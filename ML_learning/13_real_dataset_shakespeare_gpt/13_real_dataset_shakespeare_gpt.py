import os
import math
import torch
import torch.nn as nn
import torch.nn.functional as F


# ==========================================
# 1. 문자 단위 토크나이저
# ==========================================
class CharTokenizer:
    """줄바꿈, 공백, 문장부호를 포함한 모든 글자를 고유 토큰 ID로 변환하는 문자 단위 토크나이저"""
    def __init__(self, text):
        self.chars = sorted(list(set(text)))
        self.vocab_size = len(self.chars)
        self.stoi = {ch: i for i, ch in enumerate(self.chars)}
        self.itos = {i: ch for i, ch in enumerate(self.chars)}

    def encode(self, s):
        return [self.stoi[c] for c in s if c in self.stoi]

    def decode(self, ids):
        return "".join([self.itos[i] for i in ids])


# ==========================================
# 2. CausalMiniGPT 아키텍처 (배치 학습 & 샘플링 지원)
# ==========================================
class CausalMultiHeadAttention(nn.Module):
    def __init__(self, embed_dim, num_heads, max_seq_len):
        super().__init__()
        assert embed_dim % num_heads == 0
        self.embed_dim = embed_dim
        self.num_heads = num_heads
        self.head_dim = embed_dim // num_heads

        self.q_linear = nn.Linear(embed_dim, embed_dim)
        self.k_linear = nn.Linear(embed_dim, embed_dim)
        self.v_linear = nn.Linear(embed_dim, embed_dim)
        self.out_linear = nn.Linear(embed_dim, embed_dim)

        mask = torch.tril(torch.ones(max_seq_len, max_seq_len))
        self.register_buffer("mask", mask)

    def forward(self, x):
        batch_size, seq_len, _ = x.shape

        Q = self.q_linear(x).view(batch_size, seq_len, self.num_heads, self.head_dim).transpose(1, 2)
        K = self.k_linear(x).view(batch_size, seq_len, self.num_heads, self.head_dim).transpose(1, 2)
        V = self.v_linear(x).view(batch_size, seq_len, self.num_heads, self.head_dim).transpose(1, 2)

        scores = torch.matmul(Q, K.transpose(-2, -1)) / math.sqrt(self.head_dim)
        scores = scores.masked_fill(self.mask[:seq_len, :seq_len] == 0, float("-inf"))

        attention_weights = F.softmax(scores, dim=-1)
        context = torch.matmul(attention_weights, V)

        context = context.transpose(1, 2).contiguous().view(batch_size, seq_len, self.embed_dim)
        return self.out_linear(context)


class FeedForward(nn.Module):
    def __init__(self, embed_dim, ff_dim):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(embed_dim, ff_dim),
            nn.GELU(),
            nn.Linear(ff_dim, embed_dim),
        )

    def forward(self, x):
        return self.net(x)


class TransformerBlock(nn.Module):
    def __init__(self, embed_dim, num_heads, ff_dim, max_seq_len):
        super().__init__()
        self.attention = CausalMultiHeadAttention(embed_dim, num_heads, max_seq_len)
        self.norm1 = nn.LayerNorm(embed_dim)
        self.ffn = FeedForward(embed_dim, ff_dim)
        self.norm2 = nn.LayerNorm(embed_dim)

    def forward(self, x):
        x = self.norm1(x + self.attention(x))
        x = self.norm2(x + self.ffn(x))
        return x


class CausalMiniGPT(nn.Module):
    def __init__(self, vocab_size, max_seq_len, embed_dim, num_heads, ff_dim, num_layers):
        super().__init__()
        self.max_seq_len = max_seq_len
        self.token_embedding = nn.Embedding(vocab_size, embed_dim)
        self.position_embedding = nn.Embedding(max_seq_len, embed_dim)
        self.blocks = nn.ModuleList(
            [TransformerBlock(embed_dim, num_heads, ff_dim, max_seq_len) for _ in range(num_layers)]
        )
        self.final_norm = nn.LayerNorm(embed_dim)
        self.lm_head = nn.Linear(embed_dim, vocab_size)

    def forward(self, input_ids):
        batch_size, seq_len = input_ids.shape
        positions = torch.arange(0, seq_len, device=input_ids.device).unsqueeze(0)
        x = self.token_embedding(input_ids) + self.position_embedding(positions)

        for block in self.blocks:
            x = block(x)

        x = self.final_norm(x)
        return self.lm_head(x)

    @torch.no_grad()
    def generate(self, input_ids, max_new_tokens, temperature=0.8, top_k=10):
        self.eval()
        for _ in range(max_new_tokens):
            idx_cond = input_ids[:, -self.max_seq_len :]
            logits = self(idx_cond)
            scaled_logits = logits[:, -1, :] / temperature

            if top_k is not None:
                v, _ = torch.topk(scaled_logits, min(top_k, scaled_logits.size(-1)))
                scaled_logits[scaled_logits < v[:, [-1]]] = float("-inf")

            probs = F.softmax(scaled_logits, dim=-1)
            next_token = torch.multinomial(probs, num_samples=1)
            input_ids = torch.cat((input_ids, next_token), dim=1)
        return input_ids


# ==========================================
# 3. 미니배치(Mini-Batch) 생성 및 훈련/검증 루프
# ==========================================
def get_batch(data_tensor, batch_size, block_size, device):
    """긴 텍스트 텐서에서 무작위 시작 위치(ix)를 batch_size개 뽑아 (X, Y) 쌍 구성"""
    ix = torch.randint(len(data_tensor) - block_size, (batch_size,))
    x = torch.stack([data_tensor[i : i + block_size] for i in ix])
    y = torch.stack([data_tensor[i + 1 : i + block_size + 1] for i in ix])
    return x.to(device), y.to(device)


@torch.no_grad()
def estimate_loss(model, train_data, val_data, batch_size, block_size, device, eval_iters=20):
    """훈련 데이터와 검증 데이터 각각의 평균 오차(Loss)를 측정하여 과적합 감시"""
    out = {}
    model.eval()
    criterion = nn.CrossEntropyLoss()
    for split, data in [("train", train_data), ("val", val_data)]:
        losses = torch.zeros(eval_iters)
        for k in range(eval_iters):
            X, Y = get_batch(data, batch_size, block_size, device)
            logits = model(X)
            loss = criterion(logits.view(-1, logits.size(-1)), Y.reshape(-1))
            losses[k] = loss.item()
        out[split] = losses.mean().item()
    model.train()
    return out


if __name__ == "__main__":
    torch.manual_seed(42)

    # 1. 연산 장치 자동 선택 (CUDA -> Apple MPS -> CPU)
    if torch.cuda.is_available():
        device = "cuda"
    elif torch.backends.mps.is_available():
        device = "mps"
    else:
        device = "cpu"
    print(f"사용 중인 연산 장치(Device): {device}")

    # 2. 분리된 외부 데이터 파일(input.txt) 로드
    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(base_dir, "input.txt")

    if not os.path.exists(data_path):
        raise FileNotFoundError(f"데이터 파일을 찾을 수 없습니다: {data_path}\n먼저 같은 폴더에 'input.txt'를 생성해 주세요.")

    with open(data_path, "r", encoding="utf-8") as f:
        text = f.read()
    print(f"데이터 파일 로드 완료: {data_path}")

    tokenizer = CharTokenizer(text)
    full_data = torch.tensor(tokenizer.encode(text), dtype=torch.long)

    # 3. 훈련용(90%)과 검증용(10%) 데이터 분할
    n = int(0.9 * len(full_data))
    train_data = full_data[:n]
    val_data = full_data[n:]
    print(f"전체 글자 수: {len(full_data)}자 | 고유 문자(vocab_size): {tokenizer.vocab_size}개")
    print(f"훈련 데이터: {len(train_data)}자 | 검증 데이터: {len(val_data)}자\n")

    # 하이퍼파라미터 설정
    block_size = 32   # 한 번에 문맥을 파악할 최대 길이 (32글자)
    batch_size = 16   # 한 스텝에 동시에 병렬 학습할 문장 조각 수
    embed_dim = 64
    num_heads = 4
    ff_dim = 256
    num_layers = 3
    max_steps = 400

    model = CausalMiniGPT(
        vocab_size=tokenizer.vocab_size,
        max_seq_len=block_size,
        embed_dim=embed_dim,
        num_heads=num_heads,
        ff_dim=ff_dim,
        num_layers=num_layers,
    ).to(device)

    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.AdamW(model.parameters(), lr=3e-3)

    # 4. 미니배치 훈련 루프
    for step in range(1, max_steps + 1):
        if step % 100 == 0 or step == 1:
            losses = estimate_loss(model, train_data, val_data, batch_size, block_size, device)
            print(f"Step [{step:3d}/{max_steps}] | Train Loss: {losses['train']:.4f} | Val Loss: {losses['val']:.4f}")

        xb, yb = get_batch(train_data, batch_size, block_size, device)
        optimizer.zero_grad()
        logits = model(xb)
        loss = criterion(logits.view(-1, tokenizer.vocab_size), yb.reshape(-1))
        loss.backward()
        optimizer.step()

    # 5. 학습된 모델로 희곡 대본 스타일 텍스트 생성
    print("\n--- 학습된 모델의 셰익스피어 스타일 대본 생성 결과 ---")
    prompt = "First Citizen:\n"
    context = torch.tensor([tokenizer.encode(prompt)], dtype=torch.long, device=device)
    generated_ids = model.generate(context, max_new_tokens=200, temperature=0.8, top_k=10)
    print(tokenizer.decode(generated_ids[0].tolist()))
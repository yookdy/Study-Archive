import os
import math
import torch
import torch.nn as nn
import torch.nn.functional as F


# ==========================================
# 1. 문자 단위 토크나이저
# ==========================================
class CharTokenizer:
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
# 2. Dropout이 적용된 CausalMiniGPT 아키텍처
# ==========================================
class CausalMultiHeadAttention(nn.Module):
    def __init__(self, embed_dim, num_heads, max_seq_len, dropout=0.2):
        super().__init__()
        assert embed_dim % num_heads == 0
        self.embed_dim = embed_dim
        self.num_heads = num_heads
        self.head_dim = embed_dim // num_heads

        self.q_linear = nn.Linear(embed_dim, embed_dim)
        self.k_linear = nn.Linear(embed_dim, embed_dim)
        self.v_linear = nn.Linear(embed_dim, embed_dim)
        self.out_linear = nn.Linear(embed_dim, embed_dim)

        # 어텐션 가중치와 최종 출력에 각각 Dropout 적용
        self.attn_dropout = nn.Dropout(dropout)
        self.resid_dropout = nn.Dropout(dropout)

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
        attention_weights = self.attn_dropout(attention_weights)

        context = torch.matmul(attention_weights, V)
        context = context.transpose(1, 2).contiguous().view(batch_size, seq_len, self.embed_dim)
        return self.resid_dropout(self.out_linear(context))


class FeedForward(nn.Module):
    def __init__(self, embed_dim, ff_dim, dropout=0.2):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(embed_dim, ff_dim),
            nn.GELU(),
            nn.Linear(ff_dim, embed_dim),
            nn.Dropout(dropout),
        )

    def forward(self, x):
        return self.net(x)


class TransformerBlock(nn.Module):
    def __init__(self, embed_dim, num_heads, ff_dim, max_seq_len, dropout=0.2):
        super().__init__()
        self.attention = CausalMultiHeadAttention(embed_dim, num_heads, max_seq_len, dropout)
        self.norm1 = nn.LayerNorm(embed_dim)
        self.ffn = FeedForward(embed_dim, ff_dim, dropout)
        self.norm2 = nn.LayerNorm(embed_dim)

    def forward(self, x):
        x = self.norm1(x + self.attention(x))
        x = self.norm2(x + self.ffn(x))
        return x


class CausalMiniGPT(nn.Module):
    def __init__(self, vocab_size, max_seq_len, embed_dim, num_heads, ff_dim, num_layers, dropout=0.2):
        super().__init__()
        self.max_seq_len = max_seq_len
        self.token_embedding = nn.Embedding(vocab_size, embed_dim)
        self.position_embedding = nn.Embedding(max_seq_len, embed_dim)
        self.emb_dropout = nn.Dropout(dropout)

        self.blocks = nn.ModuleList(
            [TransformerBlock(embed_dim, num_heads, ff_dim, max_seq_len, dropout) for _ in range(num_layers)]
        )
        self.final_norm = nn.LayerNorm(embed_dim)
        self.lm_head = nn.Linear(embed_dim, vocab_size)

    def forward(self, input_ids):
        batch_size, seq_len = input_ids.shape
        positions = torch.arange(0, seq_len, device=input_ids.device).unsqueeze(0)
        x = self.emb_dropout(self.token_embedding(input_ids) + self.position_embedding(positions))

        for block in self.blocks:
            x = block(x)

        x = self.final_norm(x)
        return self.lm_head(x)

    @torch.no_grad()
    def generate(self, input_ids, max_new_tokens, temperature=0.8, top_k=10):
        # eval() 모드에서는 모든 Dropout 계층이 자동으로 비활성화되어 전체 뉴런을 사용함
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
# 3. 미니배치 생성 및 평가 함수
# ==========================================
def get_batch(data_tensor, batch_size, block_size, device):
    ix = torch.randint(len(data_tensor) - block_size, (batch_size,))
    x = torch.stack([data_tensor[i : i + block_size] for i in ix])
    y = torch.stack([data_tensor[i + 1 : i + block_size + 1] for i in ix])
    return x.to(device), y.to(device)


@torch.no_grad()
def estimate_loss(model, train_data, val_data, batch_size, block_size, device, eval_iters=20):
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


# ==========================================
# 4. 스케줄러 & 체크포인트 기반 실전 학습 루프
# ==========================================
if __name__ == "__main__":
    torch.manual_seed(42)

    if torch.cuda.is_available():
        device = "cuda"
    elif torch.backends.mps.is_available():
        device = "mps"
    else:
        device = "cpu"
    print(f"사용 중인 연산 장치(Device): {device}")

    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(base_dir, "input.txt")
    ckpt_path = os.path.join(base_dir, "best_gpt.pt")

    if not os.path.exists(data_path):
        raise FileNotFoundError(f"데이터 파일을 찾을 수 없습니다: {data_path}")

    with open(data_path, "r", encoding="utf-8") as f:
        text = f.read()

    tokenizer = CharTokenizer(text)
    full_data = torch.tensor(tokenizer.encode(text), dtype=torch.long)

    n = int(0.9 * len(full_data))
    train_data = full_data[:n]
    val_data = full_data[n:]

    # 하이퍼파라미터 설정
    block_size = 32
    batch_size = 16
    embed_dim = 64
    num_heads = 4
    ff_dim = 256
    num_layers = 3
    dropout = 0.2
    max_steps = 400
    initial_lr = 3e-3

    model = CausalMiniGPT(
        vocab_size=tokenizer.vocab_size,
        max_seq_len=block_size,
        embed_dim=embed_dim,
        num_heads=num_heads,
        ff_dim=ff_dim,
        num_layers=num_layers,
        dropout=dropout,
    ).to(device)

    criterion = nn.CrossEntropyLoss()
    # weight_decay=0.01을 추가하여 가중치가 과도하게 커지는 현상 추가 억제
    optimizer = torch.optim.AdamW(model.parameters(), lr=initial_lr, weight_decay=0.01)
    # CosineAnnealingLR: 학습이 진행됨에 따라 학습률을 initial_lr에서 eta_min까지 코사인 곡선으로 감소
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=max_steps, eta_min=1e-4)

    best_val_loss = float("inf")

    for step in range(1, max_steps + 1):
        if step % 100 == 0 or step == 1:
            losses = estimate_loss(model, train_data, val_data, batch_size, block_size, device)
            current_lr = scheduler.get_last_lr()[0]
            print(
                f"Step [{step:3d}/{max_steps}] | LR: {current_lr:.5f} | "
                f"Train Loss: {losses['train']:.4f} | Val Loss: {losses['val']:.4f}"
            )

            # 검증 오차가 최소 기록을 경신할 때마다 최적 가중치 저장
            if losses["val"] < best_val_loss:
                best_val_loss = losses["val"]
                torch.save(model.state_dict(), ckpt_path)

        xb, yb = get_batch(train_data, batch_size, block_size, device)
        optimizer.zero_grad()
        logits = model(xb)
        loss = criterion(logits.view(-1, tokenizer.vocab_size), yb.reshape(-1))
        loss.backward()
        optimizer.step()
        scheduler.step()  # 매 스텝마다 학습률 갱신

    # 가장 일반화 성능이 좋았던(Val Loss가 최저였던) 체크포인트 복원 후 생성
    print(f"\n최저 Val Loss({best_val_loss:.4f}) 체크포인트를 로드하여 대본을 생성합니다...")
    model.load_state_dict(torch.load(ckpt_path, map_location=device, weights_only=True))

    prompt = "First Citizen:\n"
    context = torch.tensor([tokenizer.encode(prompt)], dtype=torch.long, device=device)
    generated_ids = model.generate(context, max_new_tokens=200, temperature=0.8, top_k=10)
    print(tokenizer.decode(generated_ids[0].tolist()))
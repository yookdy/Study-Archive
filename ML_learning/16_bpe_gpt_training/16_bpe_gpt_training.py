import os
import math
from collections import Counter
import torch
import torch.nn as nn
import torch.nn.functional as F


# ==========================================
# 1. 바이트 레벨 BPE 토크나이저 (15번 통합)
# ==========================================
class SimpleBPETokenizer:
    def __init__(self):
        self.merges = {}
        self.vocab = {idx: bytes([idx]) for idx in range(256)}
        self.vocab_size = 256

    @staticmethod
    def _get_stats(ids):
        return Counter(zip(ids, ids[1:]))

    @staticmethod
    def _merge(ids, pair, new_id):
        new_ids = []
        i = 0
        while i < len(ids):
            if i < len(ids) - 1 and ids[i] == pair[0] and ids[i + 1] == pair[1]:
                new_ids.append(new_id)
                i += 2
            else:
                new_ids.append(ids[i])
                i += 1
        return new_ids

    def train(self, text, vocab_size=300):
        assert vocab_size >= 256
        num_merges = vocab_size - 256
        ids = list(text.encode("utf-8"))
        original_len = len(ids)

        for i in range(num_merges):
            stats = self._get_stats(ids)
            if not stats:
                break
            top_pair = max(stats, key=stats.get)
            new_id = 256 + i
            ids = self._merge(ids, top_pair, new_id)
            self.merges[top_pair] = new_id
            self.vocab[new_id] = self.vocab[top_pair[0]] + self.vocab[top_pair[1]]

        self.vocab_size = len(self.vocab)
        print(
            f"[BPE 학습 완료] vocab_size={self.vocab_size} | "
            f"{original_len:,} -> {len(ids):,} 토큰 ({original_len / len(ids):.2f}x 압축)"
        )
        return ids

    def encode(self, text):
        ids = list(text.encode("utf-8"))
        while len(ids) >= 2:
            stats = self._get_stats(ids)
            pair = min(stats, key=lambda p: self.merges.get(p, float("inf")))
            if pair not in self.merges:
                break
            ids = self._merge(ids, pair, self.merges[pair])
        return ids

    def decode(self, ids):
        byte_stream = b"".join(self.vocab[i] for i in ids if i in self.vocab)
        return byte_stream.decode("utf-8", errors="replace")


# ==========================================
# 2. CausalMiniGPT 아키텍처 (14번 동일)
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

        attention_weights = self.attn_dropout(F.softmax(scores, dim=-1))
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
        _, seq_len = input_ids.shape
        positions = torch.arange(0, seq_len, device=input_ids.device).unsqueeze(0)
        x = self.emb_dropout(self.token_embedding(input_ids) + self.position_embedding(positions))

        for block in self.blocks:
            x = block(x)

        return self.lm_head(self.final_norm(x))

    @torch.no_grad()
    def generate(self, input_ids, max_new_tokens, temperature=0.8, top_k=15):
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
# 4. BPE 기반 Mini-GPT 학습 및 생성 루프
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
    ckpt_path = os.path.join(base_dir, "best_bpe_gpt.pt")

    if not os.path.exists(data_path):
        raise FileNotFoundError(f"데이터 파일을 찾을 수 없습니다: {data_path}")

    with open(data_path, "r", encoding="utf-8") as f:
        text = f.read()

    # ① BPE 토크나이저 학습 및 전체 데이터 토큰화
    target_vocab_size = 300
    tokenizer = SimpleBPETokenizer()
    encoded_ids = tokenizer.train(text, vocab_size=target_vocab_size)
    full_data = torch.tensor(encoded_ids, dtype=torch.long)

    n = int(0.9 * len(full_data))
    train_data = full_data[:n]
    val_data = full_data[n:]

    # ② 하이퍼파라미터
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
    optimizer = torch.optim.AdamW(model.parameters(), lr=initial_lr, weight_decay=0.01)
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
            if losses["val"] < best_val_loss:
                best_val_loss = losses["val"]
                torch.save(model.state_dict(), ckpt_path)

        xb, yb = get_batch(train_data, batch_size, block_size, device)
        optimizer.zero_grad()
        logits = model(xb)
        loss = criterion(logits.view(-1, tokenizer.vocab_size), yb.reshape(-1))
        loss.backward()
        optimizer.step()
        scheduler.step()

    # ③ 최적 체크포인트 복원 후 BPE 토큰 단위 생성
    print(f"\n최저 Val Loss({best_val_loss:.4f}) 체크포인트를 로드하여 생성합니다...")
    model.load_state_dict(torch.load(ckpt_path, map_location=device, weights_only=True))

    prompt = "First Citizen:\n"
    prompt_ids = tokenizer.encode(prompt)
    print(f"프롬프트 토큰 수: {len(prompt_ids)}개 (원문 글자 수: {len(prompt)}자)")

    context = torch.tensor([prompt_ids], dtype=torch.long, device=device)
    generated_ids = model.generate(context, max_new_tokens=100, temperature=0.8, top_k=15)
    print("\n[생성 결과]")
    print(tokenizer.decode(generated_ids[0].tolist()))
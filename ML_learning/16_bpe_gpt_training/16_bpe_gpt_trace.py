import os
import math
from collections import Counter
import torch
import torch.nn as nn
import torch.nn.functional as F


# ==========================================
# 1. 바이트 레벨 BPE 토크나이저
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
        print("=" * 70)
        print(f"[1단계: BPE 사전 학습 완료] vocab_size={self.vocab_size}")
        print(f"  원본 바이트 수: {original_len:,} -> 압축된 토큰 수: {len(ids):,} ({original_len / len(ids):.2f}x 압축)")
        return ids

    def decode_piece(self, token_id):
        return repr(self.vocab[token_id].decode("utf-8", errors="replace"))


# ==========================================
# 2. CausalMiniGPT (16번 동일 구조)
# ==========================================
class CausalMultiHeadAttention(nn.Module):
    def __init__(self, embed_dim, num_heads, max_seq_len, dropout=0.2):
        super().__init__()
        self.num_heads = num_heads
        self.head_dim = embed_dim // num_heads
        self.embed_dim = embed_dim

        self.q_linear = nn.Linear(embed_dim, embed_dim)
        self.k_linear = nn.Linear(embed_dim, embed_dim)
        self.v_linear = nn.Linear(embed_dim, embed_dim)
        self.out_linear = nn.Linear(embed_dim, embed_dim)
        self.attn_dropout = nn.Dropout(dropout)
        self.resid_dropout = nn.Dropout(dropout)

        mask = torch.tril(torch.ones(max_seq_len, max_seq_len))
        self.register_buffer("mask", mask)

    def forward(self, x):
        B, T, _ = x.shape
        Q = self.q_linear(x).view(B, T, self.num_heads, self.head_dim).transpose(1, 2)
        K = self.k_linear(x).view(B, T, self.num_heads, self.head_dim).transpose(1, 2)
        V = self.v_linear(x).view(B, T, self.num_heads, self.head_dim).transpose(1, 2)

        scores = torch.matmul(Q, K.transpose(-2, -1)) / math.sqrt(self.head_dim)
        scores = scores.masked_fill(self.mask[:T, :T] == 0, float("-inf"))
        attn = self.attn_dropout(F.softmax(scores, dim=-1))

        out = torch.matmul(attn, V).transpose(1, 2).contiguous().view(B, T, self.embed_dim)
        return self.resid_dropout(self.out_linear(out))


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
        self.token_embedding = nn.Embedding(vocab_size, embed_dim)
        self.position_embedding = nn.Embedding(max_seq_len, embed_dim)
        self.emb_dropout = nn.Dropout(dropout)
        self.blocks = nn.ModuleList(
            [TransformerBlock(embed_dim, num_heads, ff_dim, max_seq_len, dropout) for _ in range(num_layers)]
        )
        self.final_norm = nn.LayerNorm(embed_dim)
        self.lm_head = nn.Linear(embed_dim, vocab_size)

    def forward(self, input_ids):
        _, T = input_ids.shape
        pos = torch.arange(0, T, device=input_ids.device).unsqueeze(0)
        x = self.emb_dropout(self.token_embedding(input_ids) + self.position_embedding(pos))
        for block in self.blocks:
            x = block(x)
        return self.lm_head(self.final_norm(x))


def get_batch(data_tensor, batch_size, block_size, device):
    ix = torch.randint(len(data_tensor) - block_size, (batch_size,))
    x = torch.stack([data_tensor[i : i + block_size] for i in ix])
    y = torch.stack([data_tensor[i + 1 : i + block_size + 1] for i in ix])
    return x.to(device), y.to(device)


# ==========================================
# 3. 학습 내부 과정 추적 실행
# ==========================================
if __name__ == "__main__":
    torch.manual_seed(42)
    device = "cuda" if torch.cuda.is_available() else ("mps" if torch.backends.mps.is_available() else "cpu")

    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(base_dir, "input.txt")

    if not os.path.exists(data_path):
        raise FileNotFoundError(f"데이터 파일을 찾을 수 없습니다: {data_path}")

    with open(data_path, "r", encoding="utf-8") as f:
        text = f.read()

    # ① BPE 학습 (한 번만 실행)
    tokenizer = SimpleBPETokenizer()
    encoded_ids = tokenizer.train(text, vocab_size=300)
    full_data = torch.tensor(encoded_ids, dtype=torch.long)
    train_data = full_data[: int(0.9 * len(full_data))]

    # ② 모델 & 옵티마이저 초기화
    block_size, batch_size = 32, 16
    embed_dim, num_heads, ff_dim, num_layers = 64, 4, 256, 3
    max_steps = 400
    trace_steps = {1, 2, 100, 200, 400}  # 상세 추적할 스텝

    model = CausalMiniGPT(
        tokenizer.vocab_size, block_size, embed_dim, num_heads, ff_dim, num_layers, dropout=0.2
    ).to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.AdamW(model.parameters(), lr=3e-3, weight_decay=0.01)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=max_steps, eta_min=1e-4)

    for step in range(1, max_steps + 1):
        xb, yb = get_batch(train_data, batch_size, block_size, device)

        optimizer.zero_grad()
        logits = model(xb)  # [16, 32, 300]
        loss = criterion(logits.view(-1, tokenizer.vocab_size), yb.reshape(-1))
        loss.backward()

        if step in trace_steps:
            # 0번 조각의 마지막 위치(t=31)에서 모델이 예측한 Top-3 토큰 확인
            with torch.no_grad():
                probs_last = F.softmax(logits[0, -1, :], dim=-1)
                top_probs, top_ids = torch.topk(probs_last, k=3)
                target_id = yb[0, -1].item()
                target_prob = probs_last[target_id].item()

                # 가중치 변화량 측정을 위해 업데이트 전 lm_head 가중치 복사
                w_before = model.lm_head.weight.detach().clone()
                grad_norm_lm = model.lm_head.weight.grad.norm().item()
                grad_norm_q = model.blocks[0].attention.q_linear.weight.grad.norm().item()

        optimizer.step()
        scheduler.step()

        if step in trace_steps:
            with torch.no_grad():
                delta_w = (model.lm_head.weight.detach() - w_before).norm().item()

            print("\n" + "=" * 70)
            print(f"[Step {step:3d}/{max_steps}] LR: {scheduler.get_last_lr()[0]:.5f} | Train Loss: {loss.item():.4f}")
            print(f"  - 배치 텐서 크기: X={list(xb.shape)} -> logits={list(logits.shape)}")

            # 0번 조각의 앞 8개 입력 토큰만 샘플 출력
            sample_in = [tokenizer.decode_piece(i) for i in xb[0, :8].tolist()]
            print(f"  - 0번 조각 입력(앞 8토큰): {sample_in}")

            # 예측 확률 비교
            preds_str = ", ".join(
                f"{tokenizer.decode_piece(i.item())}({p.item()*100:.1f}%)" for i, p in zip(top_ids, top_probs)
            )
            print(f"  - 0번 조각 마지막 위치 예측 Top-3: {preds_str}")
            print(f"  - 실제 정답 토큰: {tokenizer.decode_piece(target_id)} (부여한 확률: {target_prob*100:.2f}%)")

            # 기울기 및 실제 가중치 업데이트 크기
            print(f"  - 기울기 크기(Grad Norm): lm_head={grad_norm_lm:.4f} | block0.Q={grad_norm_q:.4f}")
            print(f"  - 가중치 변화량(||ΔW_lm||): {delta_w:.6f}")
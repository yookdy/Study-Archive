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
# 2. MiniGPT 아키텍처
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
        masked_scores = scores.masked_fill(self.mask[:seq_len, :seq_len] == 0, float("-inf"))
        attention_weights = F.softmax(masked_scores, dim=-1)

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


# ==========================================
# 3. 두 32문자 행렬의 상호 기울기 계산 및 업데이트 과정 출력
# ==========================================
if __name__ == "__main__":
    torch.manual_seed(42)
    device = "cpu"

    # 1. input.txt 파일 로드
    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(base_dir, "input.txt")

    if not os.path.exists(data_path):
        raise FileNotFoundError(
            f"데이터 파일을 찾을 수 없습니다: {data_path}\n먼저 같은 폴더에 'input.txt'를 생성해 주세요."
        )

    with open(data_path, "r", encoding="utf-8") as f:
        full_text = f.read()

    block_size = 32
    # 서로 다른 두 개의 32문자 구간을 뽑기 위해 최소 65자 필요
    if len(full_text) < (block_size * 2) + 1:
        raise ValueError(f"input.txt의 글자 수가 부족합니다. 최소 {(block_size * 2) + 1}자 이상이어야 합니다.")

    tokenizer = CharTokenizer(full_text)
    full_ids = torch.tensor(tokenizer.encode(full_text), dtype=torch.long, device=device)

    # 서로 다른 32문자 행렬 쌍 구성 (청크 A: 0~32번째, 청크 B: 32~64번째)
    text_A = full_text[0:block_size]
    text_B = full_text[block_size : block_size * 2]

    xb_A = full_ids[0:block_size].unsqueeze(0)                    # Shape: (1, 32)
    yb_A = full_ids[1 : block_size + 1].unsqueeze(0)              # Shape: (1, 32)

    xb_B = full_ids[block_size : block_size * 2].unsqueeze(0)     # Shape: (1, 32)
    yb_B = full_ids[block_size + 1 : (block_size * 2) + 1].unsqueeze(0) # Shape: (1, 32)

    print(f"파일 로드 완료: {data_path}")
    print(f"[문장 행렬 A (32자)]: {repr(text_A)}")
    print(f"[문장 행렬 B (32자)]: {repr(text_B)}\n")

    # 모델 및 옵티마이저 초기화
    model = CausalMiniGPT(
        vocab_size=tokenizer.vocab_size,
        max_seq_len=block_size,
        embed_dim=8,
        num_heads=2,
        ff_dim=16,
        num_layers=2,
    ).to(device)

    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.05)
    max_steps = 30

    # 추적할 대상 가중치 행렬: 첫 번째 블록의 Query 선형 변환 가중치 (8x8 행렬)
    target_weight = model.blocks[0].attention.q_linear.weight

    for step in range(1, max_steps + 1):
        show_detail = step in [1, 15, 30]

        # ---------------------------------------------------------
        # [단계 1] 첫 번째 32문자 행렬(A)이 만드는 기울기 행렬 계산
        # ---------------------------------------------------------
        optimizer.zero_grad()
        logits_A = model(xb_A)
        loss_A = criterion(logits_A.view(-1, tokenizer.vocab_size), yb_A.reshape(-1))
        loss_A.backward()
        grad_A = target_weight.grad.clone()  # A의 기울기 행렬 복사 저장

        # ---------------------------------------------------------
        # [단계 2] 두 번째 32문자 행렬(B)이 만드는 기울기 행렬 계산
        # ---------------------------------------------------------
        optimizer.zero_grad()
        logits_B = model(xb_B)
        loss_B = criterion(logits_B.view(-1, tokenizer.vocab_size), yb_B.reshape(-1))
        loss_B.backward()
        grad_B = target_weight.grad.clone()  # B의 기울기 행렬 복사 저장

        # ---------------------------------------------------------
        # [단계 3] 두 기울기 행렬의 상호 관계 분석 및 평균 기울기 적용
        # ---------------------------------------------------------
        # 실제 배치 학습(Batch Size=2)과 동일하게 두 기울기의 평균을 계산
        combined_grad = (grad_A + grad_B) / 2.0

        # 두 기울기 행렬 간의 방향 일치도(코사인 유사도) 계산
        cos_sim = F.cosine_similarity(grad_A.flatten(), grad_B.flatten(), dim=0).item()

        if show_detail:
            print("=" * 75)
            print(f"★ Step {step:2d} / {max_steps} - 두 32문자 행렬의 기울기 상호작용 및 가중치 업데이트 ★")
            print(f"  * Loss A: {loss_A.item():.4f} | Loss B: {loss_B.item():.4f}")
            print(f"  * 두 기울기 행렬의 방향 유사도(Cosine Similarity): {cos_sim:.4f}")
            print("    (1에 가까울수록 두 문장이 같은 방향으로 가중치 수정을 요구, 음수면 서로 반대 방향)")

            print("\n  [1] 업데이트 전 가중치 행렬 W_q (상위 4x4):")
            print(target_weight[:4, :4].detach().round(decimals=4))

            print("\n  [2] 문장 행렬 A가 요구하는 기울기 행렬 grad_A (상위 4x4):")
            print(grad_A[:4, :4].round(decimals=4))

            print("\n  [3] 문장 행렬 B가 요구하는 기울기 행렬 grad_B (상위 4x4):")
            print(grad_B[:4, :4].round(decimals=4))

            print("\n  [4] 서로 상쇄/보완되어 최종 합성된 평균 기울기 (grad_A + grad_B)/2 (상위 4x4):")
            print(combined_grad[:4, :4].round(decimals=4))

        # 모델의 모든 파라미터에 대해 배치(A+B) 기울기를 적용하여 업데이트
        optimizer.zero_grad()
        xb_batch = torch.cat([xb_A, xb_B], dim=0)  # Shape: (2, 32)
        yb_batch = torch.cat([yb_A, yb_B], dim=0)  # Shape: (2, 32)
        logits_batch = model(xb_batch)
        total_loss = criterion(logits_batch.view(-1, tokenizer.vocab_size), yb_batch.reshape(-1))
        total_loss.backward()
        optimizer.step()

        if show_detail:
            print("\n  [5] 기울기 반영 후 업데이트된 새 가중치 행렬 W_q (상위 4x4):")
            print(target_weight[:4, :4].detach().round(decimals=4))
            print("=" * 75 + "\n")
        elif step % 5 == 0:
            print(f"Step [{step:2d}/{max_steps}] | Total Loss: {total_loss.item():.4f} | 기울기 코사인 유사도: {cos_sim:.4f}")
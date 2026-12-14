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
# 2. 행렬 추적 기능이 포함된 MiniGPT 아키텍처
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

    def forward(self, x, verbose=False):
        batch_size, seq_len, _ = x.shape

        # 1) Q, K, V 선형 변환 및 헤드 분할
        Q = self.q_linear(x).view(batch_size, seq_len, self.num_heads, self.head_dim).transpose(1, 2)
        K = self.k_linear(x).view(batch_size, seq_len, self.num_heads, self.head_dim).transpose(1, 2)
        V = self.v_linear(x).view(batch_size, seq_len, self.num_heads, self.head_dim).transpose(1, 2)

        # 2) 유사도 행렬(Attention Scores) 계산: Q @ K^T
        scores = torch.matmul(Q, K.transpose(-2, -1)) / math.sqrt(self.head_dim)

        # 3) 미래 토큰 가리기 (Causal Masking)
        masked_scores = scores.masked_fill(self.mask[:seq_len, :seq_len] == 0, float("-inf"))

        # 4) 확률 분포(Attention Weights) 변환
        attention_weights = F.softmax(masked_scores, dim=-1)

        # 5) 가중합(Context Vector) 계산
        context = torch.matmul(attention_weights, V)
        context = context.transpose(1, 2).contiguous().view(batch_size, seq_len, self.embed_dim)
        out = self.out_linear(context)

        if verbose:
            print("\n  [Attention 내부 행렬 생성 과정 - 첫 번째 배치, 첫 번째 헤드 기준]")
            print(f"  - 가중치 행렬 W_q (상위 4x4):\n{self.q_linear.weight[:4, :4].detach().round(decimals=3)}")
            print(f"  - Q 행렬 Shape: {tuple(Q.shape)} | 상위 4x4:\n{Q[0, 0, :4, :4].detach().round(decimals=3)}")
            print(f"  - K 행렬 Shape: {tuple(K.shape)} | 상위 4x4:\n{K[0, 0, :4, :4].detach().round(decimals=3)}")
            print(f"  - 마스킹 전 유사도 행렬(Scores) (상위 4x4):\n{scores[0, 0, :4, :4].detach().round(decimals=3)}")
            print(f"  - Softmax 후 어텐션 가중치 행렬(Weights) (상위 4x4 - 하삼각 형태):\n{attention_weights[0, 0, :4, :4].detach().round(decimals=3)}")

        return out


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

    def forward(self, x, verbose=False):
        x = self.norm1(x + self.attention(x, verbose=verbose))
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

    def forward(self, input_ids, verbose=False):
        batch_size, seq_len = input_ids.shape
        positions = torch.arange(0, seq_len, device=input_ids.device).unsqueeze(0)

        tok_emb = self.token_embedding(input_ids)
        pos_emb = self.position_embedding(positions)
        x = tok_emb + pos_emb

        if verbose:
            print(f"\n[1] 입력 토큰 ID 행렬 Shape: {tuple(input_ids.shape)} -> 앞 8개: {input_ids[0, :8].tolist()}")
            print(f"[2] 토큰+위치 임베딩 결합 행렬 Shape: {tuple(x.shape)} | 상위 3x4:\n{x[0, :3, :4].detach().round(decimals=3)}")

        for i, block in enumerate(self.blocks):
            # 첫 번째 블록(Layer 0)에서만 내부 행렬 상세 출력
            x = block(x, verbose=(verbose and i == 0))

        x = self.final_norm(x)
        logits = self.lm_head(x)

        if verbose:
            print(f"\n[3] 최종 출력(Logits) 행렬 Shape: {tuple(logits.shape)} (배치, 글자수, 어휘사전크기)")
            print(f"    첫 번째 글자 다음 예측 점수(Logits 앞 10개):\n{logits[0, 0, :10].detach().round(decimals=3)}")

        return logits


# ==========================================
# 3. input.txt 로드 및 30회 학습 과정 행렬 모니터링
# ==========================================
if __name__ == "__main__":
    torch.manual_seed(42)
    device = "cpu"  # 행렬 출력 가독성을 위해 CPU 사용

    # 1. 같은 폴더의 input.txt 파일 로드
    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(base_dir, "input.txt")

    if not os.path.exists(data_path):
        raise FileNotFoundError(
            f"데이터 파일을 찾을 수 없습니다: {data_path}\n먼저 같은 폴더에 'input.txt'를 생성해 주세요."
        )

    with open(data_path, "r", encoding="utf-8") as f:
        full_text = f.read()

    block_size = 32  # 학습할 문자 길이 (32자)
    if len(full_text) < block_size + 1:
        raise ValueError(f"input.txt의 글자 수가 너무 적습니다. 최소 {block_size + 1}자 이상이어야 합니다.")

    # 토크나이저 구축 및 앞 33글자 추출 (입력 32자 + 정답 32자 구성용)
    tokenizer = CharTokenizer(full_text)
    sample_text = full_text[: block_size + 1]
    data = torch.tensor(tokenizer.encode(sample_text), dtype=torch.long, device=device)

    print(f"파일 로드 완료: {data_path}")
    print(f"전체 고유 문자 수(vocab_size): {tokenizer.vocab_size}개")
    print(f"학습에 사용할 32자 입력 구간: {repr(sample_text[:block_size])}\n")

    # 하이퍼파라미터 설정
    embed_dim = 8     # 임베딩 차원
    num_heads = 2     # 어텐션 헤드 수 (헤드당 4차원)
    ff_dim = 16       # FFN 은닉층 차원
    num_layers = 2    # 트랜스포머 블록 수
    max_steps = 30    # 총 30번 반복 학습

    # 입력(X: 0~31번째 글자)과 정답(Y: 1~32번째 글자)
    xb = data[:block_size].unsqueeze(0)        # Shape: (1, 32)
    yb = data[1 : block_size + 1].unsqueeze(0) # Shape: (1, 32)

    model = CausalMiniGPT(
        vocab_size=tokenizer.vocab_size,
        max_seq_len=block_size,
        embed_dim=embed_dim,
        num_heads=num_heads,
        ff_dim=ff_dim,
        num_layers=num_layers,
    ).to(device)

    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.05)

    # 30번 반복 학습 루프
    for step in range(1, max_steps + 1):
        # 1스텝(초기 상태), 15스텝(학습 중간), 30스텝(학습 완료)에서 행렬 생성 과정 출력
        show_matrices = step in [1, 15, 30]

        if show_matrices:
            print("=" * 70)
            print(f"★ Step {step:2d} / {max_steps} - 가중치 및 순전파 행렬 생성 과정 ★")

        optimizer.zero_grad()
        logits = model(xb, verbose=show_matrices)
        loss = criterion(logits.view(-1, tokenizer.vocab_size), yb.reshape(-1))
        loss.backward()

        if show_matrices:
            grad_norm = model.blocks[0].attention.q_linear.weight.grad.norm().item()
            print(f"[4] 역전파 가중치 기울기(Gradient Norm): {grad_norm:.4f}")
            print("=" * 70 + "\n")

        optimizer.step()

        if step % 5 == 0 or step == 1:
            pred_ids = torch.argmax(logits[0], dim=-1).tolist()
            pred_str = tokenizer.decode(pred_ids)
            print(f"Step [{step:2d}/{max_steps}] | Loss: {loss.item():.4f} | 예측: {repr(pred_str)}")
import math
import torch
import torch.nn as nn
import torch.nn.functional as F


# ==========================================
# 1. 토크나이저
# ==========================================
class SimpleTokenizer:
    def __init__(self, texts):
        words = set()
        for text in texts:
            words.update(text.split())
        self.vocab = sorted(list(words))
        self.word_to_id = {w: i for i, w in enumerate(self.vocab)}
        self.id_to_word = {i: w for i, w in enumerate(self.vocab)}
        self.vocab_size = len(self.vocab)

    def encode(self, text):
        return [self.word_to_id[w] for w in text.split()]

    def decode(self, ids):
        return " ".join([self.id_to_word[i] for i in ids])


# ==========================================
# 2. CausalMiniGPT 아키텍처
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
            nn.ReLU(),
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

    def forward(self, input_ids, tokenizer=None, trace=True):
        batch_size, seq_len = input_ids.shape
        positions = torch.arange(0, seq_len, device=input_ids.device).unsqueeze(0)

        # 단계 A: 정수 토큰이 임베딩 행렬([3, 4])로 변환
        x = self.token_embedding(input_ids) + self.position_embedding(positions)

        if trace:
            print(f"  [1단계: 임베딩 행렬 X_emb] shape={list(x[0].shape)}:")
            print(torch.round(x[0], decimals=3))

        # 단계 B: 트랜스포머 블록 통과 후 문맥 행렬 H([3, 4]) 산출
        for block in self.blocks:
            x = block(x)
        x = self.final_norm(x)

        if trace:
            print(f"\n  [2단계: 문맥 행렬 H] shape={list(x[0].shape)} (각 단어의 4차원 힌트):")
            print(torch.round(x[0], decimals=3))

        # 단계 C: 최종 가중치 행렬과 곱해져 [3, 8] 예측 점수 행렬(Logits) 산출
        logits = self.lm_head(x)

        if trace:
            # 3x8 행렬 전체 출력
            print(f"\n  [3단계: 전체 예측 점수 행렬 Logits] shape={list(logits[0].shape)} (3개 위치 x 8개 단어 점수):")
            print(torch.round(logits[0], decimals=3))

            # 3x8 행렬에서 맨 마지막 행([1, 8])만 추출하여 다음 단어 예측 확인
            last_row_logits = logits[0, -1:, :]  # shape: [1, 8]
            pred_ids = torch.argmax(logits[0], dim=-1).tolist()
            print(f"\n  [4단계: 마지막 줄 추출 Logits[-1]] shape={list(last_row_logits.shape)} ('사과를' 다음 단어 점수):")
            print(torch.round(last_row_logits, decimals=3))

            if tokenizer is not None:
                pred_words = [tokenizer.id_to_word[i] for i in pred_ids]
                print(f"  -> 현재 위치별 최고점 예측 ID: {pred_ids} => 단어: {pred_words}")

        return logits


# ==========================================
# 3. 20회 반복 학습 & [3, 4] -> [3, 8] -> [1, 8] 행렬 변화 추적
# ==========================================
if __name__ == "__main__":
    torch.manual_seed(42)

    corpus = [
        "나는 오늘 사과를 먹었다",
        "너는 어제 책을 읽었다",
    ]

    tokenizer = SimpleTokenizer(corpus)
    encoded_corpus = [tokenizer.encode(sentence) for sentence in corpus]
    data_tensor = torch.tensor(encoded_corpus)

    # 문제지 X (정수 ID)와 정답지 Y (정수 ID)
    X = data_tensor[:, :-1]  # shape: [2, 3]
    Y = data_tensor[:, 1:]   # shape: [2, 3]

    print("=== 0. 초기 입력 및 고정 정답지 확인 ===")
    print(f"단어 사전 (ID 매핑): {tokenizer.word_to_id}")
    print(f"문제지 X (첫 번째 문장): {X[0].tolist()} -> {[tokenizer.id_to_word[i] for i in X[0].tolist()]}")
    print(f"정답지 Y (첫 번째 문장): {Y[0].tolist()} -> {[tokenizer.id_to_word[i] for i in Y[0].tolist()]}\n")

    model = CausalMiniGPT(
        vocab_size=tokenizer.vocab_size,
        max_seq_len=8,
        embed_dim=4,
        num_heads=2,
        ff_dim=8,
        num_layers=1,
    )

    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.05)

    model.train()
    for epoch in range(1, 21):
        optimizer.zero_grad()

        print(f"\n==================== [Epoch {epoch:2d} / 20 행렬 연산 추적] ====================")

        # 1) 순전파: [3, 4] 문맥 행렬 -> [3, 8] 점수 행렬 -> [1, 8] 마지막 줄 추출 출력
        logits = model(X, tokenizer=tokenizer, trace=True)

        # 2) 채점: [3, 8] 점수 행렬과 고정 정답 Y 비교
        loss = criterion(logits.view(-1, tokenizer.vocab_size), Y.reshape(-1))

        # 업데이트 전 lm_head 가중치 행렬 스냅샷 (상위 3행)
        w_before = model.lm_head.weight[:3].detach().clone()

        # 3) 역전파 및 가중치 업데이트
        loss.backward()
        optimizer.step()

        w_after = model.lm_head.weight[:3].detach()

        print(f"\n  [5단계: 가중치 행렬 업데이트] lm_head.weight (상위 3행 변화):")
        print("  - 업데이트 전:\n", torch.round(w_before, decimals=4))
        print("  - 업데이트 후:\n", torch.round(w_after, decimals=4))
        print(f"\n  -> Epoch [{epoch:2d}/20] 요약 | Loss (오차): {loss.item():.4f} | 정답 확률 평균: {torch.exp(-loss).item()*100:.1f}%")
        print("==========================================================================")
    
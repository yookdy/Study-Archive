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
# 2. CausalMiniGPT 아키텍처 (Temperature & Top-K 샘플링 추가)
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

    def forward(self, input_ids):
        batch_size, seq_len = input_ids.shape
        positions = torch.arange(0, seq_len, device=input_ids.device).unsqueeze(0)
        x = self.token_embedding(input_ids) + self.position_embedding(positions)

        for block in self.blocks:
            x = block(x)

        x = self.final_norm(x)
        return self.lm_head(x)

    @torch.no_grad()
    def generate(self, input_ids, max_new_tokens, temperature= 1.0, top_k = None):
        """
        Temperature와 Top-K 샘플링을 적용한 텍스트 생성 함수
        - temperature: 낮을수록(0.2) 보수적/결정적, 높을수록(1.3) 창의적/무작위적
        - top_k: 확률이 높은 상위 K개 단어 후보만 남기고 나머지는 차단
        """
        self.eval()
        for _ in range(max_new_tokens):
            idx_cond = input_ids[:, -self.max_seq_len :]
            logits = self.forward(idx_cond)
            last_token_logits = logits[:, -1, :]

            scaled_logits = last_token_logits / temperature
        


# ==========================================
# 3. 다중 분기 문맥 학습 및 샘플링 전략 비교 테스트
# ==========================================
if __name__ == "__main__":
    torch.manual_seed(42)

    # 같은 시작 구절("나는 오늘") 뒤에 4가지 다른 결말이 이어지도록 데이터 구성
    corpus = [
        "나는 오늘 사과를 먹었다",
        "나는 오늘 바나나를 먹었다",
        "나는 오늘 책을 읽었다",
        "나는 오늘 코드를 작성한다",
        "우리는 매일 공부를 한다",
        "파이토치는 딥러닝 모델을 만든다",
    ]

    tokenizer = SimpleTokenizer(corpus)
    encoded_corpus = [tokenizer.encode(sentence) for sentence in corpus]
    data_tensor = torch.tensor(encoded_corpus)
    X = data_tensor[:, :-1]
    Y = data_tensor[:, 1:]

    model = CausalMiniGPT(
        vocab_size=tokenizer.vocab_size,
        max_seq_len=16,
        embed_dim=16,
        num_heads=2,
        ff_dim=64,
        num_layers=2,
    )

    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.01)

    model.train()
    for epoch in range(1, 251):
        optimizer.zero_grad()
        logits = model(X)
        loss = criterion(logits.view(-1, tokenizer.vocab_size), Y.reshape(-1))
        loss.backward()
        optimizer.step()

    print(f"학습 완료 최종 Loss: {loss.item():.4f}\n")

    prompt = "나는 오늘"
    input_ids = torch.tensor([tokenizer.encode(prompt)])

    # 전략 1: 낮은 Temperature (0.2) -> 확률 격차를 극대화해 가장 안전한 답변 위주 생성
    print("--- [전략 1] Temperature=0.2, Top-K=2 (보수적·일관된 생성) ---")
    for i in range(3):
        out = model.generate(input_ids, max_new_tokens=2, temperature=0.2, top_k=2)
        print(f"시도 {i+1}: {tokenizer.decode(out[0].tolist())}")

    # 전략 2: 높은 Temperature (1.3) -> 여러 후보의 확률을 고르게 높여 다채로운 답변 생성
    print("\n--- [전략 2] Temperature=1.3, Top-K=4 (창의적·다채로운 생성) ---")
    for i in range(3):
        out = model.generate(input_ids, max_new_tokens=2, temperature=1.3, top_k=4)
        print(f"시도 {i+1}: {tokenizer.decode(out[0].tolist())}")
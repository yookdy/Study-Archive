import os
import math
import torch
import torch.nn as nn
import torch.nn.functional as F


# ==========================================
# 1. 간단한 단어 단위 토크나이저 (01번 복습 및 연결)
# ==========================================
class SimpleTokenizer:
    def __init__(self, texts):
        words = set()
        for text in texts:
            words.update(text.split())
        # 가독성을 위해 정렬 후 고유 ID 부여
        self.vocab = sorted(list(words))
        self.word_to_id = {w: i for i, w in enumerate(self.vocab)}
        self.id_to_word = {i: w for i, w in enumerate(self.vocab)}
        self.vocab_size = len(self.vocab)

    def encode(self, text):
        return [self.word_to_id[w] for w in text.split()]

    def decode(self, ids):
        return " ".join([self.id_to_word[i] for i in ids])


# ==========================================
# 2. CausalMiniGPT 모델 아키텍처 (09번과 동일)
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
    def generate(self, input_ids, max_new_tokens):
        self.eval()  # 추론 모드로 전환
        for _ in range(max_new_tokens):
            idx_cond = input_ids[:, -self.max_seq_len :]
            logits = self(idx_cond)
            last_token_logits = logits[:, -1, :]
            probs = F.softmax(last_token_logits, dim=-1)
            next_token = torch.argmax(probs, dim=-1, keepdim=True)
            input_ids = torch.cat((input_ids, next_token), dim=1)
        return input_ids


# ==========================================
# 3. 학습 데이터 준비, 훈련 루프, 파일 저장 및 로드 실행
# ==========================================
if __name__ == "__main__":
    torch.manual_seed(42)

    # 학습시킬 한국어 문장 데이터 (모두 4단어로 길이 통일)
    corpus = [
        "나는 오늘 사과를 먹었다",
        "너는 어제 책을 읽었다",
        "우리는 매일 코드를 작성한다",
        "파이토치는 딥러닝 모델을 만든다",
    ]

    tokenizer = SimpleTokenizer(corpus)
    print(f"단어 사전 크기 (vocab_size): {tokenizer.vocab_size}")
    print(f"단어 사전 매핑: {tokenizer.word_to_id}\n")

    # 입력(X)과 정답(Y) 텐서 생성 (한 칸씩 밀어서 다음 단어 정답 구성)
    # 예: X = ["나는", "오늘", "사과를"], Y = ["오늘", "사과를", "먹었다"]
    encoded_corpus = [tokenizer.encode(sentence) for sentence in corpus]
    data_tensor = torch.tensor(encoded_corpus)  # shape: [4, 4]
    X = data_tensor[:, :-1]  # 앞 3단어 [4, 3]
    Y = data_tensor[:, 1:]   # 뒤 3단어 (정답) [4, 3]

    # 하이퍼파라미터 및 모델 초기화
    max_seq_len = 16
    embed_dim = 16
    num_heads = 2
    ff_dim = 64
    num_layers = 2

    model = CausalMiniGPT(tokenizer.vocab_size, max_seq_len, embed_dim, num_heads, ff_dim, num_layers)

    # 손실 함수(다중 분류 오차) 및 옵티마이저(가중치 최적화 도구) 설정
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.01)

    # 학습 루프 (200 에폭 반복)
    model.train()
    for epoch in range(1, 201):
        optimizer.zero_grad()          # 이전 단계의 기울기 초기화
        logits = model(X)              # 순전파 예측: [4, 3, vocab_size]

        # CrossEntropyLoss 계산을 위해 (배치*문장길이, 단어사전크기) 2차원으로 평탄화
        loss = criterion(logits.view(-1, tokenizer.vocab_size), Y.reshape(-1))

        loss.backward()                # 역전파: 오차에 대한 각 가중치의 기울기 계산
        optimizer.step()               # 가중치 업데이트

        if epoch % 40 == 0 or epoch == 1:
            print(f"Epoch [{epoch:3d}/200] | Loss (오차): {loss.item():.4f}")

    # 학습 완료된 가중치를 파일로 저장
    save_path = "mini_gpt_weights.pt"
    torch.save(model.state_dict(), save_path)
    print(f"\n[저장 완료] 학습된 모델 가중치가 '{save_path}' 파일에 저장되었습니다.")

    # 새로운 모델 인스턴스를 만들고 파일에서 가중치를 불러와 테스트
    loaded_model = CausalMiniGPT(tokenizer.vocab_size, max_seq_len, embed_dim, num_heads, ff_dim, num_layers)
    loaded_model.load_state_dict(torch.load(save_path, weights_only=True))

    # 문장 생성 테스트
    test_prompts = ["나는 오늘", "파이토치는 딥러닝"]
    print("\n--- 학습된 모델 문장 생성 테스트 ---")
    for prompt in test_prompts:
        input_ids = torch.tensor([tokenizer.encode(prompt)])
        output_ids = loaded_model.generate(input_ids, max_new_tokens=2)
        generated_text = tokenizer.decode(output_ids[0].tolist())
        print(f"입력: '{prompt}'  -->  생성 결과: '{generated_text}'")
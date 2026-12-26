### 문법 작성 리스트

* `import re`: 정규표현식(Regular Expression) 모듈로, 복잡한 문자열 패턴을 검색하거나 분리할 때 사용합니다.
* `from collections import Counter`: 데이터의 개수를 빠르고 쉽게 세어주는 파이썬 내장 딕셔너리 확장 클래스입니다.
* `class`: 객체지향 프로그래밍에서 데이터와 함수를 하나의 단위로 묶는 틀(설계도)을 정의합니다.
* `__init__(self)`: 클래스로부터 객체가 생성될 때 자동으로 실행되는 초기화 메서드(생성자)입니다.
* `re.findall()`: 문자열에서 정규식 패턴과 일치하는 모든 부분을 찾아 리스트로 반환합니다.
* `dict.get(key, default)`: 딕셔너리에서 키(key)에 해당하는 값을 가져오며, 키가 없을 경우 에러 대신 지정한 기본값(default)을 반환합니다.
* `' '.join(list)`: 리스트 안의 문자열 요소들을 지정한 구분자(여기서는 공백)로 연결하여 하나의 문자열로 만듭니다.
* `if __name__ == "__main__":`: 해당 파이썬 파일이 모듈로 임포트되지 않고 직접 실행되었을 때만 아래의 코드를 동작시키도록 하는 조건문입니다.

---
* `import torch`: 딥러닝과 텐서 연산에 특화된 오픈소스 머신러닝 라이브러리인 파이토치(PyTorch)를 불러옵니다.
* `torch.tensor(data)`: 일반 파이썬 리스트나 배열을 파이토치의 다차원 행렬 구조인 텐서(Tensor)로 변환합니다. (`dtype` 속성으로 데이터 타입 지정 가능)
* `tensor.ndim` / `tensor.shape`: 텐서의 차원(Dimension) 수와 행렬의 크기(형태)를 반환합니다.
* `torch.rand(rows, cols)`: 0과 1 사이의 무작위 실수 난수로 채워진 지정된 크기의 텐서를 생성합니다. (주로 모델의 초기 가중치를 설정할 때 사용)
* `tensor.view(rows, cols)`: 텐서 내부의 실제 데이터는 유지한 채 텐서의 껍데기 형태(Shape)만 새로운 크기로 재배열합니다.
* `torch.matmul(a, b)`: 두 텐서 간의 행렬 곱셈(Matrix Multiplication)을 수행합니다. 파이썬에서는 `@` 연산자로 동일하게 축약하여 사용할 수 있습니다.

----
* `import torch.nn as nn`: 딥러닝 모델의 뼈대가 되는 계층(Layer), 활성화 함수, 손실 함수 등이 포함된 파이토치 신경망 모듈을 불러옵니다.
* `nn.Module`: 파이토치에서 모든 신경망 모델이 상속받아야 하는 기본 클래스(설계도)입니다.
* `super().__init__()`: 부모 클래스인 `nn.Module`의 초기화 메서드를 실행하여 모델의 구조를 설정할 준비를 합니다.
* `nn.Linear(in, out)`: 입력(in)과 출력(out)의 크기를 지정하면 내부에 자동으로 가중치(Weight)와 편향(Bias) 텐서를 생성하여 선형 변환($Y = XW + b$)을 수행하는 신경망 계층입니다.
* `nn.ReLU()`: 음수는 0으로, 양수는 그대로 반환하여 모델에 비선형성을 더해주는 대표적인 활성화 함수입니다.
* `forward(self, x)`: 모델에 데이터가 입력되었을 때, 데이터를 각 계층에 순서대로 통과시키는 연산 흐름을 정의하는 메서드입니다.
* `torch.manual_seed()`: 난수 생성기의 시드(Seed)를 고정하여, 코드를 다시 실행해도 항상 동일한 무작위 가중치와 결과를 얻도록 합니다.

---
* `nn.Embedding(num_embeddings, embedding_dim)`: 정수 형태의 토큰 ID 리스트를 입력받아, 지정된 차원(embedding_dim)의 연속적인 실수 벡터로 매핑(Lookup)해주는 신경망 계층입니다. 단어의 의미적 유사성을 학습할 수 있는 기반이 됩니다.

---
* `torch.matmul(a, b.transpose(dim1, dim2))`: 두 텐서의 행렬 곱셈을 수행하되, 뒤쪽 두 차원의 행과 열을 서로 맞바꾼(Transpose) 상태로 내적 연산을 수행합니다. 어텐션 스코어를 계산할 때 필수적으로 사용됩니다.
* `F.softmax(tensor, dim)`: 입력받은 숫자들을 0과 1 사이의 값으로 변환하고, 지정한 차원의 총합이 정확히 1이 되도록 비율을 맞춰주는 활성화 함수입니다 (확률 분포 생성).
* `nn.Linear`를 이용한 $Q, K, V$ 생성: 입력 벡터를 각각 다른 가중치 행렬에 통과시켜 셀프 어텐션 연산에 필요한 Query, Key, Value 벡터로 변환합니다.


---
* `assert 조건, "에러메시지"`: 코드가 실행되기 위해 반드시 참이어야 하는 조건을 검증하며, 거짓일 경우 지정한 메시지와 함께 `AssertionError`를 발생시킵니다.
* `tensor.contiguous()`: `transpose()` 등으로 인해 메모리상 배열 순서가 뒤섞인 텐서를 연속적인 메모리 공간에 다시 정렬합니다. (이후 `.view()`를 안전하게 호출하기 위해 필수적으로 사용됩니다.)
* `math.sqrt(x)`: 제곱근($\sqrt{x}$)을 계산하는 파이썬 표준 수학 모듈 함수로, 어텐션 스코어가 너무 커져 기울기가 소실되는 것을 막는 스케일링($\sqrt{d_k}$)에 사용됩니다.
* `torch.randn(shape)`: 평균이 0이고 표준편차가 1인 정규분포(가우시안 분포)를 따르는 무작위 난수 텐서를 생성합니다.


---
* `nn.ModuleList(modules)`: 여러 개의 신경망 계층(`TransformerBlock` 등)을 파이썬 리스트처럼 담아 관리하면서도, 파이토치가 내부 가중치 파라미터들을 정상적으로 인식하고 학습할 수 있게 등록해 주는 컨테이너입니다.
* `torch.arange(start, end)`: `start`부터 `end - 1`까지 1씩 증가하는 1차원 정수 텐서를 생성합니다. (단어의 위치 인덱스를 만들 때 주로 사용됩니다.)
* `tensor.unsqueeze(dim)`: 지정한 `dim` 위치에 크기가 1인 새로운 차원을 추가하여 텐서의 차원 수를 늘립니다. (예: `[3]` $\rightarrow$ `[1, 3]`)
* `torch.argmax(tensor, dim)`: 지정한 차원을 기준으로 텐서 내에서 가장 큰 값이 위치한 인덱스(번호)를 반환합니다. (예측 확률이 가장 높은 최종 토큰 ID를 뽑을 때 사용합니다.)

---
* `torch.tril(tensor)`: 행렬의 주대각선을 기준으로 아래쪽 삼각형(Lower Triangle) 원소만 남기고 위쪽 삼각형은 모두 `0`으로 만드는 함수입니다. (미래 단어를 가리는 인과적 마스크 생성에 사용됩니다.)
* `tensor.masked_fill(mask, value)`: `mask` 조건이 참(`True`)인 위치의 텐서 값을 지정한 `value`(예: `float("-inf")`)로 덮어씁니다.
* `self.register_buffer("name", tensor)`: 모델의 학습 대상(가중치)은 아니지만, 모델 내부에 고정된 상수 텐서(마스크 등)를 등록하여 GPU 이동이나 저장 시 함께 관리되도록 하는 메서드입니다.
* `@torch.no_grad()`: 추론(생성) 단계에서 불필요한 기울기(Gradient) 계산을 비활성화하여 메모리 사용량을 줄이고 실행 속도를 높이는 데코레이터입니다.
* `torch.cat((t1, t2), dim)`: 두 개 이상의 텐서를 지정한 차원(`dim`) 방향으로 하나로 이어 붙입니다(Concatenate).


---
* `nn.CrossEntropyLoss()`: 모델이 예측한 각 단어의 점수(Logits)에 소프트맥스를 적용한 뒤, 실제 정답 단어 ID와의 차이(오차, Loss)를 계산하는 다중 분류 손실 함수입니다.
* `torch.optim.AdamW(params, lr)`: 역전파로 계산된 기울기를 바탕으로 모델의 가중치(`params`)를 학습률(`lr`)만큼 업데이트하는 최적화 알고리즘입니다. (현대 LLM 훈련의 표준 옵티마이저입니다.)
* `optimizer.zero_grad()` / `loss.backward()` / `optimizer.step()`: 파이토치 학습 루프의 3대 핵심 메서드로, 각각 [기존 기울기 초기화 $\rightarrow$ 역전파 기울기 계산 $\rightarrow$ 가중치 갱신]을 수행합니다.
* `torch.save(model.state_dict(), path)` / `model.load_state_dict(torch.load(path))`: 모델 내부의 모든 학습된 가중치 행렬 딕셔너리(`state_dict`)를 바이너리 파일(`.pt`)로 디스크에 저장하고 다시 불러오는 메서드입니다.
* `model.train()` / `model.eval()`: 모델을 훈련 모드(학습 중)와 평가·추론 모드(생성 중)로 전환하는 메서드입니다.



---
* `torch.round(tensor, decimals=n)`: 텐서 내부의 모든 실수 원소를 소수점 아래 `n`째 자리까지 반올림하여 행렬 출력 가독성을 높이는 함수입니다.
* `tensor.detach().clone()`: 연산 그래프(기울기 추적)에서 분리(`detach`)한 뒤 메모리에 독립적인 복사본(`clone`)을 생성하여, 가중치 업데이트 전후의 행렬 값을 비교할 때 원본 값을 보존하는 메서드입니다.
* `param.grad`: `loss.backward()` 실행 후 각 가중치 행렬(`param`)에 자동으로 저장되는 손실 함수의 편미분(기울기) 행렬 속성입니다.
* `torch.topk(tensor, k)`: 텐서에서 값이 가장 큰 상위 `k`개의 값(values)과 해당 인덱스(indices)를 내림차순으로 추출하는 함수입니다. (Top-K 샘플링에서 상위 후보만 남길 때 사용됩니다.)
* `torch.multinomial(probs, num_samples)`: 입력된 확률 분포(`probs`)의 각 확률 값에 비례하여 지정된 개수(`num_samples`)만큼 무작위로 인덱스를 추출(다항 분포 샘플링)하는 함수입니다.



---
* `torch.topk(tensor, k)`: 텐서에서 값이 가장 큰 상위 `k`개의 값(values)과 해당 인덱스(indices)를 내림차순으로 추출하는 함수입니다. (Top-K 샘플링에서 상위 후보만 남길 때 사용됩니다.)
* `torch.multinomial(probs, num_samples)`: 입력된 확률 분포(`probs`)의 각 확률 값에 비례하여 지정된 개수(`num_samples`)만큼 무작위로 인덱스를 추출(다항 분포 샘플링)하는 함수입니다.



---
* `os.path.dirname(os.path.abspath(__file__))` / `os.path.join()`: 실행 터미널의 현재 작업 디렉토리 위치와 무관하게 현재 파이썬 스크립트 파일이 위치한 폴더 기준의 절대 경로를 안전하게 조합하는 경로 처리 문법입니다.
* `nn.GELU()`: 입력이 0 근처일 때 부드러운 곡선 형태로 활성화하는 함수로, `ReLU`의 경계면 단절을 개선하여 GPT 계열 트랜스포머의 피드포워드 네트워크에서 표준으로 사용됩니다.
* `torch.randint(high, size)`: `0`부터 `high - 1` 사이의 무작위 정수를 지정된 크기(`size`) 텐서로 생성하는 함수입니다.
* `torch.stack(tensors)`: 동일한 크기의 여러 텐서를 새로운 차원(배치 차원)을 추가하여 하나의 텐서로 쌓아 올리는 함수입니다.
* `tensor.to(device)` / `model.to(device)`: 텐서와 모델의 모든 가중치 파라미터를 지정된 연산 장치(`cuda`, `mps`, `cpu`) 메모리로 이동시키는 메서드입니다.


---
* `nn.Dropout(p)`: 훈련(`model.train()`) 중 입력 텐서의 원소를 확률 `p`로 무작위 `0` 처리하고 나머지를 $\frac{1}{1-p}$배 스케일링하여 과적합을 방지하는 정규화 계층입니다. (`model.eval()` 상태에서는 자동으로 비활성화됩니다.)
* `torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max, eta_min)`: 학습 진행 스텝(`T_max`)에 따라 학습률을 코사인 곡선 형태로 초기값에서 최소값(`eta_min`)까지 부드럽게 감소시키는 스케줄러입니다.
* `torch.save(model.state_dict(), path)` / `model.load_state_dict(torch.load(...))`: 학습된 모델의 모든 가중치 파라미터 딕셔너리를 파일로 저장하고, 추론 시 다시 메모리에 복원하는 체크포인트 문법입니다.


* `text.encode("utf-8")` / `bytes.decode("utf-8", errors="replace")`: 문자열을 `0~255` 범위의 UTF-8 바이트 정수 시퀀스로 변환하고 다시 복원하여, 어떤 언어·기호도 `<UNK>` 없이 처리하는 바이트 레벨 토큰화 기반 문법입니다.
* `Counter(zip(ids, ids[1:]))`: 시퀀스에서 인접한 두 토큰 쌍(bigram)을 묶어 각각의 등장 빈도를 빠르게 집계합니다.


### 01_simple_Tokenizer

**코드 설명**
LLM이 자연어를 이해하기 위한 첫 단계인 텍스트 토큰화(Tokenization)와 단어 사전(Vocabulary) 구축 과정을 파이썬 표준 라이브러리만을 사용하여 객체지향적으로 구현한 기초 실습입니다.

**사용된 문법**
* **모듈 및 클래스:** `import re`, `Counter`, `class`, `__init__`
* **문자열 및 정규식 처리:** `re.findall()`, `text.lower()`, `join()`
* **자료구조 활용:** `Dictionary`, `List Comprehension`
* **실행 제어:** `if __name__ == "__main__":`

**결과물 및 이해**
* 정규식을 이용해 입력된 텍스트를 단어와 기호 단위로 깔끔하게 분리(`train` 단계)합니다.
* `Counter`를 활용해 등장 빈도순으로 고유한 정수 ID를 부여하여 단어장(`vocab`)과 역방향 단어장(`inverse_vocab`)을 성공적으로 구축했습니다.
* 한 번도 본 적 없는 단어를 처리하기 위해 0번 인덱스에 특수 토큰인 `<UNK>`(Unknown)를 강제로 할당하는 LLM의 필수 예외 처리 기법을 적용했습니다.
* 새로운 테스트 문장을 입력하면 모델이 연산 가능한 숫자 배열로 변환(`encode`)하고, 이를 다시 사람이 읽을 수 있는 텍스트로 복원(`decode`)하는 과정을 확인했습니다.



### 02_PyTorch_MatrixOperations

**코드 설명**
LLM의 '뇌'를 구성하는 데이터 구조인 텐서(Tensor)를 생성하고, 인공신경망의 핵심 연산인 차원 변환과 행렬 곱셈을 파이토치(PyTorch)를 이용해 수행해 보는 실습입니다.

**사용된 문법**
* **텐서 생성 및 초기화:** `torch.tensor()`, `torch.rand()`, `dtype=torch.float32`
* **텐서 속성 확인:** `tensor.ndim`, `tensor.shape`
* **텐서 조작 및 연산:** `tensor.view()`, `torch.matmul()`, `@` (행렬 곱셈 연산자)

**결과물 및 이해**
* 기본 파이썬 리스트를 2D 텐서(다차원 행렬)로 변환하고, `shape`를 통해 행렬의 크기가 `[2, 2]` 형태로 구성됨을 확인했습니다.
* 딥러닝 모델이 처음 학습을 시작할 때 가지는 초기 가중치 상태를 모사하여 `[2, 3]` 형태의 무작위 난수 텐서를 생성했습니다.
* `view()` 함수를 사용하여 데이터의 손실 없이 2x3 행렬을 3x2 행렬로 구조를 변경해 보며, 모델 내부의 데이터 흐름(Shape)을 맞추는 방법을 실습했습니다.
* `matmul()`과 `@` 연산자를 활용하여 두 행렬 간의 내적 연산(행렬 곱셈)을 수행하였고, 이것이 챗GPT 등 LLM 내부에서 일어나는 가장 기초적이고 핵심적인 연산임을 이해했습니다.


### 03_simple_neural_network

**코드 설명**
파이토치의 `nn.Module`을 상속받아 딥러닝 모델의 기본 뼈대를 만들고, 선형 계층(`nn.Linear`)과 활성화 함수(`ReLU`)를 통과하는 데이터의 흐름을 구현해 본 실습입니다.

**사용된 문법**
* **모델 뼈대 구축:** `class`, `nn.Module`, `super().__init__()`
* **신경망 계층 및 함수:** `nn.Linear()`, `nn.ReLU()`
* **연산 흐름 제어:** `forward()`
* **기타:** `torch.manual_seed()` (난수 고정), `.detach()` (그래디언트 추적 분리 출력)

**결과물 및 이해**
*  이전 코드에서 직접 수학적으로 계산했던 행렬 곱셈과 덧셈 연산($Y = XW + b$)을 파이토치의 `nn.Linear` 모듈이 가중치(`weight`)와 편향(`bias`)을 자동 생성하여 손쉽게 처리함을 확인했습니다.
* `forward` 함수를 통해 입력 데이터가 선형 계층과 활성화 함수를 순차적으로 통과하는 흐름(파이프라인)을 객체지향적으로 설계했습니다.
* `ReLU` 활성화 함수를 거치며 선형 연산의 결과 중 음수 값이 모두 0으로 처리되는 것을 눈으로 확인하고, 인공신경망에 비선형성(Non-linearity)이 추가되는 원리를 이해했습니다.

**실행 순서도 (Data Flow)**
1. **메인 블록 진입**: 스크립트 실행 시 `if __name__ == "__main__":` 블록으로 진입하여 무작위 난수 시드 고정
2. **모델 조립**: `model = SimpleNetwork()` 코드 실행 ➡️ `__init__` 함수로 점프하여 선형 계층(`Linear`)과 활성화 함수(`ReLU`) 부품 초기화
3. **데이터 준비**: 모델에 입력할 가상의 다차원 텐서 데이터(`input_data`) 생성
4. **데이터 입력 (호출)**: `model(input_data)` 코드를 통해 객체를 함수처럼 호출 ➡️ 내부에서 자동으로 `forward(x)` 함수로 점프
5. **순전파(Forward) 연산**: 입력 데이터 `x` ➡️ `linear_layer` (행렬 곱셈 연산) ➡️ `relu` (음수 필터링 비선형 변환) ➡️ 최종 결과 반환 및 종료


### 04_word_embedding

**코드 설명**
Day 1에서 생성한 정수형 토큰 ID를 인공신경망이 연산할 수 있는 연속적 실수 벡터로 변환하는 단어 임베딩(Word Embedding) 과정을 파이토치로 구현한 실습입니다.

**사용된 문법**
* `nn.Embedding(num_embeddings, embedding_dim)`: 정수 형태의 토큰 ID를 입력받아 지정된 차원의 연속적인 실수 벡터로 매핑(Lookup)해주는 신경망 계층

**임베딩(Embedding)의 역할**
* **정수 ID의 한계 극복:** 토크나이저가 부여한 정수 번호(ID)는 단순한 이름표일 뿐 숫자 간의 크기나 수학적 의미가 없기 때문에, 인공신경망이 곧바로 계산에 사용할 수 없습니다.
* **밀집 벡터 변환:** 단어들 간의 의미적 유사성과 특징을 여러 개의 실수 값(좌표)으로 이루어진 다차원 밀집 벡터(Dense Vector)로 매핑하여, 신경망이 이해하고 연산할 수 있는 유효한 데이터로 탈바꿈시켜 줍니다.

**다른 코드와의 연관성 및 전체 데이터 흐름 (Data Flow)**
1. **Day 1 (Tokenizer):** 문장을 쪼개어 정수 ID 리스트(`[1, 2, 3]`)를 생성합니다.
2. **Day 4 (Embedding):** 토크나이저의 출력을 입력(`input_ids`)으로 받아, 룩업 테이블에서 각 정수 ID에 해당하는 다차원 실수 벡터를 찾아 매핑합니다. 이 과정에서 2차원 형태의 데이터가 3차원 텐서(`[2, 3, 4]`)로 확장됩니다.
3. **Day 2 & 3 (Tensor & Linear Layer):** 임베딩을 거쳐 완성된 실수 벡터 텐서는 인공신경망의 입력 데이터($X$)가 되어, 선형 계층(`nn.Linear`)과 활성화 함수(`ReLU`)를 거치는 다음 연산 단계로 이어집니다.

**실행 순서도**
1. **임베딩 계층 조립**: `nn.Embedding(10, 4)`로 10개 단어에 대한 4차원 벡터 룩업 테이블(가중치 행렬) 생성
2. **입력 데이터 준비**: 정수 토큰 ID 텐서 `[[1, 2, 3], [0, 4, 1]]` 준비
3. **순전파(Forward) 연산**: `embedding_layer(input_ids)` 호출 ➡️ 각 정수 ID에 매핑되는 4차원 벡터를 테이블에서 추출하여 `[2, 3, 4]` 형태의 3차원 텐서로 최종 출력


### 05_self_attention

**코드 설명**
트랜스포머(Transformer)와 현대 LLM의 핵심 엔진인 셀프 어텐션(Self-Attention) 메커니즘을 파이토치로 구현하여, 문장 내 단어들이 서로 간의 연관성을 계산하고 문맥을 파악하는 과정을 실습했습니다.

**사용된 문법**
* `torch.matmul()`, `tensor.transpose()`
* `F.softmax()`
* `nn.Linear()` (Q, K, V 변환)

**셀프 어텐션(Self-Attention)의 역할**
* **문맥 파악:** 문장 속의 단어가 단독으로 존재하는 것이 아니라, 주변 다른 단어들과 어떤 밀접한 연관이 있는지 수치화하여 입체적인 의미(Context)를 파악할 수 있게 해줍니다.

**실행 순서도 (Data Flow)**
1. **입력 데이터 준비**: 배치 1, 단어 3개, 차원 4인 임베딩 텐서 `x` 준비
2. **Q, K, V 변환**: 세 개의 선형 계층(`nn.Linear`)을 거쳐 입력 데이터를 각각 Query, Key, Value 텐서로 투영
3. **어텐션 스코어 계산**: `Q`와 전치된 `K`(`K.transpose`)를 행렬 곱셈하여 단어 간 유사도 점수 산출
4. **소프트맥스 정규화**: 점수를 스케일링한 뒤 `F.softmax`를 거쳐 0~1 사이의 어텐션 가중치 확률로 변환
5. **최종 Context Vector 도출**: 어텐션 가중치와 `Value`(`V`)를 행렬 곱하여 주변 단어의 문맥이 녹아든 최종 벡터 생성


### 06_multi_head_attention

**코드 설명 및 목적**
* **목적성:** 하나의 문장을 단편적인 시선으로만 해석하는 단일 어텐션(05번)의 한계를 넘어, **입력 문장을 여러 개의 관점(Head)으로 동시에 쪼개어 읽은 뒤 입체적인 문맥 정보를 하나로 종합하는 것**을 목적으로 합니다.
* **구현 내용:** 임베딩 차원을 지정된 헤드 개수(`num_heads`)만큼 분할하여 각 헤드가 독립적으로 어텐션 연산을 병렬 수행한 뒤, 도출된 결과물을 다시 원래 차원으로 병합(Concat)하여 융합하는 멀티 헤드 어텐션 구조를 파이토치로 구현했습니다.

**사용된 문법**
* `tensor.view()`, `tensor.transpose()`, `tensor.contiguous()` (텐서 차원 분할 및 병합)
* `math.sqrt()`, `assert`, `torch.randn()` (스케일링, 차원 검증 및 정규분포 난수 생성)

**멀티 헤드 어텐션(Multi-Head Attention)의 역할**
* **다각적 문맥 파악:** 임베딩 차원을 여러 헤드로 나누어 병렬 연산함으로써, 특정 헤드는 '주어-동사' 같은 문법적 구조에 집중하고 다른 헤드는 '대명사-지시대명사' 같은 의미적 연관성에 집중하여 문장을 다각도로 이해할 수 있게 해줍니다.

**실행 순서도 (Data Flow)**
1. **Q, K, V 투영:** 정규분포 난수로 생성한 입력 텐서 `[1, 3, 8]`을 세 개의 `nn.Linear`에 통과시켜 전체 차원 크기의 `Q, K, V` 생성
2. **헤드 분할 (Split Heads):** `.view()`와 `.transpose()`를 조합해 `[1, 3, 8]` 텐서를 `[1, 2(헤드), 3(단어), 4(헤드차원)]` 형태로 변환하여 독립된 연산 공간 확보
3. **병렬 어텐션 연산:** 각 헤드별로 독립적인 `Q @ K^T` 계산 및 $\sqrt{d_k}$ 스케일링, `Softmax` 적용 후 `V`와 곱하여 헤드별 문맥 벡터 도출
4. **헤드 병합 (Concat) 및 최종 출력:** `.transpose()`와 `.contiguous().view()`로 헤드들을 다시 `[1, 3, 8]`로 합친 뒤, 최종 `out_linear` 계층을 통과시켜 정보를 융합한 최종 결과 반환



### 07_transformer_block

**코드 설명 및 목적**
* **목적성:** 06번에서 만든 멀티 헤드 어텐션에 **잔차 연결(Residual Connection), 층 정규화(LayerNorm), 피드포워드 신경망(FFN)**을 결합하여, 실제 LLM(GPT 등)이 수십 층씩 쌓아 올리는 **완전한 트랜스포머 기본 블록(Transformer Block) 하나를 완성하는 것**을 목적으로 합니다. 간단하게 설명하면 06번에서의 단어연관성에 대해서 추가적으로 연관성을 높이고 압축을 하는 코드
* **구현 내용:** 어텐션으로 문맥을 파악한 뒤 원본 정보를 보존하며 정규화(`Add & Norm`)하고, 이어서 차원을 4배 확장했다가 복원하는 `FeedForward` 신경망을 통과시켜 각 단어의 표현력을 심화시키는 전체 블록 구조를 파이토치로 구현했습니다.


**사용된 문법**
* `nn.LayerNorm()`, `nn.Sequential()` (층 정규화 및 계층 순차 조립)
* 잔차 연결 (`x + attn_out`, `x + ffn_out`)

**트랜스포머 블록 구성 요소의 역할**
* **잔차 연결 (`x + ...`):** 어텐션이나 신경망을 거치며 원래 단어의 고유 의미가 희석되는 것을 방지하고, 역전파 시 기울기 소실 문제를 해결합니다.
* **층 정규화 (`LayerNorm`):** 각 단어 벡터의 수치 스케일을 일정하게 맞춰 학습 속도와 안정성을 높입니다.
* **피드포워드 신경망 (`FeedForward`):** 어텐션이 단어 간의 관계를 섞어주었다면, FFN은 각 단어 벡터의 차원을 4배(`8 -> 32 -> 8`)로 넓혔다 줄이며 비선형적 특징을 추출해 모델의 지능(표현력)을 높입니다.

**수식적 연산 흐름 (Mathematical Flow)**
$$X \xrightarrow{\text{MHA}} \text{AttnOut} \xrightarrow{+X,\ \text{Norm}_1} X_{\text{mid}} \xrightarrow{\text{FFN (8}\to\text{32}\to\text{8)}} \text{FFNOut} \xrightarrow{+X_{\text{mid}},\ \text{Norm}_2} \text{Output}$$

* **$X_{\text{mid}} = \text{LayerNorm}_1(X + \text{MHA}(X))$**: 어텐션 결과에 원본 입력 $X$를 더한 뒤 평균 0, 분산 1로 표준화
* $\text{Output} = \text{LayerNorm}_2(X_{\text{mid}} + \text{FFN}(X_{\text{mid}}))$: 4배 확장 및 `ReLU` 압축을 거친 FFN 결과에 $X_{\text{mid}}$를 다시 더하고 표준화하여 최종 출력 생성

**실행 순서도 (Data Flow)**
1. **멀티 헤드 어텐션:** 입력 텐서 `[1, 3, 8]`이 `MultiHeadAttention`을 통과해 문맥 벡터(`attn_out`) 산출
2. **첫 번째 Add & Norm:** 원본 입력 `x`와 `attn_out`을 더한 뒤(`x + attn_out`), `nn.LayerNorm`으로 정규화 수행
3. **피드포워드 신경망 (FFN):** 정규화된 `[1, 3, 8]` 텐서를 `[1, 3, 32]`로 확장 후 `ReLU`를 적용하고 다시 `[1, 3, 8]`로 압축
4. **두 번째 Add & Norm:** FFN 입력값 `x`와 출력값 `ffn_out`을 더하고 다시 `nn.LayerNorm`을 거쳐 최종 `[1, 3, 8]` 텐서 반환



### 08_mini_gpt_model

**코드 설명 및 목적**
* **목적성:** 지금까지 개별적으로 구현한 **단어 임베딩(04번), 멀티 헤드 어텐션(06번), 트랜스포머 블록(07번)**에 **위치 임베딩(Positional Embedding)**과 **최종 언어 모델 예측 헤드(`lm_head`)**를 결합하여, **정수 토큰 배열을 입력받아 다음 단어를 예측하는 완전한 미니 GPT(LLM) 아키텍처의 전체 추론 파이프라인을 완성하는 것**을 목적으로 합니다.
* **구현 내용:** 문장 내 단어의 순서 정보를 주입하기 위해 `position_embedding`을 더하고, `nn.ModuleList`로 여러 층의 `TransformerBlock`을 쌓아 통과시킨 뒤, 마지막 토큰 위치의 출력 벡터를 단어 사전 크기(`vocab_size`)로 투영하여 다음 토큰의 확률 분포와 최종 예측 ID를 산출했습니다.

**사용된 문법**
* `nn.ModuleList()`, `nn.Embedding()`, `nn.Linear()` (블록 적층, 위치 임베딩 및 출력 투영)
* `torch.arange()`, `tensor.unsqueeze()`, `torch.argmax()` (위치 인덱스 생성 및 최고 확률 토큰 추출)

**미니 GPT 핵심 추가 요소의 역할**
* **위치 임베딩 (`position_embedding`):** 모든 단어를 동시에 병렬 처리하는 트랜스포머에게 각 단어가 문장의 몇 번째 위치에 있는지 알려주어 어순과 문맥을 구분하게 합니다.
* **트랜스포머 블록 스택 (`nn.ModuleList`):** 단일 블록을 여러 층(`num_layers`) 위로 쌓아 올려 저수준 문법부터 고수준 문맥 추론까지 단계적으로 깊게 처리합니다.
* **언어 모델 헤드 (`lm_head`):** 임베딩 차원(`8`)의 추상적인 벡터를 실제 단어 사전 크기(`10`)의 점수(Logits)로 변환하여, 다음에 등장할 가장 유력한 단어를 선택하게 해줍니다.

**수식적 연산 흐름 (Mathematical Flow)**
$$H_0 = E_{\text{token}}(X) + E_{\text{pos}}(P) \xrightarrow{\text{Block}_1 \dots \text{Block}_L} H_L \xrightarrow{\text{Norm},\ W_{\text{vocab}}} \text{Logits} \xrightarrow{\text{Softmax},\ \text{argmax}} \hat{y}_{\text{next}}$$

* **$H_0 = E_{\text{token}}(X) + E_{\text{pos}}(P)$**: 입력 토큰 ID의 의미 임베딩(`[1, 3, 8]`)에 위치 인덱스(`0, 1, 2`)의 위치 임베딩(`[1, 3, 8]`)을 더해 초기 입력 텐서 생성
* **$\text{Logits} = \text{LayerNorm}(H_L)W_{\text{vocab}} + b$**: $L$개의 트랜스포머 블록을 통과한 출력(`H_L`)을 단어 사전 크기(`vocab_size`)로 투영하여 각 단어별 점수 산출
* **$\hat{y}_{\text{next}} = \arg\max(\text{Softmax}(\text{Logits}_{t=-1}))$**: 마지막 토큰 위치(`t=-1`)의 점수를 확률 분포로 변환한 뒤 최고 확률을 가진 다음 토큰 ID 예측

**실행 순서도 (Data Flow)**
1. **임베딩 및 위치 결합:** 정수 토큰 텐서 `[1, 3]`에 대해 단어 임베딩과 `torch.arange`로 생성한 위치 임베딩을 더해 `[1, 3, 8]` 텐서 생성
2. **트랜스포머 블록 순차 통과:** `nn.ModuleList`에 담긴 2개 층의 `TransformerBlock`을 차례로 통과하며 문맥과 추론 정보 심화
3. **최종 정규화 및 Logits 산출:** `final_norm`과 `lm_head`를 거쳐 `[1, 3, 8]` 텐서를 전체 단어 사전 크기인 `[1, 3, 10]` 점수(Logits)로 변환
4. **다음 단어 예측:** 마지막 단어 위치(`[:, -1, :]`)의 점수에 `Softmax`와 `argmax`를 적용하여 가장 확률이 높은 다음 토큰 ID 도출



### 09_causal_self_attention_gpt

**코드 설명 및 목적**
* **목적성:** 08번에서 구현한 미니 GPT에 **인과적 마스킹(Causal Masking)**과 **자기회귀 생성 루프(`generate`)**를 추가하여, **현재 단어가 미래에 나올 단어를 미리 훔쳐보지 못하도록 차단하고 예측한 단어를 다시 입력에 붙여 문장을 연속적으로 생성하는 실제 GPT의 핵심 동작 원리를 구현하는 것**을 목적으로 합니다.
* **구현 내용:** `torch.tril`로 하삼각 마스크를 생성하고 `masked_fill`을 통해 미래 토큰의 어텐션 점수를 $-\infty$로 변환하여 `Softmax` 확률이 `0`이 되도록 설계했으며, `torch.cat`을 활용해 새 토큰을 한 개씩 반복 생성하는 `generate` 메서드를 완성했습니다.

**사용된 문법**
* `torch.tril()`, `tensor.masked_fill()`, `self.register_buffer()` (인과적 마스크 생성 및 적용)
* `@torch.no_grad()`, `torch.cat()` (추론 최적화 및 자기회귀 토큰 연결)

**인과적 어텐션 및 자기회귀 생성의 역할**
* **인과적 마스크 (`Causal Mask`):** 문장을 왼쪽에서 오른쪽으로 순차 생성할 때, $t$번째 단어가 $t+1$번째 이후의 미래 단어 정보를 참조하지 못하게 막아 실제 언어 생성 환경과 동일한 조건을 강제합니다.
* **자기회귀 생성 (`Autoregressive Generation`):** 모델이 예측한 다음 토큰을 기존 입력 시퀀스 끝에 이어 붙인 뒤 다시 모델에 입력하는 과정을 반복하여, 단 한 번의 예측이 아닌 연속된 문장을 만들어냅니다.

**수식적 연산 흐름 (Mathematical Flow)**
$$\text{Attention}_{\text{causal}}(Q, K, V) = \text{softmax}\left(\frac{QK^T}{\sqrt{d_k}} + M\right)V, \quad M_{ij} = \begin{cases} 0 & (i \ge j) \\ -\infty & (i < j) \end{cases}$$

$$X_{1:t} \xrightarrow{\text{CausalMiniGPT}} \hat{y}_{t+1} \implies X_{1:t+1} = [X_{1:t} \parallel \hat{y}_{t+1}] \quad (\text{반복 생성})$$

* **마스크 덧셈 ($+ M$)**: 현재 위치($i$)보다 뒤에 있는 미래 위치($j > i$)에 $-\infty$를 더해 `Softmax` 통과 후 가중치가 정확히 $e^{-\infty} = 0$이 되도록 처리
* **자기회귀 연결 ($[X_{1:t} \parallel \hat{y}_{t+1}]$)**: 예측된 토큰 $\hat{y}_{t+1}$을 기존 시퀀스 뒤에 `torch.cat`으로 결합해 다음 스텝의 입력으로 재투입

**실행 순서도 (Data Flow)**
1. **하삼각 마스크 준비:** `__init__` 단계에서 `torch.tril`로 하삼각 행렬을 생성해 `register_buffer`로 고정 등록
2. **미래 정보 차단 (`masked_fill`):** 어텐션 스코어 계산 직후 마스크가 `0`인 상삼각(미래 위치) 영역을 `-inf`로 치환하여 `Softmax` 확률을 `0`으로 차단
3. **자기회귀 생성 루프 (`generate`):** 초기 토큰 `[1, 4, 7]`을 모델에 넣어 다음 토큰을 예측하고, `torch.cat`으로 뒤에 이어 붙이는 과정을 `max_new_tokens`(4회)만큼 반복하여 총 7개 길이의 시퀀스 출력



### 10_train_and_save_gpt

**코드 설명 및 목적**
* **목적성:** 지금까지 구축한 **토크나이저(01번)와 인과적 미니 GPT 아키텍처(09번)**를 하나로 통합하고, 실제 한국어 문장 데이터로 **다음 단어 예측 학습(Training)을 수행한 뒤 학습된 가중치를 파일(`.pt`)로 저장하고 재로드하여 문장을 생성하는 LLM의 전체 수명 주기(End-to-End Pipeline)를 완성하는 것**을 목적으로 합니다.
* **구현 내용:** 입력 시퀀스 $X$와 한 칸 뒤로 밀린 정답 시퀀스 $Y$를 구성하고 `CrossEntropyLoss`와 `AdamW` 옵티마이저로 200 에폭 동안 가중치를 최적화했으며, `state_dict()`를 `mini_gpt_weights.pt` 파일로 저장한 후 새 모델 인스턴스에 불러와 프롬프트 기반 문장 생성을 검증했습니다.

**사용된 문법**
* `nn.CrossEntropyLoss()`, `torch.optim.AdamW()` (손실 계산 및 가중치 최적화)
* `optimizer.zero_grad()`, `loss.backward()`, `optimizer.step()` (역전파 훈련 루프)
* `torch.save()`, `torch.load()`, `model.state_dict()`, `model.load_state_dict()` (가중치 파일 직렬화 및 복원)

**학습 및 저장 파이프라인의 핵심 개념**
* **다음 토큰 예측 타겟 구성 ($X \rightarrow Y$):** 문장 `["나는", "오늘", "사과를", "먹었다"]`에서 입력 $X$는 `["나는", "오늘", "사과를"]`, 정답 $Y$는 한 칸 시프트된 `["오늘", "사과를", "먹었다"]`로 설정하여 모든 위치에서 다음 단어를 예측하도록 훈련합니다.
* **가중치 영구 저장 (`state_dict`):** 학습된 지식은 별도 DB 레코드가 아니라 신경망 행렬 파라미터 속에 압축되므로, `state_dict()`를 통해 `.pt` 바이너리 파일로 추출해 디스크에 보관합니다.

**수식적 연산 흐름 (Mathematical Flow)**
$$\mathcal{L} = -\frac{1}{N} \sum_{t=1}^{N} \log \frac{\exp(\text{Logits}_{t, y_t})}{\sum_{v=1}^{V} \exp(\text{Logits}_{t, v})}$$

$$\theta_{\text{new}} \leftarrow \theta_{\text{old}} - \eta \cdot \nabla_{\theta} \mathcal{L}$$

* **교차 엔트로피 손실 ($\mathcal{L}$)**: 각 시점 $t$에서 모델이 예측한 단어 사전($V$)의 확률 분포 중 실제 정답 토큰 $y_t$에 부여한 확률이 높을수록 오차 $\mathcal{L}$이 0에 수렴
* **경사 하강 업데이트 ($\theta_{\text{new}}$)**: 손실 $\mathcal{L}$을 줄이는 방향($-\nabla_{\theta}\mathcal{L}$)으로 학습률 $\eta$만큼 모델의 모든 가중치 행렬 $\theta$를 반복 갱신

**실행 순서도 (Data Flow)**
1. **데이터 토크나이징 및 타겟 분리:** 4개의 한국어 문장을 정수 ID로 인코딩한 뒤 입력 텐서 `X`(`[4, 3]`)와 한 칸 밀린 정답 텐서 `Y`(`[4, 3]`) 생성
2. **순전파 및 손실 계산:** `model(X)`로 예측한 `[4, 3, vocab_size]` Logits와 정답 `Y` 사이의 `CrossEntropyLoss` 산출
3. **역전파 및 가중치 갱신:** `zero_grad() -> backward() -> step()`을 200 에폭 반복하며 오차를 `0.00xx` 수준까지 감소시킴
4. **가중치 파일 저장 및 복원 추론:** `torch.save`로 `mini_gpt_weights.pt`를 저장한 뒤, 새 모델 객체에 `load_state_dict`로 가중치를 복원하여 `"나는 오늘"` 입력 시 `"사과를 먹었다"`를 정확히 이어서 생성



### 11_matrix_weight_update_trace (심화 정리: 행렬 연산 및 가중치 업데이트 수학적 작동 순서)

#### 1. 순전파 (Forward Pass): 행렬 내적을 통한 단어별 점수 채점
* **입력과 정답의 역할 분리:**
  * **문제지 $X$ (`[3]`):** 임의의 초기 가중치 행렬들을 통과하며 실수 행렬로 변환됩니다.
  * **정답지 $Y$ (`[3]`):** 가중치 연산을 전혀 거치지 않는 고정된 정수 인덱스 정답표입니다.
* **행렬 차원 변환 및 내적 원리:**
  1. **임베딩 및 트랜스포머 통과 ($X \rightarrow H \in \mathbb{R}^{3 \times 4}$):** 각 단어 위치별로 *"다음에 올 단어는 이런 4차원 특징을 가졌다"*는 문맥 힌트 행렬 $H$가 생성됩니다.
  2. **출력 가중치 행렬과의 내적 ($\text{Logits} = H W_{\text{lm}}^T + b \in \mathbb{R}^{3 \times 8}$):**
     * $H$ (`[3 × 4]`)의 각 행 벡터와 단어 사전 8개 후보의 고유 프로필이 담긴 $W_{\text{lm}}^T$ (`[4 × 8]`)의 각 열 벡터를 **내적(Dot Product)**합니다.
     * 문맥 힌트 벡터와 프로필 벡터의 방향이 일치할수록 내적 값이 커지며, 3개 위치 각각에 대한 8개 단어별 점수표(`Logits`)가 완성됩니다.
  3. **학습 vs 추론의 행 선택 차이:**
     * **학습(`train`) 시:** 3개 위치 모두 정답 $Y$와 비교하여 동시에 학습하므로 `[3 × 8]` 행렬 전체를 손실 함수에 전달합니다.
     * **추론(`generate`) 시:** 문장 맨 뒤에 이어질 다음 단어 1개만 필요하므로 마지막 행 $H_{-1} \in \mathbb{R}^{1 \times 4}$만 추출하여 $\text{Logits}_{-1} = H_{-1} W_{\text{lm}}^T + b \in \mathbb{R}^{1 \times 8}$을 계산하고, $\arg\max$로 최고점 단어 1개를 선택합니다.

#### 2. 손실 계산 및 역전파 (Loss & Backward): 정답과의 오차로부터 기울기 산출
* **연쇄 구조:**
  $$W \xrightarrow{\text{행렬 곱셈}} \text{Logits} \xrightarrow{\text{정답 } Y \text{와 비교}} \mathcal{L}(\text{Loss})$$
* **편미분 기울기($\text{Gradient}$)의 수학적 의미:**
  * `loss.backward()`는 모델의 예측(`Logits`)과 실제 정답($Y$) 사이의 차이인 오차 함수 $\mathcal{L}$을 각 가중치 행렬 $W$로 편미분한 기울기 행렬 $G$를 계산합니다.
  $$G = \frac{\partial \mathcal{L}}{\partial W}$$
  * 즉, **"가중치 $W$의 각 원소를 미세하게 키웠을 때, 정답과의 오차 $\mathcal{L}$이 커지는가(+) 작아지는가(-)"**를 나타냅니다.

#### 3. Epoch 간 가중치 업데이트 기준 (Gradient Descent / AdamW)
* **Epoch 1 시작 시점:** 이전 기울기가 없으므로 무작위 초기 가중치 $W^{(1)}$로 첫 순전파를 수행하고, 그 결과 발생한 첫 오차 $\mathcal{L}^{(1)}$로부터 생애 첫 기울기 $G^{(1)}$를 계산하여 $W^{(2)}$로 갱신한 뒤 Epoch 2로 넘겨줍니다.
* **매 Epoch 업데이트 공식:**
  $$W^{(t+1)} = W^{(t)} - \eta \cdot G^{(t)}$$
  *(단, $\eta$는 학습률 `lr`, $G^{(t)} = \frac{\partial \mathcal{L}^{(t)}}{\partial W^{(t)}}$)*
* **기울기 부호와 크기에 따른 자동 보폭 조절:**
  * **$G^{(t)} > 0$ (양수):** $W$를 키울수록 오차가 커지므로, $-\eta G^{(t)}$를 더해 가중치 숫자를 **감소**시킵니다.
  * **$G^{(t)} < 0$ (음수):** $W$를 키울수록 오차가 줄어들므로, $-\eta G^{(t)}$가 양수가 되어 가중치 숫자를 **증가**시킵니다.
  * **수렴 메커니즘:** 학습 초반에는 정답과의 차이가 커서 $|G^{(t)}|$가 크므로 가중치가 큰 폭으로 수정되다가, 정답에 가까워질수록 예측과 정답의 차이가 줄어들어 $|G^{(t)}| \to 0$이 되면서 조정폭이 미세해져 최적 가중치에 수렴합니다.




### 12_sampling_text_generation

**코드 설명 및 목적**
* **목적성:** 10번 코드에서 항상 최고 확률 토큰 1개만 고정 선택(`argmax`)하던 결정적 생성 방식의 단조로움을 개선하기 위해, **온도 스케일링(`Temperature`)과 상위 후보 필터링(`Top-K Sampling`), 확률 비례 추첨(`torch.multinomial`)을 결합하여 자연스럽고 다채로운 텍스트를 생성하는 디코딩 파이프라인을 구현하는 것**을 목적으로 합니다.
* **구현 내용:** 동일한 시작 구절(`"나는 오늘"`) 뒤에 여러 가지 결말이 이어지는 데이터셋으로 학습시킨 뒤, `generate` 메서드에 `temperature`와 `top_k` 파라미터를 추가하여 보수적 생성(`T=0.2`)과 창의적 생성(`T=1.3`)의 출력 다양성 차이를 비교 검증했습니다.

**사용된 문법**
* `torch.topk()`, `torch.multinomial()` (상위 K개 후보 필터링 및 확률 분포 기반 무작위 추출)
* 불리언 인덱싱 마스킹 (`scaled_logits[scaled_logits < threshold] = float("-inf")`)

**디코딩 샘플링 기법의 핵심 역할**
* **온도 조절 (`Temperature`):** `Logits`를 온도 $T$로 나누어 확률 분포의 평탄도를 조절합니다. $T < 1.0$이면 1등 후보의 확률이 더욱 극대화되어 일관된 답변을 내놓고, $T > 1.0$이면 하위 후보들의 확률도 높아져 다양한 표현을 시도합니다.
* **Top-K 샘플링 (`Top-K`):** 확률이 높은 상위 $K$개 단어만 후보군으로 남기고 나머지 하위 단어의 점수를 $-\infty$로 차단하여, 문맥에 전혀 맞지 않는 엉뚱한 단어가 뽑히는 위험을 방지합니다.
* **다항 분포 샘플링 (`torch.multinomial`):** 단순 최댓값(`argmax`) 대신 각 후보의 확률을 가중치로 삼아 제비뽑기를 수행함으로써 실행할 때마다 자연스럽게 다른 문장을 생성합니다.

**수식적 연산 흐름 (Mathematical Flow)**
$$P(x_i) = \frac{\exp(z_i / T)}{\sum_{j \in V_{\text{top-}K}} \exp(z_j / T)}, \quad \hat{y}_{\text{next}} \sim \text{Multinomial}(P)$$

* **온도 스케일링 ($z_i / T$)**: 모델의 원본 예측 점수(Logit) $z_i$를 온도 상수 $T$로 나누어 확률 분포의 날카로움(Sharpness)을 제어
* **Top-K 절단 ($V_{\text{top-}K}$)**: 상위 $K$개 토큰 집합에 속하지 않는 모든 토큰 $j \notin V_{\text{top-}K}$에 대해 $z_j = -\infty$로 마스킹하여 선택 확률을 0으로 제한

**실행 순서도 (Data Flow)**
1. **다중 문맥 학습:** `"나는 오늘"` 뒤에 `"사과를"`, `"바나나를"`, `"책을"`, `"코드를"` 등 4가지 분기가 학습된 데이터셋으로 250 에폭 훈련
2. **Temperature 스케일링:** 마지막 토큰의 `logits`를 `temperature` 값으로 나누어 점수 격차 조절
3. **Top-K 마스킹:** `torch.topk`로 $K$번째 기준 점수를 찾고, 그보다 낮은 후보들을 `-inf`로 치환
4. **확률 추첨 생성:** `Softmax`로 변환된 확률 분포에서 `torch.multinomial`로 다음 토큰을 추첨하여, 낮은 온도(일관된 생성)와 높은 온도(다양한 생성)의 문장 결과 비교 출력



### 13_real_dataset_shakespeare_gpt

**코드 설명 및 목적**
* **목적성:** 텍스트 데이터를 코드에서 분리한 외부 파일(`input.txt`)로 관리하면서, **긴 연속 텍스트 데이터를 훈련/검증 세트로 분할하고 무작위 미니배치(`get_batch`) 단위로 학습시키며 과적합 여부를 감시(`estimate_loss`)하여 대본 형식의 긴 문단을 생성하는 실전 LLM 훈련 파이프라인을 구축하는 것**을 목적으로 합니다.
* **구현 내용:** 외부 `input.txt` 로드 파이프라인, 줄바꿈과 구두점까지 토큰화하는 문자 단위 토크나이저(`CharTokenizer`), `GELU` 활성화 함수 기반 트랜스포머 블록, `cuda`/`mps`/`cpu` 자동 장치 할당, 그리고 `Train Loss`와 `Val Loss`를 주기적으로 비교 출력하는 미니배치 학습 루프를 구현했습니다.

**사용된 문법**
* `os.path.abspath(__file__)`, `os.path.join()`, `open(..., encoding="utf-8")` (분리된 외부 텍스트 데이터 로드)
* `torch.randint()`, `torch.stack()` (무작위 시작 위치 기반 미니배치 `(X, Y)` 텐서 조립)
* `nn.GELU()`, `model.to(device)` (트랜스포머 활성화 함수 및 GPU/MPS 가속 할당)

**실전 미니배치 학습의 핵심 메커니즘**
* **데이터와 모델 코드의 분리 (`input.txt`):** 학습 데이터셋을 코드 외부 텍스트 파일로 분리하여, 코드 수정 없이 `input.txt` 내용만 교체해도 다양한 문체를 즉시 학습할 수 있는 재사용 구조를 확보했습니다.
* **미니배치 추출 (`get_batch`):** 매 스텝마다 무작위 위치 `ix`에서 `block_size`(32글자) 길이의 조각을 `batch_size`(16개)만큼 뽑아 병렬로 경사 하강을 수행합니다.
* **훈련 손실 vs 검증 손실 (`Train Loss` vs `Val Loss`):** 모델이 본 적 없는 검증 데이터(`val_data`, 10%)에 대한 오차를 함께 측정함으로써 단순 암기(과적합) 여부를 모니터링합니다.

**수식적 연산 흐름 (Mathematical Flow)**
$$X_b = [x_{i_1 : i_1+T}, \dots, x_{i_B : i_B+T}]^T \in \mathbb{Z}^{B \times T}, \quad Y_b = [x_{i_1+1 : i_1+T+1}, \dots, x_{i_B+1 : i_B+T+1}]^T \in \mathbb{Z}^{B \times T}$$

$$\mathcal{L}_{\text{batch}} = -\frac{1}{B \cdot T} \sum_{b=1}^{B} \sum_{t=1}^{T} \log P_{\theta}(Y_{b,t} \mid X_{b, 1:t})$$

* **배치 단위 병렬 손실 ($\mathcal{L}_{\text{batch}}$)**: 배치 크기 $B$(16개 조각)와 문맥 길이 $T$(32토큰)에 걸쳐 총 $B \times T = 512$개의 다음 토큰 예측 오차를 한 스텝에 평균 내어 역전파 기울기를 안정화

**실행 순서도 (Data Flow)**
1. **장치 감지 및 외부 파일 로드:** `cuda`/`mps`/`cpu` 장치를 자동 설정하고 분리된 `input.txt`를 읽어 문자 ID 텐서로 변환 후 9:1로 훈련·검증 분할
2. **미니배치 샘플링 및 훈련:** 400 스텝 동안 무작위 `[16, 32]` 배치 `(xb, yb)`를 추출해 순전파 $\rightarrow$ 오차 계산 $\rightarrow$ `AdamW` 가중치 업데이트 반복
3. **과적합 모니터링 및 대본 생성:** 100 스텝마다 `Train/Val Loss`를 비교 출력하고, 학습 종료 후 `"First Citizen:\n"` 프롬프트로 200글자 길이의 희곡 대본 생성




### 14_regularized_scheduler_gpt

**코드 설명 및 목적**
* **목적성:** 13번 코드에서 소규모 데이터셋 반복 학습 시 발생한 과적합(`Train Loss` 하락 대비 `Val Loss` 상승)을 억제하기 위해, **드롭아웃 정규화(`Dropout`), 코사인 학습률 스케줄러(`CosineAnnealingLR`), 가중치 감쇠(`Weight Decay`), 그리고 최저 검증 손실 체크포인트 저장·복원 파이프라인을 적용하는 것**을 목적으로 합니다.
* **구현 내용:** 임베딩·멀티헤드 어텐션·FFN 계층에 `nn.Dropout(0.2)`를 배치하고, `AdamW(weight_decay=0.01)`과 `CosineAnnealingLR`을 연동했으며, `Val Loss` 최저점의 가중치(`best_gpt.pt`)를 자동 저장·로드하여 텍스트를 생성합니다.

**사용된 문법**
* `nn.Dropout()` (임베딩, 어텐션 가중치, 잔차 연결 경로 정규화)
* `torch.optim.lr_scheduler.CosineAnnealingLR()`, `scheduler.step()` (동적 학습률 감쇠)
* `torch.save()`, `model.load_state_dict()` (최적 검증 성능 체크포인트 저장 및 복원)

**정규화 및 학습률 스케줄링의 핵심 원리**
* **드롭아웃 (`Dropout`):** 매 훈련 스텝마다 무작위 뉴런 연결을 차단함으로써 모델이 특정 문장 순서를 통째로 암기하지 못하게 막고, 여러 뉴런이 공통된 언어 규칙을 분산 학습하도록 유도합니다.
* **코사인 학습률 감쇠 (`CosineAnnealingLR`):** 학습 초기에는 큰 학습률(`3e-3`)로 빠르게 오차를 줄이고, 후반부로 갈수록 코사인 곡선을 따라 학습률을 `1e-4`까지 낮추어 최적점 근처에서의 진동을 방지합니다.
* **최적 체크포인트 복원:** 훈련 종료 시점의 가중치 대신 `Val Loss`가 가장 낮았던 시점의 `state_dict`를 복원하여 일반화 성능이 최고조인 상태로 문장을 생성합니다.

**수식적 연산 흐름 (Mathematical Flow)**
$$\eta_t = \eta_{\min} + \frac{1}{2}(\eta_{\max} - \eta_{\min})\left(1 + \cos\left(\frac{t}{T_{\max}}\pi\right)\right)$$

$$\mathbf{y}_{\text{train}} = \frac{1}{1 - p}(\mathbf{m} \odot \mathbf{x}), \quad m_i \sim \text{Bernoulli}(1 - p)$$

* **학습률 스케줄링 ($\eta_t$)**: 스텝 $t$가 $0 \to T_{\max}$로 진행됨에 따라 학습률을 $\eta_{\max}$에서 $\eta_{\min}$으로 매끄럽게 감소
* **드롭아웃 스케일링 ($\mathbf{y}_{\text{train}}$)**: 훈련 시 확률 $1-p$로 뉴런을 유지하고 기댓값을 보존하기 위해 $\frac{1}{1-p}$배 증폭하며, 평가(`eval`) 시에는 항등 연산($\mathbf{y}_{\text{eval}} = \mathbf{x}$) 수행

**실행 순서도 (Data Flow)**
1. **정규화 모델 초기화:** `dropout=0.2`가 포함된 `CausalMiniGPT`와 `AdamW(weight_decay=0.01)` + `CosineAnnealingLR` 생성
2. **동적 학습 및 최적 체크포인트 기록:** 400 스텝 동안 가중치와 학습률(`scheduler.step()`)을 동시 갱신하며, `Val Loss` 최저 기록 경신 시마다 `best_gpt.pt` 저장
3. **최적 가중치 복원 및 생성:** 학습 종료 후 `best_gpt.pt`를 로드하고 `model.eval()`(드롭아웃 비활성화) 상태로 희곡 대본 생성




### 15_bpe_tokenizer_basics

**코드 설명 및 목적**
* **목적성:** 문자 단위(`CharTokenizer`)의 긴 시퀀스 비효율을 해결하기 위해, 실제 GPT-2/GPT-4의 핵심 토크나이저 알고리즘인 **Byte Pair Encoding(BPE)을 바이트 레벨에서 직접 구현**합니다.
* **구현 내용:** UTF-8 바이트(`0~255`)를 기본 사전으로 두고, `input.txt`에서 가장 빈도가 높은 인접 토큰 쌍을 44회 병합(`vocab_size=300`)하여 텍스트를 압축·인코딩·디코딩합니다.

**사용된 문법**
* `text.encode("utf-8")`, `b"".join(...)`, `.decode("utf-8", errors="replace")`
* `collections.Counter`, `zip(ids, ids[1:])`
* `min(stats, key=lambda p: self.merges.get(p, float("inf")))`

**실행 순서도 (Data Flow)**
1. **바이트 변환:** 텍스트를 UTF-8 바이트 정수(`0~255`) 리스트로 변환
2. **반복 병합 학습 (`train`):** 최빈 인접 쌍을 찾아 새 ID(`256+i`)로 치환하고 `self.merges` 및 `self.vocab`에 기록
3. **인코딩 / 디코딩 검증:** 학습된 병합 우선순위에 따라 샘플 문장을 압축 인코딩한 뒤, 원문과 100% 동일하게 복원되는지 확인




### 16_bpe_gpt_training

**코드 설명 및 목적**
* **목적성:** 15번에서 구현한 바이트 레벨 `SimpleBPETokenizer`를 14번의 정규화·스케줄러 기반 `CausalMiniGPT` 학습 파이프라인에 통합하여, **서브워드 단위의 언어 모델 학습 및 텍스트 생성**을 수행합니다.
* **구현 내용:** `input.txt`로 `vocab_size=300`의 BPE 어휘 사전을 학습하고 압축된 토큰 시퀀스로 `train_data`/`val_data`를 분할한 뒤, `Dropout(0.2)`, `AdamW(weight_decay=0.01)`, `CosineAnnealingLR`을 적용해 최적 가중치(`best_bpe_gpt.pt`)를 저장·복원합니다.

**핵심 변화**
* **어휘 차원 확장:** `nn.Embedding(300, 64)`, `lm_head(64, 300)` 및 `logits` 차원 `[16, 32, 44]` → `[16, 32, 300]`
* **동일 문맥 창 정보량 증가:** 동일한 `block_size=32`에 문자 단위보다 더 많은 단어·문장 문맥을 수용
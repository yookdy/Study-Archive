import os
from collections import Counter


class SimpleBPETokenizer:
    def __init__(self):
        # UTF-8 바이트(0~255)를 기본 어휘 사전으로 시작 (어떤 문자·언어도 깨지지 않음)
        self.merges = {}  # {(id_a, id_b): new_id}
        self.vocab = {idx: bytes([idx]) for idx in range(256)}

    @staticmethod
    def _get_stats(ids):
        """연속된 두 토큰 쌍(pair)의 등장 빈도를 계산"""
        return Counter(zip(ids, ids[1:]))

    @staticmethod
    def _merge(ids, pair, new_id):
        """ids 리스트에서 특정 pair를 찾아 new_id 하나로 병합"""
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

    def train(self, text, vocab_size=300, verbose=True):
        """텍스트에서 가장 빈도가 높은 토큰 쌍을 (vocab_size - 256)번 병합"""
        assert vocab_size >= 256, "기본 바이트 사전(256) 이상이어야 합니다."
        num_merges = vocab_size - 256

        # 문자열을 UTF-8 바이트 정수 리스트(0~255)로 변환
        ids = list(text.encode("utf-8"))
        original_len = len(ids)

        for i in range(num_merges):
            stats = self._get_stats(ids)
            if not stats:
                break

            # 가장 많이 등장한 쌍 선택
            top_pair = max(stats, key=stats.get)
            new_id = 256 + i

            # 병합 수행 및 규칙·사전 기록
            ids = self._merge(ids, top_pair, new_id)
            self.merges[top_pair] = new_id
            self.vocab[new_id] = self.vocab[top_pair[0]] + self.vocab[top_pair[1]]

            if verbose and (i < 10 or (i + 1) % 10 == 0):
                merged_str = self.vocab[new_id].decode("utf-8", errors="replace")
                print(
                    f"Merge [{i + 1:2d}/{num_merges}] | "
                    f"{top_pair} -> {new_id} ({repr(merged_str)}) | "
                    f"빈도: {stats[top_pair]:3d}"
                )

        print(f"\n압축 결과: {original_len} 토큰 -> {len(ids)} 토큰 (압축률: {original_len / len(ids):.2f}x)")

    def encode(self, text):
        """학습된 병합 순서(merges)대로 새 텍스트를 토큰 ID 리스트로 변환"""
        ids = list(text.encode("utf-8"))
        while len(ids) >= 2:
            stats = self._get_stats(ids)
            # 현재 존재하는 쌍 중 가장 먼저 학습된(new_id가 작은) 쌍부터 병합
            pair = min(stats, key=lambda p: self.merges.get(p, float("inf")))
            if pair not in self.merges:
                break
            ids = self._merge(ids, pair, self.merges[pair])
        return ids

    def decode(self, ids):
        """토큰 ID 리스트를 다시 UTF-8 문자열로 복원"""
        byte_stream = b"".join(self.vocab[i] for i in ids)
        return byte_stream.decode("utf-8", errors="replace")


if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(base_dir, "input.txt")

    if not os.path.exists(data_path):
        raise FileNotFoundError(f"데이터 파일을 찾을 수 없습니다: {data_path}")

    with open(data_path, "r", encoding="utf-8") as f:
        text = f.read()

    # 256(기본 바이트) + 44(병합 규칙) = 총 300개 어휘 사전 학습
    tokenizer = SimpleBPETokenizer()
    tokenizer.train(text, vocab_size=300, verbose=True)

    # 인코딩 / 디코딩 검증
    sample = "First Citizen:\nBefore we proceed any further, hear me speak."
    encoded = tokenizer.encode(sample)
    decoded = tokenizer.decode(encoded)

    print("\n--- 인코딩 / 디코딩 검증 ---")
    print(f"원문 길이(글자 수): {len(sample)}")
    print(f"BPE 토큰 개수: {len(encoded)}")
    print(f"토큰 ID: {encoded}")
    print(f"토큰 조각: {[tokenizer.vocab[i].decode('utf-8', errors='replace') for i in encoded]}")
    print(f"복원 일치 여부: {sample == decoded}")
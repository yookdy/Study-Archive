import os
from collections import Counter


class TracingBPETokenizer:
    def __init__(self):
        self.merges = {}
        self.vocab = {idx: bytes([idx]) for idx in range(256)}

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

    def _id_to_str(self, token_id):
        return repr(self.vocab[token_id].decode("utf-8", errors="replace"))

    def train_with_trace(self, text, num_merges=10, sample_text="First Citizen:\n"):
        ids = list(text.encode("utf-8"))
        sample_ids = list(sample_text.encode("utf-8"))

        print(f"[초기 샘플 문장]: {repr(sample_text)}")
        print(f"[초기 토큰 리스트 ({len(sample_ids)}개)]: {[self._id_to_str(i) for i in sample_ids]}\n")
        print("=" * 70)

        for i in range(num_merges):
            stats = self._get_stats(ids)
            if not stats:
                break

            # ① 상위 5개 빈출 쌍 출력
            top_5 = stats.most_common(5)
            print(f"Step {i + 1} | 현재 전체 토큰 수: {len(ids):,}개")
            print("  [빈도 상위 5개 쌍]")
            for rank, (pair, count) in enumerate(top_5, start=1):
                p_str = f"{self._id_to_str(pair[0])} + {self._id_to_str(pair[1])}"
                mark = "  <-- 1등 선택!" if rank == 1 else ""
                print(f"    {rank}. {pair} ({p_str}) : {count:,}회{mark}")

            # ② 1등 쌍 선택 및 병합 규칙 등록
            top_pair, top_count = top_5[0]
            new_id = 256 + i
            self.merges[top_pair] = new_id
            self.vocab[new_id] = self.vocab[top_pair[0]] + self.vocab[top_pair[1]]

            # ③ 전체 데이터 및 샘플 문장에 실제 병합 적용
            prev_sample_len = len(sample_ids)
            ids = self._merge(ids, top_pair, new_id)
            sample_ids = self._merge(sample_ids, top_pair, new_id)

            print(
                f"  -> 병합 완료: {self._id_to_str(top_pair[0])} + {self._id_to_str(top_pair[1])} "
                f"=> 새 토큰 ID {new_id} ({self._id_to_str(new_id)})"
            )

            # 샘플 문장에서 실제로 병합이 일어났는지 출력
            if len(sample_ids) < prev_sample_len:
                print(f"  [샘플 압축됨! {prev_sample_len}개 -> {len(sample_ids)}개]: {[self._id_to_str(x) for x in sample_ids]}")
            else:
                print("  [샘플 변화 없음]")
            print("-" * 70)


if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(base_dir, "input.txt")

    if not os.path.exists(data_path):
        raise FileNotFoundError(f"데이터 파일을 찾을 수 없습니다: {data_path}")

    with open(data_path, "r", encoding="utf-8") as f:
        text = f.read()

    tracer = TracingBPETokenizer()
    # 처음 10번의 병합 과정을 단계별로 상세 출력
    tracer.train_with_trace(text, num_merges=10, sample_text="First Citizen:\nBefore we proceed")
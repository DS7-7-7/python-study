# 성능 측정과 최적화

**규칙 1: 추측하지 말고 측정하라.** 느린 곳은 거의 항상 생각한 곳이 아니에요.
**규칙 2: 먼저 맞게, 그다음 빠르게.** 테스트가 있어야 최적화 후에도 결과가 같은지 확인할 수 있어요.

## 1. 간단한 시간 측정

```python
import time

start = time.perf_counter()
total = sum(i * i for i in range(1_000_000))
print(f"{time.perf_counter() - start:.3f}초")
```

## 2. timeit: 작은 코드 비교

```python
import timeit

print(timeit.timeit("[i * 2 for i in range(1000)]", number=10_000))
print(timeit.timeit("list(map(lambda i: i * 2, range(1000)))", number=10_000))
```

```bash
python -m timeit "'-'.join(str(n) for n in range(100))"
python -m timeit "'-'.join(map(str, range(100)))"
```

Jupyter에서는 `%timeit 코드` 한 줄이면 돼요.

## 3. cProfile: 어디가 느린지 찾기

프로그램 전체를 돌리면서 **함수별로 시간을 얼마나 썼는지** 알려 줘요.

```bash
python -m cProfile -s cumulative main.py      # 누적 시간 순 정렬
python -m cProfile -o profile.out main.py     # 파일로 저장
```

```python
import cProfile
import pstats

def slow():
    return sum(sorted([i % 97 for i in range(200_000)]))

def main():
    for _ in range(5):
        slow()

cProfile.run("main()", "profile.out")
stats = pstats.Stats("profile.out")
stats.sort_stats("cumulative").print_stats(5)   # 상위 5개
```

| 열 | 의미 |
|---|---|
| `ncalls` | 호출 횟수 |
| `tottime` | 그 함수 **자체**에서 쓴 시간 |
| `cumtime` | 그 함수 + 안에서 부른 함수들까지 |

> 결과를 그림으로 보기: `snakeviz profile.out` (외부 도구)

**Python 3.15의 새 프로파일러**: 3.15에서 프로파일링 도구를 모은 `profiling` 패키지와, 실행 중인 프로세스에 붙어서 거의 부담 없이 측정하는 **샘플링 프로파일러 Tachyon**이 추가됐어요. 운영 중인 프로그램을 멈추지 않고 측정할 때 유용해요. 사용법은 공식 문서의 "What's new in Python 3.15"를 참고하세요.

외부 도구 `py-spy`도 같은 방식(실행 중인 프로세스에 붙기)으로 많이 써요.

## 4. 메모리 측정

```python
import tracemalloc

tracemalloc.start()
data = [str(i) * 10 for i in range(100_000)]
current, peak = tracemalloc.get_traced_memory()
print(f"현재 {current / 1e6:.1f}MB, 최대 {peak / 1e6:.1f}MB")
tracemalloc.stop()

import sys
print(sys.getsizeof([1, 2, 3]))     # 객체 하나의 크기 (안의 내용물은 미포함)
```

## 5. 자주 효과 있는 최적화 (효과 큰 순)

**① 알고리즘·자료구조 바꾸기** ← 가장 효과가 큼

```python
# O(n²) → O(n): 포함 확인은 set으로
allowed = set(allowed_list)
result = [x for x in items if x in allowed]
```

**② 같은 일 반복하지 않기**

```python
# 반복문 안에서 매번 같은 계산·조회 → 밖으로
import re
PATTERN = re.compile(r"\d+")             # 컴파일은 한 번만

from functools import cache
@cache
def expensive(n): ...                     # 같은 입력이면 결과 재사용
```

**③ 내장 함수·표준 라이브러리 쓰기** (C로 구현돼서 빠름)

```python
words = ["a", "b", "c"]
s = "".join(words)          # ✅  (+= 로 문자열 이어붙이기 반복은 느림)
total = sum(range(1000))    # ✅  (직접 for 누적보다 빠름)
```

**④ 큰 데이터는 제너레이터로** (메모리 절약)

**⑤ I/O가 느리면 동시성** (네트워크·파일 대기 → `06_concurrency.md`)

**⑥ 계산이 무거우면**
- 숫자 배열 계산 → `numpy` (반복문 대신 배열 연산)
- 표 데이터 → `pandas`, `polars`
- CPU 여러 개 쓰기 → `multiprocessing`
- 그래도 느리면 → `numba`, `Cython`, Rust 확장

## 6. 하지 말아야 할 것

- 측정 없이 "이게 더 빠를 것 같아서" 코드를 어렵게 바꾸기
- 전체 시간의 1%를 쓰는 함수를 열심히 최적화하기 (프로파일러가 알려 준 **상위 몇 개**만)
- 읽기 어려운 한 줄 트릭 (`lambda` 중첩 등)으로 몇 % 줄이기

## 핵심 순서

```
느리다 → 측정(cProfile) → 가장 오래 걸리는 곳 확인
      → 알고리즘/자료구조 개선 → 다시 측정 → 테스트로 결과 확인
```

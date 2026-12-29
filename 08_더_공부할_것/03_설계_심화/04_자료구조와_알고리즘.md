# 자료구조와 알고리즘 기초

"돌아가는 코드"와 "빠른 코드"의 차이를 만드는 감각이에요. 코딩 테스트 준비에도 필요해요.

## 1. 시간 복잡도 (Big-O)

데이터가 **n개**로 늘어날 때 시간이 얼마나 늘어나는지를 나타내요.

| 표기 | 이름 | n=1,000일 때 대략 | 예 |
|---|---|---|---|
| O(1) | 상수 | 1 | 딕셔너리 조회 |
| O(log n) | 로그 | 10 | 이진 탐색 |
| O(n) | 선형 | 1,000 | 리스트 전체 훑기 |
| O(n log n) | | 10,000 | 정렬 |
| O(n²) | 제곱 | 1,000,000 | 이중 반복문 |
| O(2ⁿ) | 지수 | 우주 나이보다 김 | 모든 조합 시도 |

## 2. 파이썬 자료형별 속도 (가장 중요)

| 연산 | list | dict / set | deque |
|---|---|---|---|
| `x in` (포함 확인) | **O(n)** 느림 | **O(1)** 빠름 | O(n) |
| 인덱스 접근 `a[i]` | O(1) | - | O(n) |
| 끝에 추가/삭제 | O(1) | O(1) | O(1) |
| **앞에** 추가/삭제 | **O(n)** 느림 | - | **O(1)** |
| 정렬 | O(n log n) | - | - |

**실전에서 가장 흔한 개선**

```python
import time

big_list = list(range(100_000))
big_set = set(big_list)
targets = range(99_000, 100_000)

t = time.perf_counter()
found = [x for x in targets if x in big_list]     # O(n) × 1000번
print(f"list: {time.perf_counter() - t:.3f}s")

t = time.perf_counter()
found = [x for x in targets if x in big_set]      # O(1) × 1000번
print(f"set:  {time.perf_counter() - t:.5f}s")    # 수백~수천 배 빠름
```

**"포함 여부를 여러 번 확인한다" → set/dict로 바꾸기.** 이거 하나만 기억해도 큰 차이가 나요.

## 3. 상황별 자료구조 선택

| 하고 싶은 것 | 자료구조 |
|---|---|
| 순서대로 쌓고 인덱스로 접근 | `list` |
| 키로 빠르게 찾기 | `dict` |
| 중복 제거, 포함 확인 | `set` |
| 큐 (앞에서 꺼내기), 최근 N개 유지 | `collections.deque` |
| 개수 세기 | `collections.Counter` |
| 기본값 있는 딕셔너리 | `collections.defaultdict` |
| 가장 작은/큰 것 계속 꺼내기 (우선순위 큐) | `heapq` |
| 정렬된 리스트에서 위치 찾기·삽입 | `bisect` |

```python
from collections import deque, Counter
import heapq, bisect

q = deque([1, 2, 3]); q.appendleft(0); q.popleft()     # 큐
recent = deque(maxlen=3)                                 # 최근 3개만 유지
for x in range(10): recent.append(x)
print(recent)                                            # deque([7, 8, 9])

print(Counter("mississippi").most_common(2))             # [('i', 4), ('s', 4)]

tasks = []
heapq.heappush(tasks, (2, "보통"))
heapq.heappush(tasks, (1, "긴급"))
print(heapq.heappop(tasks))                              # (1, '긴급')  가장 작은 것
print(heapq.nlargest(2, [5, 1, 9, 3]))                   # [9, 5]

scores = [60, 70, 80, 90]
print(bisect.bisect(scores, 75))                         # 2  → 75는 2번 자리에 들어감
```

## 4. 꼭 알아야 할 알고리즘

**정렬**: 직접 구현하지 말고 `sorted()` / `.sort()` (Timsort, O(n log n))

```python
people = [("철수", 25), ("영희", 22), ("민수", 25)]
print(sorted(people, key=lambda p: (-p[1], p[0])))   # 나이 내림차순, 이름 오름차순
```

**이진 탐색**: 정렬된 데이터에서 O(log n)

```python
def binary_search(arr, target):
    lo, hi = 0, len(arr) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if arr[mid] == target:
            return mid
        if arr[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1

print(binary_search([1, 3, 5, 7, 9, 11], 7))   # 3
```

**재귀와 메모이제이션 (동적 계획법 입문)**

```python
from functools import cache

@cache
def ways(n):                     # 계단을 1칸 또는 2칸씩 오르는 방법 수
    if n <= 1:
        return 1
    return ways(n - 1) + ways(n - 2)

print(ways(50))                  # cache 없으면 사실상 안 끝남
```

**BFS (너비 우선 탐색)**: 최단 거리, 그래프·미로

```python
from collections import deque

graph = {"A": ["B", "C"], "B": ["D"], "C": ["D", "E"], "D": ["F"], "E": ["F"], "F": []}

def shortest_path(start, goal):
    queue = deque([[start]])
    visited = {start}
    while queue:
        path = queue.popleft()
        node = path[-1]
        if node == goal:
            return path
        for nxt in graph[node]:
            if nxt not in visited:
                visited.add(nxt)
                queue.append(path + [nxt])

print(shortest_path("A", "F"))   # ['A', 'B', 'D', 'F']
```

**투 포인터, 슬라이딩 윈도우**: 이중 반복문(O(n²))을 O(n)으로

```python
def max_sum_window(nums, k):     # 연속 k개 합의 최댓값
    window = sum(nums[:k])
    best = window
    for i in range(k, len(nums)):
        window += nums[i] - nums[i - k]    # 하나 넣고 하나 빼기
        best = max(best, window)
    return best

print(max_sum_window([1, 4, 2, 10, 2, 3, 1, 0, 20], 3))   # 21  (1 + 0 + 20)
```

## 5. 공부 순서와 연습

1. 위 **2번 표** (자료형별 속도) 완전히 익히기 ← 실무에 바로 도움
2. 정렬·이진 탐색·재귀
3. 스택/큐, 해시, BFS/DFS
4. 동적 계획법, 그리디
5. 그래프 최단 경로(다익스트라), 트리

연습 사이트: **프로그래머스**, **백준(solved.ac 단계별)**, LeetCode

> 실무에서는 알고리즘을 직접 짤 일이 적어요. 대신 **"이 코드는 데이터가 10배 늘면 몇 배 느려질까?"**를 떠올리는 감각이 중요해요.

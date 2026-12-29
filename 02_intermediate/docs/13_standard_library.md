# 자주 쓰는 표준 라이브러리

```python
from collections import deque, namedtuple
from functools import lru_cache, partial
from itertools import chain, groupby, product, combinations

q = deque([1, 2]); q.appendleft(0); q.pop()       # 양쪽 끝 빠른 큐
Point = namedtuple("Point", "x y"); Point(1, 2).x

@lru_cache                     # 결과 캐싱 (메모이제이션)
def fib(n):
    return n if n < 2 else fib(n - 1) + fib(n - 2)

list(combinations([1, 2, 3], 2))  # [(1,2), (1,3), (2,3)]
```

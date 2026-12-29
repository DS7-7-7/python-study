# 제너레이터 (메모리 절약)

```python
def count_up(n):
    for i in range(n):
        yield i            # 하나씩 생성

gen = (x**2 for x in range(10**9))   # 제너레이터 표현식, 메모리 거의 안 씀
next(gen)
```

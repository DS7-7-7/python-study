# 컨텍스트 매니저 직접 만들기

```python
from contextlib import contextmanager

@contextmanager
def opened(path):
    print("열기")
    yield path
    print("닫기")

with opened("x") as p:
    ...
```

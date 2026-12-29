# `__slots__`

속성 고정 → 메모리 절약, 오타 속성 방지
```python
class Point:
    __slots__ = ("x", "y")
    def __init__(self, x, y):
        self.x, self.y = x, y
```

# 매직 메서드 (연산자 오버로딩)

```python
class Vector:
    def __init__(self, x, y):
        self.x, self.y = x, y
    def __add__(self, o):     return Vector(self.x + o.x, self.y + o.y)   # +
    def __eq__(self, o):      return (self.x, self.y) == (o.x, o.y)       # ==
    def __len__(self):        return 2                                    # len()
    def __getitem__(self, i): return (self.x, self.y)[i]                  # v[0]
    def __call__(self):       return "호출됨"                              # v()
```

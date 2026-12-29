# 맛보기: 디스크립터와 메타클래스

(라이브러리 만들 때 주로 사용, 처음엔 몰라도 됨)
```python
class Positive:                      # 디스크립터: 속성 접근을 가로챔
    def __set_name__(self, owner, name): self.name = "_" + name
    def __get__(self, obj, objtype=None): return getattr(obj, self.name)
    def __set__(self, obj, v):
        if v <= 0: raise ValueError("양수만")
        setattr(obj, self.name, v)

class Product:
    price = Positive()
```

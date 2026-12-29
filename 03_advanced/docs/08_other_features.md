# 그 밖에 알아두면 좋은 것

```python
# 바다코끼리 연산자 (3.8+): 대입과 동시에 사용
if (n := len(data)) > 10:
    print(n)

# property: getter / setter
class Temp:
    def __init__(self):
        self._c = 0

    @property
    def c(self):
        return self._c

    @c.setter
    def c(self, v):
        if v < -273:
            raise ValueError
        self._c = v

# 추상 클래스
from abc import ABC, abstractmethod

class Shape(ABC):
    @abstractmethod
    def area(self): ...
```

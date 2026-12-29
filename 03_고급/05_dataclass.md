# dataclass

```python
from dataclasses import dataclass, field

@dataclass
class User:
    name: str
    age: int = 0
    tags: list[str] = field(default_factory=list)

u = User("철수", 25)   # __init__, __repr__, __eq__ 자동 생성
```

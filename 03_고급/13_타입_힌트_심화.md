# 타입 힌트 심화

```python
from typing import Protocol, TypedDict, Self, Literal, Callable

class Drawable(Protocol):            # 덕 타이핑용 인터페이스
    def draw(self) -> None: ...

class UserDict(TypedDict):           # 딕셔너리 구조 지정
    name: str
    age: int

class Builder:
    def set(self, v) -> Self:        # 메서드 체이닝 반환 타입
        return self

Mode = Literal["r", "w"]             # 정해진 값만 허용
Handler = Callable[[int], str]       # 함수 타입
```

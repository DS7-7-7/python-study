# 타입 힌트

```python
def add(a: int, b: int) -> int:
    return a + b

def find(users: list[str], name: str) -> str | None:
    return name if name in users else None

# 3.12+ 제네릭 문법
def first[T](items: list[T]) -> T:
    return items[0]

type UserId = int    # 타입 별칭
```

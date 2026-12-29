# 구조적 패턴 매칭 `match` (3.10+)

```python
def handle(cmd):
    match cmd:
        case {"action": "move", "x": x, "y": y}:
            return f"{x},{y}로 이동"
        case [first, *rest]:
            return f"리스트, 첫 값 {first}"
        case str() as s if s.startswith("/"):
            return "명령어"
        case _:
            return "알 수 없음"
```

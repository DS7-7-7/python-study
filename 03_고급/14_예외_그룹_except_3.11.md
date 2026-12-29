# 예외 그룹 `except*` (3.11+)

여러 예외를 한 번에 처리 (주로 async)
```python
try:
    raise ExceptionGroup("여러 오류", [ValueError("a"), TypeError("b")])
except* ValueError as eg:
    print("ValueError 처리", eg.exceptions)
except* TypeError as eg:
    print("TypeError 처리", eg.exceptions)
```

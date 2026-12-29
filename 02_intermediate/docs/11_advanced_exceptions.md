# 예외 심화: 사용자 정의 예외, raise from, assert

```python
class InsufficientBalance(Exception):
    pass

try:
    int("abc")
except ValueError as e:
    raise InsufficientBalance("변환 실패") from e   # 원인 예외 연결

assert age >= 0, "나이는 음수일 수 없음"   # 디버깅용 검사
```

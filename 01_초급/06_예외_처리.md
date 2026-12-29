# 예외 처리

```python
try:
    result = 10 / 0
except ZeroDivisionError as e:
    print("0으로 나눌 수 없음:", e)
else:
    print("성공")
finally:
    print("항상 실행")
```

# 조건문과 반복문

```python
if age >= 20:
    print("성인")
elif age >= 14:
    print("청소년")
else:
    print("어린이")

for i in range(5):                 # 0~4
    print(i)

for idx, v in enumerate(nums):     # 인덱스 + 값
    print(idx, v)

for k, v in user.items():
    print(k, v)

while age > 0:
    age -= 10
    if age < 5:
        break
```

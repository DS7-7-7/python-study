# 컬렉션 4종

```python
nums = [1, 2, 3]                      # list: 순서 O, 수정 O
point = (10, 20)                      # tuple: 순서 O, 수정 X
user = {"name": "철수", "age": 25}    # dict: 키-값
tags = {"python", "ai"}               # set: 중복 X

nums.append(4)
user["email"] = "a@b.com"
print(nums[-1], user.get("phone", "없음"))
```

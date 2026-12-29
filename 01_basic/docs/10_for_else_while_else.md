# for-else, while-else

`break` 없이 끝까지 돌았을 때만 `else` 실행
```python
for n in nums:
    if n < 0:
        print("음수 발견")
        break
else:
    print("음수 없음")
```

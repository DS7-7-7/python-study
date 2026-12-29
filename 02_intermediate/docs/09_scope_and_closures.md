# 스코프: global, nonlocal, 클로저

```python
count = 0
def inc():
    global count     # 전역 변수 수정
    count += 1

def make_counter():
    n = 0
    def counter():
        nonlocal n   # 바깥 함수 변수 수정
        n += 1
        return n
    return counter   # 클로저: n을 기억하는 함수

c = make_counter()
c(), c()   # 1, 2
```

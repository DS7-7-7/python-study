# 제너레이터 심화

고급 문서에서 `yield`의 기본을 봤어요. 여기서는 **파이프라인, `yield from`, `itertools`**로 큰 데이터를 메모리 걱정 없이 다루는 법을 정리해요.

## 1. 복습: 제너레이터는 "필요할 때 하나씩"

```python
def numbers():
    print("시작")
    yield 1
    print("1 다음")
    yield 2

g = numbers()      # 아직 아무것도 실행 안 됨
print(next(g))     # 시작 → 1
print(next(g))     # 1 다음 → 2
# next(g)          # StopIteration (끝)
```

- 리스트: 전부 만들어서 메모리에 올림
- 제너레이터: **요청할 때마다 하나씩** 만들고, 한 번 다 쓰면 끝 (재사용 불가)

## 2. 파이프라인: 제너레이터를 이어 붙이기

10GB 로그 파일도 한 줄씩 흘려보내면 메모리를 거의 안 써요.

```python
from pathlib import Path

Path("app.log").write_text(
    "INFO 시작\nERROR 디스크 부족\nINFO 처리\nERROR 연결 끊김\n", encoding="utf-8"
)

def read_lines(path):
    with open(path, encoding="utf-8") as f:
        for line in f:                    # 파일 객체도 한 줄씩 읽는 이터레이터
            yield line.rstrip("\n")

def only_errors(lines):
    for line in lines:
        if line.startswith("ERROR"):
            yield line

def messages(lines):
    for line in lines:
        yield line.split(" ", 1)[1]

pipeline = messages(only_errors(read_lines("app.log")))
for msg in pipeline:
    print(msg)            # 디스크 부족 / 연결 끊김

Path("app.log").unlink()
```

같은 걸 제너레이터 표현식으로 짧게:

```python
lines = ["INFO a", "ERROR b", "ERROR c"]
errors = (l for l in lines if l.startswith("ERROR"))
msgs = (l.split(" ", 1)[1] for l in errors)
print(list(msgs))         # ['b', 'c']
```

## 3. `yield from`: 다른 이터러블을 그대로 넘겨주기

```python
def flatten(nested):
    for item in nested:
        if isinstance(item, list):
            yield from flatten(item)     # 재귀 결과를 그대로 흘려보냄
        else:
            yield item

print(list(flatten([1, [2, [3, 4]], 5])))   # [1, 2, 3, 4, 5]
```

`yield from x`는 `for v in x: yield v`와 같아요 (더 짧고 빠름).

## 4. 무한 제너레이터

```python
import itertools

def fibonacci():
    a, b = 0, 1
    while True:              # 끝이 없어도 OK, 필요한 만큼만 꺼내 쓰니까
        yield a
        a, b = b, a + b

print(list(itertools.islice(fibonacci(), 10)))   # 앞에서 10개만
```

## 5. `itertools` 핵심 도구

```python
import itertools as it

list(it.chain([1, 2], [3], [4, 5]))              # [1, 2, 3, 4, 5] 이어 붙이기
list(it.islice(range(100), 2, 10, 3))            # [2, 5, 8] 제너레이터 슬라이싱
list(it.batched(range(7), 3))                    # [(0,1,2), (3,4,5), (6,)] 3개씩 묶기 (3.12+)
list(it.pairwise([1, 2, 4, 7]))                  # [(1,2), (2,4), (4,7)] 이웃끼리
list(it.accumulate([1, 2, 3, 4]))                # [1, 3, 6, 10] 누적합
list(it.takewhile(lambda x: x < 3, [1, 2, 5, 1]))# [1, 2] 조건 깨질 때까지
list(it.product("AB", [1, 2]))                   # [('A',1), ('A',2), ('B',1), ('B',2)]
list(it.permutations([1, 2, 3], 2))              # 순열
list(it.combinations([1, 2, 3], 2))              # 조합
list(it.islice(it.count(10, 5), 4))              # [10, 15, 20, 25] count는 무한이라 islice와 같이

# groupby: 연속으로 같은 키끼리 묶기 (먼저 정렬 필요!)
data = sorted(["apple", "avocado", "banana", "blueberry", "cherry"], key=lambda w: w[0])
for key, group in it.groupby(data, key=lambda w: w[0]):
    print(key, list(group))
```

## 6. 제너레이터에 값 보내기: `send` (참고)

```python
def running_average():
    total, count, avg = 0, 0, None
    while True:
        value = yield avg          # 값을 받고, 평균을 돌려줌
        total += value
        count += 1
        avg = total / count

avg = running_average()
next(avg)                 # 처음 한 번은 next로 시작
print(avg.send(10))       # 10.0
print(avg.send(20))       # 15.0
```

> 요즘은 이런 용도로 `async`/클래스를 더 많이 써서, 읽을 수 있을 정도로만 알아두면 돼요.

## 7. 주의할 점

```python
g = (x * 2 for x in range(3))
print(list(g))   # [0, 2, 4]
print(list(g))   # []  ← 한 번 다 쓰면 비어 있음. 다시 쓰려면 새로 만들기

print(len(list(g)))   # 제너레이터는 len()이 없어요. 리스트로 바꾸면 메모리 이점이 사라짐
```

## 핵심 정리

- 큰 데이터는 **리스트 대신 제너레이터 파이프라인**
- 재귀·중첩은 `yield from`
- 묶기·자르기·이어붙이기는 `itertools`
- 제너레이터는 **한 번만** 쓸 수 있다

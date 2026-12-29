# 가변/불변, 참조, copy와 deepcopy

초보가 가장 많이 막히는 버그의 원인이에요. **파이썬 변수는 값을 담는 상자가 아니라, 객체를 가리키는 이름표**라는 것부터 이해하면 돼요.

## 1. 변수는 이름표다

```python
a = [1, 2, 3]
b = a            # 복사가 아니라, 같은 리스트에 이름표를 하나 더 붙임
b.append(4)
print(a)         # [1, 2, 3, 4]  ← a도 바뀜!
print(a is b)    # True  (같은 객체)
print(id(a) == id(b))  # True
```

```
a ──┐
    ├──▶ [1, 2, 3, 4]
b ──┘
```

## 2. 가변(mutable) vs 불변(immutable)

| 불변 (바꿀 수 없음) | 가변 (바꿀 수 있음) |
|---|---|
| `int`, `float`, `bool`, `str`, `tuple`, `frozenset`, `bytes`, `None` | `list`, `dict`, `set`, `bytearray`, 직접 만든 클래스 객체 대부분 |

불변 객체는 "바꾸는 것처럼 보여도" 실제로는 **새 객체를 만들어** 이름표를 옮겨요.

```python
s = "hi"
t = s
s += "!"          # 새 문자열 "hi!"를 만들고 s만 그쪽을 가리킴
print(t)          # hi  ← t는 그대로

x = 10
y = x
x += 1
print(y)          # 10
```

## 3. 함수 인자도 이름표가 전달된다

```python
def add_item(lst):
    lst.append("new")      # 받은 리스트 자체를 수정 → 바깥에도 반영

def reassign(lst):
    lst = ["other"]        # 이름표만 새로 붙임 → 바깥은 그대로

items = ["a"]
add_item(items)
reassign(items)
print(items)               # ['a', 'new']
```

> 함수가 받은 리스트·딕셔너리를 **수정하는지, 새로 만들어 돌려주는지** 이름이나 문서로 분명히 하세요. 안전하게 하려면 수정하지 말고 새로 만들어 `return`.

## 4. 얕은 복사 vs 깊은 복사

```python
import copy

original = [[1, 2], [3, 4]]

shallow = original.copy()          # = list(original) = original[:] = copy.copy(original)
deep = copy.deepcopy(original)

original[0].append(99)

print(shallow)   # [[1, 2, 99], [3, 4]]  ← 안쪽 리스트는 공유됨
print(deep)      # [[1, 2], [3, 4]]      ← 완전히 독립
```

```
얕은 복사: 바깥 상자만 새로, 안쪽 내용물은 같은 것을 가리킴
original ──▶ [ ●, ● ]      shallow ──▶ [ ●, ● ]
               │  └──────────────────────┼──┘──▶ [3, 4]
               └─────────────────────────┘─────▶ [1, 2, 99]
```

| 방법 | 언제 |
|---|---|
| `lst.copy()`, `dict(d)`, `d.copy()`, `lst[:]` | 안에 숫자·문자열 같은 불변 값만 있을 때 |
| `copy.deepcopy(x)` | 리스트 안에 리스트, 딕셔너리 안에 리스트처럼 **중첩**일 때 |

## 5. 자주 하는 실수

**① 2차원 리스트 만들기**

```python
grid = [[0] * 3] * 3          # ❌ 같은 줄 하나를 3번 가리킴
grid[0][0] = 1
print(grid)                   # [[1, 0, 0], [1, 0, 0], [1, 0, 0]]

grid = [[0] * 3 for _ in range(3)]   # ✅ 줄마다 새 리스트
grid[0][0] = 1
print(grid)                   # [[1, 0, 0], [0, 0, 0], [0, 0, 0]]
```

**② 가변 기본값** (중급 문서에서 다룬 내용)

```python
def add(item, bucket=None):   # ✅ 기본값은 None으로
    bucket = [] if bucket is None else bucket
    bucket.append(item)
    return bucket
```

**③ 반복 중에 리스트 수정**

```python
nums = [1, 2, 3, 4]
for n in nums:
    if n % 2 == 0:
        nums.remove(n)        # ❌ 건너뛰는 원소가 생김
nums = [1, 2, 3, 4]
nums = [n for n in nums if n % 2 != 0]   # ✅ 새로 만들기
print(nums)                   # [1, 3]
```

## 6. `is` vs `==`

```python
a = [1, 2]
b = [1, 2]
print(a == b)    # True   값이 같은가
print(a is b)    # False  같은 객체인가

x = None
print(x is None) # ✅ None, True, False 비교는 is
```

## 7. 불변으로 안전하게 만들기

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class Point:
    x: int
    y: int

p = Point(1, 2)
# p.x = 10   → FrozenInstanceError

COLORS = ("red", "green")          # 바뀌면 안 되는 목록은 tuple
ALLOWED = frozenset({"a", "b"})    # 바뀌면 안 되는 집합은 frozenset
```

## 핵심 정리

- `=`는 복사가 아니라 **이름표 붙이기**
- 가변 객체를 여러 이름이 가리키면, 한쪽 수정이 다른 쪽에도 보인다
- 중첩 구조 복사는 `copy.deepcopy`
- 바뀌면 안 되는 데이터는 `tuple`, `frozenset`, `frozen=True` dataclass

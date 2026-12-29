# `functools` 심화

함수를 다루는 도구 모음이에요. `wraps`, `lru_cache`, `partial`은 앞에서 봤고, 여기서는 실무에서 자주 쓰는 나머지를 정리해요.

## 1. `cache` / `lru_cache`: 결과 기억하기

```python
from functools import cache, lru_cache

@cache                          # 개수 제한 없이 저장 (3.9+)
def fib(n):
    return n if n < 2 else fib(n - 1) + fib(n - 2)

@lru_cache(maxsize=128)         # 최근 128개만 저장 (메모리 제한)
def slow_square(n):
    return n * n

print(fib(100))
print(fib.cache_info())         # 적중/실패 횟수 확인
fib.cache_clear()               # 캐시 비우기
```

> 인자가 **해시 가능**(숫자, 문자열, 튜플)해야 하고, 결과가 **항상 같은 함수**(순수 함수)에만 쓰세요. 현재 시각이나 DB 값을 돌려주는 함수에 쓰면 옛날 값이 나와요.

## 2. `cached_property`: 한 번만 계산하는 속성

```python
from functools import cached_property

class Report:
    def __init__(self, numbers):
        self.numbers = numbers

    @cached_property
    def total(self):
        print("계산 중...")
        return sum(self.numbers)

r = Report([1, 2, 3])
print(r.total)    # 계산 중... 6
print(r.total)    # 6  (다시 계산 안 함)
del r.total       # 캐시 지우면 다음에 다시 계산
```

## 3. `partial`: 인자 일부를 미리 채운 함수

```python
from functools import partial

def power(base, exp):
    return base ** exp

square = partial(power, exp=2)
cube = partial(power, exp=3)
print(square(5), cube(2))     # 25 8

# 콜백에 인자를 넘길 때 유용
import json
pretty = partial(json.dumps, ensure_ascii=False, indent=2)
print(pretty({"이름": "철수"}))
```

## 4. `singledispatch`: 타입별로 다르게 동작하는 함수

`if isinstance(...) elif isinstance(...)` 사슬을 깔끔하게 바꿔 줘요.

```python
from functools import singledispatch
from datetime import date

@singledispatch
def to_text(value) -> str:              # 기본 동작
    return str(value)

@to_text.register
def _(value: int) -> str:
    return f"{value:,}"

@to_text.register
def _(value: date) -> str:
    return value.strftime("%Y년 %m월 %d일")

@to_text.register
def _(value: list) -> str:
    return ", ".join(to_text(v) for v in value)

print(to_text(1234567))               # 1,234,567
print(to_text(date(2026, 12, 29)))    # 2026년 12월 29일
print(to_text([1000, "abc"]))         # 1,000, abc
```

클래스 메서드용은 `singledispatchmethod`를 써요.

## 5. `reduce`: 누적해서 하나로 줄이기

```python
from functools import reduce
import operator

print(reduce(operator.mul, [1, 2, 3, 4]))          # 24  (1*2*3*4)
print(reduce(lambda acc, d: acc | d, [{"a": 1}, {"b": 2}], {}))   # 딕셔너리 합치기
```

> 합계는 `sum`, 최댓값은 `max`처럼 전용 함수가 있으면 그게 더 읽기 쉬워요.

## 6. `total_ordering`: 비교 연산자 자동 완성

```python
from functools import total_ordering

@total_ordering
class Version:
    def __init__(self, major, minor):
        self.major, self.minor = major, minor

    def __eq__(self, other):
        return (self.major, self.minor) == (other.major, other.minor)

    def __lt__(self, other):              # == 와 < 만 정의하면
        return (self.major, self.minor) < (other.major, other.minor)

print(Version(1, 2) >= Version(1, 0))     # >, >=, <= 가 자동으로 생김 → True
print(sorted([Version(2, 0), Version(1, 5)])[0].major)   # 1
```

> dataclass라면 `@dataclass(order=True)`가 더 간단해요.

## 7. `wraps` 복습: 데코레이터 만들 때 필수

```python
from functools import wraps

def log_calls(func):
    @wraps(func)                      # 원래 함수 이름·문서를 유지
    def wrapper(*args, **kwargs):
        print(f"→ {func.__name__}{args}")
        return func(*args, **kwargs)
    return wrapper

@log_calls
def add(a, b):
    """두 수를 더한다"""
    return a + b

add(1, 2)
print(add.__name__, add.__doc__)      # add 두 수를 더한다  (wraps 없으면 wrapper None)
```

## 8. 함께 쓰면 좋은 `operator` 모듈

```python
from operator import itemgetter, attrgetter

people = [{"name": "철수", "age": 25}, {"name": "영희", "age": 22}]
print(sorted(people, key=itemgetter("age")))       # lambda p: p["age"] 대신

from dataclasses import dataclass
@dataclass
class P:
    name: str
    age: int
print(max([P("a", 3), P("b", 7)], key=attrgetter("age")))   # lambda p: p.age 대신
```

## 핵심 정리

| 도구 | 한 줄 요약 |
|---|---|
| `cache`, `lru_cache` | 같은 입력이면 결과 재사용 |
| `cached_property` | 한 번만 계산하는 속성 |
| `partial` | 인자 미리 채우기 |
| `singledispatch` | 타입별 분기 함수 |
| `reduce` | 누적해서 하나로 |
| `total_ordering` | 비교 연산자 자동 생성 |
| `wraps` | 데코레이터에 필수 |

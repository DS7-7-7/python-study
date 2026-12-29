# 타입 힌트 심화

기본 타입 힌트(`int`, `list[str]`, `str | None`)와 `Protocol`, `TypedDict`는 앞에서 봤어요. 여기서는 **제네릭, 오버로드, 타입 좁히기** 등 라이브러리 코드를 읽고 쓸 때 필요한 것들이에요.

> 타입 힌트는 실행에 영향을 주지 않아요. **타입 검사기(mypy, pyright)와 편집기 자동완성**을 위한 정보예요. (`02_dev_tools/05_type_checkers.md` 참고)

## 1. 제네릭: "어떤 타입이든, 들어온 타입 그대로"

```python
# 3.12+ 새 문법 (권장)
def first[T](items: list[T]) -> T:
    return items[0]

n = first([1, 2, 3])        # 검사기가 n을 int로 앎
s = first(["a", "b"])       # s는 str

# 제네릭 클래스
class Box[T]:
    def __init__(self, value: T):
        self.value = value

    def get(self) -> T:
        return self.value

b = Box(10)                  # Box[int]
```

이전 버전 문법 (오래된 코드에서 자주 보임):

```python
from typing import TypeVar, Generic

T = TypeVar("T")

def first_old(items: list[T]) -> T:
    return items[0]

class OldBox(Generic[T]):
    def __init__(self, value: T):
        self.value = value
```

## 2. 제약 걸기: bound

```python
from typing import Protocol

class HasLen(Protocol):
    def __len__(self) -> int: ...

def longest[T: HasLen](a: T, b: T) -> T:     # T는 len()이 되는 타입이어야 함
    return a if len(a) >= len(b) else b

print(longest("abc", "de"))       # abc
print(longest([1], [1, 2, 3]))    # [1, 2, 3]

def total[N: (int, float)](xs: list[N]) -> N:  # int 또는 float만
    return sum(xs)
```

## 3. 타입 별칭

```python
type UserId = int
type Json = dict[str, "Json"] | list["Json"] | str | int | float | bool | None   # 재귀도 가능
type Pair[T] = tuple[T, T]                                                       # 제네릭 별칭

def get_user(uid: UserId) -> None: ...
```

## 4. 오버로드: 입력에 따라 반환 타입이 다를 때

```python
from typing import overload, Literal

@overload
def load(raw: Literal[True]) -> bytes: ...
@overload
def load(raw: Literal[False] = ...) -> str: ...

def load(raw: bool = False) -> str | bytes:     # 실제 구현은 하나
    data = b"hello"
    return data if raw else data.decode()

x = load()            # 검사기가 str로 앎
y = load(raw=True)    # bytes로 앎
```

## 5. 함수 타입: Callable, ParamSpec

```python
from collections.abc import Callable
from functools import wraps

Handler = Callable[[str, int], bool]        # (str, int)를 받아 bool 반환

def run(h: Handler) -> bool:
    return h("x", 1)

# 데코레이터가 원래 함수의 인자 타입을 그대로 유지하게 하기
def logged[**P, R](func: Callable[P, R]) -> Callable[P, R]:
    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        print("호출:", func.__name__)
        return func(*args, **kwargs)
    return wrapper

@logged
def add(a: int, b: int) -> int:
    return a + b

add(1, 2)          # 검사기가 add의 인자 타입을 여전히 앎
```

## 6. 타입 좁히기: TypeIs, TypeGuard

```python
from typing import TypeIs      # 3.13+ (이전엔 TypeGuard)

def is_str_list(val: list[object]) -> TypeIs[list[str]]:
    return all(isinstance(x, str) for x in val)

def process(items: list[object]) -> None:
    if is_str_list(items):
        print(", ".join(items))    # 여기서 items는 list[str]로 취급
```

`isinstance`, `is None` 검사 뒤에는 검사기가 **자동으로** 타입을 좁혀 줘요.

```python
def length(x: str | None) -> int:
    if x is None:
        return 0
    return len(x)          # 여기서 x는 str
```

## 7. 그 밖에 자주 보는 것

```python
from typing import Final, ClassVar, Any, Never, assert_never, Literal, NamedTuple
from enum import Enum

MAX_SIZE: Final = 100                 # 상수 (다시 대입하면 검사기가 경고)

class Config:
    instances: ClassVar[int] = 0      # 인스턴스 변수가 아니라 클래스 변수

def parse(x: Any) -> None: ...        # 아무 타입 (검사 포기, 최소한으로만)

class Point(NamedTuple):              # 타입 있는 튜플
    x: int
    y: int

# 모든 경우를 다 처리했는지 검사기가 확인하게 하기
class Color(Enum):
    RED = 1
    GREEN = 2

def describe(c: Color) -> str:
    match c:
        case Color.RED:
            return "빨강"
        case Color.GREEN:
            return "초록"
        case _:
            assert_never(c)          # 새 색이 추가되면 검사기가 여기서 오류를 알려 줌
```

## 8. 런타임에 타입 정보 쓰기

```python
from typing import get_type_hints

def f(a: int, b: str = "x") -> bool: ...
print(get_type_hints(f))     # {'a': int, 'b': str, 'return': bool}
```

pydantic, FastAPI, dataclass 같은 라이브러리가 이 정보를 읽어서 검증·변환을 자동으로 해요.

## 핵심 정리

| 하고 싶은 것 | 도구 |
|---|---|
| 들어온 타입 그대로 돌려주기 | 제네릭 `def f[T](x: T) -> T` |
| 특정 타입만 허용 | `[T: Bound]`, `[T: (int, float)]` |
| 입력에 따라 반환 타입이 다름 | `@overload` |
| 데코레이터가 인자 타입 유지 | `ParamSpec` (`[**P, R]`) |
| 검사 함수로 타입 좁히기 | `TypeIs` |
| 빠진 경우 검사 | `assert_never` |

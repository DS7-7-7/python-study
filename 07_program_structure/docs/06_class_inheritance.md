# 클래스 상속

## 1. 상속이란

부모 클래스의 속성과 메서드를 **물려받아서**, 필요한 부분만 **추가하거나 바꾸는** 것.
"A는 B의 한 종류다 (is-a)"가 자연스러울 때 써요. 예: 개는 동물이다, JSON 저장소는 저장소다.

```
        Animal  (부모 / 상위 / 기반 클래스)
        ┌──┴──┐
      Dog    Cat  (자식 / 하위 / 파생 클래스)
```

## 2. 기본 문법과 `super().__init__()`

```python
class Animal:
    def __init__(self, name: str):
        self.name = name

    def eat(self):
        return f"{self.name}가 밥을 먹는다"


class Dog(Animal):                       # 괄호 안에 부모 클래스
    def __init__(self, name: str, breed: str):
        super().__init__(name)           # ★ 부모의 __init__ 먼저 실행 (self.name 설정)
        self.breed = breed               # 자식만의 속성 추가

    def fetch(self):                     # 자식만의 메서드 추가
        return f"{self.name}가 공을 물어온다"


d = Dog("바둑이", "진돗개")
print(d.eat())      # 바둑이가 밥을 먹는다   ← 부모에게 물려받은 메서드
print(d.fetch())    # 바둑이가 공을 물어온다 ← 자식이 추가한 메서드
print(d.breed)      # 진돗개
```

- 자식에 `__init__`이 **없으면** 부모의 `__init__`이 그대로 쓰여요.
- 자식에 `__init__`이 **있으면** 부모 것은 자동 호출되지 않아요 → `super().__init__(...)`을 꼭 불러야 해요.

## 3. 오버라이드: 부모 메서드 바꾸기

```python
class Animal:
    def __init__(self, name):
        self.name = name

    def speak(self):
        return "..."

    def introduce(self):
        return f"나는 {self.name}, {self.speak()}"


class Dog(Animal):
    def speak(self):                     # 같은 이름으로 다시 정의 → 덮어쓰기
        return "멍멍"


class Cat(Animal):
    def speak(self):
        return "야옹"

    def introduce(self):
        base = super().introduce()       # ★ 부모 버전을 호출하고
        return base + " (도도하게)"       #    거기에 덧붙이기


print(Dog("바둑이").introduce())   # 나는 바둑이, 멍멍
print(Cat("나비").introduce())     # 나는 나비, 야옹 (도도하게)
```

`introduce()`는 부모에만 있는데도, 안에서 부르는 `self.speak()`는 **실제 객체(자식)의 버전**이 실행돼요. 이게 상속의 핵심 동작이에요.

## 4. 다형성: 같은 코드로 여러 종류 다루기

```python
class Animal:
    def speak(self): return "..."

class Dog(Animal):
    def speak(self): return "멍멍"

class Cat(Animal):
    def speak(self): return "야옹"

class Duck(Animal):
    def speak(self): return "꽥꽥"


animals: list[Animal] = [Dog(), Cat(), Duck()]
for a in animals:
    print(a.speak())        # 종류를 신경 쓰지 않고 똑같이 호출 → 각자 알아서 동작
```

`if type == "dog": ... elif type == "cat": ...` 같은 분기 없이, **새 동물을 추가해도 반복문 코드는 그대로**예요.

## 5. 추상 클래스(ABC): "이 메서드는 꼭 만들어라" 규칙 정하기

부모는 **규칙(틀)**만 정하고, 실제 구현은 자식에게 강제할 때 써요.

```python
from abc import ABC, abstractmethod


class Shape(ABC):
    @abstractmethod
    def area(self) -> float: ...         # 자식이 반드시 구현해야 함

    def describe(self) -> str:           # 공통 기능은 부모에서 구현
        return f"{type(self).__name__}의 넓이: {self.area():.1f}"


class Rect(Shape):
    def __init__(self, w, h):
        self.w, self.h = w, h

    def area(self):
        return self.w * self.h


class Circle(Shape):
    def __init__(self, r):
        self.r = r

    def area(self):
        return 3.14159 * self.r ** 2


for s in [Rect(3, 4), Circle(2)]:
    print(s.describe())
# Rect의 넓이: 12.0
# Circle의 넓이: 12.6

# Shape()            → TypeError: 추상 클래스는 객체로 못 만듦
# class Bad(Shape): pass; Bad()  → TypeError: area를 구현 안 함
```

## 6. 가계부 예제에 적용하기

`04_composition_patterns.md`의 "저장 방식 갈아끼우기"를 상속으로 **규칙화**한 버전이에요. (`code/expense_example/storage.py`)

```python
import json
from abc import ABC, abstractmethod
from pathlib import Path
from models import Expense


class BaseStorage(ABC):
    @abstractmethod
    def load(self) -> list[Expense]: ...

    @abstractmethod
    def save(self, expenses: list[Expense]) -> None: ...

    def count(self) -> int:              # 모든 저장소가 물려받는 공통 기능
        return len(self.load())


class JsonStorage(BaseStorage):          # 파일 저장
    def __init__(self, path: str):
        self.path = Path(path)

    def load(self):
        if not self.path.exists():
            return []
        data = json.loads(self.path.read_text(encoding="utf-8"))
        return [Expense(**d) for d in data]

    def save(self, expenses):
        data = [e.__dict__ for e in expenses]
        self.path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


class MemoryStorage(BaseStorage):        # 테스트용 메모리 저장
    def __init__(self):
        self._data = []

    def load(self):
        return list(self._data)

    def save(self, expenses):
        self._data = list(expenses)
```

```python
# service.py: 부모 타입(BaseStorage)만 알면 됨
class ExpenseManager:
    def __init__(self, storage: BaseStorage):
        self.storage = storage

# main.py: 옵션에 따라 자식 클래스 선택
storage = MemoryStorage() if args.memory else JsonStorage("expenses.json")
manager = ExpenseManager(storage)
```

```
$ python main.py            # expenses.json 파일에 저장
$ python main.py --memory   # 파일 없이 메모리에만
```

→ **상속(규칙 통일) + 포함(관리자가 저장소를 가짐) + 주입(main에서 선택)** 이 한 번에 쓰인 구조예요.

## 7. 타입 확인: `isinstance`, `issubclass`

```python
class Animal: ...
class Dog(Animal): ...

d = Dog()
isinstance(d, Dog)        # True
isinstance(d, Animal)     # True  ← 자식 객체는 부모 타입이기도 함
issubclass(Dog, Animal)   # True
type(d) is Animal         # False ← type()은 정확한 클래스만 비교
```

## 8. 다중 상속, MRO, 믹스인

**다중 상속**: 부모를 여러 개 둘 수 있어요.

```python
class A:
    def hello(self): return "A"

class B(A):
    def hello(self): return "B → " + super().hello()

class C(A):
    def hello(self): return "C → " + super().hello()

class D(B, C):
    def hello(self): return "D → " + super().hello()


print(D().hello())    # D → B → C → A
print([k.__name__ for k in D.__mro__])   # ['D', 'B', 'C', 'A', 'object']
```

- **MRO (메서드 탐색 순서)**: 메서드를 찾을 때 어느 클래스부터 볼지 정한 순서. `클래스.__mro__`로 확인.
- `super()`는 "부모"가 아니라 **MRO상 다음 클래스**를 부른다는 점이 핵심이에요.

**믹스인(Mixin)**: 작은 기능 하나만 끼워 넣는 용도의 부모 클래스. 실무에서 다중 상속은 주로 이 형태로 써요.

```python
import json


class JsonMixin:
    def to_json(self) -> str:
        return json.dumps(self.__dict__, ensure_ascii=False)


class ReprMixin:
    def __repr__(self):
        attrs = ", ".join(f"{k}={v!r}" for k, v in self.__dict__.items())
        return f"{type(self).__name__}({attrs})"


class User(JsonMixin, ReprMixin):
    def __init__(self, name, age):
        self.name, self.age = name, age


u = User("철수", 25)
print(u)              # User(name='철수', age=25)
print(u.to_json())    # {"name": "철수", "age": 25}
```

## 9. 자주 하는 실수

```python
# ❌ super().__init__() 빼먹기 → 부모 속성이 없어서 AttributeError
class Dog(Animal):
    def __init__(self, name, breed):
        self.breed = breed          # self.name이 설정되지 않음!

# ❌ 이름만 비슷하게 만들어서 오버라이드가 안 됨 (오타)
class Dog(Animal):
    def speek(self): ...            # speak가 아니라 새 메서드가 생김
```

> 오타 실수는 `from typing import override` 후 메서드 위에 `@override`를 붙이면 타입 검사기(mypy, pyright)가 잡아 줘요. (3.12+)

```python
# ❌ 재사용하려고 억지로 상속 (is-a가 아님)
class Car(Engine): ...      # 자동차는 엔진"이다"? → 아님

# ✅ 포함으로
class Car:
    def __init__(self, engine: Engine):
        self.engine = engine        # 자동차는 엔진을 "가진다"
```

## 10. 상속 vs 포함, 언제 뭘 쓰나

| 질문 | 답이 예라면 |
|---|---|
| "A는 B의 한 종류다"가 자연스러운가? | 상속 |
| "A는 B를 가지고 있다/사용한다"인가? | 포함 |
| 여러 클래스가 같은 메서드 규칙을 따라야 하나? | 추상 클래스 상속 (또는 `Protocol`) |
| 코드 몇 줄 재사용이 목적인가? | 상속 말고 함수나 포함 |
| 상속이 3단계 이상 깊어지나? | 구조를 다시 생각해 보기 |

**요약**: 상속은 **"규칙을 통일하고 종류를 나눌 때"**, 포함은 **"부품을 조립할 때"**. 실무에서는 얕은 상속(1~2단계) + 포함 + 주입 조합이 가장 흔해요.

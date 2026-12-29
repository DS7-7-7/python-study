# SOLID 원칙

앞의 "모듈 분리" 문서에서 한 것들의 **이론적 근거**예요. 객체지향 설계의 다섯 가지 원칙 앞 글자를 딴 이름이에요.

| 글자 | 원칙 | 한 줄 요약 |
|---|---|---|
| **S** | 단일 책임 (Single Responsibility) | 바뀌는 이유는 하나만 |
| **O** | 개방-폐쇄 (Open/Closed) | 기능 추가는 새 코드로, 기존 코드는 수정 없이 |
| **L** | 리스코프 치환 (Liskov Substitution) | 자식은 부모 자리에 그대로 들어갈 수 있어야 |
| **I** | 인터페이스 분리 (Interface Segregation) | 안 쓰는 메서드를 강요하지 않기 |
| **D** | 의존성 역전 (Dependency Inversion) | 구체적인 것 말고 추상에 의존 |

## S: 단일 책임 원칙

**클래스·모듈은 바뀌는 이유가 하나여야 한다.**

```python
# ❌ 계산, 저장, 출력이 한 클래스에 → 출력 형식만 바꿔도, 저장 방식만 바꿔도 이 클래스를 고쳐야 함
class ExpenseBook:
    def add(self, item, amount): ...
    def total(self): ...
    def save_to_json(self, path): ...
    def print_report(self): ...

# ✅ 바뀌는 이유별로 분리
class ExpenseService:       # 계산 규칙이 바뀌면
    def add(self, item, amount): ...
    def total(self): ...

class JsonRepository:       # 저장 방식이 바뀌면
    def save(self, expenses): ...

def print_report(service):  # 출력 형식이 바뀌면
    ...
```

## O: 개방-폐쇄 원칙

**확장에는 열려 있고, 수정에는 닫혀 있다.** 새 기능을 추가할 때 기존 코드를 고치지 않고 새 코드를 더하는 구조.

```python
# ❌ 새 형식 추가할 때마다 이 함수를 수정해야 함
def export(rows, fmt):
    if fmt == "csv": ...
    elif fmt == "json": ...
    elif fmt == "xlsx": ...      # 계속 늘어남

# ✅ 등록 방식: 새 형식 = 새 함수 추가, export는 그대로
EXPORTERS = {}

def register(fmt):
    def deco(func):
        EXPORTERS[fmt] = func
        return func
    return deco

@register("csv")
def to_csv(rows): ...

def export(rows, fmt):
    return EXPORTERS[fmt](rows)
```

## L: 리스코프 치환 원칙

**자식 클래스는 부모 클래스가 쓰이는 곳 어디에나 문제없이 들어갈 수 있어야 한다.**

```python
class Storage:
    def save(self, data: list) -> None: ...

# ❌ 부모의 약속을 깨는 자식
class ReadOnlyStorage(Storage):
    def save(self, data):
        raise NotImplementedError("읽기 전용")   # Storage를 기대한 코드가 갑자기 터짐

# ✅ 애초에 "읽기"와 "쓰기"를 나눠서 설계 (→ I 원칙)
```

상속은 "**is-a**"가 행동까지 성립할 때만. 정사각형은 수학적으로 직사각형이지만, `set_width()`가 있는 직사각형 클래스를 상속하면 문제가 생기는 게 유명한 예예요.

## I: 인터페이스 분리 원칙

**쓰지 않는 메서드를 구현하라고 강요하지 않는다.** 큰 인터페이스 하나보다 작은 것 여러 개.

```python
from typing import Protocol

# ❌ 너무 큰 인터페이스: 읽기만 하는 곳도 save, delete를 구현해야 함
class Repository(Protocol):
    def get(self, id: int): ...
    def list_all(self): ...
    def save(self, item): ...
    def delete(self, id: int): ...

# ✅ 필요한 만큼씩
class Reader(Protocol):
    def get(self, id: int): ...
    def list_all(self): ...

class Writer(Protocol):
    def save(self, item): ...
    def delete(self, id: int): ...

def build_report(source: Reader): ...      # 읽기만 필요한 곳은 Reader만 요구
```

## D: 의존성 역전 원칙

**고수준 코드(비즈니스 로직)가 저수준 코드(파일, DB)에 직접 의존하지 말고, 둘 다 추상에 의존한다.**

```python
# ❌ 서비스가 구체적인 JSON 저장소를 직접 만듦
class ExpenseService:
    def __init__(self):
        self.repo = JsonRepository("data.json")

# ✅ 추상(규칙)에 의존하고, 구체적인 건 밖에서 주입
from abc import ABC, abstractmethod

class ExpenseRepository(ABC):
    @abstractmethod
    def add(self, expense): ...

class ExpenseService:
    def __init__(self, repo: ExpenseRepository):
        self.repo = repo
```

```
❌  ExpenseService ──▶ JsonRepository

✅  ExpenseService ──▶ ExpenseRepository (추상) ◀── JsonRepository
                                              ◀── MemoryRepository
```

화살표 방향이 "뒤집혀서(역전)" 저수준 쪽이 추상을 바라보게 돼요. 테스트할 때 가짜 저장소를 넣을 수 있는 이유예요.

## 파이썬에서 SOLID를 적용할 때

- 파이썬은 **덕 타이핑**이라 추상 클래스 없이도 같은 메서드만 있으면 동작해요. `Protocol`로 "이런 메서드가 있으면 된다"를 표현하는 게 가볍고 파이썬다워요.
- 클래스가 꼭 필요하지 않으면 **함수**로. 함수 하나가 책임 하나면 그게 S 원칙이에요.
- **원칙은 도구지 목표가 아니에요.** 작은 스크립트에 SOLID를 다 적용하면 오히려 복잡해져요. 코드가 바뀌기 어렵다고 느낄 때 꺼내 쓰세요.

## 함께 알아두면 좋은 원칙

| 원칙 | 의미 |
|---|---|
| **DRY** (Don't Repeat Yourself) | 같은 지식을 두 곳에 두지 않기. 단, 우연히 비슷한 코드를 억지로 합치진 않기 |
| **KISS** (Keep It Simple) | 가능한 한 단순하게 |
| **YAGNI** (You Aren't Gonna Need It) | 지금 필요 없는 기능은 미리 만들지 않기 |
| **상속보다 조합** | 07_program_structure/04_composition_patterns.md 참고 |

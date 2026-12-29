# 디자인 패턴 (파이썬식)

디자인 패턴은 "자주 나오는 설계 문제의 이름 붙은 해법"이에요. 원래 Java·C++ 기준으로 정리된 게 많아서, **파이썬에서는 함수·모듈·딕셔너리로 훨씬 간단하게** 되는 경우가 많아요. 패턴 이름은 다른 개발자와 대화할 때 쓰는 공용어로 알아두면 돼요.

## 1. 전략 (Strategy): 알고리즘 갈아끼우기

**상황**: 할인 방식이 여러 개고, 상황에 따라 바꿔 써야 할 때

```python
from collections.abc import Callable

# 파이썬식: 클래스 대신 함수를 넘기면 끝
def no_discount(price: int) -> int:
    return price

def ten_percent(price: int) -> int:
    return int(price * 0.9)

def member_discount(price: int) -> int:
    return max(price - 3000, 0)

def checkout(price: int, discount: Callable[[int], int]) -> int:
    return discount(price)

print(checkout(20000, ten_percent))       # 18000
print(checkout(20000, member_discount))   # 17000
```

상태가 필요하면 클래스(+ `Protocol`)로, 아니면 함수로.

## 2. 팩토리 (Factory): 어떤 객체를 만들지 한곳에서 결정

**상황**: 설정값에 따라 다른 클래스를 만들어야 할 때

```python
class JsonStorage:
    def __init__(self, path): self.path = path

class MemoryStorage:
    def __init__(self, path=None): pass

STORAGES = {                     # 파이썬식: 딕셔너리 등록부
    "json": JsonStorage,
    "memory": MemoryStorage,
}

def create_storage(kind: str, path: str = "data.json"):
    try:
        cls = STORAGES[kind]
    except KeyError:
        raise ValueError(f"알 수 없는 저장소: {kind}") from None
    return cls(path)

s = create_storage("memory")
```

앞의 모듈 분리 문서의 `bootstrap.build_service()`가 바로 팩토리예요.

**등록 데코레이터** 형태도 자주 봐요:

```python
EXPORTERS = {}

def exporter(name):
    def register(func):
        EXPORTERS[name] = func
        return func
    return register

@exporter("csv")
def to_csv(rows): return "csv..."

@exporter("json")
def to_json(rows): return "json..."

print(EXPORTERS["csv"]([]))      # 새 형식 추가 = 함수 하나 추가, 다른 코드 수정 없음
```

## 3. 옵저버 (Observer): 일이 생기면 구독자에게 알리기

**상황**: 지출이 추가되면 → 알림 보내기, 통계 갱신, 로그 남기기 (서로 모르게)

```python
from collections import defaultdict
from collections.abc import Callable

class EventBus:
    def __init__(self):
        self._handlers: dict[str, list[Callable]] = defaultdict(list)

    def subscribe(self, event: str, handler: Callable) -> None:
        self._handlers[event].append(handler)

    def publish(self, event: str, **data) -> None:
        for handler in self._handlers[event]:
            handler(**data)

bus = EventBus()
bus.subscribe("expense_added", lambda item, amount: print(f"[알림] {item} {amount}원"))
bus.subscribe("expense_added", lambda item, amount: amount > 50000 and print("[경고] 큰 지출"))

bus.publish("expense_added", item="노트북", amount=1_200_000)
```

지출을 추가하는 코드는 알림·경고 코드를 전혀 몰라요 → 기능 추가가 쉬움.

## 4. 어댑터 (Adapter): 인터페이스 맞춰 주기

**상황**: 외부 라이브러리의 사용법이 우리 코드가 기대하는 모양과 다를 때

```python
class ExternalSmsApi:                     # 바꿀 수 없는 외부 코드
    def send_text_message(self, phone_number, body, sender_id): ...

class Notifier:                           # 우리 코드가 원하는 모양
    def notify(self, to: str, message: str) -> None: ...

class SmsNotifier(Notifier):              # 어댑터: 둘을 연결
    def __init__(self, api: ExternalSmsApi, sender: str):
        self.api, self.sender = api, sender

    def notify(self, to, message):
        self.api.send_text_message(phone_number=to, body=message, sender_id=self.sender)
```

나중에 SMS 업체를 바꿔도 `SmsNotifier`만 새로 만들면 돼요. 앞의 `repositories/`가 저장소에 대한 어댑터예요.

## 5. 데코레이터 패턴 (= 파이썬 데코레이터)

기능을 **감싸서** 덧붙이기. 파이썬은 문법(`@`)으로 지원해요. 로깅, 시간 측정, 캐싱, 권한 검사 등.

```python
import functools, time

def timed(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        t = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            print(f"{func.__name__}: {time.perf_counter() - t:.3f}s")
    return wrapper
```

## 6. 싱글톤 (Singleton): 객체 하나만

**파이썬식**: 모듈 자체가 한 번만 로드되니까, **모듈 수준 변수**면 충분해요.

```python
# settings.py
settings = load_settings()      # 다른 곳에서 from settings import settings
```

> 하지만 전역 객체는 테스트를 어렵게 만들어요. 가능하면 **만들어서 넘겨주는(주입)** 쪽을 선호하세요.

## 7. 템플릿 메서드: 순서는 부모가, 세부는 자식이

```python
from abc import ABC, abstractmethod

class Report(ABC):
    def generate(self) -> str:                 # 전체 순서는 고정
        return "\n".join([self.header(), self.body(), "-- 끝 --"])

    def header(self) -> str:
        return "== 보고서 =="

    @abstractmethod
    def body(self) -> str: ...                 # 자식이 채움

class SalesReport(Report):
    def body(self):
        return "매출: 100만원"

print(SalesReport().generate())
```

## 8. 언제 쓰나

| 패턴 | 이런 냄새가 나면 |
|---|---|
| 전략 | `if type == ...: elif ...:` 분기가 계속 늘어남 |
| 팩토리 | 객체 생성 `if`문이 여러 곳에 흩어져 있음 |
| 옵저버 | 한 기능에 "그리고 이것도, 저것도" 호출이 계속 붙음 |
| 어댑터 | 외부 라이브러리 호출이 코드 곳곳에 퍼져 있음 |
| 데코레이터 | 여러 함수 앞뒤에 같은 코드가 반복됨 |

> **패턴을 쓰려고 코드를 짜지 마세요.** 문제가 생겼을 때 "아, 이건 그 패턴으로 풀면 되겠다"가 올바른 순서예요. 참고: [refactoring.guru/ko/design-patterns](https://refactoring.guru/ko/design-patterns) (한국어, 파이썬 예제 있음)

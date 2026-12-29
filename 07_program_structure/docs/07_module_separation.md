# 모듈은 어떻게 나누는 게 좋은가

앞의 가계부 예제(`code/expense_example/`)는 파일 5개짜리 입문용 구조예요. 프로그램이 커지면 **데이터층, 저장층, 로직층, 설정, 실행부**를 더 분명하게 나누는 게 좋아요. 이 문서는 그 기준과 방법을 정리한 거예요.

---

## 1. 왜 나누나

| 안 나누면 | 나누면 |
|---|---|
| 파일 저장 방식을 바꾸려면 여기저기 다 고쳐야 함 | 저장 모듈 하나만 바꾸면 됨 |
| `print`, 파일, 계산이 한 함수에 섞여서 테스트가 어려움 | 계산 로직만 따로 테스트 가능 |
| 설정 값(경로 등)이 코드 곳곳에 하드코딩 | 설정 한곳에서 관리 |
| 파일 하나가 수천 줄 | 파일마다 역할이 하나 |

**원칙 하나만 기억하면 돼요: "바뀌는 이유가 다른 코드는 다른 모듈에 둔다."**
저장 방식이 바뀌는 이유와 합계 계산 규칙이 바뀌는 이유는 다르니까, 다른 파일에 있어야 해요.

---

## 2. 계층 구조 한눈에 보기

```
┌───────────────────────────────────────────┐
│  실행부 / 표현층   cli.py, __main__.py       │  사용자 입력·출력 (argparse, print)
├───────────────────────────────────────────┤
│  조립             bootstrap.py              │  설정 보고 부품 생성·연결
├───────────────────────────────────────────┤
│  서비스층         services.py               │  앱이 "하는 일" (비즈니스 로직)
├───────────────────────────────────────────┤
│  저장층           repositories/             │  파일·DB 읽고 쓰기
├───────────────────────────────────────────┤
│  데이터층         models.py                 │  다루는 "것"의 모양과 규칙
└───────────────────────────────────────────┘
  옆에서 모두가 쓰는 것: config.py(설정), exceptions.py(예외), formatting.py(도우미)
```

**의존 방향은 위 → 아래로만.** 아래층은 위층을 절대 import하지 않아요.

| 모듈 | import해도 되는 것 | import하면 안 되는 것 |
|---|---|---|
| `models` | `exceptions`, 표준 라이브러리 | 나머지 전부 |
| `repositories` | `models`, `exceptions` | `services`, `cli`, `config` |
| `services` | `models`, `repositories`(추상 타입만), `exceptions` | `cli`, `config`, 구체 저장소 |
| `bootstrap` | 전부 (조립 담당이라) | |
| `cli` | `bootstrap`, `services`, `config`, `formatting` | |

---

## 3. 계층별 역할

### ① 데이터층: `models.py`

**하는 일**: 데이터의 모양 정의, 데이터 자체의 규칙 검사, dict와 서로 변환
**안 하는 일**: 파일 읽기, 출력, 설정 읽기

```python
from dataclasses import dataclass, field
from datetime import date
from expense_app.exceptions import ValidationError

@dataclass(frozen=True)
class Expense:
    item: str
    amount: int
    category: str
    spent_on: date = field(default_factory=date.today)

    def __post_init__(self):                 # 데이터 규칙은 데이터가 직접 지킨다
        if self.amount <= 0:
            raise ValidationError(f"금액은 0보다 커야 합니다: {self.amount}")

    def to_dict(self) -> dict:               # 저장층이 쓰기 좋은 형태로
        return {"item": self.item, "amount": self.amount,
                "category": self.category, "spent_on": self.spent_on.isoformat()}

    @classmethod
    def from_dict(cls, d: dict) -> "Expense":
        return cls(d["item"], int(d["amount"]), d["category"],
                   date.fromisoformat(d["spent_on"]))
```

> **포인트**: 아무것도 모르는 바닥 모듈이라 어디서 import해도 안전해요. 테스트도 제일 쉬워요.

### ② 저장층: `repositories/` (파일 저장, DB)

**하는 일**: 데이터를 어디에 어떻게 저장하고 꺼내는지
**안 하는 일**: 합계 계산 같은 로직, 출력, "경로를 어디로 할지" 결정 (경로는 밖에서 받음)

저장 방식이 여러 개 생길 수 있으니 **폴더(패키지)**로 만들고, 추상 클래스로 규칙을 통일해요.

```
repositories/
├── __init__.py       ← 공개할 이름 모아서 내보내기
├── base.py           ← 규칙(추상 클래스)
├── json_repo.py      ← JSON 파일 구현
└── memory_repo.py    ← 메모리 구현 (테스트용)
```

```python
# base.py
from abc import ABC, abstractmethod
from expense_app.models import Expense

class ExpenseRepository(ABC):
    @abstractmethod
    def add(self, expense: Expense) -> None: ...

    @abstractmethod
    def list_all(self) -> list[Expense]: ...
```

```python
# json_repo.py
import json
from pathlib import Path
from expense_app.exceptions import StorageError
from expense_app.models import Expense
from expense_app.repositories.base import ExpenseRepository

class JsonExpenseRepository(ExpenseRepository):
    def __init__(self, path: Path):          # 경로는 밖(설정)에서 받는다
        self.path = path

    def _read(self) -> list[dict]:
        if not self.path.exists():
            return []
        try:
            return json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as e:
            raise StorageError(f"파일을 읽지 못했습니다: {self.path}") from e

    def add(self, expense: Expense) -> None:
        rows = self._read()
        rows.append(expense.to_dict())
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")

    def list_all(self) -> list[Expense]:
        return [Expense.from_dict(r) for r in self._read()]
```

```python
# __init__.py
from expense_app.repositories.base import ExpenseRepository
from expense_app.repositories.json_repo import JsonExpenseRepository
from expense_app.repositories.memory_repo import MemoryExpenseRepository

__all__ = ["ExpenseRepository", "JsonExpenseRepository", "MemoryExpenseRepository"]
```

> **포인트**: `json`, `open`, 파일 경로 같은 단어는 **저장층 밖으로 새어 나가면 안 돼요.** 파일 오류도 여기서 `StorageError`로 바꿔서 던져요.

### ③ 서비스층: `services.py` (비즈니스 로직)

**하는 일**: 앱의 기능 (추가, 합계, 카테고리별 집계…)
**안 하는 일**: `print`/`input`, argparse, 파일 경로, 설정 파일 읽기

```python
from collections import defaultdict
from expense_app.models import Expense
from expense_app.repositories import ExpenseRepository   # 추상 타입만 앎

class ExpenseService:
    def __init__(self, repository: ExpenseRepository):
        self.repository = repository

    def add_expense(self, item: str, amount: int, category: str) -> Expense:
        expense = Expense(item, amount, category)     # 검증은 모델이 함
        self.repository.add(expense)
        return expense

    def total(self) -> int:
        return sum(e.amount for e in self.repository.list_all())

    def total_by_category(self) -> dict[str, int]:
        result = defaultdict(int)
        for e in self.repository.list_all():
            result[e.category] += e.amount
        return dict(result)
```

> **포인트**: 결과를 **출력하지 않고 돌려주기(return)**만 해요. 그래야 CLI든 웹이든 GUI든 같은 서비스를 재사용할 수 있어요.

### ④ 설정: `config.py` + `config.toml`

**하는 일**: 설정 값을 모아서 **하나의 객체**로 만들기
**안 하는 일**: 그 설정으로 무언가를 실행하기

**규칙: `os.getenv()`나 설정 파일 읽기는 `config.py`에서만.** 다른 모듈은 완성된 `Settings` 객체를 받아서 써요.

**설정 우선순위** (아래로 갈수록 강함):
```
1. 코드 기본값        Settings 클래스의 기본값
2. 설정 파일          config.toml
3. 환경 변수          EXPENSE_STORAGE=memory
4. 명령줄 옵션        --storage memory
```

```toml
# config.toml
[app]
storage = "json"                 # json | memory
data_path = "data/expenses.json"
currency_unit = "원"
log_level = "WARNING"
```

```python
# config.py
import os
import tomllib                       # 3.11+ 표준 라이브러리 (TOML 읽기)
from dataclasses import dataclass, fields, replace
from pathlib import Path
from expense_app.exceptions import ConfigError

BASE_DIR = Path(__file__).resolve().parent.parent    # 프로젝트 루트

@dataclass(frozen=True)              # 실행 중에 설정이 바뀌지 않게
class Settings:
    storage: str = "json"
    data_path: Path = BASE_DIR / "data" / "expenses.json"
    currency_unit: str = "원"
    log_level: str = "WARNING"

    def __post_init__(self):         # 잘못된 값은 시작할 때 바로 잡기
        if self.storage not in ("json", "memory"):
            raise ConfigError(f"알 수 없는 storage: {self.storage!r}")

def _clean(values: dict) -> dict:
    known = {f.name for f in fields(Settings)}
    out = {k: v for k, v in values.items() if k in known and v not in (None, "")}
    if "data_path" in out:
        p = Path(out["data_path"])
        out["data_path"] = p if p.is_absolute() else BASE_DIR / p
    return out

def load_settings(config_file: Path = BASE_DIR / "config.toml", **cli_overrides) -> Settings:
    merged = {}
    if config_file.exists():
        with config_file.open("rb") as f:
            merged.update(_clean(tomllib.load(f).get("app", {})))
    env = {f.name: os.environ.get("EXPENSE_" + f.name.upper()) for f in fields(Settings)}
    merged.update(_clean(env))
    merged.update(_clean(cli_overrides))
    return replace(Settings(), **merged)
```

> **설정 관련 주의**
> - 비밀번호, API 키는 **코드나 config.toml에 쓰지 말고 환경 변수**로. (`.env` 파일을 쓴다면 `.gitignore`에 꼭 추가)
> - 대신 `config.example.toml`이나 `.env.example`처럼 **값이 빠진 예시 파일**을 커밋해 두면 다른 사람이 설정하기 쉬워요.
> - 상대 경로는 "실행한 위치" 기준이라 헷갈려요. `BASE_DIR` 기준으로 바꿔 두면 어디서 실행해도 같은 파일을 가리켜요.
> - 규모가 커지면 `pydantic-settings` 같은 라이브러리가 타입 변환·검증을 대신해 줘요.

### ⑤ 조립: `bootstrap.py`

**하는 일**: 설정을 보고 어떤 부품을 만들지 결정하고 연결하기
→ "어떤 저장소를 쓸지" 같은 **선택은 이 한곳에서만** 해요.

```python
from expense_app.config import Settings
from expense_app.repositories import JsonExpenseRepository, MemoryExpenseRepository
from expense_app.services import ExpenseService

def build_service(settings: Settings) -> ExpenseService:
    if settings.storage == "memory":
        repo = MemoryExpenseRepository()
    else:
        repo = JsonExpenseRepository(settings.data_path)
    return ExpenseService(repo)
```

> 작은 프로그램에서는 이 함수를 `cli.py` 안에 둬도 괜찮아요. 핵심은 **조립 코드가 한곳에 모여 있는 것**이에요.

### ⑥ 실행부: `cli.py` + `__main__.py`

**하는 일**: 사용자 입력 받기(argparse), 서비스 호출, 결과 출력, 예외를 친절한 메시지로 바꾸기
**안 하는 일**: 계산, 파일 저장

```python
# cli.py
import argparse
import logging
import sys
from expense_app.bootstrap import build_service
from expense_app.config import load_settings
from expense_app.exceptions import ExpenseAppError
from expense_app.formatting import format_money

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="expense_app", description="간단한 가계부")
    p.add_argument("--storage", choices=["json", "memory"], help="저장 방식 덮어쓰기")
    sub = p.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="지출 추가")
    add.add_argument("item")
    add.add_argument("amount", type=int)
    add.add_argument("category")

    sub.add_parser("report", help="합계 보기")
    return p

def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        settings = load_settings(storage=args.storage)
        logging.basicConfig(level=settings.log_level)
        service = build_service(settings)

        if args.command == "add":
            e = service.add_expense(args.item, args.amount, args.category)
            print(f"추가됨: {e.item} {format_money(e.amount, settings.currency_unit)}")
        elif args.command == "report":
            print(f"총 지출: {format_money(service.total(), settings.currency_unit)}")
            for cat, amt in service.total_by_category().items():
                print(f"  - {cat}: {format_money(amt, settings.currency_unit)}")
        return 0
    except ExpenseAppError as e:          # 예상한 오류 → 메시지만 보여 주고 종료 코드 1
        print(f"오류: {e}", file=sys.stderr)
        return 1
```

```python
# __main__.py  →  `python -m expense_app` 으로 실행할 수 있게 해 줌
from expense_app.cli import main

raise SystemExit(main())
```

```bash
python -m expense_app add 점심 9000 식비
python -m expense_app report
python -m expense_app --storage memory report
EXPENSE_STORAGE=memory python -m expense_app report     # 환경 변수로 (Mac/Linux)
```

> **포인트**: `main(argv=None)`처럼 인자 목록을 받게 만들면, 테스트에서 `main(["report"])`로 바로 호출할 수 있어요.

### ⑦ 옆에서 모두가 쓰는 것

| 모듈 | 역할 |
|---|---|
| `exceptions.py` | 앱 전용 예외를 한곳에. 부모 `ExpenseAppError` 아래에 `ConfigError`, `ValidationError`, `StorageError` |
| `formatting.py` | 상태 없는 도우미 함수 (`format_money`) |
| 로깅 | 각 모듈에서 `logger = logging.getLogger(__name__)`. **설정(`basicConfig`)은 실행부에서 한 번만** |

```python
# exceptions.py
class ExpenseAppError(Exception): ...      # cli에서 이것만 잡으면 앱 오류 전부 처리
class ConfigError(ExpenseAppError): ...
class ValidationError(ExpenseAppError): ...
class StorageError(ExpenseAppError): ...
```

> `utils.py`는 "어디 둘지 모르는 것"이 쌓이는 쓰레기통이 되기 쉬워요. `formatting.py`, `dates.py`처럼 **무엇을 하는지 드러나는 이름**이 좋아요.

---

## 4. 완성된 폴더 구조

```
expense-app/                    ← 프로젝트 루트
├── pyproject.toml              ← 프로젝트 정보, 의존성 (선택)
├── README.md
├── config.toml                 ← 설정 파일
├── .gitignore                  ← data/, .env, __pycache__/ 등
├── data/                       ← 실행하면 생기는 데이터 (커밋 안 함)
├── expense_app/                ← 패키지 (코드는 전부 여기)
│   ├── __init__.py
│   ├── __main__.py             ← python -m expense_app
│   ├── cli.py                  ← 실행부
│   ├── bootstrap.py            ← 조립
│   ├── config.py               ← 설정
│   ├── services.py             ← 비즈니스 로직
│   ├── models.py               ← 데이터
│   ├── exceptions.py
│   ├── formatting.py
│   └── repositories/           ← 저장
│       ├── __init__.py
│       ├── base.py
│       ├── json_repo.py
│       └── memory_repo.py
└── tests/                      ← 테스트는 코드 패키지 밖에
    ├── __init__.py
    ├── test_models.py
    └── test_services.py
```

---

## 5. 패키지와 import 규칙

**`__init__.py`**: 폴더를 패키지로 만들어요. 비워 둬도 되고, 공개할 이름을 다시 내보내는 데 써도 돼요.

**절대 import를 기본으로**:
```python
from expense_app.models import Expense        # ✅ 절대 import: 어디서 왔는지 명확
from .models import Expense                   # 상대 import: 패키지 안에서만 가능
from models import Expense                    # ❌ 실행 위치에 따라 깨짐
```

**실행은 `python -m 패키지`로**:
```bash
cd expense-app
python -m expense_app          # ✅ 패키지 기준으로 import가 잘 동작
python expense_app/cli.py      # ❌ "No module named expense_app" 오류 나기 쉬움
```

**순환 import 피하기**: A가 B를 import하고 B가 A를 import하면 오류가 나요. 대부분 **계층 방향을 어겼다는 신호**라서, 공통 부분을 아래층(models 등)으로 내리면 해결돼요.

---

## 6. 테스트가 쉬워지는 이유

계층을 나눴기 때문에 **파일도, 설정도, 입력도 없이** 로직만 테스트할 수 있어요.

```python
# tests/test_services.py
import unittest
from expense_app.exceptions import ValidationError
from expense_app.repositories import MemoryExpenseRepository
from expense_app.services import ExpenseService

class TestExpenseService(unittest.TestCase):
    def setUp(self):
        self.service = ExpenseService(MemoryExpenseRepository())   # 진짜 파일 대신 메모리

    def test_total(self):
        self.service.add_expense("점심", 9000, "식비")
        self.service.add_expense("버스", 1500, "교통")
        self.assertEqual(self.service.total(), 10500)

    def test_negative_amount(self):
        with self.assertRaises(ValidationError):
            self.service.add_expense("이상함", -100, "기타")
```

```bash
python -m unittest        # 또는 pytest
```

---

## 7. 규모별로 어디까지 나눌까

과하게 나누는 것도 문제예요. 규모에 맞게 고르세요.

| 규모 | 구조 |
|---|---|
| 스크립트 (100줄 이하) | 파일 하나. 함수로만 나누고 `if __name__ == "__main__":` |
| 작은 프로그램 | `main.py` + `models.py` + `storage.py` + `service.py` (기존 `code/expense_example/` 수준) |
| 중간 프로그램 | 이 문서의 구조: 패키지 + config + exceptions + repositories 폴더 + tests |
| 큰 프로그램 | 기능별로 묶기 (`users/`, `expenses/`, `reports/` 안에 각자 models·services·repositories) |

**나눌 때가 됐다는 신호**
- 파일 하나가 300~500줄을 넘어간다
- 한 파일에 `import json`, `import argparse`, 계산 로직이 같이 있다
- "저장 방식만 바꾸고 싶은데" 여러 파일을 고쳐야 한다
- 테스트하려는데 파일이나 입력이 꼭 필요하다
- 한 패키지 안 모듈이 10개 안팎으로 늘어난다 → 하위 패키지(폴더)로 묶을 때 (Real Python 기준)

**키우는 순서** (Real Python 권장): 모듈 몇 개 → 얇은 진입점(`__main__.py`, `cli.py`) → 모듈이 늘어나면 하위 패키지

---

## 8. 기존 예제와 비교

| 기존 `code/expense_example/` | 이 문서의 구조 | 바뀐 점 |
|---|---|---|
| `models.py` | `models.py` | 검증(`__post_init__`), `to_dict`/`from_dict` 추가 |
| `storage.py` | `repositories/` 폴더 | 구현별 파일 분리, 저장 오류를 `StorageError`로 |
| `service.py` | `services.py` | 거의 같음 (원래 잘 분리돼 있었음) |
| `utils.py` | `formatting.py` | 역할이 드러나는 이름 |
| `main.py` | `cli.py` + `bootstrap.py` + `__main__.py` | 입출력·조립·진입점 분리 |
| (하드코딩 `"expenses.json"`) | `config.py` + `config.toml` | 설정 한곳에서 관리, 환경 변수·옵션으로 덮어쓰기 |
| (없음) | `exceptions.py` | 오류 종류 구분, cli에서 친절한 메시지 |
| (없음) | `tests/` | 메모리 저장소로 로직 테스트 |

## 9. 참고 자료와 비교: 이 구조가 맞나?

널리 참고되는 자료들과 비교한 결과, **큰 틀은 표준적인 방식과 일치**해요. 아래는 일치하는 점과 보완할 점이에요.

### 일치하는 점

**계층 이름 대응** (Architecture Patterns with Python, 일명 Cosmic Python)

| 이 문서 | Cosmic Python | 역할 |
|---|---|---|
| `models.py` | `domain/` | 데이터와 규칙 |
| `services.py` | `service_layer/` | 기능 (유스케이스) |
| `repositories/` | `adapters/` | ORM·저장소 등 외부 입출력 |
| `cli.py`, `__main__.py` | `entrypoints/` | 앱을 실행시키는 입구 |
| `config.py` | `config.py` | 설정 |
| `tests/` | `tests/` (unit, integration, e2e) | 테스트 |

- **추상 저장소에 의존**: 서비스는 추상 저장소만 알고, 테스트에는 가짜(메모리) 저장소, 실제 실행에는 진짜 저장소를 넣는다 → 책의 핵심 패턴과 같음
- **얇은 `__main__.py` + `cli.py`의 `main()`**, **인자 파싱과 로직 분리**, **최상위 `tests/`**, **`utils.py` 같은 잡동사니 파일 피하기** → Real Python 가이드와 같음
- **설정은 코드와 분리, 환경 변수 우선, 비밀 값은 환경 변수로** → Twelve-Factor App의 Config 원칙과 같음

### 보완할 점

**① flat layout vs src layout**

이 문서의 구조는 패키지 폴더를 프로젝트 최상단에 두는 **flat layout**이에요. 패키지를 `src/` 아래에 두는 **src layout**도 있어요.

```
flat layout                      src layout
expense-app/                     expense-app/
├── pyproject.toml               ├── pyproject.toml
├── expense_app/                 ├── src/
│   └── ...                      │   └── expense_app/
└── tests/                       │       └── ...
                                 └── tests/
```

| | flat | src |
|---|---|---|
| 설치 없이 바로 실행 | 가능 | 불가 (`pip install -e .` 필요) |
| 배포 시 파일 누락 같은 패키징 실수 발견 | 잘 안 드러남 | 잘 드러남 |
| 권장 용도 | **애플리케이션** (가계부, 사내 도구, 웹앱) | **라이브러리** (PyPI 배포, 재사용 패키지) |

→ 앱이면 지금처럼 flat으로 시작하고, 배포할 라이브러리가 되면 `src/`로 옮기면 돼요. 옮기는 건 폴더 이동 + `pyproject.toml` 설정 한 줄 정도예요.

**② 계층이 항상 좋은 건 아니다**

Cosmic Python 저자가 꼽은 서비스 계층의 단점:
- 추상화 층이 하나 더 늘어난다
- 서비스에 로직을 너무 많이 넣으면 모델이 데이터만 든 껍데기가 되는 **빈약한 도메인(Anemic Domain)** 안티패턴이 된다

그래서 **처음부터 서비스 계층을 만들기보다, 실행부(cli·웹 뷰)에 조율 로직이 새어 들어오기 시작할 때 도입**하라고 권해요.

> **규칙은 서비스가 아니라 모델에.** "금액은 양수", "항목 이름은 비어 있으면 안 됨" 같은 데이터 자체의 규칙은 `Expense.__post_init__`처럼 모델이 직접 지키게 하고, 서비스는 "저장소에서 꺼내서 → 모델에게 시키고 → 저장"하는 **조율**만 하는 게 좋아요.

**③ 하위 패키지로 나누는 시점**

모듈부터 만들고 → 얇은 진입점을 붙이고 → 모듈이 10개 안팎으로 늘어나면 하위 패키지로 묶기. (`7. 규모별로 어디까지 나눌까` 참고)

### 참고 자료

- [Architecture Patterns with Python, 4장 Service Layer (Cosmic Python)](https://www.cosmicpython.com/book/chapter_04_service_layer.html): 무료 공개, 2장 Repository 패턴도 함께 보면 좋음
- [Python Project Structure: How to Choose the Right Layout (Real Python)](https://realpython.com/python-project-structure/)
- [src layout vs flat layout (Python Packaging User Guide, 공식)](https://packaging.python.org/discussions/src-layout-vs-flat-layout/)
- [The Twelve-Factor App: III. Config](https://12factor.net/config)

---

## 핵심 요약

1. **바뀌는 이유가 다르면 다른 모듈에.**
2. **의존은 위 → 아래로만.** 데이터층은 아무것도 모른다.
3. **설정은 `config.py`에서만 읽고**, 객체로 만들어 넘긴다.
4. **선택(어떤 저장소?)은 조립 한곳에서만.**
5. **서비스는 출력하지 않고 돌려준다.** 출력은 실행부 몫.
6. **규모에 맞게.** 작은 프로그램을 억지로 10개 파일로 나눌 필요는 없다.

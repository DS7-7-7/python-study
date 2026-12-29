# 부품 하나씩 만들기

바닥 부품부터 위로 쌓아 올리는 순서예요: models → utils → storage → service → main

## ① 데이터: `models.py`

```python
from dataclasses import dataclass

@dataclass
class Expense:
    item: str
    amount: int
    category: str
```

→ 다른 부품을 전혀 모르는 **가장 바닥 부품**. "지출 한 건은 이렇게 생겼다"는 정의일 뿐이에요.

## ② 도우미 함수: `utils.py`

```python
def format_won(amount: int) -> str:
    return f"{amount:,}원"
```

→ 어디서든 가져다 쓰는 **독립 함수**.

## ③ 저장: `storage.py`

```python
import json
from pathlib import Path
from models import Expense

class Storage:
    def __init__(self, path: str):
        self.path = Path(path)

    def load(self) -> list[Expense]:
        if not self.path.exists():
            return []
        data = json.loads(self.path.read_text(encoding="utf-8"))
        return [Expense(**d) for d in data]          # dict → Expense 객체

    def save(self, expenses: list[Expense]) -> None:
        data = [e.__dict__ for e in expenses]        # Expense 객체 → dict
        self.path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
```

→ `Expense`를 **import해서 사용**. 부품이 부품을 쓰기 시작하는 지점이에요.

## ④ 핵심 기능: `service.py`

```python
from collections import defaultdict
from models import Expense
from storage import Storage

class ExpenseManager:
    def __init__(self, storage: Storage):     # ★ 다른 클래스를 받아서 품음
        self.storage = storage
        self.expenses = storage.load()

    def add(self, item: str, amount: int, category: str) -> None:
        self.expenses.append(Expense(item, amount, category))
        self.storage.save(self.expenses)      # ★ 품은 객체에게 일을 맡김

    def total(self) -> int:
        return sum(e.amount for e in self.expenses)

    def by_category(self) -> dict[str, int]:
        result = defaultdict(int)
        for e in self.expenses:
            result[e.category] += e.amount
        return dict(result)
```

→ **조합의 핵심.** `ExpenseManager`는 저장 방법을 직접 모르고, 받은 `Storage` 객체에게 "저장해 줘"라고 맡기기만 해요.

## ⑤ 조립 + 실행: `main.py`

```python
from storage import Storage
from service import ExpenseManager
from utils import format_won

def print_report(manager: ExpenseManager) -> None:
    print(f"총 지출: {format_won(manager.total())}")
    for cat, amount in manager.by_category().items():
        print(f"  - {cat}: {format_won(amount)}")

def main():
    storage = Storage("expenses.json")        # 1) 부품 생성
    manager = ExpenseManager(storage)         # 2) 부품끼리 연결 (조립)

    manager.add("점심", 9000, "식비")           # 3) 사용
    manager.add("버스", 1500, "교통")
    manager.add("커피", 4500, "식비")

    print_report(manager)                     # 4) 결과 출력

if __name__ == "__main__":
    main()
```

실행 결과:

```
$ python main.py
총 지출: 15,000원
  - 식비: 13,500원
  - 교통: 1,500원
```

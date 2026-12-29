from collections import defaultdict

from models import Expense
from storage import BaseStorage


class ExpenseManager:
    def __init__(self, storage: BaseStorage):   # 어떤 저장소든 BaseStorage 규칙만 지키면 OK
        self.storage = storage
        self.expenses = storage.load()

    def add(self, item: str, amount: int, category: str) -> None:
        if amount <= 0:
            raise ValueError("금액은 0보다 커야 합니다")
        self.expenses.append(Expense(item, amount, category))
        self.storage.save(self.expenses)

    def total(self) -> int:
        return sum(e.amount for e in self.expenses)

    def by_category(self) -> dict[str, int]:
        result: dict[str, int] = defaultdict(int)
        for e in self.expenses:
            result[e.category] += e.amount
        return dict(result)

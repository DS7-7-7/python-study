import json
from abc import ABC, abstractmethod
from pathlib import Path

from models import Expense


class BaseStorage(ABC):
    """저장소의 '규칙'만 정하는 부모 클래스 (직접 객체로 만들 수 없음)"""

    @abstractmethod
    def load(self) -> list[Expense]: ...

    @abstractmethod
    def save(self, expenses: list[Expense]) -> None: ...

    def count(self) -> int:
        """자식들이 그대로 물려받아 쓰는 공통 메서드"""
        return len(self.load())


class JsonStorage(BaseStorage):
    """JSON 파일에 저장"""

    def __init__(self, path: str):
        self.path = Path(path)

    def load(self) -> list[Expense]:
        if not self.path.exists():
            return []
        data = json.loads(self.path.read_text(encoding="utf-8"))
        return [Expense(**d) for d in data]

    def save(self, expenses: list[Expense]) -> None:
        data = [e.__dict__ for e in expenses]
        self.path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


class MemoryStorage(BaseStorage):
    """메모리에만 저장 (테스트용, 프로그램 끄면 사라짐)"""

    def __init__(self):
        self._data: list[Expense] = []

    def load(self) -> list[Expense]:
        return list(self._data)

    def save(self, expenses: list[Expense]) -> None:
        self._data = list(expenses)

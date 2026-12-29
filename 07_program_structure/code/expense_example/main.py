import argparse

from service import ExpenseManager
from storage import JsonStorage, MemoryStorage
from utils import format_won


def print_report(manager: ExpenseManager) -> None:
    print(f"총 지출: {format_won(manager.total())}")
    for cat, amount in manager.by_category().items():
        print(f"  - {cat}: {format_won(amount)}")


def main():
    parser = argparse.ArgumentParser(description="간단한 가계부")
    parser.add_argument("--memory", action="store_true", help="파일 대신 메모리에 저장")
    args = parser.parse_args()

    # 1) 부품 생성: 옵션에 따라 다른 저장소 선택 (상속 덕분에 갈아끼우기 가능)
    storage = MemoryStorage() if args.memory else JsonStorage("expenses.json")

    # 2) 부품끼리 연결 (조립)
    manager = ExpenseManager(storage)

    # 3) 사용
    manager.add("점심", 9000, "식비")
    manager.add("버스", 1500, "교통")
    manager.add("커피", 4500, "식비")

    # 4) 결과 출력
    print_report(manager)
    print(f"저장된 건수: {storage.count()}건")   # 부모에게 물려받은 메서드


if __name__ == "__main__":
    main()

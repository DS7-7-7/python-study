# 예제: 가계부 프로그램

`07_프로그램_구조`의 설명을 실제로 돌려 볼 수 있는 코드예요. 저장소에 상속(`06_클래스_상속.md`)까지 적용한 버전이에요.

## 실행

```bash
cd 예제_가계부
python main.py            # expenses.json 파일에 저장
python main.py --memory   # 파일 없이 메모리에만 저장
python main.py --help     # 옵션 안내
```

> `python main.py`를 여러 번 실행하면 파일에 지출이 계속 쌓여요. 처음부터 다시 하려면 `expenses.json`을 지우세요.

## 파일 역할

| 파일 | 역할 |
|---|---|
| `models.py` | 데이터: `Expense` |
| `utils.py` | 도우미 함수: `format_won()` |
| `storage.py` | 저장: `BaseStorage`(추상) → `JsonStorage`, `MemoryStorage` |
| `service.py` | 핵심 기능: `ExpenseManager` |
| `main.py` | 조립 + 실행 (+ 명령줄 옵션) |

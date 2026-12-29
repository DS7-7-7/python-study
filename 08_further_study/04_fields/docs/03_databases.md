# 데이터베이스 (SQL, sqlite3, SQLAlchemy)

JSON 파일 저장은 데이터가 많아지거나, 동시에 여러 곳에서 쓰거나, 복잡하게 검색해야 하면 한계가 와요. 그때 데이터베이스를 써요.

## 1. 관계형 DB 개념

```
테이블 expenses
┌────┬──────┬────────┬──────────┐
│ id │ item │ amount │ category │   ← 열(column)
├────┼──────┼────────┼──────────┤
│ 1  │ 점심 │ 9000   │ 식비     │   ← 행(row)
│ 2  │ 버스 │ 1500   │ 교통     │
└────┴──────┴────────┴──────────┘
```

| DB | 특징 |
|---|---|
| **SQLite** | 파일 하나가 DB. 설치 필요 없음, 파이썬 내장. 개인 앱·학습·작은 서비스 |
| **PostgreSQL** | 실무 표준. 서버 필요 |
| MySQL / MariaDB | 많이 쓰임 |

## 2. SQL 기초

```sql
CREATE TABLE expenses (
    id       INTEGER PRIMARY KEY,
    item     TEXT NOT NULL,
    amount   INTEGER NOT NULL CHECK (amount > 0),
    category TEXT DEFAULT '기타'
);

INSERT INTO expenses (item, amount, category) VALUES ('점심', 9000, '식비');

SELECT * FROM expenses WHERE category = '식비' ORDER BY amount DESC LIMIT 10;
SELECT category, SUM(amount) AS total FROM expenses GROUP BY category;

UPDATE expenses SET amount = 9500 WHERE id = 1;
DELETE FROM expenses WHERE id = 2;
```

**JOIN**: 테이블 여러 개 연결

```sql
SELECT u.name, e.item, e.amount
FROM expenses e
JOIN users u ON e.user_id = u.id;
```

## 3. 파이썬 내장 sqlite3

```python
import sqlite3

conn = sqlite3.connect("expenses.db")      # 파일 없으면 생성 (":memory:"면 메모리)
conn.row_factory = sqlite3.Row             # 결과를 dict처럼 접근

conn.execute("""
    CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY,
        item TEXT NOT NULL,
        amount INTEGER NOT NULL,
        category TEXT
    )
""")

with conn:                                 # 블록이 성공하면 commit, 오류면 rollback
    conn.execute(
        "INSERT INTO expenses (item, amount, category) VALUES (?, ?, ?)",   # ✅ 항상 ? 사용
        ("점심", 9000, "식비"),
    )
    conn.executemany(
        "INSERT INTO expenses (item, amount, category) VALUES (?, ?, ?)",
        [("버스", 1500, "교통"), ("커피", 4500, "식비")],
    )

for row in conn.execute("SELECT category, SUM(amount) AS total FROM expenses GROUP BY category"):
    print(row["category"], row["total"])

conn.close()
```

> **절대 f-string으로 SQL에 값을 넣지 마세요** (SQL 인젝션, `03_design/07_security.md`).

## 4. 앞의 구조에 끼워 넣기

저장소 계층만 새로 만들면 서비스는 그대로예요.

```python
import sqlite3
from expense_app.models import Expense
from expense_app.repositories.base import ExpenseRepository

class SqliteExpenseRepository(ExpenseRepository):
    def __init__(self, path: str):
        self.conn = sqlite3.connect(path)
        self.conn.execute(
            "CREATE TABLE IF NOT EXISTS expenses (item TEXT, amount INTEGER, category TEXT, spent_on TEXT)"
        )

    def add(self, e: Expense) -> None:
        with self.conn:
            self.conn.execute(
                "INSERT INTO expenses VALUES (?, ?, ?, ?)",
                (e.item, e.amount, e.category, e.spent_on.isoformat()),
            )

    def list_all(self) -> list[Expense]:
        rows = self.conn.execute("SELECT item, amount, category, spent_on FROM expenses")
        return [Expense.from_dict(dict(zip(["item", "amount", "category", "spent_on"], r))) for r in rows]
```

## 5. ORM: SQLAlchemy

SQL 대신 **파이썬 클래스**로 테이블을 다루는 도구예요. DB 종류를 바꿔도 코드가 거의 그대로예요.

```bash
uv add sqlalchemy
```

```python
from sqlalchemy import create_engine, select, func, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session

class Base(DeclarativeBase):
    pass

class ExpenseRow(Base):
    __tablename__ = "expenses"
    id: Mapped[int] = mapped_column(primary_key=True)
    item: Mapped[str] = mapped_column(String(100))
    amount: Mapped[int]
    category: Mapped[str] = mapped_column(default="기타")

engine = create_engine("sqlite:///expenses.db")   # PostgreSQL: "postgresql+psycopg://user:pw@host/db"
Base.metadata.create_all(engine)

with Session(engine) as session:
    session.add_all([ExpenseRow(item="점심", amount=9000, category="식비"),
                     ExpenseRow(item="버스", amount=1500, category="교통")])
    session.commit()

    stmt = select(ExpenseRow).where(ExpenseRow.amount > 5000).order_by(ExpenseRow.amount.desc())
    for e in session.scalars(stmt):
        print(e.item, e.amount)

    totals = session.execute(
        select(ExpenseRow.category, func.sum(ExpenseRow.amount)).group_by(ExpenseRow.category)
    ).all()
    print(totals)
```

- **마이그레이션**(테이블 구조 변경 이력 관리): `alembic`
- FastAPI와 함께라면 `SQLModel`(SQLAlchemy + pydantic)도 많이 써요

## 6. 공부 순서

1. SQL 기초: SELECT, WHERE, ORDER BY, GROUP BY, JOIN, INSERT/UPDATE/DELETE
2. sqlite3로 직접 써 보기 (DB Browser for SQLite로 내용 확인)
3. 설계: 기본키, 외래키, 정규화 (중복 없이 테이블 나누기), 인덱스
4. 트랜잭션 (`with conn:` = 전부 성공하거나 전부 취소)
5. SQLAlchemy ORM
6. PostgreSQL + Docker로 띄워 보기

연습: [SQLBolt](https://sqlbolt.com), 프로그래머스 SQL 고득점 Kit

## 7. 기타 DB

| 종류 | 예 | 용도 |
|---|---|---|
| 키-값 / 캐시 | Redis | 세션, 캐시, 작업 큐 |
| 문서형 | MongoDB | 구조가 자주 바뀌는 JSON 데이터 |
| 분석용 | DuckDB | 큰 CSV/Parquet를 SQL로 빠르게 분석 (설치 간단) |
| 벡터 DB | pgvector, Chroma | AI 검색(RAG) |

# 웹 백엔드 (HTTP, FastAPI, pydantic)

## 1. HTTP 기초

웹은 **요청(request)** 과 **응답(response)** 이에요.

```
클라이언트 (브라우저, 앱)                       서버 (파이썬)
   GET /expenses?category=식비   ──────▶
                                ◀──────   200 OK
                                          [{"item": "점심", "amount": 9000}]
```

| 메서드 | 의미 | 예 |
|---|---|---|
| `GET` | 조회 | 지출 목록 보기 |
| `POST` | 생성 | 지출 추가 |
| `PUT` / `PATCH` | 전체 / 일부 수정 | 금액 수정 |
| `DELETE` | 삭제 | |

| 상태 코드 | 의미 |
|---|---|
| `200` OK, `201` Created | 성공 |
| `400` Bad Request, `422` | 요청 내용이 잘못됨 |
| `401` / `403` | 로그인 필요 / 권한 없음 |
| `404` Not Found | 없음 |
| `500` | 서버 오류 (버그) |

**REST API**: 주소는 "무엇(명사)", 메서드는 "무엇을 할지(동사)"
- `GET /expenses` 목록, `POST /expenses` 추가, `GET /expenses/3` 하나, `DELETE /expenses/3` 삭제

## 2. 프레임워크 선택

| | FastAPI | Django | Flask |
|---|---|---|---|
| 특징 | 타입 힌트 기반, 자동 문서, async | 관리자 페이지·ORM·로그인 등 다 들어 있음 | 최소한의 기능, 자유로움 |
| 잘 맞는 곳 | API 서버, AI 서비스 백엔드 | 큰 웹 서비스, 관리 기능 많은 사이트 | 작은 서비스, 학습 |

API를 처음 배운다면 **FastAPI**를 추천해요. 지금까지 배운 타입 힌트·dataclass 감각이 그대로 이어져요.

## 3. FastAPI 시작

```bash
uv add "fastapi[standard]"
```

```python
# app.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="가계부 API")

class ExpenseIn(BaseModel):                  # 요청 데이터 형식 + 자동 검증
    item: str = Field(min_length=1)
    amount: int = Field(gt=0)
    category: str = "기타"

class ExpenseOut(ExpenseIn):
    id: int

DB: dict[int, ExpenseOut] = {}               # 예제용 (실제론 DB)

@app.get("/expenses")
def list_expenses(category: str | None = None) -> list[ExpenseOut]:
    items = DB.values()
    return [e for e in items if category is None or e.category == category]

@app.post("/expenses", status_code=201)
def create_expense(data: ExpenseIn) -> ExpenseOut:
    new = ExpenseOut(id=len(DB) + 1, **data.model_dump())
    DB[new.id] = new
    return new

@app.get("/expenses/{expense_id}")
def get_expense(expense_id: int) -> ExpenseOut:
    if expense_id not in DB:
        raise HTTPException(status_code=404, detail="없는 지출")
    return DB[expense_id]
```

```bash
fastapi dev app.py
```

- `http://127.0.0.1:8000/docs` 에 들어가면 **API 문서와 테스트 화면이 자동으로** 생겨요
- `amount`에 `-5`나 `"abc"`를 보내면 pydantic이 자동으로 422 오류를 돌려줘요

## 4. pydantic: 외부 데이터 검증

웹이 아니어도 **밖에서 들어오는 데이터**(API 응답, 설정, JSON 파일) 검증에 아주 많이 써요.

```python
from pydantic import BaseModel, ValidationError, EmailStr   # EmailStr은 pydantic[email] 필요
from datetime import date

class User(BaseModel):
    name: str
    age: int
    joined: date

u = User.model_validate({"name": "철수", "age": "25", "joined": "2026-12-29"})
print(u.age + 1)               # 26  ← 문자열 "25"를 int로 자동 변환
print(u.model_dump_json())     # JSON으로

try:
    User(name="영희", age="스물", joined="어제")
except ValidationError as e:
    print(e)                   # 어떤 필드가 왜 틀렸는지 자세히
```

설정 관리용 `pydantic-settings`도 있어요 (07_module_separation.md의 config를 자동화).

## 5. 앞에서 배운 구조와 연결

```
expense_app/
├── api/              ← entrypoint: FastAPI 라우터 (cli.py 대신)
│   └── routes.py
├── services.py       ← 그대로 재사용!
├── models.py
└── repositories/     ← JSON → DB 저장소로 교체
```

라우터 함수는 cli처럼 **입력 받고 → 서비스 호출 → 결과 반환**만 해요. 서비스 계층을 잘 나눠 뒀다면 CLI와 웹 API가 같은 로직을 공유해요.

## 6. 공부 순서

1. HTTP 기초 (메서드, 상태 코드, JSON, 헤더)
2. FastAPI 공식 튜토리얼 (한국어 번역 있음)
3. pydantic 모델로 요청·응답 정의
4. DB 연결 (`03_databases.md`)
5. 인증 (로그인, JWT 토큰)
6. 테스트 (`TestClient`), 배포 (`06_deployment.md`)

## 7. 웹 요청 보내기 (클라이언트 쪽)

```python
import httpx      # 또는 requests

r = httpx.get("https://api.github.com/repos/python/cpython", timeout=10)
r.raise_for_status()           # 4xx, 5xx면 예외
print(r.json()["stargazers_count"])
```

> `timeout`을 항상 지정하세요. 안 하면 서버가 응답 안 할 때 영원히 기다릴 수 있어요.

# API 설계 (REST)

남이 내 API를 쓸 때 **헷갈리지 않게** 만드는 규칙이에요. 한 번 공개하면 바꾸기 어려우니 처음에 잘 정하는 게 중요해요.

## 1. 주소(URL)는 명사, 동작은 메서드

```
✅ 좋은 예                              ❌ 나쁜 예
GET    /expenses          목록          GET  /getExpenses
POST   /expenses          생성          POST /createExpense
GET    /expenses/7        하나 조회     GET  /expense?id=7&action=view
PATCH  /expenses/7        일부 수정     POST /updateExpense
DELETE /expenses/7        삭제          GET  /deleteExpense/7   ← GET으로 삭제는 위험
GET    /users/3/expenses  3번 사용자의 지출 (관계)
```

**이름 규칙**
- 복수형 명사: `/expenses`, `/users`
- 소문자 + 하이픈: `/expense-categories`
- 동사가 꼭 필요한 동작은 하위 경로로: `POST /orders/7/cancel`

## 2. 메서드의 성질

| 메서드 | 용도 | 안전 (데이터 안 바꿈) | 멱등 (여러 번 해도 결과 같음) |
|---|---|---|---|
| GET | 조회 | ✅ | ✅ |
| POST | 생성 | ❌ | ❌ (두 번 보내면 두 개 생김) |
| PUT | 전체 교체 | ❌ | ✅ |
| PATCH | 일부 수정 | ❌ | 보통 ❌ |
| DELETE | 삭제 | ❌ | ✅ |

멱등한 요청은 **재시도해도 안전**해요. POST는 재시도 시 중복 생성 위험이 있어서, 결제처럼 중요한 곳은 `Idempotency-Key` 헤더로 중복을 막아요.

## 3. 상태 코드 고르기

| 코드 | 언제 |
|---|---|
| `200 OK` | 조회·수정 성공 |
| `201 Created` | 생성 성공 (+ 만든 데이터 반환) |
| `204 No Content` | 성공했지만 돌려줄 내용 없음 (삭제) |
| `400 Bad Request` | 요청 형식이 잘못됨 |
| `401 Unauthorized` | 인증 안 됨 (누군지 모름) |
| `403 Forbidden` | 인증은 됐지만 권한 없음 |
| `404 Not Found` | 없는 자원 |
| `409 Conflict` | 충돌 (이미 있는 이메일로 가입 등) |
| `422 Unprocessable Content` | 형식은 맞지만 값이 규칙 위반 (FastAPI 검증 오류 기본값) |
| `429 Too Many Requests` | 요청 제한 초과 |
| `500 Internal Server Error` | 서버 버그 |
| `503 Service Unavailable` | 점검 중, 과부하 |

> **오류인데 200을 돌려주고 바디에 `{"success": false}`** 를 넣는 건 피하세요. 클라이언트가 상태 코드로 판단할 수 없어요.

## 4. 오류 응답 형식 통일

모든 오류를 같은 모양으로 돌려주면 클라이언트가 처리하기 쉬워요.

```json
{
  "error": {
    "code": "INVALID_AMOUNT",
    "message": "금액은 0보다 커야 합니다",
    "details": [{"field": "amount", "value": -5}]
  }
}
```

표준 형식으로는 **RFC 9457 (Problem Details)** 가 있어요: `type`, `title`, `status`, `detail` 필드.

FastAPI에서 앱 예외를 한곳에서 변환하기:

```python
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

class AppError(Exception):
    def __init__(self, code: str, message: str, status: int = 400):
        self.code, self.message, self.status = code, message, status

app = FastAPI()

@app.exception_handler(AppError)
async def handle_app_error(request: Request, exc: AppError):
    return JSONResponse(status_code=exc.status,
                        content={"error": {"code": exc.code, "message": exc.message}})
```

## 5. 목록 API: 페이지, 필터, 정렬

```
GET /expenses?category=식비&min_amount=5000&sort=-amount&limit=20&cursor=abc
```

```json
{
  "items": [ ... ],
  "next_cursor": "def",
  "total": 132
}
```

- **목록은 항상 페이지 단위로** (전체를 한 번에 주지 않기)
- 정렬: `sort=amount`(오름차순), `sort=-amount`(내림차순)처럼 규칙 하나로
- 응답을 배열 `[...]` 대신 **객체 `{"items": [...]}`** 로 감싸면 나중에 필드를 추가하기 쉬워요

## 6. 데이터 형식 규칙

- JSON 키 이름 규칙 하나로 통일: `snake_case` 또는 `camelCase`
- 날짜·시간은 **ISO 8601 + 시간대**: `"2026-12-29T16:00:00+09:00"` 또는 UTC `"...Z"`
- 금액은 **정수(원 단위)** 나 문자열로 (float는 오차)
- ID는 숫자 대신 문자열로 주면 나중에 형식을 바꾸기 쉬워요
- `null`과 "필드 없음"의 의미를 정해 두기

## 7. 버전 관리

API를 바꾸면 기존 사용자가 깨질 수 있어요.

```
/v1/expenses   ← 기존 사용자
/v2/expenses   ← 바뀐 형식
```

**깨지지 않는 변경** (버전 안 올려도 됨): 새 필드 추가, 새 엔드포인트 추가, 선택적 파라미터 추가
**깨지는 변경** (버전 올리기): 필드 삭제·이름 변경, 타입 변경, 필수 파라미터 추가, 상태 코드 의미 변경

## 8. 문서: OpenAPI

API의 주소, 파라미터, 응답 형식을 기계가 읽을 수 있게 적은 표준 형식이에요.

- **FastAPI는 코드에서 자동 생성** → `/docs`(Swagger UI), `/redoc`, `/openapi.json`
- 다른 언어 개발자도 이 문서로 클라이언트 코드를 자동 생성할 수 있어요
- 타입 힌트와 pydantic 모델에 `description`, 예시(`examples`)를 달아 두면 문서가 좋아져요

```python
from pydantic import BaseModel, Field

class ExpenseIn(BaseModel):
    item: str = Field(description="항목 이름", examples=["점심"])
    amount: int = Field(gt=0, description="금액(원)", examples=[9000])
```

## 9. 설계 체크리스트

- [ ] URL은 복수 명사, 동작은 메서드
- [ ] 상태 코드를 의미에 맞게
- [ ] 오류 응답 형식 통일
- [ ] 목록은 페이지 + 필터 + 정렬
- [ ] 날짜는 ISO 8601 + 시간대, 키 이름 규칙 통일
- [ ] 인증 방식과 권한 정리 (`03_api_auth.md`)
- [ ] 요청 제한(rate limit) 정책
- [ ] 버전 전략
- [ ] OpenAPI 문서 + 예시

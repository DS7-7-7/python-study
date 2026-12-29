# gRPC와 GraphQL: REST 말고 다른 API 방식

REST만 알아도 대부분 충분하지만, 회사·서비스에 따라 이 둘을 만나게 돼요. **언제 쓰는지**와 **기본 모양**을 알아두면 돼요.

## 1. 한눈에 비교

| | REST | GraphQL | gRPC |
|---|---|---|---|
| 요청 모양 | URL + 메서드 | 쿼리 문자열 하나로 필요한 필드 지정 | 함수 호출처럼 |
| 데이터 형식 | JSON | JSON | Protocol Buffers (바이너리) |
| 주소 | 자원마다 여러 개 | 보통 `/graphql` 하나 | 서비스.메서드 |
| 장점 | 단순, 어디서나 지원, 캐시 쉬움 | 필요한 것만 한 번에 | 빠름, 타입 엄격, 스트리밍 |
| 단점 | 너무 많이/적게 받는 경우 | 서버 구현·캐시 복잡 | 브라우저에서 직접 쓰기 어려움, 사람이 읽기 어려움 |
| 주로 쓰는 곳 | 공개 API, 대부분의 웹 | 화면이 복잡한 프론트엔드 (모바일·웹) | 회사 내부 서버끼리 (마이크로서비스) |

## 2. GraphQL

**문제 (REST)**: 사용자 화면 하나를 그리려고 `/users/3`, `/users/3/posts`, `/posts/{id}/comments`를 여러 번 호출하고, 필요 없는 필드까지 다 받음

**GraphQL**: 필요한 모양을 쿼리로 적어서 한 번에 받음

```graphql
query {
  user(id: 3) {
    name
    posts(last: 2) {
      title
      commentCount
    }
  }
}
```

```json
{"data": {"user": {"name": "철수", "posts": [{"title": "첫 글", "commentCount": 4}]}}}
```

**파이썬에서 호출 (그냥 HTTP POST)**

```python
import httpx

query = """
query($id: ID!) {
  user(id: $id) { name email }
}
"""
r = httpx.post("https://api.example.com/graphql",
               json={"query": query, "variables": {"id": "3"}},
               headers={"Authorization": "Bearer ..."}, timeout=10)
body = r.json()
if body.get("errors"):                     # GraphQL은 오류여도 200을 줄 수 있어요 → errors 필드 확인
    raise RuntimeError(body["errors"])
print(body["data"]["user"])
```

GitHub, Shopify 등이 GraphQL API를 제공해요. 클라이언트 라이브러리로 `gql`도 있어요.

**서버 만들기 (Strawberry, 타입 힌트 기반)**

```python
import strawberry

@strawberry.type
class Expense:
    item: str
    amount: int

@strawberry.type
class Query:
    @strawberry.field
    def expenses(self, min_amount: int = 0) -> list[Expense]:
        data = [Expense(item="점심", amount=9000), Expense(item="버스", amount=1500)]
        return [e for e in data if e.amount >= min_amount]

schema = strawberry.Schema(query=Query)
result = schema.execute_sync("{ expenses(minAmount: 5000) { item amount } }")
print(result.data)      # {'expenses': [{'item': '점심', 'amount': 9000}]}
```

FastAPI와 연결: `strawberry.fastapi.GraphQLRouter`

## 3. gRPC

**`.proto` 파일로 서비스와 메시지 형식을 먼저 정의** → 각 언어용 코드를 자동 생성 → 함수 호출하듯 사용.

```protobuf
// expense.proto
syntax = "proto3";

service ExpenseService {
  rpc GetTotal (TotalRequest) returns (TotalReply);
  rpc StreamExpenses (TotalRequest) returns (stream Expense);   // 서버 스트리밍
}

message TotalRequest { string category = 1; }
message TotalReply   { int64 total = 1; }
message Expense      { string item = 1; int64 amount = 2; }
```

```bash
uv add grpcio grpcio-tools
python -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. expense.proto
# → expense_pb2.py (메시지), expense_pb2_grpc.py (서비스) 생성
```

**서버**

```python
from concurrent import futures
import grpc
import expense_pb2, expense_pb2_grpc

class ExpenseService(expense_pb2_grpc.ExpenseServiceServicer):
    def GetTotal(self, request, context):
        totals = {"식비": 13500, "교통": 1500}
        return expense_pb2.TotalReply(total=totals.get(request.category, 0))

server = grpc.server(futures.ThreadPoolExecutor(max_workers=4))
expense_pb2_grpc.add_ExpenseServiceServicer_to_server(ExpenseService(), server)
server.add_insecure_port("[::]:50051")      # 운영에서는 TLS 사용
server.start()
server.wait_for_termination()
```

**클라이언트**

```python
import grpc
import expense_pb2, expense_pb2_grpc

with grpc.insecure_channel("localhost:50051") as channel:
    stub = expense_pb2_grpc.ExpenseServiceStub(channel)
    reply = stub.GetTotal(expense_pb2.TotalRequest(category="식비"), timeout=5)
    print(reply.total)        # 13500
```

**특징**
- HTTP/2 위에서 동작, 바이너리라 JSON보다 작고 빠름
- `.proto`가 계약서 역할 → 서버(Go)와 클라이언트(Python)가 언어가 달라도 타입이 맞음
- 양방향 스트리밍 지원
- 브라우저에서 직접 호출은 어려워서(gRPC-Web 등 별도 필요) 주로 **서버끼리** 써요

## 4. 선택 가이드

```
공개 API, 일반적인 웹/앱 백엔드     → REST (기본값)
프론트 화면이 복잡하고 데이터가 얽힘  → GraphQL 고려
내부 서버끼리, 성능·타입 엄격함 중요  → gRPC 고려
실시간 양방향                       → WebSocket (07번 문서)
```

> 처음엔 **REST를 제대로** 익히는 게 우선이에요. GraphQL·gRPC는 회사나 프로젝트에서 쓰게 될 때 공식 튜토리얼로 시작해도 충분해요.

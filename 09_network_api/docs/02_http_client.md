# HTTP 클라이언트 심화 (httpx, requests)

다른 서버의 API를 호출하는 쪽이에요. 예제는 **httpx**로 쓸게요. `requests`와 사용법이 거의 같고, 비동기(async)도 지원해요.

```bash
uv add httpx          # 또는 python -m pip install httpx
```

| | requests | httpx |
|---|---|---|
| 사용법 | 가장 널리 쓰임 | requests와 거의 같음 |
| async | 없음 | 있음 (`AsyncClient`) |
| HTTP/2 | 없음 | 있음 (옵션) |
| 기본 타임아웃 | **없음** (무한 대기 가능) | 5초 |

## 1. HTTP 메시지 구조

```
요청                                      응답
POST /v1/expenses HTTP/1.1               HTTP/1.1 201 Created
Host: api.example.com                    Content-Type: application/json
Authorization: Bearer abc123             
Content-Type: application/json           {"id": 7, "item": "점심"}

{"item": "점심", "amount": 9000}
└ 메서드 + 경로 / 헤더 / 빈 줄 / 바디 ┘    └ 상태 코드 / 헤더 / 빈 줄 / 바디 ┘
```

## 2. 기본 요청

```python
import httpx

BASE = "https://api.example.com"

r = httpx.get(f"{BASE}/expenses", params={"category": "식비", "page": 1})   # ?category=...&page=1
r = httpx.post(f"{BASE}/expenses", json={"item": "점심", "amount": 9000})   # JSON 바디
r = httpx.post(f"{BASE}/login", data={"id": "me", "pw": "..."})              # 폼 데이터
r = httpx.put(f"{BASE}/expenses/7", json={"amount": 9500})
r = httpx.delete(f"{BASE}/expenses/7")
```

## 3. 응답 다루기

```python
r = httpx.get(f"{BASE}/expenses")

r.status_code          # 200
r.headers["content-type"]
r.json()               # JSON → dict/list
r.text                 # 문자열
r.content              # bytes (이미지, 파일)

r.raise_for_status()   # 4xx, 5xx면 httpx.HTTPStatusError 발생 ← 습관적으로 호출
```

## 4. Client(세션) 쓰기: 실무에서는 항상

같은 서버에 여러 번 요청하면 **연결을 재사용**해서 빨라지고, 공통 설정을 한 번만 해요.

```python
import httpx

with httpx.Client(
    base_url="https://api.example.com/v1",
    headers={"Authorization": "Bearer abc123", "User-Agent": "expense-app/1.0"},
    timeout=httpx.Timeout(10.0, connect=3.0),     # 전체 10초, 연결 3초
) as client:
    r = client.get("/expenses")                   # base_url 뒤에 붙음
    r.raise_for_status()
    items = r.json()
```

## 5. 타임아웃: 반드시 지정

```python
try:
    r = httpx.get("https://slow.example.com", timeout=5)
except httpx.TimeoutException:
    print("5초 안에 응답 없음")
```

타임아웃이 없으면 상대 서버가 멈췄을 때 **내 프로그램도 영원히 멈춰요.**

## 6. 오류 처리

```python
import httpx

def fetch_user(client: httpx.Client, user_id: int) -> dict | None:
    try:
        r = client.get(f"/users/{user_id}")
        r.raise_for_status()
        return r.json()
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 404:
            return None                                   # 없는 건 정상적인 경우로 처리
        raise                                             # 나머지는 위로
    except httpx.RequestError as e:                       # 연결 실패, 타임아웃, DNS 등
        raise ConnectionError(f"요청 실패: {e.request.url}") from e
```

| 예외 | 언제 |
|---|---|
| `httpx.RequestError` | 응답을 아예 못 받음 (연결, DNS, 타임아웃) |
| `httpx.TimeoutException` | 그중 타임아웃 |
| `httpx.HTTPStatusError` | 응답은 받았지만 4xx/5xx (`raise_for_status()` 시) |

## 7. 페이지네이션: 여러 페이지 다 가져오기

API는 결과를 나눠서 줘요. 세 가지 방식이 흔해요.

```python
# ① 페이지 번호 방식: ?page=1, ?page=2 ...
def fetch_all_pages(client):
    page = 1
    while True:
        r = client.get("/items", params={"page": page, "size": 100})
        r.raise_for_status()
        data = r.json()
        yield from data["items"]                 # 제너레이터로 하나씩 흘려보내기
        if not data["has_next"]:
            break
        page += 1

# ② 커서 방식: 응답에 "다음 위치"가 들어 있음 (대형 API에서 흔함)
def fetch_all_cursor(client):
    cursor = None
    while True:
        params = {"limit": 100} | ({"cursor": cursor} if cursor else {})
        data = client.get("/items", params=params).raise_for_status().json()
        yield from data["items"]
        cursor = data.get("next_cursor")
        if not cursor:
            break

# ③ Link 헤더 방식 (GitHub 등): 응답 헤더에 다음 페이지 URL
def fetch_all_links(client, url):
    while url:
        r = client.get(url).raise_for_status()
        yield from r.json()
        url = r.links.get("next", {}).get("url")   # httpx가 Link 헤더를 파싱해 줌
```

## 8. 파일 업로드·다운로드

```python
import httpx

# 업로드 (multipart/form-data)
with open("receipt.jpg", "rb") as f:
    r = httpx.post("https://api.example.com/upload",
                   files={"file": ("receipt.jpg", f, "image/jpeg")},
                   data={"memo": "점심 영수증"})

# 큰 파일 다운로드: 메모리에 다 올리지 않고 조각조각 저장
with httpx.stream("GET", "https://example.com/big.zip", timeout=30) as r:
    r.raise_for_status()
    with open("big.zip", "wb") as f:
        for chunk in r.iter_bytes(chunk_size=64 * 1024):
            f.write(chunk)
```

## 9. 비동기로 여러 요청 동시에

```python
import asyncio
import httpx

async def main():
    async with httpx.AsyncClient(base_url="https://api.example.com", timeout=10) as client:
        tasks = [client.get(f"/users/{i}") for i in range(1, 21)]
        responses = await asyncio.gather(*tasks)          # 20개를 동시에
        users = [r.json() for r in responses if r.status_code == 200]

asyncio.run(main())
```

동시 요청 수 제한은 `05_api_in_practice.md` 참고.

## 10. 디버깅

```python
import logging
logging.basicConfig(level=logging.DEBUG)      # httpx가 요청/응답 정보를 로그로 출력

r = httpx.get("https://httpbin.org/get")
print(r.request.method, r.request.url, r.request.headers)   # 실제로 보낸 요청 확인
```

- 테스트용 서버: `https://httpbin.org` (보낸 요청을 그대로 돌려줌)
- 명령줄로 먼저 확인: `curl -v https://api.example.com/...`
- VS Code 확장 "REST Client", 앱 Postman / Bruno로 API를 먼저 눌러 보고 코드로 옮기면 편해요

## 11. 테스트할 때: 진짜 서버 없이

```python
import httpx

def handler(request: httpx.Request) -> httpx.Response:
    if request.url.path == "/users/1":
        return httpx.Response(200, json={"id": 1, "name": "철수"})
    return httpx.Response(404)

client = httpx.Client(base_url="https://api.test", transport=httpx.MockTransport(handler))
print(client.get("/users/1").json())      # {'id': 1, 'name': '철수'}
print(client.get("/users/2").status_code) # 404
```

## 핵심 정리

- `Client`로 연결 재사용 + 공통 설정
- **타임아웃은 항상**, `raise_for_status()`는 습관
- 연결 오류(`RequestError`)와 상태 코드 오류(`HTTPStatusError`)를 구분
- 페이지는 제너레이터로 이어서 가져오기
- 큰 파일은 `stream`

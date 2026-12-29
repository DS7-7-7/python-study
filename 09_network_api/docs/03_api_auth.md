# API 인증 (API 키, Bearer 토큰, OAuth2, JWT)

**인증(Authentication)**: 너 누구야? → 로그인
**인가(Authorization)**: 너 이거 해도 돼? → 권한

## 1. 방식 비교

| 방식 | 어떻게 | 언제 |
|---|---|---|
| **API 키** | 발급받은 키를 헤더에 넣음 | 서버 ↔ 서버, 공개 데이터 API, AI API |
| **Bearer 토큰** | 로그인해서 받은 토큰을 `Authorization` 헤더에 | 로그인한 사용자의 요청 |
| **OAuth2** | "구글로 로그인"처럼 다른 서비스가 대신 인증하고 권한을 위임 | 남의 계정 데이터에 접근 (구글 캘린더, GitHub 등) |
| **JWT** | 토큰 형식의 하나. 정보 + 서명이 들어 있음 | Bearer 토큰으로 많이 씀 |
| Basic 인증 | `아이디:비밀번호`를 헤더에 | 간단한 내부 도구 (HTTPS 필수) |

## 2. API 키

```python
import os
import httpx

API_KEY = os.environ["WEATHER_API_KEY"]          # 절대 코드에 직접 쓰지 않기

client = httpx.Client(
    base_url="https://api.weather.example",
    headers={"X-API-Key": API_KEY},              # 헤더 이름은 서비스마다 다름 (문서 확인)
    timeout=10,
)
# 일부 서비스는 쿼리로: params={"apikey": API_KEY} → URL이 로그에 남을 수 있어 헤더가 더 안전
```

## 3. Bearer 토큰

```python
import httpx

# 1) 로그인해서 토큰 받기
r = httpx.post("https://api.example.com/auth/login",
               json={"email": "me@example.com", "password": "..."}, timeout=10)
token = r.raise_for_status().json()["access_token"]

# 2) 이후 요청에 토큰 넣기
client = httpx.Client(
    base_url="https://api.example.com",
    headers={"Authorization": f"Bearer {token}"},
    timeout=10,
)
```

**토큰 만료 처리**: 보통 짧게 쓰는 **access token**과 오래 쓰는 **refresh token**을 같이 받아요. access token이 만료되면(401 응답) refresh token으로 새로 받아요.

```python
import httpx

class TokenAuth(httpx.Auth):
    """401이 오면 토큰을 갱신하고 한 번 다시 시도"""

    def __init__(self, get_token, refresh_token):
        self._get_token = get_token
        self._refresh = refresh_token

    def auth_flow(self, request):
        request.headers["Authorization"] = f"Bearer {self._get_token()}"
        response = yield request
        if response.status_code == 401:
            self._refresh()
            request.headers["Authorization"] = f"Bearer {self._get_token()}"
            yield request
```

## 4. JWT (JSON Web Token)

`xxxxx.yyyyy.zzzzz` 세 부분으로 된 문자열이에요.

```
헤더 (알고리즘)  .  내용 (사용자 id, 만료 시간 등)  .  서명
```

- 내용은 **암호화가 아니라 인코딩**이라 누구나 읽을 수 있어요 → **비밀 정보를 넣지 않기**
- 서명 덕분에 **위조는 불가능**해요 (서버의 비밀 키가 있어야 서명을 만들 수 있음)

```bash
uv add pyjwt
```

```python
import jwt                      # PyJWT
from datetime import datetime, timedelta, UTC

SECRET = "server-only-secret-key-at-least-32-bytes-long!"   # 실제로는 환경 변수
# HS256 키는 32바이트 이상 권장. 생성: python -c "import secrets; print(secrets.token_hex(32))"

# 서버: 로그인 성공 시 토큰 발급
token = jwt.encode(
    {"sub": "user-42", "role": "admin", "exp": datetime.now(UTC) + timedelta(minutes=30)},
    SECRET, algorithm="HS256",
)

# 서버: 요청이 오면 검증
try:
    payload = jwt.decode(token, SECRET, algorithms=["HS256"])   # 알고리즘을 꼭 지정
    print(payload["sub"], payload["role"])
except jwt.ExpiredSignatureError:
    print("만료된 토큰")
except jwt.InvalidTokenError:
    print("잘못된 토큰")
```

## 5. OAuth2: "구글로 로그인" / 남의 서비스 데이터 접근

**흐름 (Authorization Code 방식, 가장 흔함)**

```
1. 내 앱 → 사용자를 구글 로그인 페이지로 보냄 (client_id, 요청 권한 scope, 돌아올 주소)
2. 사용자가 구글에서 로그인하고 "허용" 클릭
3. 구글 → 내 앱의 돌아올 주소로 일회용 code를 붙여서 보냄
4. 내 앱 서버 → 구글에 code + client_secret을 보내서 access token으로 교환
5. 내 앱 → access token으로 구글 API 호출 (캘린더 읽기 등)
```

- `client_id`, `client_secret`은 각 서비스 개발자 콘솔에서 발급
- **scope**: 필요한 최소 권한만 요청 (캘린더 "읽기"만 필요하면 쓰기 권한은 요청하지 않기)
- 직접 구현하기보다 라이브러리 사용: `authlib`, 각 서비스 공식 SDK (`google-auth` 등)
- 사람 없이 서버끼리 쓰는 경우는 **Client Credentials** 방식 (client_id + secret으로 바로 토큰)

## 6. 내 API에 인증 붙이기 (FastAPI 예)

```python
from fastapi import FastAPI, Depends, HTTPException, Header

app = FastAPI()
VALID_KEYS = {"key-for-team-a"}       # 실제로는 DB나 환경 변수

def require_api_key(x_api_key: str = Header()):
    if x_api_key not in VALID_KEYS:
        raise HTTPException(status_code=401, detail="잘못된 API 키")
    return x_api_key

@app.get("/secret-data")
def secret_data(key: str = Depends(require_api_key)):
    return {"data": "인증된 사용자만 볼 수 있음"}
```

> 헤더를 아예 안 보내면 FastAPI는 필수 값 누락으로 422를 돌려줘요. 401로 통일하고 싶으면 `x_api_key: str | None = Header(default=None)`로 받고 `None`일 때도 401을 던지세요.

FastAPI 공식 문서의 "Security" 튜토리얼에 OAuth2 + JWT 예제가 자세히 있어요.

## 7. 보안 규칙

- 키·토큰·비밀번호는 **환경 변수**로, 코드·Git·로그에 남기지 않기
- 인증 정보는 **HTTPS로만** 보내기
- 토큰은 **짧은 만료 시간** + refresh
- 키가 유출되면 **즉시 폐기·재발급**
- 401(누군지 모름)과 403(누군지는 알지만 권한 없음)을 구분해서 응답
- 비밀번호 저장은 해시 (`08_further_study/03_design/07_security.md`)

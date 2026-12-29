# 외부 API 사용 실무

외부 API를 "한 번 호출"하는 건 쉽지만, **안정적으로 계속** 쓰려면 재시도, 요청 제한, 캐싱, 감싸기가 필요해요.

## 1. 외부 API는 클래스로 감싸기

API 호출 코드가 여기저기 흩어지면, 주소나 인증 방식이 바뀔 때 전부 고쳐야 해요. **클라이언트 클래스 하나**로 모으세요. (모듈 분리 문서의 "저장층/어댑터"와 같은 생각)

```python
from dataclasses import dataclass
import httpx

@dataclass(frozen=True)
class Weather:                       # 외부 응답을 우리 앱의 모델로 바꿔서 돌려줌
    city: str
    temp: float

class WeatherApiError(Exception):
    pass

class WeatherClient:
    def __init__(self, api_key: str, base_url: str = "https://api.weather.example",
                 transport: httpx.BaseTransport | None = None):
        self._client = httpx.Client(
            base_url=base_url,
            headers={"X-API-Key": api_key},
            timeout=10,
            transport=transport,     # 테스트할 때 가짜 응답을 넣기 위한 구멍
        )

    def current(self, city: str) -> Weather:
        try:
            r = self._client.get("/current", params={"city": city})
            r.raise_for_status()
        except httpx.HTTPError as e:
            raise WeatherApiError(f"날씨 조회 실패: {city}") from e
        data = r.json()
        return Weather(city=data["location"]["name"], temp=data["current"]["temp_c"])

    def close(self) -> None:
        self._client.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
```

**장점**
- 앱의 나머지 코드는 `Weather` 객체만 알고, 외부 JSON 구조를 몰라요
- 외부 API의 오류를 앱 예외(`WeatherApiError`)로 바꿔 줘요
- `transport`에 가짜를 넣어 **인터넷 없이 테스트** 가능 (`02_HTTP_클라이언트_심화.md` 11번)

## 2. 재시도 (일시적 오류만)

재시도할 것: 연결 오류, 타임아웃, `429`, `500`, `502`, `503`, `504`
재시도하면 안 되는 것: `400`, `401`, `403`, `404`, `422` (몇 번 보내도 결과가 같음)

```python
import time
import random
import httpx

RETRY_STATUS = {429, 500, 502, 503, 504}

def get_with_retry(client: httpx.Client, url: str, attempts: int = 4, **kwargs) -> httpx.Response:
    for i in range(attempts):
        try:
            r = client.get(url, **kwargs)
            if r.status_code not in RETRY_STATUS:
                return r                                    # 성공 또는 재시도해도 소용없는 오류
            wait = float(r.headers.get("Retry-After", 0))   # 서버가 기다릴 시간을 알려 주면 따르기
        except (httpx.ConnectError, httpx.TimeoutException):
            wait = 0
            if i == attempts - 1:
                raise
        if i == attempts - 1:
            return r
        wait = max(wait, 0.5 * 2 ** i) + random.uniform(0, 0.3)   # 지수 백오프 + 흔들기
        time.sleep(wait)
    raise RuntimeError("도달하지 않음")
```

> 실무에서는 `tenacity` 라이브러리나 `httpx`의 `transport=httpx.HTTPTransport(retries=3)`(연결 실패만 재시도)를 함께 써요. **POST 같은 멱등하지 않은 요청**은 재시도 전에 중복 처리 위험을 확인하세요.

## 3. 요청 제한(Rate Limit) 지키기

대부분 API는 "분당 60회" 같은 제한이 있고, 넘으면 `429`를 돌려줘요.

**응답 헤더 확인** (서비스마다 이름이 조금씩 달라요)

```
X-RateLimit-Limit: 60
X-RateLimit-Remaining: 3
X-RateLimit-Reset: 1767000000
Retry-After: 20
```

**내 쪽에서 속도 조절하기**

```python
import time

class RateLimiter:
    """초당 최대 rate번 호출"""
    def __init__(self, rate: float):
        self.interval = 1 / rate
        self._last = 0.0

    def wait(self):
        now = time.monotonic()
        sleep_for = self._last + self.interval - now
        if sleep_for > 0:
            time.sleep(sleep_for)
        self._last = time.monotonic()

limiter = RateLimiter(rate=5)     # 초당 5번
for i in range(3):
    limiter.wait()
    # client.get(...)
```

**비동기에서 동시 요청 수 제한**

```python
import asyncio
import httpx

async def fetch_all(ids: list[int]) -> list[dict]:
    sem = asyncio.Semaphore(5)                        # 동시에 최대 5개
    async with httpx.AsyncClient(base_url="https://api.example.com", timeout=10) as client:
        async def one(i):
            async with sem:
                r = await client.get(f"/items/{i}")
                r.raise_for_status()
                return r.json()
        return await asyncio.gather(*(one(i) for i in ids))
```

## 4. 캐싱: 같은 걸 또 묻지 않기

```python
import time

class TTLCache:
    """일정 시간(ttl초) 동안만 기억"""
    def __init__(self, ttl: float):
        self.ttl = ttl
        self._data: dict = {}

    def get(self, key):
        item = self._data.get(key)
        if item and time.monotonic() - item[1] < self.ttl:
            return item[0]
        return None

    def set(self, key, value):
        self._data[key] = (value, time.monotonic())

cache = TTLCache(ttl=600)          # 10분

def get_weather_cached(client, city):
    if (hit := cache.get(city)) is not None:
        return hit
    result = client.current(city)
    cache.set(city, result)
    return result
```

- 자주 바뀌지 않는 데이터(환율, 날씨, 코드 목록)에 효과적
- 여러 서버가 같이 쓰려면 Redis에 캐시
- HTTP 캐시 헤더(`Cache-Control`, `ETag`)를 지원하는 API라면 `hishel` 같은 라이브러리로 자동 처리 가능

## 5. 응답 검증: 외부 데이터를 믿지 않기

외부 API는 예고 없이 형식이 바뀌거나, 필드가 비어서 올 수 있어요.

```python
from pydantic import BaseModel, ValidationError

class CurrentWeather(BaseModel):
    temp_c: float
    humidity: int | None = None       # 없을 수도 있는 필드

raw = {"temp_c": "3.5", "humidity": 60, "unknown": "무시됨"}
w = CurrentWeather.model_validate(raw)   # 타입 변환 + 검증, 모르는 필드는 무시
print(w.temp_c + 1)                      # 4.5
```

검증이 실패하면 "외부 API 형식이 바뀌었다"는 걸 바로 알 수 있어요 (엉뚱한 곳에서 `KeyError`가 나는 것보다 훨씬 찾기 쉬움).

## 6. 공식 SDK가 있으면 SDK 먼저

Stripe, Slack, OpenAI·Anthropic, Google, AWS(boto3) 등은 **공식 파이썬 SDK**가 있어요. 인증, 재시도, 페이지네이션이 이미 들어 있으니 직접 HTTP를 짜기 전에 확인하세요.

## 7. 운영 체크리스트

- [ ] 키는 환경 변수, 로그에 안 찍힘
- [ ] 모든 요청에 타임아웃
- [ ] 일시적 오류만 재시도 (지수 백오프)
- [ ] 요청 제한 준수 (`429`, `Retry-After` 처리)
- [ ] 외부 응답 검증 (pydantic)
- [ ] API 호출은 클라이언트 클래스 한곳에
- [ ] 실패 시 앱이 어떻게 동작할지 정함 (캐시된 값 사용? 오류 메시지?)
- [ ] 요청 수·실패율·응답 시간을 로그로 남김

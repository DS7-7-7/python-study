# 웹훅 (Webhook)

## 1. 폴링 vs 웹훅

```
폴링 (내가 계속 물어봄)                     웹훅 (일이 생기면 상대가 알려 줌)
내 앱 ── 결제 됐어? ──▶ 결제사              결제사 ── POST /webhooks/payment ──▶ 내 앱
내 앱 ◀── 아직 ─────── 결제사                     {"event": "paid", "order": 123}
내 앱 ── 결제 됐어? ──▶ 결제사              내 앱 ── 200 OK ──▶ 결제사
내 앱 ◀── 아직 ─────── 결제사
...                                        → 즉시, 낭비 없음
```

**웹훅 = 외부 서비스가 내 서버의 주소로 HTTP 요청(보통 POST)을 보내 주는 것**

예: 결제 완료(Stripe, 토스페이먼츠), GitHub push, Slack 메시지, 배송 상태 변경

## 2. 받는 쪽 만들기 (FastAPI)

```python
from fastapi import FastAPI, Request, HTTPException, BackgroundTasks

app = FastAPI()

@app.post("/webhooks/payment")
async def payment_webhook(request: Request, background: BackgroundTasks):
    body = await request.body()                           # 서명 검증에는 원본 bytes가 필요
    try:
        verify_signature(body, request.headers.get("X-Signature", ""))   # 아래 3번
    except PermissionError:
        raise HTTPException(status_code=401, detail="서명 불일치")
    event = await request.json()

    if is_already_processed(event["id"]):                 # 아래 4번
        return {"ok": True}

    background.add_task(handle_event, event)              # 무거운 처리는 뒤로 미루고
    return {"ok": True}                                   # 빨리 200 응답
```

**받는 쪽 규칙**
1. **서명 검증**: 진짜 그 서비스가 보낸 건지 확인
2. **빨리 응답**: 보통 몇 초 안에 2xx를 안 주면 실패로 보고 재전송해요 → 무거운 일은 백그라운드·작업 큐로
3. **중복 처리 방지**: 같은 이벤트가 여러 번 올 수 있어요
4. **순서를 믿지 않기**: 늦게 일어난 이벤트가 먼저 올 수 있어요

## 3. 서명 검증 (HMAC)

누구나 내 웹훅 주소로 가짜 요청을 보낼 수 있어요. 그래서 서비스는 **공유 비밀 키로 서명**을 만들어 헤더에 넣어 보내요.

```python
import hmac
import hashlib

WEBHOOK_SECRET = b"whsec_example"     # 서비스 설정 화면에서 발급, 실제로는 환경 변수

def make_signature(body: bytes, secret: bytes = WEBHOOK_SECRET) -> str:
    return hmac.new(secret, body, hashlib.sha256).hexdigest()

def verify_signature(body: bytes, received: str, secret: bytes = WEBHOOK_SECRET) -> None:
    expected = make_signature(body, secret)
    if not hmac.compare_digest(expected, received):      # == 대신 compare_digest (시간 차 공격 방지)
        raise PermissionError("서명 불일치")

body = b'{"id": "evt_1", "event": "paid", "order": 123}'
sig = make_signature(body)                     # 보내는 쪽(서비스)이 하는 일
verify_signature(body, sig)                    # 받는 쪽: 통과
try:
    verify_signature(b'{"order": 999}', sig)   # 내용이 바뀌면
except PermissionError as e:
    print(e)                                   # 서명 불일치
```

- 서명 방식(헤더 이름, 타임스탬프 포함 여부, 인코딩)은 **서비스마다 달라요** → 공식 문서대로. 공식 SDK에 검증 함수가 있으면 그걸 쓰세요
- 타임스탬프를 같이 서명하는 서비스는 **오래된 요청 거부**(재전송 공격 방지)도 해요
- JSON을 파싱했다가 다시 만들면 바이트가 달라져서 검증이 실패해요 → **받은 원본 bytes로 검증**

## 4. 중복 처리 방지 (멱등성)

```python
processed_ids: set[str] = set()    # 실제로는 DB 테이블 (이벤트 ID에 UNIQUE 제약)

def is_already_processed(event_id: str) -> bool:
    if event_id in processed_ids:
        return True
    processed_ids.add(event_id)
    return False

def handle_event(event: dict) -> None:
    print("처리:", event["id"])
```

## 5. 개발할 때: 로컬에서 웹훅 받기

외부 서비스는 내 컴퓨터의 `localhost`에 접근할 수 없어요.

- **터널 도구**: `ngrok http 8000`, Cloudflare Tunnel → 임시 공개 주소를 내 컴퓨터로 연결
- **서비스 CLI**: Stripe CLI처럼 로컬로 이벤트를 전달해 주는 도구를 제공하는 곳도 있어요
- **테스트용 수신기**: webhook.site에서 실제로 어떤 요청이 오는지 먼저 확인

## 6. 보내는 쪽 만들기 (내 서비스가 웹훅을 제공할 때)

```python
import hmac, hashlib, json
import httpx

def send_webhook(url: str, secret: bytes, event: dict) -> bool:
    body = json.dumps(event, ensure_ascii=False).encode()
    signature = hmac.new(secret, body, hashlib.sha256).hexdigest()
    try:
        r = httpx.post(url, content=body, timeout=5,
                       headers={"Content-Type": "application/json", "X-Signature": signature})
        return r.is_success
    except httpx.HTTPError:
        return False
    # 실패하면 작업 큐에서 간격을 늘려 가며 재전송 (1분, 5분, 30분 ...)
```

- 이벤트마다 **고유 ID**를 넣기 (받는 쪽 중복 처리용)
- 실패 시 재전송 + 계속 실패하면 비활성화·알림
- 받는 쪽 주소로 **내부망 주소(127.0.0.1 등)를 등록 못 하게** 막기 (SSRF 방지)

## 핵심 정리

| 받을 때 | 보낼 때 |
|---|---|
| 서명 검증 (원본 bytes, `compare_digest`) | 서명 붙이기 |
| 빠르게 2xx, 무거운 일은 백그라운드 | 타임아웃 짧게 |
| 이벤트 ID로 중복 방지 | 이벤트 ID 넣기 |
| 순서 믿지 않기 | 실패 시 재전송 |

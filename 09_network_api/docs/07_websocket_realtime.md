# WebSocket과 실시간 통신

## 1. HTTP의 한계

HTTP는 **클라이언트가 물어봐야만** 서버가 답해요. 채팅·알림·주식 시세처럼 **서버가 먼저 보내야** 하는 경우엔 방법이 필요해요.

| 방식 | 어떻게 | 방향 | 언제 |
|---|---|---|---|
| 폴링 | 몇 초마다 계속 요청 | 클 → 서 | 간단, 실시간성 낮아도 될 때 |
| **SSE** (Server-Sent Events) | HTTP 연결을 열어 두고 서버가 계속 흘려보냄 | 서 → 클 (한 방향) | 알림, 진행 상황, AI 답변 글자 단위 출력 |
| **WebSocket** | 연결 하나로 양쪽이 자유롭게 주고받음 | 양방향 | 채팅, 게임, 협업 편집 |

```
HTTP:       요청 → 응답 (끝)   요청 → 응답 (끝)
SSE:        요청 → 응답… 응답… 응답… (서버가 계속)
WebSocket:  연결 ⇄ 메시지 ⇄ 메시지 ⇄ … (양쪽 아무 때나)
```

## 2. WebSocket 서버·클라이언트 (websockets 라이브러리)

```bash
uv add websockets
```

**에코 서버 + 클라이언트**

```python
import asyncio
from websockets.asyncio.server import serve
from websockets.asyncio.client import connect

async def echo(websocket):
    async for message in websocket:              # 연결이 끊길 때까지 메시지 받기
        await websocket.send(f"받음: {message}")

async def main():
    async with serve(echo, "localhost", 8765):   # 서버 시작
        async with connect("ws://localhost:8765") as ws:   # 같은 프로그램에서 클라이언트로 접속
            await ws.send("안녕")
            print(await ws.recv())               # 받음: 안녕

asyncio.run(main())
```

실제로는 서버는 `await asyncio.Future()`(영원히 대기)로 계속 켜 두고, 클라이언트는 브라우저나 다른 프로그램이에요.

**채팅방: 모두에게 보내기**

```python
import asyncio
import json
from websockets.asyncio.server import serve, broadcast

CONNECTED = set()

async def chat(websocket):
    CONNECTED.add(websocket)
    try:
        async for raw in websocket:
            msg = json.loads(raw)
            broadcast(CONNECTED, json.dumps({"from": msg["name"], "text": msg["text"]},
                                            ensure_ascii=False))
    finally:
        CONNECTED.discard(websocket)             # 끊기면 꼭 제거

async def main():
    async with serve(chat, "0.0.0.0", 8765):
        await asyncio.Future()                   # 계속 실행

# asyncio.run(main())
```

**브라우저 쪽 (JavaScript)**

```html
<script>
  const ws = new WebSocket("ws://localhost:8765");
  ws.onmessage = (e) => console.log(JSON.parse(e.data));
  ws.onopen = () => ws.send(JSON.stringify({name: "철수", text: "안녕"}));
</script>
```

## 3. FastAPI에서 WebSocket

```python
from fastapi import FastAPI, WebSocket, WebSocketDisconnect

app = FastAPI()
clients: set[WebSocket] = set()

@app.websocket("/ws")
async def ws_endpoint(websocket: WebSocket):
    await websocket.accept()
    clients.add(websocket)
    try:
        while True:
            text = await websocket.receive_text()
            for c in list(clients):
                await c.send_text(text)
    except WebSocketDisconnect:
        clients.discard(websocket)
```

## 4. SSE: 서버 → 클라이언트 한 방향 스트리밍

일반 HTTP라서 WebSocket보다 간단하고, 프록시·방화벽에서도 잘 통과해요.

```python
import asyncio
from fastapi import FastAPI
from fastapi.responses import StreamingResponse

app = FastAPI()

@app.get("/progress")
async def progress():
    async def events():
        for pct in range(0, 101, 20):
            yield f"data: {pct}\n\n"             # SSE 형식: "data: 내용" + 빈 줄
            await asyncio.sleep(0.5)
    return StreamingResponse(events(), media_type="text/event-stream")
```

```html
<script>
  const es = new EventSource("/progress");
  es.onmessage = (e) => console.log("진행률", e.data);
</script>
```

> AI 챗봇이 답을 한 글자씩 보여 주는 것도 보통 SSE 방식이에요.

## 5. 실무에서 신경 쓸 것

| 문제 | 해결 |
|---|---|
| 연결이 조용히 끊김 | ping/pong으로 살아 있는지 확인 (websockets는 기본 지원) |
| 클라이언트 재접속 | 끊기면 몇 초 뒤 자동 재연결 (간격을 늘려 가며) |
| 메시지 형식 | JSON + `type` 필드로 종류 구분: `{"type": "chat", ...}` |
| 인증 | 연결 시 토큰 확인 (쿼리 파라미터나 첫 메시지) |
| 서버 여러 대 | 서버마다 연결이 따로라서, 서버끼리 메시지를 나누려면 Redis Pub/Sub 등 필요 (`09_message_queues.md`) |
| 보안 | 운영에서는 `wss://` (TLS) |

## 6. 선택 가이드

```
서버가 먼저 보낼 일이 있나?
 ├─ 아니오 → 그냥 HTTP API
 └─ 예 → 클라이언트도 자주 보내나?
          ├─ 예 (채팅, 게임) → WebSocket
          └─ 아니오 (알림, 진행률, AI 스트리밍) → SSE
          (몇 초~몇 분 지연이 괜찮으면 → 폴링이 가장 단순)
```

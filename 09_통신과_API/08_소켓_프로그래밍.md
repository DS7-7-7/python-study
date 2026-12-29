# 소켓 프로그래밍 기초 (socket)

HTTP, WebSocket, DB 연결 모두 결국 **소켓** 위에서 돌아가요. 실무에서 직접 쓸 일은 적지만, 원리를 알면 통신 오류를 이해하기 쉬워지고 IoT·게임·사내 장비 통신 같은 곳에서는 직접 쓰기도 해요.

## 1. 소켓이란

**네트워크 통신의 끝점(전화기)** 이에요. "IP 주소 + 포트"로 상대를 찾아 연결하고, 바이트를 주고받아요.

```
서버                                   클라이언트
socket()                               socket()
bind(주소, 포트)   ← 전화번호 등록
listen()          ← 전화 대기
accept()  ◀───── 연결 요청 ────────── connect(주소, 포트)
recv() / send() ◀──── 데이터 ────▶   send() / recv()
close()                                close()
```

## 2. TCP 에코 서버와 클라이언트

한 파일에서 서버를 스레드로 띄우고 클라이언트로 접속해 보는 예제예요.

```python
import socket
import threading

HOST, PORT = "127.0.0.1", 50007
ready = threading.Event()

def server():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:   # IPv4, TCP
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)    # 재실행 시 "Address already in use" 방지
        srv.bind((HOST, PORT))
        srv.listen()
        ready.set()
        conn, addr = srv.accept()                # 연결 올 때까지 대기
        with conn:
            print("서버: 접속", addr)
            while data := conn.recv(1024):       # 최대 1024바이트씩, 빈 bytes면 상대가 끊은 것
                conn.sendall(b"echo: " + data)

t = threading.Thread(target=server, daemon=True)
t.start()
ready.wait()

with socket.create_connection((HOST, PORT), timeout=5) as cli:     # 클라이언트
    cli.sendall("안녕".encode("utf-8"))           # 소켓은 bytes만 보냄
    print("클라이언트:", cli.recv(1024).decode("utf-8"))

t.join(timeout=1)
```

## 3. 가장 중요한 함정: 메시지 경계

TCP는 **바이트의 흐름**이에요. `send("안녕")`, `send("반가워")` 두 번 보내도, 받는 쪽 `recv`에는 `"안녕반가워"`가 한 번에 오거나, `"안녕반"` + `"가워"`처럼 쪼개져 올 수 있어요.

**해결: 메시지 경계를 직접 정하기**

```python
import struct
import socket

def send_msg(sock: socket.socket, data: bytes) -> None:
    sock.sendall(struct.pack("!I", len(data)) + data)   # 앞 4바이트에 길이를 붙여 보냄

def recv_exact(sock: socket.socket, n: int) -> bytes:
    buf = b""
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            raise ConnectionError("연결 끊김")
        buf += chunk
    return buf

def recv_msg(sock: socket.socket) -> bytes:
    (length,) = struct.unpack("!I", recv_exact(sock, 4))  # 길이 먼저 읽고
    return recv_exact(sock, length)                       # 그 길이만큼 정확히 읽기

a, b = socket.socketpair()          # 테스트용으로 연결된 소켓 한 쌍
send_msg(a, "첫 번째".encode())
send_msg(a, "두 번째 메시지".encode())
print(recv_msg(b).decode(), "/", recv_msg(b).decode())
a.close(); b.close()
```

다른 방법: 줄바꿈(`\n`)으로 구분 (텍스트 프로토콜, 예: Redis, SMTP), 또는 JSON 한 줄씩.

> HTTP, WebSocket 같은 프로토콜이 바로 이런 규칙을 정해 둔 거예요. 직접 소켓을 쓰면 이걸 스스로 정해야 해요.

## 4. 여러 클라이언트 동시에: asyncio 스트림

```python
import asyncio

async def handle(reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
    addr = writer.get_extra_info("peername")
    while line := await reader.readline():        # 줄 단위 프로토콜
        writer.write(b"echo: " + line)
        await writer.drain()
    writer.close()
    await writer.wait_closed()

async def main():
    server = await asyncio.start_server(handle, "127.0.0.1", 50008)
    async with server:
        reader, writer = await asyncio.open_connection("127.0.0.1", 50008)   # 테스트 클라이언트
        writer.write("안녕\n".encode())
        await writer.drain()
        print((await reader.readline()).decode().strip())   # echo: 안녕
        writer.close()
        await writer.wait_closed()

asyncio.run(main())
```

간단한 동기 서버는 표준 라이브러리 `socketserver.ThreadingTCPServer`로도 만들 수 있어요.

## 5. UDP

연결 없이 데이터 덩어리(datagram)를 보내요. 경계는 유지되지만 **도착·순서 보장이 없어요.**

```python
import socket

recv_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
recv_sock.bind(("127.0.0.1", 50009))
recv_sock.settimeout(2)

send_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
send_sock.sendto("핑".encode(), ("127.0.0.1", 50009))

data, addr = recv_sock.recvfrom(1024)
print(data.decode(), addr)
send_sock.close(); recv_sock.close()
```

## 6. 실무 팁

- **항상 타임아웃**: `sock.settimeout(5)` 또는 `create_connection(..., timeout=5)`
- `send` 대신 **`sendall`** (send는 일부만 보낼 수 있음)
- 문자열은 `encode()` / `decode()` (인코딩 문서 참고)
- 직접 프로토콜을 만들기 전에 **HTTP·WebSocket·MQTT 같은 기존 프로토콜로 되는지** 먼저 생각하기
- 포트 사용 확인: `netstat -an` / `lsof -i :8000` (Mac·Linux)
- 장비 통신(시리얼 포트)은 `pyserial`, IoT는 `paho-mqtt`(MQTT)를 많이 써요

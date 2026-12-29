# 네트워크 기초

API, 웹, 소켓 등 모든 통신의 바탕이에요. 코드를 쓰기 전에 "요청 하나가 어떻게 상대에게 도착하는지"를 그림으로 이해해 두면 오류를 만났을 때 원인을 훨씬 빨리 찾아요.

## 1. 요청 하나가 도착하기까지

`https://api.example.com:443/users?id=3` 을 요청하면:

```
1. DNS       api.example.com → 93.184.216.34      (이름을 주소로)
2. TCP 연결   내 컴퓨터:52731 ──▶ 93.184.216.34:443   (연결 수립)
3. TLS       암호화 약속 (인증서 확인)                (HTTPS일 때)
4. HTTP      GET /users?id=3  ──▶                   (요청)
             ◀── 200 OK + JSON                      (응답)
```

## 2. 주소 구조 (URL)

```
https://api.example.com:443/v1/users?id=3&sort=name#top
└─┬─┘   └──────┬──────┘ └┬┘└───┬───┘└──────┬──────┘└┬┘
scheme       host      port  path      query     fragment
```

```python
from urllib.parse import urlparse, parse_qs, urlencode

u = urlparse("https://api.example.com:443/v1/users?id=3&sort=name")
print(u.scheme, u.hostname, u.port, u.path)   # https api.example.com 443 /v1/users
print(parse_qs(u.query))                      # {'id': ['3'], 'sort': ['name']}
print(urlencode({"q": "파이썬 책", "page": 2})) # q=%ED%8C%8C...&page=2  (한글·공백은 인코딩)
```

## 3. IP 주소와 포트

- **IP 주소**: 컴퓨터의 주소. `192.168.0.10` (IPv4), `2001:db8::1` (IPv6)
- **포트**: 한 컴퓨터 안에서 어느 프로그램인지 (0~65535)

| 주소 | 의미 |
|---|---|
| `127.0.0.1` / `localhost` | 내 컴퓨터 자신 |
| `0.0.0.0` (서버가 듣는 주소) | 모든 네트워크에서 접속 허용 |
| `192.168.x.x`, `10.x.x.x` | 공유기 안쪽 사설 주소 (밖에서 직접 접속 불가) |

| 포트 | 보통 쓰는 곳 |
|---|---|
| 80 / 443 | HTTP / HTTPS |
| 22 | SSH |
| 5432 / 3306 | PostgreSQL / MySQL |
| 6379 | Redis |
| 8000, 8080, 5000 | 개발용 웹 서버 |

> 서버를 `127.0.0.1`로 띄우면 **내 컴퓨터에서만**, `0.0.0.0`으로 띄우면 **다른 기기에서도** 접속 가능해요. Docker 안의 서버가 접속이 안 되면 대부분 이 문제예요.

## 4. DNS: 이름 → 주소

```python
import socket

print(socket.gethostbyname("localhost"))    # 127.0.0.1
# socket.getaddrinfo("python.org", 443)     # 실제 주소들 (인터넷 필요)
```

```bash
nslookup python.org     # 명령줄로 확인
```

## 5. TCP vs UDP

| | TCP | UDP |
|---|---|---|
| 연결 | 먼저 연결을 맺음 | 그냥 보냄 |
| 신뢰성 | 순서 보장, 빠진 건 다시 보냄 | 보장 없음 (빠질 수 있음) |
| 속도 | 상대적으로 느림 | 빠름 |
| 쓰는 곳 | HTTP, 이메일, DB, 파일 전송 (대부분) | 실시간 게임, 영상 통화, DNS |

(HTTP/3은 UDP 위의 QUIC을 써요. 몰라도 파이썬 라이브러리가 알아서 처리해요.)

## 6. 계층으로 보기

```
애플리케이션   HTTP, WebSocket, gRPC, SMTP     ← 우리가 주로 다루는 곳
보안          TLS (HTTPS의 S)
전송          TCP / UDP                       ← socket 모듈
인터넷        IP
링크          Wi-Fi, 이더넷
```

## 7. HTTPS와 TLS

- 주고받는 내용을 **암호화**하고, 접속한 서버가 **진짜인지 인증서로 확인**해요
- 파이썬 라이브러리는 기본으로 인증서를 검사해요
- `verify=False` 같은 옵션으로 검사를 끄면 중간에서 가로채기가 가능해져요 → **운영 코드에서 끄지 않기**
- 회사 네트워크에서 인증서 오류가 나면, 끄는 대신 회사 인증서(CA)를 지정하는 방법을 쓰세요

## 8. 자주 만나는 오류와 의미

| 오류 | 의미 | 확인할 것 |
|---|---|---|
| `Name or service not known`, `getaddrinfo failed` | DNS 실패 | 주소 오타, 인터넷 연결 |
| `Connection refused` | 그 포트에서 듣는 프로그램이 없음 | 서버가 켜졌는지, 포트 번호 |
| `Timeout` | 응답이 안 옴 | 방화벽, 서버 과부하, 주소 |
| `SSL: CERTIFICATE_VERIFY_FAILED` | 인증서 확인 실패 | 시간 설정, 회사 프록시, 인증서 |
| `Address already in use` | 포트를 이미 다른 프로그램이 사용 | 이전 실행이 남아 있는지 |

## 9. 프록시, 방화벽, NAT

- **프록시**: 중간에서 요청을 대신 전달 (회사 네트워크). 환경 변수 `HTTPS_PROXY`를 대부분의 라이브러리가 따라요
- **방화벽**: 허용된 포트만 통과
- **NAT**: 공유기 안쪽 기기들이 공인 IP 하나를 같이 씀 → 집 컴퓨터에 밖에서 접속하려면 포트 포워딩이나 터널(ngrok 등)이 필요해요

## 핵심 정리

- URL = 프로토콜 + 호스트 + 포트 + 경로 + 쿼리
- DNS로 주소 찾고 → TCP 연결 → (TLS) → HTTP 요청/응답
- `127.0.0.1`은 나만, `0.0.0.0`은 모두
- 오류 메시지로 어느 단계에서 실패했는지 판단하기

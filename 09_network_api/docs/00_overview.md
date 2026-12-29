# 통신과 API: 개요

웹 백엔드, 자동화, AI 서비스 등 거의 모든 분야에서 공통으로 쓰이는 "프로그램끼리 대화하는 법"을 모았어요.

## 전체 지도

```
                         ┌─ 01 네트워크 기초 (IP, 포트, DNS, TCP, TLS) ─┐   ← 모든 것의 바탕
                         │                                              │
  내가 남의 API를 쓸 때    │   02 HTTP 클라이언트 → 03 인증 → 05 실무       │
  내가 API를 만들 때       │   04 API 설계 → 03 인증                       │
  상대가 먼저 알려 줄 때    │   06 웹훅 (서버 ↔ 서버)                       │
                         │   07 WebSocket·SSE (서버 ↔ 브라우저 실시간)    │
  서비스끼리 일 나눌 때     │   09 메시지 큐                                │
  다른 방식의 API          │   10 gRPC·GraphQL                            │
  원리를 바닥부터          │   08 소켓                                     │
                         └──────────────────────────────────────────────┘
```

## 파일 목록

| 파일 | 내용 | 중요도 |
|---|---|---|
| [01 네트워크 기초](01_network_basics.md) | URL 구조, IP·포트, DNS, TCP/UDP, HTTPS, 자주 보는 오류 | ★★★ |
| [02 HTTP 클라이언트 심화](02_http_client.md) | httpx, Client, 타임아웃, 오류 처리, 페이지네이션, 파일, async, 테스트 | ★★★ |
| [03 API 인증](03_api_auth.md) | API 키, Bearer 토큰, 토큰 갱신, JWT, OAuth2 | ★★★ |
| [04 API 설계](04_api_design.md) | REST 규칙, 상태 코드, 오류 형식, 목록 API, 버전, OpenAPI | ★★☆ |
| [05 API 사용 실무](05_api_in_practice.md) | 클라이언트 클래스, 재시도, 요청 제한, 캐싱, 응답 검증 | ★★☆ |
| [06 웹훅](06_webhooks.md) | 받기·보내기, HMAC 서명 검증, 중복 처리 | ★★☆ |
| [07 WebSocket과 실시간](07_websocket_realtime.md) | 폴링 vs SSE vs WebSocket, 채팅 서버, FastAPI | ★★☆ |
| [08 소켓 프로그래밍](08_sockets.md) | TCP·UDP, 메시지 경계, asyncio 스트림 | ★☆☆ |
| [09 메시지 큐](09_message_queues.md) | 작업 큐 vs Pub/Sub, Redis, Celery | ★☆☆ |
| [10 gRPC와 GraphQL](10_grpc_graphql.md) | REST와 비교, 기본 사용법, 선택 기준 | ★☆☆ |

## 추천 순서

1. **01 → 02 → 03**: 외부 API를 안정적으로 호출할 수 있게
2. **05**: 실제 서비스 API(날씨, 공공데이터, AI API 등) 하나 골라서 클라이언트 클래스 만들어 보기
3. **04**: FastAPI로 내 API 만들기 (`08_further_study/04_fields/02_web_backend.md`와 같이)
4. **06, 07**: 필요할 때 (결제 연동, 채팅·알림)
5. **08, 09, 10**: 원리가 궁금하거나 회사·프로젝트에서 쓰게 될 때

## 연습 과제 아이디어

- 공공데이터포털 API로 오늘 미세먼지 조회 → 나쁨이면 알림
- GitHub API로 내 저장소 목록과 별 개수 정리 (페이지네이션 연습)
- FastAPI로 가계부 REST API + 오류 형식 통일 + API 키 인증
- WebSocket으로 간단한 채팅방
- 가계부에 "지출 추가 시 웹훅 보내기" 기능 붙이기

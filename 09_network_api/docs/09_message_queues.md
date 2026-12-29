# 메시지 큐 (작업 큐, Pub/Sub)

## 1. 왜 필요한가

```
❌ 직접 호출                               ✅ 큐를 사이에 둠
웹 서버 ── 이메일 보내기(5초) ──▶ 완료     웹 서버 ── "이메일 보내 줘" ──▶ [큐] ──▶ 워커
사용자는 5초 기다림                         즉시 응답                          천천히 처리
워커가 죽으면 요청도 실패                   워커가 죽어도 큐에 남아 있음 → 나중에 처리
```

**장점**
- **비동기 처리**: 오래 걸리는 일(이메일, 이미지 변환, AI 처리, 리포트)을 뒤로 미룸
- **부하 완화**: 요청이 몰려도 큐에 쌓아 두고 처리 가능한 속도로
- **분리**: 보내는 쪽과 처리하는 쪽이 서로를 몰라도 됨
- **신뢰성**: 처리 실패 시 재시도

## 2. 두 가지 패턴

| 패턴 | 의미 | 예 |
|---|---|---|
| **작업 큐** (Point-to-Point) | 메시지 하나를 워커 **하나**가 처리 | 이메일 발송, 썸네일 생성 |
| **Pub/Sub** (발행/구독) | 메시지 하나를 구독자 **모두**가 받음 | "주문 완료" → 결제·재고·알림 서비스가 각각 반응 |

```
작업 큐:   생산자 ──▶ [■■■] ──▶ 워커1 (■)
                              ──▶ 워커2 (■)     하나씩 나눠 가짐

Pub/Sub:   발행자 ──▶ (주제) ──▶ 구독자A (■)
                             ──▶ 구독자B (■)     모두 같은 걸 받음
```

## 3. 원리: 파이썬 내장 queue로 체험

```python
import queue
import threading
import time

jobs: queue.Queue = queue.Queue()

def worker(name: str):
    while True:
        job = jobs.get()                 # 일이 올 때까지 대기
        if job is None:                  # 종료 신호
            jobs.task_done()
            break
        time.sleep(0.1)                  # 처리 중...
        print(f"{name} 처리: {job}")
        jobs.task_done()

workers = [threading.Thread(target=worker, args=(f"워커{i}",)) for i in range(2)]
for w in workers: w.start()

for i in range(5):
    jobs.put(f"이메일 #{i}")             # 생산자: 큐에 넣기만 하고 바로 다음 일

jobs.join()                              # 모두 처리될 때까지 대기
for _ in workers: jobs.put(None)
for w in workers: w.join()
```

이건 한 프로그램 안에서만 돼요. **여러 프로그램·서버 사이**에서 쓰려면 아래의 외부 메시지 브로커가 필요해요.

## 4. 도구 비교

| 도구 | 특징 | 언제 |
|---|---|---|
| **Redis** | 캐시 겸용, 리스트·Pub/Sub·Streams 지원, 설치 간단 | 작은~중간 규모, 이미 Redis를 쓸 때 |
| **RabbitMQ** | 전통적인 메시지 브로커, 라우팅 기능 풍부 | 작업 큐, 신뢰성 중요 |
| **Kafka** | 대용량 이벤트 로그, 메시지를 오래 보관·재생 | 대규모 데이터 파이프라인, 이벤트 스트리밍 |
| 클라우드 | AWS SQS·SNS, Google Pub/Sub | 서버 관리 없이 |

## 5. Redis로 해 보기

```bash
docker run -d -p 6379:6379 redis      # Redis 실행
uv add redis
```

**작업 큐 (리스트)**

```python
import json
import redis

r = redis.Redis(decode_responses=True)

# 생산자
r.lpush("jobs:email", json.dumps({"to": "a@example.com", "subject": "환영합니다"}))

# 워커 (별도 프로그램)
while True:
    _, raw = r.brpop("jobs:email")        # 비어 있으면 올 때까지 대기
    job = json.loads(raw)
    print("발송:", job["to"])
```

**Pub/Sub**

```python
import redis
r = redis.Redis(decode_responses=True)

# 구독자 (별도 프로그램)
p = r.pubsub()
p.subscribe("order:completed")
for msg in p.listen():
    if msg["type"] == "message":
        print("주문 완료 이벤트:", msg["data"])

# 발행자
r.publish("order:completed", '{"order_id": 123}')
```

> Redis Pub/Sub은 **구독자가 꺼져 있을 때 온 메시지는 사라져요.** 놓치면 안 되는 이벤트는 Redis Streams, RabbitMQ, Kafka를 쓰세요.

## 6. 파이썬 작업 큐 프레임워크

직접 워커 루프를 짜기보다 프레임워크를 쓰면 재시도·예약·모니터링이 들어 있어요.

| 도구 | 특징 |
|---|---|
| **Celery** | 가장 널리 쓰임. Redis/RabbitMQ 위에서 동작. 기능 많음 |
| RQ | Redis 기반, 단순 |
| arq, Dramatiq, Taskiq | async 친화, 가벼움 |

```python
# tasks.py (Celery)
from celery import Celery

app = Celery("tasks", broker="redis://localhost:6379/0")

@app.task(bind=True, max_retries=3, default_retry_delay=10)
def send_email(self, to: str, subject: str):
    try:
        ...  # 실제 발송
    except ConnectionError as e:
        raise self.retry(exc=e)
```

```bash
celery -A tasks worker --loglevel=info     # 워커 실행
```

```python
# 웹 서버 쪽
from tasks import send_email
send_email.delay("a@example.com", "환영합니다")   # 큐에 넣고 즉시 반환
```

## 7. 설계할 때 주의

- **메시지는 여러 번 올 수 있어요** (재시도 때문) → 처리는 **멱등하게** (`06_webhooks.md` 4번과 같은 원리)
- **순서 보장은 기본이 아니에요** → 순서가 중요하면 설계에 반영
- 메시지에는 **ID와 필요한 최소 정보**만 (큰 파일은 저장소에 두고 경로만)
- 계속 실패하는 메시지는 **Dead Letter Queue**로 빼서 나중에 확인
- 큐 길이·처리 시간·실패율을 모니터링

## 8. 언제 도입하나

- 사용자 요청 처리 중 **몇 초 이상** 걸리는 작업이 있다
- 외부 서비스 장애가 내 서비스 응답에 영향을 준다
- 같은 이벤트에 반응해야 하는 곳이 여러 군데다

작은 프로젝트라면 FastAPI의 `BackgroundTasks`로 시작하고, 필요해지면 큐로 옮기세요.

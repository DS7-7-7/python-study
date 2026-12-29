# 동시성 심화 (asyncio, 스레드, 프로세스)

## 1. 먼저 구분하기: 무엇이 느린가

| 느린 이유 | 예 | 도구 |
|---|---|---|
| **기다림 (I/O)** | 웹 요청, DB, 파일, API | `asyncio` 또는 스레드 |
| **계산 (CPU)** | 이미지 처리, 큰 수학 계산 | 프로세스 (`multiprocessing`) |

**GIL**: 일반 파이썬(CPython)은 한 번에 한 스레드만 파이썬 코드를 실행해요. 그래서 **스레드는 기다리는 일에만 효과**가 있고, 계산을 빠르게 하려면 프로세스를 써요.
(GIL을 없앤 **free-threaded 빌드**가 3.13에 실험적으로 나왔고 이후 버전에서 정식 지원으로 넘어가는 중이에요. 이 빌드에서는 스레드로도 계산 병렬화가 돼요. 아직은 라이브러리 호환성을 확인하고 써야 해요.)

## 2. asyncio 실전

**기본: 여러 작업을 동시에 기다리기**

```python
import asyncio
import time

async def fetch(name: str, delay: float) -> str:
    await asyncio.sleep(delay)            # 실제로는 네트워크 요청
    return f"{name} 완료"

async def main():
    start = time.perf_counter()
    results = await asyncio.gather(
        fetch("A", 1), fetch("B", 1), fetch("C", 1),
    )
    print(results, f"{time.perf_counter() - start:.1f}초")   # 3초가 아니라 약 1초

asyncio.run(main())
```

**TaskGroup (3.11+): 하나가 실패하면 나머지 자동 취소** ← 새 코드는 이걸 추천

```python
import asyncio

async def fetch(n):
    await asyncio.sleep(0.1)
    if n == 3:
        raise ValueError(f"{n}번 실패")
    return n

async def main():
    try:
        async with asyncio.TaskGroup() as tg:
            tasks = [tg.create_task(fetch(i)) for i in range(5)]
        print([t.result() for t in tasks])
    except* ValueError as eg:                  # 실패들은 ExceptionGroup으로 옴
        print("실패:", eg.exceptions)

asyncio.run(main())
```

**타임아웃**

```python
import asyncio

async def slow():
    await asyncio.sleep(10)

async def main():
    try:
        async with asyncio.timeout(1):         # 3.11+
            await slow()
    except TimeoutError:
        print("1초 초과, 포기")

asyncio.run(main())
```

**동시 실행 개수 제한 (서버에 너무 많이 보내지 않기)**

```python
import asyncio

sem = asyncio.Semaphore(3)                     # 동시에 최대 3개

async def fetch(i):
    async with sem:
        await asyncio.sleep(0.2)
        return i

async def main():
    results = await asyncio.gather(*(fetch(i) for i in range(10)))
    print(results)

asyncio.run(main())
```

**async 안에서 일반(동기) 함수 쓰기**

```python
import asyncio, time

def blocking_io():
    time.sleep(1)                              # ❌ async 안에서 그냥 부르면 전체가 멈춤
    return "done"

async def main():
    result = await asyncio.to_thread(blocking_io)   # ✅ 별도 스레드에서
    print(result)

asyncio.run(main())
```

**async 규칙**
- `async def` 함수는 `await`로 불러야 실행돼요 (그냥 부르면 코루틴 객체만 생김)
- async 함수 안에서 `time.sleep`, `requests.get` 같은 **블로킹 함수 금지** → `asyncio.sleep`, `httpx.AsyncClient`
- 한번 async를 쓰면 호출하는 쪽도 async가 돼요. 프로그램 전체 구조를 정하고 쓰세요.

## 3. 스레드: 기존 동기 코드를 그대로 병렬로

```python
from concurrent.futures import ThreadPoolExecutor, as_completed
import time

def download(url):
    time.sleep(0.5)                 # 네트워크 대기라고 가정
    return f"{url} OK"

urls = [f"https://example.com/{i}" for i in range(8)]

with ThreadPoolExecutor(max_workers=4) as ex:
    futures = {ex.submit(download, u): u for u in urls}
    for f in as_completed(futures):          # 끝나는 순서대로
        print(f.result())
```

**공유 데이터는 Lock으로**

```python
import threading

counter = 0
lock = threading.Lock()

def work():
    global counter
    for _ in range(100_000):
        with lock:                  # 동시에 고치면 값이 틀어짐
            counter += 1

threads = [threading.Thread(target=work) for _ in range(4)]
for t in threads: t.start()
for t in threads: t.join()
print(counter)                      # 400000
```

> 가능하면 공유 상태를 만들지 말고, **결과를 반환**받아서 모으는 방식(위 `as_completed`)이 안전해요.

## 4. 프로세스: 계산을 CPU 여러 개로

```python
from concurrent.futures import ProcessPoolExecutor

def heavy(n):
    return sum(i * i for i in range(n))

if __name__ == "__main__":          # 프로세스 사용 시 필수 (특히 Windows)
    with ProcessPoolExecutor() as ex:
        results = list(ex.map(heavy, [5_000_000] * 8))
    print(len(results))
```

- 프로세스끼리는 메모리를 공유하지 않아서 **데이터를 복사**해 주고받아요 → 데이터가 크면 오히려 느릴 수 있음
- 넘기는 함수·데이터는 pickle 가능해야 해요 (lambda 불가)

## 5. 선택 가이드

```
기다리는 일이 많다?
 ├─ 예 → 새로 짜는 코드, 동시 요청이 아주 많음 → asyncio
 │       기존 동기 코드 / 라이브러리가 동기 → ThreadPoolExecutor
 └─ 아니오(계산이 무겁다) → ProcessPoolExecutor
                          (numpy·pandas로 바꿀 수 있으면 그게 먼저)
```

| | asyncio | 스레드 | 프로세스 |
|---|---|---|---|
| 적합 | I/O, 수천 개 동시 연결 | I/O, 기존 코드 | CPU 계산 |
| 메모리 | 가장 적음 | 보통 | 많음 |
| 주의 | 블로킹 함수 금지 | 공유 데이터 Lock | 데이터 복사 비용, `__main__` 가드 |

## 6. 더 나아가기

- 웹 서버(FastAPI)는 내부적으로 asyncio를 써요 → `04_fields/02_web_backend.md`
- 작업 큐(오래 걸리는 작업을 백그라운드로): Celery, RQ, arq
- 여러 대 서버로 분산: Ray, Dask

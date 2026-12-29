# 동시성 선택 기준

| 상황 | 도구 |
|---|---|
| 네트워크·파일 대기 많음 (I/O) | `asyncio` 또는 `threading` |
| 계산이 무거움 (CPU) | `multiprocessing`, `concurrent.futures.ProcessPoolExecutor` |
| 간단하게 병렬 실행 | `concurrent.futures.ThreadPoolExecutor` |

```python
from concurrent.futures import ThreadPoolExecutor

with ThreadPoolExecutor(max_workers=4) as ex:
    results = list(ex.map(download, urls))
```
> 3.13부터 GIL 없는 free-threaded 빌드가 생겼고, 3.14에서 정식 지원 단계가 됨 → 스레드로도 CPU 병렬 처리가 가능해지는 중.

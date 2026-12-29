# 비동기 `async/await`

```python
import asyncio

async def fetch(n):
    await asyncio.sleep(1)
    return n

async def main():
    results = await asyncio.gather(fetch(1), fetch(2), fetch(3))
    print(results)       # 3초가 아니라 약 1초

asyncio.run(main())
```

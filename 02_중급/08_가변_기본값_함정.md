# ⚠️ 가변 기본값 함정

```python
def add(item, bucket=[]):       # ❌ 리스트가 호출마다 공유됨
    bucket.append(item)
    return bucket

def add(item, bucket=None):     # ✅ 올바른 방법
    if bucket is None:
        bucket = []
    bucket.append(item)
    return bucket
```

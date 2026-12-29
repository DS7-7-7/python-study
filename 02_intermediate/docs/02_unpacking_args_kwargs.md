# 언패킹과 `*args`, `**kwargs`

```python
a, b = b, a                  # 스왑
first, *rest = [1, 2, 3, 4]  # first=1, rest=[2, 3, 4]

def func(*args, **kwargs):
    print(args)    # 튜플
    print(kwargs)  # 딕셔너리

func(1, 2, x=3)
merged = {**dict1, **dict2}  # 딕셔너리 합치기 (또는 dict1 | dict2)
```

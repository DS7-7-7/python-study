# lambda와 내장 함수

```python
people = [("철수", 25), ("영희", 22)]
people.sort(key=lambda p: p[1])

list(map(str.upper, ["a", "b"]))
list(filter(lambda x: x > 0, [-1, 2, 3]))
list(zip(["a", "b"], [1, 2]))        # [('a', 1), ('b', 2)]
any([False, True]), all([True, True])
sorted(nums, reverse=True)
```

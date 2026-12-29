# 파일 입출력과 `with`

```python
with open("data.txt", "w", encoding="utf-8") as f:
    f.write("hello")

with open("data.txt", encoding="utf-8") as f:
    for line in f:
        print(line.strip())
```

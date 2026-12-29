# 클래스 메서드 종류

```python
class User:
    count = 0                        # 클래스 변수

    def __init__(self, name):        # 인스턴스 메서드
        self.name = name

    @classmethod
    def from_email(cls, email):      # 대체 생성자로 자주 씀
        return cls(email.split("@")[0])

    @staticmethod
    def is_valid(name):              # self/cls 필요 없는 유틸
        return len(name) > 0
```

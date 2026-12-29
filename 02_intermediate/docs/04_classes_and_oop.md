# 클래스와 객체지향

```python
class Animal:
    def __init__(self, name):
        self.name = name

    def speak(self):
        return "..."

    def __repr__(self):              # 매직 메서드
        return f"Animal({self.name!r})"

class Dog(Animal):                   # 상속
    def speak(self):
        return f"{self.name}: 멍멍"

d = Dog("바둑이")
print(d.speak())
```

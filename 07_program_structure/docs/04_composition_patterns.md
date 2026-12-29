# 부품을 조합하는 4가지 방식

| 방식 | 의미 | 예시 |
|---|---|---|
| **함수 → 함수 호출** | 함수 안에서 다른 함수를 부름 | `print_report()` 안에서 `format_won()` 호출 |
| **포함 (조합, has-a)** | 클래스가 다른 객체를 속성으로 가짐 | `ExpenseManager`가 `self.storage`를 가짐 |
| **상속 (is-a)** | 기존 클래스를 확장 | `class JsonStorage(BaseStorage):` |
| **주입 (의존성 주입)** | 필요한 객체를 밖에서 만들어서 넘겨줌 | `ExpenseManager(storage)` |

## 1. 함수 → 함수 호출

```python
def format_won(amount):
    return f"{amount:,}원"

def print_total(amounts):
    print("합계:", format_won(sum(amounts)))   # 함수 안에서 함수 사용
```

## 2. 포함 (has-a): "관리자는 저장소를 **가지고 있다**"

```python
class ExpenseManager:
    def __init__(self, storage):
        self.storage = storage      # 다른 객체를 속성으로 보관

    def add(self, ...):
        self.storage.save(...)      # 그 객체에게 일을 맡김 (위임)
```

## 3. 상속 (is-a): "JSON 저장소는 저장소**이다**"

```python
class JsonStorage(BaseStorage):
    ...
```

자세한 내용은 `06_class_inheritance.md` 참고.

## 4. 주입: 안에서 만들지 말고 밖에서 넘겨받기

```python
# ❌ 안에서 직접 생성 → 저장 방식을 바꾸려면 이 클래스를 고쳐야 함
class ExpenseManager:
    def __init__(self):
        self.storage = Storage("expenses.json")

# ✅ 밖에서 받기 → main에서 무엇을 넣을지 결정
class ExpenseManager:
    def __init__(self, storage):
        self.storage = storage
```

## 왜 "포함 + 주입"을 많이 쓰나

```python
# 나중에 저장 방식을 DB로 바꾸고 싶다면?
class DBStorage:
    def load(self): ...
    def save(self, expenses): ...

manager = ExpenseManager(DBStorage())   # main에서 이 한 줄만 바꾸면 끝
```

- `ExpenseManager` 코드는 **한 줄도 안 고쳐도** 돼요.
- 테스트할 때 진짜 파일 대신 `MemoryStorage()`를 넣으면 파일이 안 생겨서 편해요.
- 실무 격언: **"상속보다 조합을 우선하라 (Composition over Inheritance)"**

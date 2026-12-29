# 실행할 때 실제로 일어나는 흐름

```
python main.py
   │
   ├─ import 단계: storage, service, utils 파일을 읽어 클래스·함수를 "정의만" 해 둠
   │
   └─ if __name__ == "__main__": → main() 호출
         │
         ├─ Storage("expenses.json")         객체 생성
         ├─ ExpenseManager(storage)          → 내부에서 storage.load() 호출
         ├─ manager.add(...)                 → Expense(...) 생성 → storage.save() 호출
         └─ print_report(manager)            → manager.total() → format_won() 호출
```

## 꼭 알아둘 점

1. **import하면 정의만 되고 실행은 안 된다.**
   `def`, `class`는 "이런 게 있다"고 등록만 해요. 실제 동작은 `main()`이 호출될 때 시작돼요.

2. **`if __name__ == "__main__":`**
   - `python main.py`로 직접 실행하면 `__name__`이 `"__main__"` → `main()` 실행
   - 다른 파일이 `import main` 하면 `__name__`이 `"main"` → 실행 안 됨
   - 그래서 테스트 코드나 다른 모듈에서 안전하게 import할 수 있어요.

3. **모듈 최상단에 실행 코드를 두지 않기.**
   ```python
   # ❌ import만 해도 실행돼 버림
   manager = ExpenseManager(Storage("x.json"))
   manager.add("점심", 9000, "식비")

   # ✅ 함수 안에 넣고 main에서 호출
   def main():
       ...
   ```

4. **호출 스택**: `main()` → `print_report()` → `manager.total()` → … 처럼 함수가 함수를 부르고, 끝나면 거꾸로 돌아와요. 에러가 나면 traceback에 이 순서가 그대로 찍히니까 **맨 아래 줄부터** 읽으면 원인을 찾기 쉬워요.

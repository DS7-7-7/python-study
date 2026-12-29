# 에러 처리 전략

`try/except` 문법은 알아도, **어디서 잡고 어디서 던질지**가 실력이에요.

## 1. 두 가지 스타일: EAFP vs LBYL

```python
d = {"a": 1}

# LBYL (Look Before You Leap): 미리 확인
if "b" in d:
    value = d["b"]
else:
    value = 0

# EAFP (Easier to Ask Forgiveness than Permission): 일단 하고 실패하면 처리
try:
    value = d["b"]
except KeyError:
    value = 0
```

파이썬은 **EAFP**를 선호해요. 확인과 실행 사이에 상황이 바뀌는 문제(파일이 그 사이에 지워짐 등)도 없어요. 단, 간단한 경우엔 `d.get("b", 0)` 같은 전용 방법이 제일 좋아요.

## 2. 원칙 1: 좁게 잡기

```python
# ❌ 모든 오류를 삼킴 → 오타(NameError)까지 숨겨서 버그를 못 찾음
try:
    result = process(data)
except:
    pass

# ❌ Exception도 너무 넓음
try:
    result = process(data)
except Exception:
    result = None

# ✅ 예상한 오류만, 처리할 수 있는 곳에서
try:
    amount = int(user_input)
except ValueError:
    print("숫자를 입력하세요")
```

- `try` 블록은 **오류가 날 수 있는 줄만** 감싸기
- 처리 방법을 모르면 **잡지 말고 위로 올려 보내기**

## 3. 원칙 2: 어디서 잡나

```
cli.py (실행부)       ← 여기서 잡아서 사용자에게 친절한 메시지 + 종료 코드
   ▲
services.py          ← 보통 잡지 않음 (규칙 위반이면 던짐)
   ▲
repositories/        ← 저수준 오류(OSError, JSONDecodeError)를 앱 예외(StorageError)로 바꿔서 던짐
   ▲
models.py            ← 데이터 규칙 위반이면 ValidationError 던짐
```

- **아래층**: 원인에 맞는 예외로 **바꿔서 던지기** (`raise ... from e`)
- **중간층**: 대부분 그냥 통과
- **맨 위(진입점)**: 한 번에 잡아서 처리

```python
# repositories/json_repo.py
try:
    return json.loads(self.path.read_text(encoding="utf-8"))
except (OSError, json.JSONDecodeError) as e:
    raise StorageError(f"파일을 읽지 못했습니다: {self.path}") from e   # 원인 연결
```

## 4. 원칙 3: 앱 전용 예외 계층

```python
class AppError(Exception):
    """이 앱이 의도적으로 던지는 모든 예외의 부모"""

class ValidationError(AppError): ...
class NotFoundError(AppError): ...
class StorageError(AppError): ...

class ExternalServiceError(AppError):
    def __init__(self, service: str, status: int):
        super().__init__(f"{service} 응답 오류 ({status})")
        self.service = service
        self.status = status
```

```python
import sys

def main():
    try:
        run()
    except AppError as e:          # 예상한 오류 → 메시지만
        print(f"오류: {e}", file=sys.stderr)
        return 1
    # 예상 못 한 오류(버그)는 잡지 않음 → traceback이 보여서 고칠 수 있음
```

## 5. 원칙 4: 정리는 with / finally

```python
# 파일, 연결, 잠금은 오류가 나도 반드시 닫아야 함
with open("data.txt", encoding="utf-8") as f:     # ✅ 자동으로 닫힘
    data = f.read()

lock_acquired = acquire_lock()
try:
    do_work()
finally:
    release_lock()                                # 오류가 나도 실행
```

## 6. 원칙 5: 경계에서 검증하기

밖에서 들어오는 값(사용자 입력, 파일, API 응답)은 **들어오는 순간** 검증하고, 안쪽 코드는 검증된 값을 믿고 써요.

```python
def parse_amount(text: str) -> int:
    try:
        value = int(text.replace(",", ""))
    except ValueError:
        raise ValidationError(f"숫자가 아닙니다: {text!r}") from None
    if value <= 0:
        raise ValidationError("금액은 0보다 커야 합니다")
    return value
```

## 7. 재시도: 일시적인 오류

네트워크처럼 **잠깐 실패했다가 다시 되는** 오류는 몇 번 재시도해요. 간격을 점점 늘리는 게 핵심(지수 백오프).

```python
import time
import random

def retry(func, attempts=3, base_delay=0.5, retry_on=(ConnectionError, TimeoutError)):
    for i in range(attempts):
        try:
            return func()
        except retry_on:
            if i == attempts - 1:
                raise                                   # 마지막이면 포기하고 그대로 던짐
            delay = base_delay * 2 ** i + random.uniform(0, 0.1)   # 0.5, 1, 2초 ...
            time.sleep(delay)
```

> 실무에서는 `tenacity` 라이브러리를 많이 써요. **입력값 오류 같은 건 재시도해도 소용없으니** 재시도할 예외를 꼭 지정하세요.

## 8. 여러 오류를 모아서 알리기

```python
errors = []
for i, row in enumerate([{"amount": "100"}, {"amount": "abc"}, {"amount": "-5"}], 1):
    try:
        parse_amount(row["amount"])
    except ValidationError as e:
        errors.append(f"{i}행: {e}")

if errors:
    print("\n".join(errors))      # 첫 오류에서 멈추지 않고 전부 보여 주기
```

(여러 예외를 한꺼번에 던지려면 `ExceptionGroup` + `except*`)

## 9. 하지 말아야 할 것

| ❌ | 이유 | ✅ |
|---|---|---|
| `except: pass` | 버그를 숨김 | 좁게 잡고, 최소한 로그 |
| 오류 대신 `None`/`-1` 반환 | 호출한 쪽이 확인을 잊음 | 예외 던지기 |
| 예외로 일반 흐름 제어 (반복문 탈출 등) | 읽기 어려움 | `break`, `return` |
| `raise Exception("...")` | 구체적으로 잡을 수 없음 | 전용 예외 클래스 |
| 원인 버리기 `raise NewError()` | 디버깅 정보 사라짐 | `raise NewError() from e` |
| 오류 메시지에 비밀번호·토큰 | 로그로 새어 나감 | 민감 정보 제외 |

## 핵심 정리

1. 예상한 오류만, 처리할 수 있는 곳에서 **좁게** 잡기
2. 아래층은 **바꿔서 던지고**, 맨 위에서 **한 번에** 처리
3. 앱 전용 **예외 계층** 만들기
4. 자원 정리는 **with / finally**
5. 외부 입력은 **경계에서 검증**
6. 일시적 오류만 **재시도**

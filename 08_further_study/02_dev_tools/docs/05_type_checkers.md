# 타입 검사기 (mypy, pyright)

타입 힌트는 실행할 때 아무것도 검사하지 않아요. **타입 검사기**가 코드를 실행하지 않고 읽어서, 타입이 안 맞는 곳을 미리 찾아 줘요.

```python
def total(prices: list[int]) -> int:
    return sum(prices)

total(["1000", "2000"])     # 실행하면 TypeError... 검사기는 실행 전에 알려 줌
```

```
error: List item 0 has incompatible type "str"; expected "int"
```

## 1. 도구 선택

| 도구 | 특징 |
|---|---|
| **mypy** | 가장 오래된 표준 검사기. 명령줄에서 많이 씀 |
| **pyright** | 빠름. VS Code의 Pylance가 내부적으로 사용 → 편집기에서 빨간 줄로 보이는 게 이것 |

둘 다 좋아요. VS Code를 쓰면 이미 pyright 기반 검사를 보고 있는 거예요. CI에서 확실히 검사하려면 둘 중 하나를 명령줄로 돌려요.

## 2. 설치와 실행

```bash
uv add --dev mypy
mypy expense_app            # 패키지 검사

uv add --dev pyright
pyright
```

## 3. 설정

```toml
# pyproject.toml
[tool.mypy]
python_version = "3.12"
strict = true                     # 엄격 모드: 타입 없는 함수도 경고
ignore_missing_imports = true     # 타입 정보 없는 외부 라이브러리는 넘어가기

[tool.pyright]
typeCheckingMode = "standard"     # "basic" → "standard" → "strict"
```

VS Code에서는 설정 `python.analysis.typeCheckingMode`를 `"standard"`로 바꾸면 편집기에서 더 많이 잡아 줘요.

## 4. 단계적으로 도입하기

기존 코드에 한 번에 `strict`를 켜면 오류가 수백 개 나와요.

1. 기본 모드로 시작 → 진짜 버그부터 고치기
2. **새로 쓰는 코드**와 **핵심 모듈**(models, services)부터 타입 힌트 꼼꼼히
3. 익숙해지면 `strict` 켜기

## 5. 자주 보는 오류와 해결

**① None일 수 있는 값**

```python
def find(name: str) -> str | None: ...

user = find("철수")
print(user.upper())          # error: "None"에는 upper가 없음

if user is not None:         # ✅ 확인하고 쓰기 → 검사기가 str로 좁혀 줌
    print(user.upper())
```

**② 반환 타입 빠짐**

```python
def parse(s: str) -> int:
    if s.isdigit():
        return int(s)
    # error: Missing return statement → 다른 경우도 처리하거나 raise
    raise ValueError(s)
```

**③ 외부 라이브러리 타입 정보 없음**

```bash
uv add --dev types-requests     # 많은 라이브러리가 types-패키지명 으로 타입 정보 제공
```

**④ 정말 어쩔 수 없을 때**

```python
from typing import cast

value = cast(int, some_untyped_call())   # "이건 int라고 믿어" (검사 안 함)
x = risky()  # type: ignore[attr-defined]  ← 이 줄만 무시 (이유를 남기기)
```

> `cast`와 `type: ignore`가 많으면 타입 힌트의 의미가 사라져요. 최소한으로.

## 6. 런타임 검증과의 차이

| | 타입 검사기 | pydantic 등 런타임 검증 |
|---|---|---|
| 언제 | 실행 **전**, 코드를 읽어서 | 실행 **중**, 실제 값을 보고 |
| 무엇을 | 개발자의 실수 | 외부에서 들어오는 데이터 (사용자 입력, API, 파일) |

둘 다 필요해요. 코드 안은 검사기가, **밖에서 들어오는 값**은 런타임 검증이 지켜요.

## 7. CI에 넣기

```bash
ruff check . && ruff format --check . && mypy expense_app && pytest
```

이 한 줄이 통과해야 코드를 합치는 규칙을 만들면 품질이 꾸준히 유지돼요. (`04_fields/06_deployment.md`의 GitHub Actions 참고)

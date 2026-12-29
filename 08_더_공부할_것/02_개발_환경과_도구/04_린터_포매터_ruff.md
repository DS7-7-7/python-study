# 린터·포매터 (ruff)

| | 하는 일 | 예 |
|---|---|---|
| **포매터** | 코드 **모양**을 자동으로 통일 | 띄어쓰기, 줄바꿈, 따옴표 |
| **린터** | 버그 가능성·나쁜 습관을 **찾아서 알려 줌** | 안 쓰는 import, 정의 안 된 변수, `except:` 남용 |

예전엔 black(포매터) + flake8(린터) + isort(import 정렬)를 따로 썼는데, 지금은 **ruff 하나로** 다 되고 훨씬 빨라요.

## 1. 설치와 실행

```bash
uv add --dev ruff          # 또는 python -m pip install ruff

ruff check .               # 문제 찾기
ruff check . --fix         # 자동으로 고칠 수 있는 건 고치기
ruff format .              # 코드 모양 정리
ruff format . --check      # 정리가 필요한지만 확인 (CI에서 사용)
```

## 2. 무엇을 잡아 주나

```python
import os, sys                 # F401: sys를 안 씀 / E401: import 한 줄에 여러 개
def calc(x):
    try:
        return 10/x
    except:                    # E722: 맨 except는 모든 오류를 삼킴
        pass
    if x == None:              # E711: None 비교는 is
        print(undefined_name)  # F821: 정의 안 된 이름 → 실행 전에 버그 발견!
```

## 3. 설정 (pyproject.toml)

```toml
[tool.ruff]
line-length = 100
target-version = "py312"

[tool.ruff.lint]
select = [
    "E", "F",   # 기본 오류 (pycodestyle, pyflakes)
    "I",        # import 정렬
    "B",        # 흔한 버그 패턴 (bugbear)
    "UP",       # 최신 문법으로 업그레이드 제안
    "SIM",      # 더 간단하게 쓸 수 있는 코드
]
ignore = ["E501"]   # 줄 길이는 포매터에 맡김

[tool.ruff.format]
quote-style = "double"
```

> 처음엔 기본값으로 쓰다가, 하나씩 규칙을 늘려 가세요. 한 번에 다 켜면 경고가 수백 개 나와요.

## 4. 특정 줄만 예외 처리

```python
import some_module  # noqa: F401   ← 이 줄은 F401 무시 (이유를 주석으로 남기기)
```

## 5. 편집기 연동

- **VS Code**: "Ruff" 확장 설치 → 저장할 때 자동 정리
  ```json
  // .vscode/settings.json
  {
    "[python]": {
      "editor.defaultFormatter": "charliermarsh.ruff",
      "editor.formatOnSave": true,
      "editor.codeActionsOnSave": { "source.organizeImports": "explicit" }
    }
  }
  ```
- **PyCharm**: Ruff 플러그인

## 6. 커밋 전에 자동 검사: pre-commit

```bash
uv add --dev pre-commit
```

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.x.x            # 최신 버전으로 (pre-commit autoupdate)
    hooks:
      - id: ruff
        args: [--fix]
      - id: ruff-format
```

```bash
pre-commit install         # 이제 git commit 할 때마다 자동 실행
```

## 7. PEP 8: 파이썬 스타일 가이드 핵심

ruff가 대부분 잡아 주지만, 이름 짓기는 직접 지켜야 해요.

| 대상 | 규칙 | 예 |
|---|---|---|
| 변수, 함수, 모듈 | `snake_case` | `total_amount`, `load_data()` |
| 클래스 | `PascalCase` | `ExpenseService` |
| 상수 | `UPPER_SNAKE` | `MAX_SIZE` |
| 내부용 | 앞에 `_` | `_read()`, `_cache` |
| 들여쓰기 | 공백 4칸 | |
| 함수 이름 | 동사로 | `calculate_total()` ✅ `total()`은 속성처럼 보임 |
| bool 변수 | is/has/can | `is_valid`, `has_items` |

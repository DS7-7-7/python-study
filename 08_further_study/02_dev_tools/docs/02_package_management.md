# 패키지 관리 (pip, pyproject.toml)

## 1. pip 기본

```bash
python -m pip install requests            # 설치
python -m pip install "requests>=2.31"    # 버전 조건
python -m pip install -U requests         # 업그레이드
python -m pip uninstall requests
python -m pip list                        # 설치된 목록
python -m pip show requests               # 패키지 정보
```

> `pip` 대신 `python -m pip`을 쓰면 "어느 파이썬에 설치되는지" 헷갈릴 일이 없어요.

## 2. 의존성 목록: 옛날 방식 requirements.txt

```bash
python -m pip freeze > requirements.txt    # 현재 설치된 버전을 그대로 기록
python -m pip install -r requirements.txt  # 목록대로 설치
```

```text
# requirements.txt
requests==2.32.3
pydantic==2.10.4
```

아직 많이 보이지만, 새 프로젝트는 `pyproject.toml`을 쓰는 게 표준이에요.

## 3. pyproject.toml: 요즘 표준

프로젝트 정보, 의존성, 도구 설정을 **파일 하나에** 모아요.

```toml
[project]
name = "expense-app"
version = "0.1.0"
description = "간단한 가계부"
readme = "README.md"
requires-python = ">=3.12"
dependencies = [               # 실행에 필요한 패키지
    "httpx>=0.27",
    "pydantic>=2.0",
]

[project.optional-dependencies]  # 선택 기능: pip install "expense-app[excel]"
excel = ["openpyxl>=3.1"]

[dependency-groups]              # 개발할 때만 필요한 것 (uv가 사용)
dev = ["pytest>=8", "ruff", "mypy"]

[project.scripts]                # 설치하면 `expense` 명령어가 생김
expense = "expense_app.cli:main"

[build-system]                   # 패키지로 만들 때 쓸 빌드 도구
requires = ["hatchling"]
build-backend = "hatchling.build"

# ↓ 도구 설정도 여기에
[tool.ruff]
line-length = 100

[tool.pytest.ini_options]
testpaths = ["tests"]
```

## 4. 버전 지정 방법

| 표기 | 의미 |
|---|---|
| `requests` | 아무 버전 |
| `requests>=2.31` | 2.31 이상 |
| `requests>=2.31,<3` | 2.31 이상 3 미만 (메이저 변경 방지) |
| `requests~=2.31` | 2.31 이상, 2.x 안에서 |
| `requests==2.32.3` | 정확히 이 버전 |

**원칙**
- `pyproject.toml`에는 **범위**로 적기 (`>=2.31,<3`)
- **정확한 버전 고정은 lock 파일**이 담당 (`uv.lock`, `poetry.lock` 등) → 모든 컴퓨터에서 같은 버전 설치 보장
- 앱이면 lock 파일을 Git에 **올리고**, 라이브러리면 범위만 적어요

## 5. 내 프로젝트를 개발 모드로 설치

```bash
python -m pip install -e .        # editable 설치: 코드 고치면 바로 반영
uv sync                           # uv는 이걸 자동으로 해 줌
```

이러면 어디서든 `import expense_app`이 되고, `[project.scripts]`에 적은 `expense` 명령어도 생겨요.

## 6. 관리 도구 비교

| 도구 | 특징 |
|---|---|
| `pip` + `venv` | 기본 내장. lock 기능 없음 |
| **`uv`** | 빠름, lock 파일, 파이썬 버전 관리까지. 새 프로젝트 추천 |
| `poetry` | uv 이전에 많이 쓰던 올인원 도구 |
| `pipx` | 명령줄 도구(ruff, black 등)를 전역에 따로 설치 (uv의 `uv tool`과 비슷) |
| `conda` | 데이터 과학, 파이썬 아닌 라이브러리(C, CUDA)까지 관리 |

## 7. 의존성 관리 팁

- 패키지를 추가하기 전에 **표준 라이브러리로 되는지** 먼저 확인
- 마지막 업데이트가 오래된, 다운로드가 적은 패키지는 조심
- 보안 취약점 검사: `pip-audit` (`uvx pip-audit`)
- 정기적으로 업데이트하고 테스트 돌리기 (한꺼번에 몇 년치 올리면 고생해요)

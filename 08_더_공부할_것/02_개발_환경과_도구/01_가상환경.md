# 가상환경 (venv, uv)

## 1. 왜 필요한가

컴퓨터에 파이썬이 하나뿐이면, 프로젝트 A는 `pandas 2.x`, 프로젝트 B는 `pandas 1.x`가 필요할 때 충돌해요.
**가상환경 = 프로젝트마다 따로 쓰는 파이썬 + 패키지 공간**이에요.

```
컴퓨터
├── 프로젝트 A/.venv/   ← pandas 2.x
└── 프로젝트 B/.venv/   ← pandas 1.x
```

**규칙: 프로젝트마다 가상환경 하나. 전역 파이썬에 `pip install` 하지 않기.**

## 2. 기본 도구: venv (파이썬 내장)

```bash
cd my_project
python -m venv .venv                 # .venv 폴더에 가상환경 만들기

# 활성화 (켜기)
source .venv/bin/activate            # Mac / Linux
.venv\Scripts\activate               # Windows (cmd, PowerShell)

# 켜지면 프롬프트 앞에 (.venv)가 붙음
pip install requests                 # 이제 이 프로젝트에만 설치됨
python main.py

deactivate                           # 끄기
```

- `.venv` 폴더는 **Git에 올리지 않아요** (`.gitignore`에 추가). 다른 사람은 의존성 목록을 보고 새로 만들어요.
- VS Code는 `.venv`를 자동으로 찾아요. 안 되면 `Ctrl+Shift+P` → "Python: Select Interpreter"

## 3. 요즘 많이 쓰는 도구: uv

`uv`는 가상환경, 패키지 설치, 파이썬 버전 관리를 **한 번에, 아주 빠르게** 해 주는 도구예요. 새 프로젝트라면 uv로 시작하는 걸 추천해요.

**설치**

```bash
# Mac / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh
# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
# 또는 기존 파이썬으로
pip install uv
```

**프로젝트 시작부터 실행까지**

```bash
uv init expense-app          # 프로젝트 폴더 + pyproject.toml 생성
cd expense-app

uv add requests              # 패키지 추가 (pyproject.toml에 기록 + .venv 자동 생성·설치)
uv add --dev pytest ruff     # 개발용 패키지 (배포에는 안 들어감)
uv remove requests           # 제거

uv run python main.py        # 가상환경 활성화 없이 바로 실행
uv run pytest                # 도구 실행도 마찬가지

uv sync                      # 다른 컴퓨터에서 받았을 때: 목록대로 그대로 설치
```

**파이썬 버전 관리**

```bash
uv python install 3.13       # 파이썬 자체를 설치
uv python pin 3.13           # 이 프로젝트는 3.13 사용 (.python-version 파일 생성)
uvx ruff check .             # 설치 없이 도구 한 번 실행 (uv tool run의 줄임)
```

## 4. venv vs uv

| | venv + pip | uv |
|---|---|---|
| 설치 | 파이썬에 내장 | 따로 설치 |
| 속도 | 보통 | 매우 빠름 |
| 의존성 기록 | `requirements.txt` 직접 관리 | `pyproject.toml` + `uv.lock` 자동 |
| 파이썬 버전 관리 | 안 됨 (pyenv 등 별도) | 됨 |
| 추천 | 기본 원리 이해용, 회사 환경이 정해진 경우 | 새 프로젝트 |

> 원리는 같아요. uv도 결국 `.venv` 폴더를 만들어요. venv를 먼저 이해하면 uv가 무엇을 대신해 주는지 보여요.

## 5. 지금 어떤 파이썬을 쓰고 있는지 확인

```python
import sys
print(sys.executable)   # 실행 중인 파이썬 경로 → .venv 안이면 가상환경
print(sys.prefix != sys.base_prefix)   # True면 가상환경 안
```

```bash
which python      # Mac / Linux
where python      # Windows
```

## 6. 자주 겪는 문제

| 증상 | 원인 / 해결 |
|---|---|
| 설치했는데 `ModuleNotFoundError` | 다른 파이썬에 설치됨 → 가상환경 활성화 확인, `python -m pip install` 사용 |
| Windows에서 activate가 막힘 | PowerShell 실행 정책 → `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| VS Code가 패키지를 못 찾음 | 인터프리터를 `.venv`로 선택 |
| `pip` 와 `python` 버전이 다름 | 항상 `python -m pip ...` 형태로 쓰면 안전 |

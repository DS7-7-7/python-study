# 보안 기초

작은 개인 프로젝트라도 GitHub에 올리거나, 웹에 띄우거나, 다른 사람 데이터를 다루는 순간 필요해요.

## 1. 비밀 값 관리

비밀번호, API 키, DB 접속 정보는 **코드에 쓰지 않아요.**

```python
# ❌ GitHub에 올리는 순간 유출
API_KEY = "sk-abc123..."

# ✅ 환경 변수에서 읽기
import os
API_KEY = os.environ.get("MY_API_KEY")
if not API_KEY:
    raise RuntimeError("MY_API_KEY 환경 변수를 설정하세요")
```

로컬 개발에서는 `.env` 파일 + `python-dotenv`를 많이 써요.

```text
# .env  ← 반드시 .gitignore에 추가!
MY_API_KEY=sk-abc123...
```

```python
from dotenv import load_dotenv   # pip install python-dotenv
load_dotenv()                    # .env 내용을 환경 변수로 불러옴
```

- `.env.example`(값은 비운 예시)은 커밋해서 어떤 값이 필요한지 알려 주기
- 실수로 커밋했으면 **즉시 키를 폐기하고 새로 발급** (기록에서 지우는 것만으론 부족)
- 로그, 오류 메시지, 화면 출력에 비밀 값이 찍히지 않게

## 2. SQL 인젝션: 쿼리에 값을 직접 끼워 넣지 않기

```python
import sqlite3

conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE users (name TEXT, role TEXT)")
conn.execute("INSERT INTO users VALUES ('admin', 'admin'), ('철수', 'user')")

name = "x' OR '1'='1"            # 악의적인 입력

# ❌ 문자열로 조립 → 모든 사용자가 조회됨
rows = conn.execute(f"SELECT * FROM users WHERE name = '{name}'").fetchall()
print(len(rows))                 # 2  (뚫림)

# ✅ 매개변수 바인딩: 값은 항상 ?로 넘기기
rows = conn.execute("SELECT * FROM users WHERE name = ?", (name,)).fetchall()
print(len(rows))                 # 0
```

ORM(SQLAlchemy 등)을 쓰면 기본적으로 안전하지만, 직접 SQL 문자열을 만들 땐 항상 이 규칙.

## 3. 명령어 인젝션: shell=True 피하기

```python
import subprocess

filename = "report.txt; rm -rf ~"     # 악의적인 입력

# ❌ 셸이 ; 뒤를 별도 명령으로 실행
# subprocess.run(f"cat {filename}", shell=True)

# ✅ 리스트로 넘기면 filename 전체가 그냥 "파일 이름"으로 취급됨
subprocess.run(["cat", filename], check=False)
```

## 4. 위험한 함수

| 함수 | 위험 | 대안 |
|---|---|---|
| `eval(text)`, `exec(text)` | 입력이 코드로 실행됨 | 숫자면 `int()`, 리터럴이면 `ast.literal_eval()` |
| `pickle.load()` | 신뢰 못 하는 파일을 열면 임의 코드 실행 | 외부 데이터는 `json` |
| `yaml.load()` | 같은 문제 | `yaml.safe_load()` |
| `random` 으로 토큰·비밀번호 생성 | 예측 가능 | `secrets` 모듈 |

```python
import secrets, ast

token = secrets.token_urlsafe(32)          # 로그인 토큰, 초대 링크 등
code = f"{secrets.randbelow(1_000_000):06d}"   # 6자리 인증번호
print(ast.literal_eval("[1, 2, {'a': 3}]"))    # 안전한 리터럴 파싱
```

## 5. 비밀번호 저장: 절대 그대로 저장하지 않기

```python
import hashlib, secrets, hmac

def hash_password(password: str) -> tuple[bytes, bytes]:
    salt = secrets.token_bytes(16)                         # 사용자마다 다른 소금값
    digest = hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)
    return salt, digest

def verify_password(password: str, salt: bytes, digest: bytes) -> bool:
    check = hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)
    return hmac.compare_digest(check, digest)              # 시간 차 공격 방지 비교

salt, digest = hash_password("my-secret")
print(verify_password("my-secret", salt, digest))   # True
print(verify_password("wrong", salt, digest))       # False
```

- `md5`, `sha256` 한 번 돌리는 것만으로는 부족해요 (너무 빨라서 무차별 대입에 약함)
- 실무에서는 `argon2-cffi`나 `bcrypt` 라이브러리, 또는 웹 프레임워크 내장 기능 사용

## 6. 파일 경로: 사용자 입력으로 경로 만들 때

```python
from pathlib import Path

BASE = Path("uploads").resolve()

def safe_path(user_filename: str) -> Path:
    p = (BASE / user_filename).resolve()
    if not p.is_relative_to(BASE):                 # ../../etc/passwd 같은 탈출 차단
        raise ValueError("허용되지 않는 경로")
    return p

print(safe_path("photo.png"))
# safe_path("../../secret.txt")  → ValueError
```

## 7. 외부 입력은 모두 의심하기

- 사용자 입력, 파일, API 응답, URL 파라미터 → **경계에서 검증** (타입, 길이, 범위, 형식)
- 웹이라면: 출력할 때 HTML 이스케이프(템플릿 엔진이 대부분 자동), CSRF, CORS 설정
- 업로드 파일: 확장자만 믿지 말고 크기·형식 확인

## 8. 의존성 보안

```bash
uvx pip-audit           # 설치된 패키지의 알려진 취약점 검사
```

- 패키지 이름 오타 주의 (`requests` vs `reqeusts` 같은 가짜 패키지가 실제로 있어요)
- 오래 관리 안 된 패키지는 피하기
- 정기적으로 업데이트

## 9. 개인정보

- 꼭 필요한 정보만 모으고, 필요 없어지면 지우기
- 로그에 이름, 전화번호, 주민번호 등을 남기지 않기 (마스킹)
- 한국에서 서비스한다면 개인정보 보호법 기본 내용은 알아두기

## 체크리스트

- [ ] 코드·Git에 비밀 값 없음 (`.env`는 `.gitignore`)
- [ ] SQL은 매개변수 바인딩
- [ ] `subprocess`는 리스트 + `shell=False`
- [ ] `eval`, `pickle`(외부 데이터), `yaml.load` 안 씀
- [ ] 토큰은 `secrets`, 비밀번호는 해시
- [ ] 외부 입력 검증
- [ ] `pip-audit` 통과

# 배포 (Docker, CI, 서버)

"내 컴퓨터에서는 되는데..."를 없애고, 코드를 다른 사람·서버가 쓸 수 있게 만드는 단계예요.

## 1. 무엇을 배포하나

| 만든 것 | 배포 방법 |
|---|---|
| 명령줄 도구, 라이브러리 | PyPI에 패키지로 올리기 (`uv build`, `uv publish`) |
| 개인용 자동화 스크립트 | 내 컴퓨터 스케줄러, 또는 GitHub Actions |
| 웹 서비스 (FastAPI 등) | Docker 이미지 → 클라우드 서버 |
| 데이터 대시보드 | Streamlit Community Cloud 등 |

## 2. Docker: 실행 환경을 통째로 포장

"파이썬 버전 + 패키지 + 코드"를 **이미지** 하나로 묶어서, 어디서든 똑같이 실행해요.

```dockerfile
# Dockerfile
FROM python:3.13-slim

WORKDIR /app

# 의존성 먼저 (코드가 바뀌어도 이 단계는 캐시 재사용 → 빌드 빨라짐)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# 비밀 값은 이미지에 넣지 않고, 실행할 때 환경 변수로
ENV PYTHONUNBUFFERED=1
EXPOSE 8000
CMD ["fastapi", "run", "app.py", "--port", "8000"]
```

```text
# .dockerignore  (이미지에 넣지 않을 것)
.venv
__pycache__
.git
.env
data/
```

```bash
docker build -t expense-api .
docker run -p 8000:8000 -e MY_API_KEY=... expense-api
```

**여러 컨테이너 함께 (앱 + DB)**: `docker compose`

```yaml
# compose.yaml
services:
  api:
    build: .
    ports: ["8000:8000"]
    environment:
      DATABASE_URL: postgresql+psycopg://app:secret@db/expenses
    depends_on: [db]
  db:
    image: postgres:17
    environment:
      POSTGRES_USER: app
      POSTGRES_PASSWORD: secret
      POSTGRES_DB: expenses
    volumes: ["pgdata:/var/lib/postgresql/data"]
volumes:
  pgdata:
```

```bash
docker compose up
```

## 3. CI: 코드를 올릴 때마다 자동 검사 (GitHub Actions)

```yaml
# .github/workflows/ci.yml
name: CI
on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4          # 액션 버전은 최신 확인
      - uses: actions/setup-python@v5
        with:
          python-version: "3.13"
      - run: pip install -r requirements.txt pytest ruff mypy
      - run: ruff check .
      - run: ruff format --check .
      - run: mypy expense_app
      - run: pytest
```

GitHub에 push하면 자동으로 실행되고, 실패하면 Pull Request에 ❌가 떠요. **"검사 통과한 코드만 main에 합친다"**는 규칙을 만들 수 있어요.

**CD (자동 배포)**: 테스트 통과 후 → Docker 이미지 빌드 → 서버에 자동 반영. CI에 단계를 이어 붙이는 방식이에요.

## 4. 어디에 올리나

| 종류 | 예 | 특징 |
|---|---|---|
| PaaS (쉬움) | Render, Railway, Fly.io | GitHub 연결하면 자동 배포. 처음 해 보기 좋음 |
| 컨테이너 서비스 | Google Cloud Run, AWS App Runner | Docker 이미지를 올리면 알아서 실행·확장 |
| 가상 서버 (VPS) | AWS EC2, 네이버 클라우드, Oracle Cloud | 자유도 높음, 직접 관리할 게 많음 |
| 서버리스 함수 | AWS Lambda | 요청 있을 때만 실행, 짧은 작업 |

> 무료 요금제 조건과 가격은 자주 바뀌니 각 서비스 공식 페이지를 확인하세요.

## 5. 운영 체크리스트

- [ ] 비밀 값은 환경 변수 / 서비스의 비밀 값 관리 기능으로
- [ ] `DEBUG` 꺼짐, 로그 레벨 `INFO`
- [ ] 로그는 표준 출력으로 (플랫폼이 수집)
- [ ] 헬스 체크 엔드포인트 (`GET /health` → 200)
- [ ] 의존성 버전 고정 (lock 파일 또는 `requirements.txt`)
- [ ] DB 백업
- [ ] 오류 알림 (Sentry 등)
- [ ] HTTPS (대부분 플랫폼이 자동 제공)

## 6. 공부 순서

1. Git + GitHub (`02_dev_tools/08_git.md`)
2. GitHub Actions로 테스트 자동화
3. Docker 기초: 이미지, 컨테이너, Dockerfile, 포트, 볼륨, 환경 변수
4. PaaS에 FastAPI 앱 하나 올려 보기
5. docker compose로 앱 + DB
6. 리눅스 기초 명령어, 네트워크 기초 (도메인, HTTPS, 포트)

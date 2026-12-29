# 로깅 (logging)

`print`는 개발 중 잠깐 확인용이고, 프로그램이 **돌아가는 동안 남길 기록**은 `logging`을 써요.

| | print | logging |
|---|---|---|
| 중요도 구분 | 없음 | DEBUG / INFO / WARNING / ERROR / CRITICAL |
| 끄고 켜기 | 코드를 지워야 함 | 레벨 설정 하나로 |
| 출력 위치 | 화면 | 화면, 파일, 원격 서버 등 동시에 |
| 시간·위치 정보 | 직접 써야 함 | 자동 |

## 1. 기본 사용

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)-8s %(name)s: %(message)s",
)

logger = logging.getLogger(__name__)     # 모듈마다 이렇게 하나씩

logger.debug("자세한 내부 정보")           # INFO 레벨이라 안 보임
logger.info("서버 시작: 포트 %d", 8000)
logger.warning("디스크 80%% 사용")
logger.error("파일 저장 실패")
```

```
2026-12-29 16:00:00,123 INFO     __main__: 서버 시작: 포트 8000
```

## 2. 레벨 선택 기준

| 레벨 | 언제 | 예 |
|---|---|---|
| `DEBUG` | 개발 중 자세한 흐름 | "캐시에서 3건 읽음" |
| `INFO` | 정상적인 주요 사건 | "사용자 로그인", "작업 완료" |
| `WARNING` | 문제는 아니지만 주의 | "설정 없음, 기본값 사용" |
| `ERROR` | 기능 하나가 실패 | "결제 요청 실패" |
| `CRITICAL` | 프로그램 전체가 위험 | "DB 연결 불가" |

운영 환경은 보통 `INFO` 또는 `WARNING`, 문제 조사할 때만 `DEBUG`로 내려요.

## 3. 규칙

**① 설정은 진입점에서 한 번만**

```python
# cli.py (main 안에서)
logging.basicConfig(level=settings.log_level)

# 다른 모듈은 logger만 가져다 씀
logger = logging.getLogger(__name__)
```

라이브러리를 만들 때는 `basicConfig`를 **절대 부르지 마세요**. 사용하는 쪽이 정해요.

**② 메시지는 % 방식으로 넘기기**

```python
logger.debug("사용자 %s, 금액 %d", name, amount)    # ✅ 레벨이 꺼져 있으면 문자열을 아예 안 만듦
logger.debug(f"사용자 {name}, 금액 {amount}")        # 동작은 하지만 항상 문자열을 만듦
```

**③ 예외는 `logger.exception`**

```python
import logging
logger = logging.getLogger(__name__)

try:
    1 / 0
except ZeroDivisionError:
    logger.exception("계산 실패")     # ERROR 레벨 + traceback 자동 포함
```

**④ 비밀번호, 토큰, 개인정보는 로그에 남기지 않기**

## 4. 파일로 남기기 + 화면 동시 출력

```python
import logging
from logging.handlers import RotatingFileHandler

logger = logging.getLogger("expense_app")
logger.setLevel(logging.DEBUG)

console = logging.StreamHandler()
console.setLevel(logging.INFO)                       # 화면에는 INFO 이상

file = RotatingFileHandler(
    "app.log", maxBytes=1_000_000, backupCount=3,    # 1MB 넘으면 새 파일, 최대 3개 보관
    encoding="utf-8",
)
file.setLevel(logging.DEBUG)                         # 파일에는 전부

fmt = logging.Formatter("%(asctime)s %(levelname)s %(name)s:%(lineno)d %(message)s")
console.setFormatter(fmt)
file.setFormatter(fmt)

logger.addHandler(console)
logger.addHandler(file)
```

```
logger ──┬── StreamHandler (INFO↑)  → 화면
         └── RotatingFileHandler (DEBUG↑) → app.log, app.log.1, ...
```

## 5. 설정을 dict로 한 번에 (규모가 커지면)

```python
import logging.config

logging.config.dictConfig({
    "version": 1,
    "formatters": {"simple": {"format": "%(asctime)s %(levelname)s %(name)s: %(message)s"}},
    "handlers": {
        "console": {"class": "logging.StreamHandler", "formatter": "simple", "level": "INFO"},
    },
    "loggers": {
        "expense_app": {"level": "DEBUG", "handlers": ["console"]},
        "httpx": {"level": "WARNING"},          # 외부 라이브러리 로그는 줄이기
    },
})
```

## 6. logger 이름의 계층 구조

`getLogger(__name__)`을 쓰면 이름이 `expense_app.services`, `expense_app.repositories.json_repo`처럼 패키지 구조를 따라가요. 그래서 `expense_app` logger 하나만 설정하면 **하위 모듈 전체**에 적용돼요.

## 7. 더 나아가기

- **구조화 로그(JSON)**: 서버 로그를 검색·분석 도구로 보낼 때. `structlog` 라이브러리
- **loguru**: 설정 없이 바로 쓰는 간편한 대안 라이브러리
- 서버에서는 로그를 파일 대신 **표준 출력**으로 내보내고, 수집은 Docker·클라우드가 맡는 방식이 많아요

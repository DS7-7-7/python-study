# 더 공부할 것: 로드맵

앞의 01~07 폴더가 **문법과 프로그램 구조**였다면, 여기는 실제로 프로그램을 만들고 관리하는 데 필요한 나머지예요.

## 1순위: 문법 보충 (`01_syntax_extra/`)

| 파일 | 왜 필요한가 |
|---|---|
| [01 가변·불변과 복사](01_syntax_extra/docs/01_mutability_and_copy.md) | `b = a` 후 `b`를 고쳤더니 `a`도 바뀌는 버그의 원인 |
| [02 정규표현식](01_syntax_extra/docs/02_regex.md) | 문자열 패턴 찾기·검사 |
| [03 날짜와 시간](01_syntax_extra/docs/03_datetime.md) | 날짜 계산, 시간대 |
| [04 JSON과 CSV](01_syntax_extra/docs/04_json_and_csv.md) | 데이터 저장·교환 기본 형식 |
| [05 문자열 인코딩](01_syntax_extra/docs/05_string_encoding.md) | 한글 깨짐의 원인 |
| [06 제너레이터 심화](01_syntax_extra/docs/06_advanced_generators.md) | 큰 데이터 파이프라인, `yield from`, `itertools` |
| [07 functools 심화](01_syntax_extra/docs/07_functools.md) | 캐싱, `singledispatch`, `partial` |
| [08 타입 힌트 심화](01_syntax_extra/docs/08_advanced_type_hints.md) | 제네릭, 오버로드, 타입 좁히기 |

## 2순위: 개발 환경과 도구 (`02_dev_tools/`) ← 실무 필수

| 파일 | 내용 |
|---|---|
| [01 가상환경](02_dev_tools/docs/01_virtual_environments.md) | venv, uv |
| [02 패키지 관리](02_dev_tools/docs/02_package_management.md) | pip, pyproject.toml, 버전 고정 |
| [03 테스트](02_dev_tools/docs/03_testing_pytest.md) | pytest, fixture, mock, 커버리지 |
| [04 린터·포매터](02_dev_tools/docs/04_linting_ruff.md) | ruff, PEP 8, pre-commit |
| [05 타입 검사기](02_dev_tools/docs/05_type_checkers.md) | mypy, pyright |
| [06 디버깅](02_dev_tools/docs/06_debugging.md) | traceback 읽기, breakpoint, VS Code 디버거 |
| [07 로깅](02_dev_tools/docs/07_logging.md) | logging 레벨, 파일 저장, 설정 |
| [08 Git](02_dev_tools/docs/08_git.md) | 버전 관리, 브랜치, .gitignore |
| [09 GitHub에 올리기](02_dev_tools/docs/09_github_upload.md) | SSH 키 등록, 첫 업로드, rejected·충돌 해결, 최신 버전으로 교체 |

## 3순위: 설계 심화 (`03_design/`)

| 파일 | 내용 |
|---|---|
| [01 에러 처리 전략](03_design/docs/01_error_handling.md) | 어디서 잡고 던질지, 예외 계층, 재시도 |
| [02 디자인 패턴](03_design/docs/02_design_patterns.md) | 전략, 팩토리, 옵저버, 어댑터 (파이썬식) |
| [03 SOLID 원칙](03_design/docs/03_solid.md) | 모듈 분리의 이론적 근거 |
| [04 자료구조와 알고리즘](03_design/docs/04_data_structures_algorithms.md) | 시간 복잡도, 자료형별 속도, 기본 알고리즘 |
| [05 성능 측정](03_design/docs/05_performance.md) | timeit, cProfile, 최적화 순서 |
| [06 동시성 심화](03_design/docs/06_concurrency.md) | asyncio TaskGroup·timeout, 스레드, 프로세스 |
| [07 보안 기초](03_design/docs/07_security.md) | 비밀 값, SQL 인젝션, 비밀번호 해시 |

## 4순위: 분야별 (`04_fields/`) ← 하고 싶은 방향 하나 고르기

| 파일 | 방향 |
|---|---|
| [01 데이터 분석](04_fields/docs/01_data_analysis.md) | numpy, pandas, 시각화 |
| [02 웹 백엔드](04_fields/docs/02_web_backend.md) | HTTP, FastAPI, pydantic |
| [03 데이터베이스](04_fields/docs/03_databases.md) | SQL, sqlite3, SQLAlchemy |
| [04 자동화와 크롤링](04_fields/docs/04_automation_scraping.md) | 파일·엑셀 자동화, BeautifulSoup, Playwright |
| [05 AI·머신러닝](04_fields/docs/05_ai_ml.md) | scikit-learn, PyTorch, LLM API |
| [06 배포](04_fields/docs/06_deployment.md) | Docker, GitHub Actions, 클라우드 |

## 추천 순서

```
① 1순위 중 01(복사), 03(날짜), 04(JSON·CSV), 02(정규식)   ← 바로 쓸 일이 많음
② 2순위 01~04 + 08 (가상환경, 패키지, pytest, ruff, Git)  ← "제대로 된 프로젝트" 갖추기
③ 2순위 06~07 (디버깅, 로깅)                              ← 혼자 문제 해결
④ 4순위에서 분야 하나 골라 작은 프로젝트 완성              ← 문법이 손에 붙는 단계
⑤ 3순위는 프로젝트가 커져서 필요해질 때
```

> **가장 중요한 건 ④번이에요.** 문서를 다 읽고 시작하려 하지 말고, 작은 프로젝트를 만들면서 막히는 부분을 찾아 읽는 방식이 훨씬 빨리 늘어요.

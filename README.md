# 파이썬 문법 정리 (초급 → 고급)

> 기준: Python 3.15 (2026년 10월 출시, 현재 최신 안정 버전)


## 🟢 초급: 기본기
- [변수와 기본 자료형](01_basic/docs/01_variables_and_types.md)
- [문자열 다루기 (f-string 필수)](01_basic/docs/02_strings_and_fstring.md)
- [컬렉션 4종](01_basic/docs/03_collections.md)
- [조건문과 반복문](01_basic/docs/04_conditionals_and_loops.md)
- [함수](01_basic/docs/05_functions.md)
- [예외 처리](01_basic/docs/06_exceptions.md)
- [연산자와 비교](01_basic/docs/07_operators_and_comparison.md)
- [슬라이싱](01_basic/docs/08_slicing.md)
- [삼항 연산자 / 자주 쓰는 문자열 메서드](01_basic/docs/09_ternary_and_string_methods.md)
- [for-else, while-else](01_basic/docs/10_for_else_while_else.md)
- [스크립트 진입점](01_basic/docs/11_script_entry_point.md)

## 🟡 중급: 파이썬답게 쓰기
- [컴프리헨션](02_intermediate/docs/01_comprehensions.md)
- [언패킹과 `*args`, `**kwargs`](02_intermediate/docs/02_unpacking_args_kwargs.md)
- [lambda와 내장 함수](02_intermediate/docs/03_lambda_and_builtins.md)
- [클래스와 객체지향](02_intermediate/docs/04_classes_and_oop.md)
- [파일 입출력과 `with`](02_intermediate/docs/05_file_io_and_with.md)
- [모듈 import](02_intermediate/docs/06_modules_and_import.md)
- [함수 인자 고급: `/`, `*`](02_intermediate/docs/07_advanced_function_arguments.md)
- [⚠️ 가변 기본값 함정](02_intermediate/docs/08_mutable_default_trap.md)
- [스코프: global, nonlocal, 클로저](02_intermediate/docs/09_scope_and_closures.md)
- [f-string 디버그 출력](02_intermediate/docs/10_fstring_debugging.md)
- [예외 심화: 사용자 정의 예외, raise from, assert](02_intermediate/docs/11_advanced_exceptions.md)
- [enum](02_intermediate/docs/12_enum.md)
- [자주 쓰는 표준 라이브러리](02_intermediate/docs/13_standard_library.md)

## 🔴 고급: 실무·라이브러리 수준
- [데코레이터](03_advanced/docs/01_decorators.md)
- [제너레이터 (메모리 절약)](03_advanced/docs/02_generators.md)
- [컨텍스트 매니저 직접 만들기](03_advanced/docs/03_context_managers.md)
- [타입 힌트](03_advanced/docs/04_type_hints.md)
- [dataclass](03_advanced/docs/05_dataclass.md)
- [구조적 패턴 매칭 `match` (3.10+)](03_advanced/docs/06_pattern_matching.md)
- [비동기 `async/await`](03_advanced/docs/07_async_await.md)
- [그 밖에 알아두면 좋은 것](03_advanced/docs/08_other_features.md)
- [클래스 메서드 종류](03_advanced/docs/09_class_and_static_methods.md)
- [매직 메서드 (연산자 오버로딩)](03_advanced/docs/10_magic_methods.md)
- [이터레이터 프로토콜](03_advanced/docs/11_iterator_protocol.md)
- [`__slots__`](03_advanced/docs/12_slots.md)
- [타입 힌트 심화](03_advanced/docs/13_advanced_type_hints.md)
- [예외 그룹 `except*` (3.11+)](03_advanced/docs/14_exception_groups.md)
- [동시성 선택 기준](03_advanced/docs/15_concurrency_choices.md)
- [맛보기: 디스크립터와 메타클래스](03_advanced/docs/16_descriptors_and_metaclasses.md)

## 🧩 프로그램 구조 (함수·클래스 조합)
- [역할 나누기](07_program_structure/docs/01_dividing_roles.md)
- [부품 하나씩 만들기](07_program_structure/docs/02_building_components.md)
- [실행 흐름](07_program_structure/docs/03_execution_flow.md)
- [조합하는 4가지 방식](07_program_structure/docs/04_composition_patterns.md)
- [직접 짤 때 순서](07_program_structure/docs/05_how_to_build.md)
- [클래스 상속](07_program_structure/docs/06_class_inheritance.md)
- [모듈 분리: 데이터층·저장층·서비스층·config](07_program_structure/docs/07_module_separation.md)
- [예제: 가계부 프로그램 (실행 가능한 코드)](07_program_structure/code/expense_example/README.md)

## 📚 더 공부할 것
- [로드맵 (여기부터 보기)](08_further_study/00_roadmap.md)

### 문법 보충
- [가변/불변, 참조, copy와 deepcopy](08_further_study/01_syntax_extra/docs/01_mutability_and_copy.md)
- [정규표현식 (`re`)](08_further_study/01_syntax_extra/docs/02_regex.md)
- [날짜와 시간 (`datetime`, `zoneinfo`)](08_further_study/01_syntax_extra/docs/03_datetime.md)
- [JSON과 CSV 다루기](08_further_study/01_syntax_extra/docs/04_json_and_csv.md)
- [문자열 인코딩 (`str`과 `bytes`, UTF-8)](08_further_study/01_syntax_extra/docs/05_string_encoding.md)
- [제너레이터 심화](08_further_study/01_syntax_extra/docs/06_advanced_generators.md)
- [`functools` 심화](08_further_study/01_syntax_extra/docs/07_functools.md)
- [타입 힌트 심화](08_further_study/01_syntax_extra/docs/08_advanced_type_hints.md)

### 개발 환경과 도구
- [가상환경 (venv, uv)](08_further_study/02_dev_tools/docs/01_virtual_environments.md)
- [패키지 관리 (pip, pyproject.toml)](08_further_study/02_dev_tools/docs/02_package_management.md)
- [테스트 (pytest)](08_further_study/02_dev_tools/docs/03_testing_pytest.md)
- [린터·포매터 (ruff)](08_further_study/02_dev_tools/docs/04_linting_ruff.md)
- [타입 검사기 (mypy, pyright)](08_further_study/02_dev_tools/docs/05_type_checkers.md)
- [디버깅](08_further_study/02_dev_tools/docs/06_debugging.md)
- [로깅 (logging)](08_further_study/02_dev_tools/docs/07_logging.md)
- [Git (버전 관리)](08_further_study/02_dev_tools/docs/08_git.md)
- [GitHub에 올리기 (Windows, SSH)](08_further_study/02_dev_tools/docs/09_github_upload.md)

### 설계 심화
- [에러 처리 전략](08_further_study/03_design/docs/01_error_handling.md)
- [디자인 패턴 (파이썬식)](08_further_study/03_design/docs/02_design_patterns.md)
- [SOLID 원칙](08_further_study/03_design/docs/03_solid.md)
- [자료구조와 알고리즘 기초](08_further_study/03_design/docs/04_data_structures_algorithms.md)
- [성능 측정과 최적화](08_further_study/03_design/docs/05_performance.md)
- [동시성 심화 (asyncio, 스레드, 프로세스)](08_further_study/03_design/docs/06_concurrency.md)
- [보안 기초](08_further_study/03_design/docs/07_security.md)

### 분야별
- [데이터 분석 (numpy, pandas, 시각화)](08_further_study/04_fields/docs/01_data_analysis.md)
- [웹 백엔드 (HTTP, FastAPI, pydantic)](08_further_study/04_fields/docs/02_web_backend.md)
- [데이터베이스 (SQL, sqlite3, SQLAlchemy)](08_further_study/04_fields/docs/03_databases.md)
- [자동화와 크롤링](08_further_study/04_fields/docs/04_automation_scraping.md)
- [AI·머신러닝](08_further_study/04_fields/docs/05_ai_ml.md)
- [배포 (Docker, CI, 서버)](08_further_study/04_fields/docs/06_deployment.md)

## 🌐 통신과 API
- [통신과 API: 개요](09_network_api/docs/00_overview.md)
- [네트워크 기초](09_network_api/docs/01_network_basics.md)
- [HTTP 클라이언트 심화 (httpx, requests)](09_network_api/docs/02_http_client.md)
- [API 인증 (API 키, Bearer 토큰, OAuth2, JWT)](09_network_api/docs/03_api_auth.md)
- [API 설계 (REST)](09_network_api/docs/04_api_design.md)
- [외부 API 사용 실무](09_network_api/docs/05_api_in_practice.md)
- [웹훅 (Webhook)](09_network_api/docs/06_webhooks.md)
- [WebSocket과 실시간 통신](09_network_api/docs/07_websocket_realtime.md)
- [소켓 프로그래밍 기초 (socket)](09_network_api/docs/08_sockets.md)
- [메시지 큐 (작업 큐, Pub/Sub)](09_network_api/docs/09_message_queues.md)
- [gRPC와 GraphQL: REST 말고 다른 API 방식](09_network_api/docs/10_grpc_graphql.md)

## 기타
- [✨ 최신 문법 (3.12 ~ 3.15)](04_latest_syntax/docs/01_python_3.12_to_3.15.md)
- [⌨️ 명령줄 인자 (`--옵션`)](05_cli_arguments/docs/01_cli_arguments.md)
- [공부 순서 추천](06_study_order.md)

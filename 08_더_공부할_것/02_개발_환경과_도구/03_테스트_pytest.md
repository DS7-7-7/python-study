# 테스트 (pytest)

앞에서 `unittest`로 맛보기를 했어요. 실무에서는 대부분 **pytest**를 써요. 더 짧고, 기능이 많아요.

```bash
uv add --dev pytest pytest-cov      # 또는 python -m pip install pytest pytest-cov
```

## 1. 기본: 그냥 assert

```python
# calc.py
def add(a, b):
    return a + b

def divide(a, b):
    if b == 0:
        raise ValueError("0으로 나눌 수 없음")
    return a / b
```

```python
# tests/test_calc.py
import pytest
from calc import add, divide

def test_add():
    assert add(1, 2) == 3

def test_divide():
    assert divide(10, 4) == 2.5

def test_divide_by_zero():
    with pytest.raises(ValueError, match="0으로"):
        divide(1, 0)

def test_float():
    assert 0.1 + 0.2 == pytest.approx(0.3)     # 소수 오차 무시
```

```bash
pytest                  # tests/ 안의 test_*.py 안의 test_* 함수를 전부 실행
pytest -v               # 자세히
pytest -k divide        # 이름에 divide 들어간 것만
pytest -x               # 처음 실패하면 멈춤
pytest --lf             # 지난번 실패한 것만 다시
```

**규칙**: 파일 이름 `test_*.py`, 함수 이름 `test_*`, 클래스 이름 `Test*`

## 2. fixture: 테스트 준비물 재사용

```python
import pytest
from expense_app.repositories import MemoryExpenseRepository
from expense_app.services import ExpenseService

@pytest.fixture
def service():                         # 함수 이름 = fixture 이름
    return ExpenseService(MemoryExpenseRepository())

def test_total(service):               # 인자 이름으로 자동 주입
    service.add_expense("점심", 9000, "식비")
    assert service.total() == 9000

def test_empty(service):               # 테스트마다 새로 만들어짐 → 서로 영향 없음
    assert service.total() == 0
```

**정리(teardown)가 필요하면 `yield`**

```python
@pytest.fixture
def db():
    conn = connect_test_db()
    yield conn          # 여기서 테스트 실행
    conn.close()        # 테스트 끝나면 정리
```

여러 테스트 파일에서 같이 쓰는 fixture는 `tests/conftest.py`에 두면 import 없이 쓸 수 있어요.

## 3. 내장 fixture

```python
def test_save_file(tmp_path):                  # 임시 폴더 (테스트 끝나면 자동 삭제)
    f = tmp_path / "data.json"
    f.write_text("[]", encoding="utf-8")
    assert f.exists()

def test_env(monkeypatch):                     # 환경 변수·함수 임시 교체
    monkeypatch.setenv("EXPENSE_STORAGE", "memory")
    import os
    assert os.environ["EXPENSE_STORAGE"] == "memory"

def test_output(capsys):                       # print 출력 잡기
    print("안녕")
    assert capsys.readouterr().out == "안녕\n"
```

## 4. parametrize: 같은 테스트를 여러 입력으로

```python
import pytest

@pytest.mark.parametrize("a, b, expected", [
    (1, 2, 3),
    (0, 0, 0),
    (-1, 1, 0),
])
def test_add(a, b, expected):
    assert a + b == expected
```

## 5. 가짜 객체 (mock)

외부 API, 현재 시각처럼 **테스트할 때마다 달라지는 것**은 가짜로 바꿔요.

```python
from unittest.mock import Mock

def get_weather(client):
    data = client.get("/weather")
    return f"{data['temp']}도"

def test_weather():
    fake = Mock()
    fake.get.return_value = {"temp": 3}
    assert get_weather(fake) == "3도"
    fake.get.assert_called_once_with("/weather")
```

> 앞의 모듈 분리 문서처럼 **의존성을 주입받게 설계**하면, mock 대신 `MemoryRepository` 같은 간단한 가짜 클래스를 넣으면 돼서 훨씬 편해요.

## 6. 커버리지: 코드의 몇 %가 테스트되나

```bash
pytest --cov=expense_app --cov-report=term-missing
```

```
Name                       Stmts   Miss  Cover   Missing
expense_app/services.py       20      2    90%   31-32
```

> 100%가 목표는 아니에요. **핵심 로직(서비스, 모델)은 높게**, 단순한 출력 코드는 낮아도 괜찮아요.

## 7. 무엇을 테스트하나

| 종류 | 대상 | 비율 |
|---|---|---|
| 단위 테스트 | 함수·클래스 하나 (모델, 서비스) | 가장 많이 |
| 통합 테스트 | 실제 파일·DB와 함께 (JsonRepository + tmp_path) | 적당히 |
| E2E 테스트 | 프로그램 전체 (`main(["report"])`) | 조금 |

**좋은 테스트**
- 이름만 봐도 무엇을 확인하는지 안다: `test_negative_amount_raises_error`
- 하나의 테스트는 하나만 확인한다
- 정상 경우 + **경계값**(0, 빈 리스트) + **오류 경우**를 다 확인
- 다른 테스트 순서에 영향받지 않는다

## 8. pyproject.toml 설정

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "-v"
```

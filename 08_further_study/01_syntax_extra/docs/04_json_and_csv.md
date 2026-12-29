# JSON과 CSV 다루기

데이터를 파일로 저장하거나 다른 프로그램과 주고받을 때 가장 많이 쓰는 두 형식이에요.

| | JSON | CSV |
|---|---|---|
| 모양 | 중첩 가능한 객체 `{"a": [1, 2]}` | 표 (행과 열) |
| 잘 맞는 데이터 | 설정, API 응답, 계층 구조 | 엑셀 같은 표 데이터 |
| 파이썬 모듈 | `json` | `csv` |

## 1. JSON 기본

```python
import json

data = {"name": "철수", "age": 25, "tags": ["python", "ai"], "active": True}

# 파이썬 → JSON 문자열
s = json.dumps(data, ensure_ascii=False, indent=2)   # 한글 그대로, 보기 좋게
print(s)

# JSON 문자열 → 파이썬
back = json.loads(s)
print(back["tags"][0])        # python
```

| 파이썬 | JSON |
|---|---|
| `dict` | object `{}` |
| `list`, `tuple` | array `[]` |
| `str` | string |
| `int`, `float` | number |
| `True` / `False` / `None` | `true` / `false` / `null` |

## 2. JSON 파일 읽고 쓰기

```python
import json
from pathlib import Path

path = Path("user.json")
data = {"name": "철수", "scores": [90, 85]}

# 쓰기
with path.open("w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

# 읽기
with path.open(encoding="utf-8") as f:
    loaded = json.load(f)

# 짧게: pathlib 사용
path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
loaded = json.loads(path.read_text(encoding="utf-8"))
path.unlink()   # 예제 파일 정리
```

> `dump`/`load`는 **파일**, `dumps`/`loads`는 **문자열** (s = string)

## 3. JSON으로 바로 못 바꾸는 것

`datetime`, `set`, 직접 만든 클래스는 그대로 저장 못 해요.

```python
import json
from dataclasses import dataclass, asdict
from datetime import date

@dataclass
class Expense:
    item: str
    amount: int
    spent_on: date

e = Expense("점심", 9000, date(2026, 12, 29))

# 방법 1: dict로 바꾸고, 특수 타입은 default 함수로 처리
def to_json_value(obj):
    if isinstance(obj, date):
        return obj.isoformat()
    raise TypeError(f"{type(obj)}는 JSON으로 바꿀 수 없음")

s = json.dumps(asdict(e), default=to_json_value, ensure_ascii=False)
print(s)    # {"item": "점심", "amount": 9000, "spent_on": "2026-12-29"}

# 읽을 때는 직접 되돌리기
d = json.loads(s)
e2 = Expense(d["item"], d["amount"], date.fromisoformat(d["spent_on"]))
```

> 규모가 커지면 `pydantic`이 검증·변환을 자동으로 해 줘요 (웹 백엔드 문서 참고).

## 4. CSV 읽기

```python
import csv
from pathlib import Path

Path("sales.csv").write_text("name,price,qty\n사과,1000,3\n배,2000,1\n", encoding="utf-8")

# 딕셔너리로 읽기 (첫 줄을 헤더로 사용) → 가장 추천
with open("sales.csv", newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        print(row["name"], int(row["price"]) * int(row["qty"]))   # 값은 전부 문자열!

# 리스트로 읽기
with open("sales.csv", newline="", encoding="utf-8") as f:
    reader = csv.reader(f)
    header = next(reader)
    rows = list(reader)
print(header, rows)
```

## 5. CSV 쓰기

```python
import csv

rows = [
    {"name": "사과", "price": 1000},
    {"name": "배, 신고", "price": 2000},    # 쉼표가 있어도 csv 모듈이 알아서 따옴표 처리
]

with open("out.csv", "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=["name", "price"])
    writer.writeheader()
    writer.writerows(rows)
```

**CSV 주의점**
- 열 때 항상 `newline=""` (안 하면 Windows에서 빈 줄이 끼어요)
- **엑셀에서 열 파일은 `encoding="utf-8-sig"`** → 한글이 안 깨져요
- 읽은 값은 모두 **문자열** → `int()`, `float()`로 변환 필요
- `split(",")`로 직접 나누지 마세요. 값 안의 쉼표·따옴표 처리가 깨져요

## 6. 그 밖의 형식

| 형식 | 모듈 | 용도 |
|---|---|---|
| TOML | `tomllib` (읽기 전용, 3.11+) | 설정 파일, `pyproject.toml` |
| YAML | `pyyaml` (외부) | 설정 파일, Docker·CI 설정 |
| Excel | `openpyxl` (외부) | `.xlsx` 읽고 쓰기 |
| 대용량 표 | `pandas` (외부) | `pd.read_csv()`, 분석까지 |

```python
import tomllib

cfg = tomllib.loads('[app]\nname = "가계부"\ndebug = true\n')
print(cfg["app"]["name"])
```

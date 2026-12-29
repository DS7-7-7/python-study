# ✨ 최신 문법 (3.12 ~ 3.15)

Python 3.15의 주요 변화: lazy import, `frozendict`·`sentinel` 내장 타입, 기본 인코딩 UTF-8 전환, 컴프리헨션 안 언패킹 등.

```python
# 3.15: lazy import (실제로 쓸 때 로딩 → 시작 속도 개선)
lazy import json
lazy from pathlib import Path
# 주의: 모듈 최상단에서만 가능 (함수·클래스·try 안에서는 SyntaxError)

# 3.15: 기존 import를 한꺼번에 lazy로
__lazy_modules__ = ["json", "pathlib"]
import json      # lazy
import os        # 그대로 즉시 로딩

# 3.15: 컴프리헨션 안에서 언패킹 (리스트 평탄화가 쉬워짐)
lists = [[1, 2], [3, 4], [5]]
[*L for L in lists]                # [1, 2, 3, 4, 5]
{*s for s in [{1, 2}, {2, 3}]}     # {1, 2, 3}
{**d for d in [{"a": 1}, {"b": 2}]}  # {'a': 1, 'b': 2}

# 3.15: frozendict (수정 불가 딕셔너리, 해시 가능 → dict 키로도 사용 가능)
cfg = frozendict(host="localhost", port=8080)
# cfg["port"] = 9000  → TypeError
# 3.15: sentinel 내장 타입 → "값 없음"을 None과 구분하는 고유 값 만들 때 사용

# 3.14: 괄호 없이 여러 예외 잡기 (as 없을 때)
try:
    ...
except ValueError, TypeError:
    ...

# 3.14: t-string (템플릿 문자열, 안전한 SQL/HTML 처리용)
template = t"Hello {name}"

# 3.12: f-string 안에서 같은 따옴표 중첩 가능
print(f"{user["name"]}")
```

- `lazy import`: 이름을 처음 사용할 때까지 모듈 로딩을 미룸. 무거운 라이브러리를 많이 쓰는 CLI 도구·앱에서 체감 효과가 큼.

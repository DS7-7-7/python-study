# 정규표현식 (`re`)

문자열에서 **패턴**을 찾고, 검사하고, 바꾸는 도구예요. 이메일·전화번호 검사, 로그에서 값 뽑기 등에 써요.

## 1. 기본 함수

```python
import re

text = "주문번호 A-123, A-456 / 문의 010-1234-5678"

re.search(r"\d+", text)            # 처음 찾은 것 하나 (Match 객체 또는 None)
re.findall(r"A-\d+", text)         # ['A-123', 'A-456']  모두 리스트로
re.sub(r"\d", "*", "010-1234")     # '***-****'  바꾸기
re.split(r"[,/]\s*", "a, b/ c")    # ['a', 'b', 'c']
re.fullmatch(r"\d{3}", "123")      # 문자열 전체가 패턴과 일치하는지 (검증용)
```

> 패턴 앞에 `r"..."`(raw string)를 붙이세요. 안 붙이면 `\d`, `\b` 같은 역슬래시가 엉뚱하게 해석돼요.

## 2. 자주 쓰는 패턴 문법

| 패턴 | 의미 | 예 |
|---|---|---|
| `.` | 아무 글자 하나 (줄바꿈 제외) | `a.c` → abc, a1c |
| `\d` / `\D` | 숫자 / 숫자 아님 | `\d{4}` → 2026 |
| `\w` / `\W` | 글자·숫자·_ (한글 포함) / 아님 | `\w+` → 단어 |
| `\s` / `\S` | 공백 / 공백 아님 | |
| `[abc]` / `[^abc]` | 셋 중 하나 / 셋 다 아님 | `[가-힣]` → 한글 한 글자 |
| `*` `+` `?` | 0개 이상 / 1개 이상 / 0~1개 | `\d+` |
| `{n}` `{n,m}` | 정확히 n개 / n~m개 | `\d{3,4}` |
| `^` `$` | 문자열 시작 / 끝 | `^\d+$` |
| `\b` | 단어 경계 | `\bcat\b` |
| `(...)` | 그룹 (뽑아내기) | `(\d+)-(\d+)` |
| `(?P<name>...)` | 이름 붙인 그룹 | |
| `a|b` | a 또는 b | `jpg|png` |

## 3. 그룹으로 값 뽑기

```python
import re

m = re.search(r"(\d{3})-(\d{4})-(\d{4})", "연락처: 010-1234-5678")
if m:
    print(m.group(0))   # 010-1234-5678 (전체)
    print(m.group(1))   # 010
    print(m.groups())   # ('010', '1234', '5678')

# 이름 붙인 그룹: 읽기 쉬움
log = "2026-12-29 15:30:01 ERROR disk full"
m = re.match(r"(?P<date>\S+) (?P<time>\S+) (?P<level>\w+) (?P<msg>.*)", log)
print(m["level"], m["msg"])        # ERROR disk full
print(m.groupdict())               # {'date': ..., 'time': ..., 'level': ..., 'msg': ...}
```

## 4. 여러 번 쓰는 패턴은 compile

```python
import re

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")

for s in ["me@test.com", "wrong@", "a.b+c@mail.co.kr"]:
    print(s, bool(EMAIL.fullmatch(s)))
```

## 5. 플래그

```python
import re

re.findall(r"python", "Python python", flags=re.IGNORECASE)   # 대소문자 무시
re.findall(r"^\w+", "a\nb\nc", flags=re.MULTILINE)            # ^가 줄마다 적용 → ['a','b','c']
re.search(r"a.b", "a\nb", flags=re.DOTALL)                    # .이 줄바꿈도 포함
```

## 6. 탐욕적(greedy) vs 최소(lazy) 매칭

```python
import re

html = "<b>굵게</b> 그리고 <b>또</b>"
re.findall(r"<b>.*</b>", html)    # ['<b>굵게</b> 그리고 <b>또</b>']  최대한 길게
re.findall(r"<b>.*?</b>", html)   # ['<b>굵게</b>', '<b>또</b>']     ? 붙이면 최소로
```

## 7. sub에 함수 쓰기

```python
import re

def mask(m):
    return m.group(1) + "-****-" + m.group(3)

print(re.sub(r"(\d{3})-(\d{4})-(\d{4})", mask, "010-1234-5678"))   # 010-****-5678
```

## 8. 주의할 점

- **HTML·JSON 파싱에 정규식 쓰지 않기** → `BeautifulSoup`, `json` 사용
- 이메일 같은 복잡한 형식은 **완벽한 정규식이 없어요.** 대략 검사하고, 실제로는 인증 메일 등으로 확인
- 간단한 건 문자열 메서드가 더 빠르고 읽기 쉬워요: `s.startswith()`, `"x" in s`, `s.split()`
- 패턴 연습: [regex101.com](https://regex101.com) (Python 모드 선택)

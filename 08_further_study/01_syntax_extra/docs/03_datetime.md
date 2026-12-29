# 날짜와 시간 (`datetime`, `zoneinfo`)

## 1. 기본 타입

| 타입 | 의미 | 예 |
|---|---|---|
| `date` | 날짜만 | 2026-12-29 |
| `time` | 시각만 | 15:30:00 |
| `datetime` | 날짜 + 시각 | 2026-12-29 15:30:00 |
| `timedelta` | 기간 (차이) | 3일 2시간 |

```python
from datetime import date, datetime, timedelta

today = date.today()
now = datetime.now()
d = date(2026, 12, 25)
dt = datetime(2026, 12, 25, 18, 30)

print(d.year, d.month, d.day, d.weekday())   # weekday(): 월=0 ... 일=6
```

## 2. 날짜 계산

```python
from datetime import date, datetime, timedelta

d = date(2026, 12, 29)
print(d + timedelta(days=3))          # 2027-01-01
print(d - timedelta(weeks=1))         # 2026-12-22

diff = date(2027, 1, 1) - d           # 결과는 timedelta
print(diff.days)                      # 3

start = datetime(2026, 12, 29, 9, 0)
end = datetime(2026, 12, 29, 18, 30)
print((end - start).total_seconds() / 3600)   # 9.5 (시간)
```

> 월 단위 계산(“한 달 뒤”)은 `timedelta`로 안 돼요. 달마다 일수가 달라서요. `python-dateutil`의 `relativedelta`를 쓰거나 직접 처리해야 해요.

## 3. 문자열 ↔ 날짜

```python
from datetime import datetime, date

# 날짜 → 문자열 (strftime: string FORMAT)
dt = datetime(2026, 12, 29, 15, 30)
print(dt.strftime("%Y-%m-%d %H:%M"))       # 2026-12-29 15:30
print(dt.strftime("%Y년 %m월 %d일"))        # 2026년 12월 29일

# 문자열 → 날짜 (strptime: string PARSE TIME)
dt2 = datetime.strptime("2026/12/29 09:05", "%Y/%m/%d %H:%M")

# ISO 형식은 전용 메서드가 더 간단
print(dt.isoformat())                      # 2026-12-29T15:30:00
print(date.fromisoformat("2026-12-29"))
print(datetime.fromisoformat("2026-12-29T15:30:00+09:00"))
```

| 코드 | 의미 | 코드 | 의미 |
|---|---|---|---|
| `%Y` | 연도 4자리 | `%H` | 시 (00~23) |
| `%m` | 월 (01~12) | `%M` | 분 |
| `%d` | 일 | `%S` | 초 |
| `%a` / `%A` | 요일 약자 / 전체 | `%p` | AM/PM |

## 4. 시간대(timezone): 실무에서 가장 중요

시간대 정보가 **없는** datetime(naive)과 **있는** datetime(aware)이 있어요. 서버·DB·여러 나라 사용자를 다루면 **반드시 aware**를 쓰세요.

```python
from datetime import datetime, UTC          # UTC는 3.11+ (이전엔 timezone.utc)
from zoneinfo import ZoneInfo

seoul = ZoneInfo("Asia/Seoul")
ny = ZoneInfo("America/New_York")

now_utc = datetime.now(UTC)                  # ✅ 현재 시각 (UTC 기준, aware)
now_seoul = datetime.now(seoul)

print(now_seoul.tzinfo)                      # Asia/Seoul
print(now_seoul.astimezone(ny))              # 같은 순간을 뉴욕 시간으로

meeting = datetime(2027, 1, 5, 10, 0, tzinfo=seoul)
print(meeting.astimezone(UTC))               # 2027-01-05 01:00:00+00:00
```

**규칙**
- 저장·계산은 **UTC**로, 화면에 보여 줄 때만 사용자 시간대로 변환
- `datetime.utcnow()`는 3.12부터 사용 중단 권고(deprecated) → `datetime.now(UTC)` 사용
- naive와 aware는 서로 빼거나 비교할 수 없어요 (TypeError)
- Windows에서 `ZoneInfo`가 오류 나면 `pip install tzdata`

## 5. 시간 측정과 대기

```python
import time

start = time.perf_counter()     # 실행 시간 측정용 (정밀)
time.sleep(0.1)                 # 0.1초 대기
print(f"{time.perf_counter() - start:.2f}초")

time.time()                     # 1970-01-01 이후 초 (유닉스 타임스탬프)
```

```python
from datetime import datetime, UTC

ts = 1767000000
print(datetime.fromtimestamp(ts, UTC))       # 타임스탬프 → datetime
print(datetime.now(UTC).timestamp())         # datetime → 타임스탬프
```

## 6. 달력 관련

```python
import calendar

print(calendar.monthrange(2027, 2))   # (요일, 일수) → 2월은 며칠?
print(calendar.isleap(2028))          # 윤년인가
```

## 핵심 정리

- 기간 계산은 `timedelta`, 월 단위는 `relativedelta`
- 주고받는 형식은 **ISO 8601** (`isoformat`, `fromisoformat`)
- 시간대는 `zoneinfo`, 저장은 **UTC**, 현재 시각은 `datetime.now(UTC)`
- 실행 시간 측정은 `time.perf_counter()`

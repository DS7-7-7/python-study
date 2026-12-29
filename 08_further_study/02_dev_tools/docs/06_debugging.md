# 디버깅

## 1. Traceback 읽는 법

```
Traceback (most recent call last):
  File "main.py", line 12, in <module>
    main()
  File "main.py", line 9, in main
    print(average([]))
  File "main.py", line 4, in average
    return sum(nums) / len(nums)
           ~~~~~~~~~~^~~~~~~~~~~
ZeroDivisionError: division by zero
```

1. **맨 아래 줄부터**: 오류 종류와 메시지 → `ZeroDivisionError: division by zero`
2. **바로 위**: 실제로 터진 위치 → `average` 함수 4번째 줄
3. **위로 올라가며**: 누가 불렀는지 → `main`이 빈 리스트를 넘김 ← **진짜 원인**
4. `~~~^~~~` 표시가 문제 부분을 가리켜요 (3.11+)

| 자주 보는 오류 | 흔한 원인 |
|---|---|
| `NameError` | 오타, 정의 전에 사용 |
| `AttributeError: 'NoneType' ...` | 함수가 `None`을 돌려줌 (return 빠짐) |
| `TypeError` | 타입이 안 맞음, 인자 개수 틀림 |
| `KeyError` / `IndexError` | 없는 키 / 범위 밖 인덱스 |
| `ModuleNotFoundError` | 패키지 미설치, 가상환경 다름, import 경로 |
| `UnicodeDecodeError` | 인코딩 (문법 보충 05번 문서) |

## 2. print 디버깅 (빠르게 확인)

```python
x, items = 10, [1, 2]
print(f"{x=}, {items=}")          # x=10, items=[1, 2]   변수 이름까지 출력
print(f"{type(x)=}")
```

> 확인 끝나면 지우세요. 계속 남길 정보는 `logging`으로 (다음 문서).

## 3. breakpoint(): 실행을 멈추고 들여다보기

```python
def average(nums):
    breakpoint()                  # 여기서 멈추고 (Pdb) 프롬프트가 뜸
    return sum(nums) / len(nums)
```

| 명령 | 의미 |
|---|---|
| `p 변수` / `pp 변수` | 값 출력 / 보기 좋게 출력 |
| `n` (next) | 다음 줄 (함수 안으로 안 들어감) |
| `s` (step) | 다음 줄 (함수 안으로 들어감) |
| `c` (continue) | 다음 중단점까지 계속 |
| `l` / `ll` | 주변 코드 / 함수 전체 보기 |
| `w` (where) | 호출 스택 보기 |
| `u` / `d` | 스택 위/아래로 이동 (호출한 쪽 변수 보기) |
| `b 20` | 20번째 줄에 중단점 |
| `q` | 종료 |

```bash
python -m pdb main.py          # 처음부터 디버거로 실행
python -m pdb -c continue main.py   # 오류 나면 그 자리에서 멈춤 (사후 디버깅)
```

## 4. VS Code 디버거 (가장 편함)

1. 줄 번호 왼쪽 클릭 → 빨간 점(중단점)
2. `F5` → "Python Debugger" → "Python File"
3. 멈추면 왼쪽 패널에서 **변수 값, 호출 스택**을 마우스로 확인
4. `F10` 다음 줄, `F11` 함수 안으로, `F5` 계속

**조건부 중단점**: 빨간 점 우클릭 → "Edit Breakpoint" → `i == 500` 처럼 조건을 걸면 반복문 500번째에서만 멈춰요.

명령줄 인자가 필요하면 `.vscode/launch.json`:

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "가계부 report",
      "type": "debugpy",
      "request": "launch",
      "module": "expense_app",
      "args": ["report"]
    }
  ]
}
```

## 5. 디버깅 전략

1. **재현하기**: 언제나 같은 오류가 나는 최소 입력을 찾기
2. **범위 좁히기**: 절반 지점에 print/중단점 → 문제가 앞쪽인지 뒤쪽인지 → 반복 (이진 탐색)
3. **가정 확인하기**: "이 값은 당연히 리스트겠지" → 실제로 찍어 보기
4. **고친 뒤 테스트 추가**: 같은 버그가 다시 생기지 않게
5. **막히면 설명하기**: 누군가(또는 고무 오리)에게 코드를 한 줄씩 설명하다 보면 원인이 보여요

## 6. 기타 도구

```python
import traceback
try:
    1 / 0
except ZeroDivisionError:
    traceback.print_exc()          # 프로그램을 멈추지 않고 traceback만 출력

import faulthandler
faulthandler.enable()              # 프로그램이 멈춰 버렸을 때(hang, crash) 위치 확인용
```

```python
# assert: 개발 중 "절대 일어나면 안 되는 상황" 검사
def withdraw(balance, amount):
    assert amount > 0, f"amount는 양수여야 함: {amount}"
    return balance - amount
```

> `assert`는 `python -O`로 실행하면 꺼져요. 사용자 입력 검증에는 쓰지 말고 `if` + `raise`를 쓰세요.

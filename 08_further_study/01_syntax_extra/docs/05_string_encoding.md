# 문자열 인코딩 (`str`과 `bytes`, UTF-8)

"한글이 깨져요"의 원인은 거의 다 인코딩이에요.

## 1. str과 bytes

| | `str` | `bytes` |
|---|---|---|
| 내용 | 사람이 읽는 **글자** (유니코드) | 컴퓨터가 저장·전송하는 **바이트** (0~255) |
| 예 | `"안녕"` | `b'\xec\x95\x88\xeb\x85\x95'` |
| 어디서 | 프로그램 안에서 다룰 때 | 파일, 네트워크, 암호화 |

```python
s = "안녕"
b = s.encode("utf-8")        # 글자 → 바이트 (인코딩)
print(b)                     # b'\xec\x95\x88\xeb\x85\x95'
print(len(s), len(b))        # 2 6  ← 한글 한 글자는 UTF-8에서 3바이트

print(b.decode("utf-8"))     # 바이트 → 글자 (디코딩): 안녕
```

**원칙**: 프로그램 안에서는 `str`로 다루고, **밖으로 나갈 때 인코딩, 들어올 때 디코딩**.

## 2. 인코딩 종류

| 인코딩 | 설명 |
|---|---|
| **UTF-8** | 전 세계 표준. **항상 이걸 기본으로** |
| `utf-8-sig` | 앞에 BOM 표시가 붙은 UTF-8. 엑셀이 한글 CSV를 제대로 여는 데 필요 |
| `cp949` / `euc-kr` | 옛날 한국어 Windows 인코딩. 오래된 파일·공공데이터에서 가끔 만남 |
| `ascii` | 영어만 |

## 3. 깨지는 이유와 해결

```python
b = "한글".encode("utf-8")

try:
    print(b.decode("cp949"))       # 다른 인코딩으로 읽음
except UnicodeDecodeError as e:
    print("오류:", e)

print(b.decode("utf-8"))           # ✅ 저장한 인코딩과 같은 걸로 읽기
```

| 증상 | 원인 | 해결 |
|---|---|---|
| `UnicodeDecodeError` | 파일 인코딩과 다른 걸로 읽음 | 맞는 `encoding=` 지정 (`utf-8` 안 되면 `cp949` 시도) |
| `ì•ˆë…•` 같은 글자 | UTF-8을 다른 인코딩으로 해석 | 위와 같음 |
| 엑셀에서 CSV 한글 깨짐 | 엑셀이 BOM 없는 UTF-8을 잘 못 알아봄 | 쓸 때 `encoding="utf-8-sig"` |

## 4. 파일을 열 때 항상 encoding 명시

```python
from pathlib import Path

Path("memo.txt").write_text("메모", encoding="utf-8")

with open("memo.txt", encoding="utf-8") as f:         # ✅
    print(f.read())

text = Path("memo.txt").read_text(encoding="utf-8")   # ✅
Path("memo.txt").unlink()
```

- 예전에는 `encoding`을 안 쓰면 **운영체제 기본값**(한국어 Windows는 cp949)이 쓰여서, 같은 코드가 Mac에선 되고 Windows에선 깨졌어요.
- **Python 3.15부터 기본 인코딩이 UTF-8로 바뀌었어요.** 그래도 이전 버전과 호환하고 의도를 분명히 하려면 `encoding="utf-8"`을 계속 적는 게 좋아요.

## 5. 깨진 데이터 다루기

```python
b = b"abc\xff"
print(b.decode("utf-8", errors="replace"))   # abc�   깨진 부분을 �로
print(b.decode("utf-8", errors="ignore"))    # abc    깨진 부분 버리기
```

> 데이터 손실이 생기니까 최후의 수단으로만.

## 6. 유니코드 조합형 문제 (Mac 파일명)

Mac에서 만든 한글 파일명은 `ㅎ+ㅏ+ㄴ`처럼 자모가 분리된 형태(NFD)일 때가 있어서, 눈으로는 같아 보여도 `==`가 False가 나와요.

```python
import unicodedata

a = "한글"
b = unicodedata.normalize("NFD", a)    # 자모 분리 형태
print(a == b, len(a), len(b))          # False 2 6
print(unicodedata.normalize("NFC", b) == a)   # True  ← 비교 전에 NFC로 통일
```

## 7. 그 밖에 알아두면 좋은 것

```python
print(ord("가"), chr(44032))     # 44032 가   글자 ↔ 코드 번호
print("\u00e9")                  # é          유니코드 이스케이프
print("ABC".lower(), "ß".casefold())   # 대소문자 무시 비교는 casefold()가 더 정확
```

## 핵심 정리

- 안에서는 `str`, 밖과 주고받을 때 `encode`/`decode`
- 기본은 **UTF-8**, 파일 열 때 `encoding="utf-8"` 습관
- 엑셀용 CSV는 `utf-8-sig`, 옛날 한국 파일은 `cp949`
- 한글 비교가 이상하면 `unicodedata.normalize("NFC", ...)`

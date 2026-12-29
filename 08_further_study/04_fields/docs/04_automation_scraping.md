# 자동화와 크롤링

반복 업무를 파이썬에 맡기는 분야예요. 배운 걸 바로 생활·업무에 써먹기 가장 좋아요.

## 1. 파일·폴더 자동화 (표준 라이브러리만으로)

```python
from pathlib import Path
import shutil

downloads = Path.home() / "Downloads"

# 확장자별로 폴더 정리
folders = {".pdf": "문서", ".jpg": "사진", ".png": "사진", ".xlsx": "엑셀"}
for f in downloads.iterdir():
    if f.is_file() and f.suffix.lower() in folders:
        target = downloads / folders[f.suffix.lower()]
        target.mkdir(exist_ok=True)
        shutil.move(str(f), target / f.name)

# 이름 일괄 변경
for i, f in enumerate(sorted(Path("photos").glob("*.jpg")), 1):
    f.rename(f.with_name(f"여행_{i:03d}.jpg"))

# 하위 폴더까지 검색
big_files = [p for p in Path(".").rglob("*") if p.is_file() and p.stat().st_size > 100_000_000]
```

> 파일을 옮기거나 지우는 코드는 **먼저 print로 무엇을 할지 확인**하고 실제 실행하세요.

## 2. 엑셀 자동화 (openpyxl)

```bash
uv add openpyxl
```

```python
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font

wb = Workbook()
ws = wb.active
ws.title = "지출"
ws.append(["항목", "금액"])
for row in [("점심", 9000), ("버스", 1500)]:
    ws.append(row)
ws["A4"], ws["B4"] = "합계", "=SUM(B2:B3)"     # 엑셀 수식
ws["A1"].font = Font(bold=True)
wb.save("지출.xlsx")

wb = load_workbook("지출.xlsx")
for row in wb["지출"].iter_rows(min_row=2, values_only=True):
    print(row)
```

데이터 정리·집계가 많으면 `pandas.read_excel` / `to_excel`이 더 편해요.

## 3. 웹 요청 (API 호출)

웹사이트가 **API를 제공하면 크롤링보다 API가 먼저**예요. 안정적이고 허용된 방법이에요.

```python
import httpx

r = httpx.get(
    "https://api.github.com/search/repositories",
    params={"q": "language:python", "sort": "stars"},
    timeout=10,
)
r.raise_for_status()
for repo in r.json()["items"][:5]:
    print(repo["full_name"], repo["stargazers_count"])
```

## 4. HTML에서 데이터 뽑기 (BeautifulSoup)

```bash
uv add httpx beautifulsoup4
```

```python
from bs4 import BeautifulSoup

html = """
<ul class="news">
  <li><a href="/1">첫 번째 기사</a><span class="date">12-29</span></li>
  <li><a href="/2">두 번째 기사</a><span class="date">12-28</span></li>
</ul>
"""
soup = BeautifulSoup(html, "html.parser")
for li in soup.select("ul.news li"):          # CSS 선택자
    a = li.select_one("a")
    print(a.get_text(strip=True), a["href"], li.select_one(".date").text)
```

실제 페이지는 `httpx.get(url).text`를 `BeautifulSoup`에 넣으면 돼요. 선택자는 브라우저 개발자 도구(F12)에서 요소를 우클릭 → "Copy selector"로 찾아요.

## 5. 브라우저 자동화 (Playwright)

자바스크립트로 내용이 그려지는 페이지, 로그인·클릭이 필요한 작업에 써요.

```bash
uv add playwright
uv run playwright install chromium
```

```python
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)    # False면 브라우저 창이 보임
    page = browser.new_page()
    page.goto("https://example.com")
    print(page.title())
    print(page.locator("h1").inner_text())
    page.screenshot(path="shot.png")
    browser.close()
```

## 6. 정해진 시간에 실행하기

| 방법 | 용도 |
|---|---|
| Windows 작업 스케줄러 / Mac·Linux `cron` | 컴퓨터가 켜져 있을 때 매일 9시 등 |
| `schedule` 라이브러리 | 파이썬 프로그램을 계속 켜 두고 그 안에서 |
| GitHub Actions `schedule` | 내 컴퓨터가 꺼져 있어도 클라우드에서 |

```text
# crontab -e   (매일 오전 9시)
0 9 * * * /home/me/project/.venv/bin/python /home/me/project/report.py
```

## 7. 그 밖의 자동화

| 하고 싶은 것 | 도구 |
|---|---|
| 이메일 보내기 | `smtplib` + `email` (내장) |
| PDF 읽기·합치기 | `pypdf`, `pdfplumber` |
| Word 문서 | `python-docx` |
| 이미지 크기 조절·변환 | `Pillow` |
| 키보드·마우스 조작 | `pyautogui` |
| 슬랙·텔레그램 알림 | 각 서비스 웹훅 / API |

## 8. 크롤링 예절과 주의 (중요)

- 사이트의 **이용약관**과 `robots.txt`(예: `https://사이트/robots.txt`)를 확인하고 따르기
- **API가 있으면 API 사용**
- 요청 사이에 **간격 두기** (`time.sleep`) → 서버에 부담 주지 않기
- 로그인이 필요한 개인 데이터, 저작권 있는 콘텐츠를 대량으로 수집·재배포하지 않기
- 개인정보는 수집하지 않기
- 사이트 구조가 바뀌면 코드가 깨져요 → 선택자를 한곳에 모아 두고, 실패하면 알림 받게

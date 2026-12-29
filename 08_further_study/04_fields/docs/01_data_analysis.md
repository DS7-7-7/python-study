# 데이터 분석 (numpy, pandas, 시각화)

```bash
uv add numpy pandas matplotlib jupyter     # 또는 pip install ...
```

## 1. 도구 지도

| 도구 | 역할 |
|---|---|
| **Jupyter** (또는 VS Code 노트북) | 코드를 조각조각 실행하며 결과를 바로 보는 환경 |
| **numpy** | 숫자 배열 계산 (모든 데이터 도구의 바닥) |
| **pandas** | 표 데이터 (엑셀처럼 행·열) 읽기, 정리, 집계 |
| **polars** | pandas와 비슷한 일을 더 빠르게 하는 최신 대안 |
| **matplotlib / seaborn** | 그래프 |

## 2. numpy: 반복문 대신 배열 연산

```python
import numpy as np

prices = np.array([1000, 2500, 3000, 1200])
qty = np.array([3, 1, 2, 5])

print(prices * qty)               # [3000 2500 6000 6000]  원소끼리 계산 (for문 필요 없음)
print((prices * qty).sum())       # 17500
print(prices.mean(), prices.max())
print(prices[prices > 1500])      # 조건으로 거르기: [2500 3000]

m = np.arange(6).reshape(2, 3)    # 2행 3열
print(m.T)                        # 전치
```

파이썬 리스트 반복문보다 수십~수백 배 빨라요.

## 3. pandas: 표 데이터

```python
import pandas as pd

df = pd.DataFrame({
    "날짜": pd.to_datetime(["2026-12-01", "2026-12-01", "2026-12-02", "2026-12-03"]),
    "항목": ["점심", "버스", "커피", "점심"],
    "분류": ["식비", "교통", "식비", "식비"],
    "금액": [9000, 1500, 4500, 8000],
})

print(df.head())                         # 앞부분 보기
df.info()                                # 열 타입, 결측치
print(df.describe())                     # 기초 통계

print(df[df["금액"] > 5000])                         # 조건 필터
print(df.groupby("분류")["금액"].sum())               # 분류별 합계
print(df.sort_values("금액", ascending=False))       # 정렬
df["부가세"] = df["금액"] * 0.1                       # 새 열
print(df.pivot_table(index="날짜", columns="분류", values="금액", aggfunc="sum", fill_value=0))
```

**파일 읽고 쓰기**

```python
df = pd.read_csv("data.csv", encoding="utf-8")          # 한국 공공데이터는 encoding="cp949"인 경우 많음
df = pd.read_excel("data.xlsx")                          # openpyxl 필요
df.to_csv("out.csv", index=False, encoding="utf-8-sig")  # 엑셀에서 한글 안 깨지게
```

**데이터 정리 (실무 시간의 대부분)**

```python
df.isna().sum()                     # 열별 빈 값 개수
df = df.dropna(subset=["금액"])      # 금액 빈 행 제거
df["분류"] = df["분류"].fillna("기타")
df = df.drop_duplicates()
df["금액"] = pd.to_numeric(df["금액"], errors="coerce")   # 숫자 아닌 건 NaN으로
df["월"] = df["날짜"].dt.month
```

## 4. 시각화

```python
import matplotlib.pyplot as plt

plt.rcParams["font.family"] = "Malgun Gothic"   # Windows 한글 (Mac: "AppleGothic")
plt.rcParams["axes.unicode_minus"] = False       # 마이너스 기호 깨짐 방지

summary = df.groupby("분류")["금액"].sum()
summary.plot(kind="bar", title="분류별 지출")
plt.ylabel("원")
plt.tight_layout()
plt.savefig("chart.png", dpi=150)
plt.show()
```

> **한글이 네모(□)로 나오면** 위 폰트 설정이 필요해요.

## 5. 공부 순서

1. Jupyter 사용법
2. pandas: 읽기 → 보기(`head`, `info`) → 필터 → `groupby` → 정리 → 저장
3. matplotlib 기본 그래프 (막대, 선, 산점도)
4. numpy 기초 (pandas 안에서 쓰이니까 필요할 때)
5. 실제 데이터로 연습: 공공데이터포털, Kaggle, 내 가계부·카드 내역
6. 통계 기초 (평균, 중앙값, 분포, 상관관계)

## 6. 함정

- `df[df["a"] > 1]["b"] = 0` 처럼 두 번 거쳐 수정하면 원본이 안 바뀔 수 있어요 → `df.loc[df["a"] > 1, "b"] = 0`
- `for`로 행을 하나씩 도는 코드는 느려요 → 열 단위 연산·`groupby`로
- 날짜 열은 `pd.to_datetime`으로 꼭 변환
- 큰 파일(수 GB)은 `polars`나 `duckdb`가 훨씬 빠르고 메모리를 덜 써요

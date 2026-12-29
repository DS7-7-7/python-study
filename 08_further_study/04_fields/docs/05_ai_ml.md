# AI·머신러닝

크게 두 갈래예요.

| | 머신러닝 직접 만들기 | AI 모델 가져다 쓰기 |
|---|---|---|
| 하는 일 | 데이터로 모델을 **학습**시킴 | 이미 만들어진 모델(LLM 등)을 **API로 호출** |
| 도구 | scikit-learn, PyTorch | 각 회사의 SDK, LangChain 등 |
| 필요한 것 | 데이터 분석, 수학·통계 기초 | 파이썬, 웹 요청, 프롬프트 작성 |

## 1. 머신러닝 기본 흐름 (scikit-learn)

```bash
uv add scikit-learn pandas
```

```python
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

# 1) 데이터 준비
X, y = load_iris(return_X_y=True)                 # X: 특징(꽃잎 길이 등), y: 정답(품종)

# 2) 학습용 / 평가용 나누기 (평가는 처음 보는 데이터로!)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 3) 학습
model = RandomForestClassifier(random_state=42)
model.fit(X_train, y_train)

# 4) 평가
pred = model.predict(X_test)
print(f"정확도: {accuracy_score(y_test, pred):.2f}")

# 5) 새 데이터 예측
print(model.predict([[5.1, 3.5, 1.4, 0.2]]))
```

scikit-learn의 모델은 거의 다 `fit` → `predict` 같은 모양이라, 하나를 익히면 나머지도 쉬워요.

**주요 개념**

| 개념 | 의미 |
|---|---|
| 지도학습 | 정답이 있는 데이터로 학습 (분류: 스팸/정상, 회귀: 집값 예측) |
| 비지도학습 | 정답 없이 패턴 찾기 (군집화: 고객 그룹 나누기) |
| 과적합 | 학습 데이터만 외워서 새 데이터에 못 맞히는 것 |
| 교차 검증 | 데이터를 여러 번 나눠서 평가 → 더 믿을 만한 성능 |
| 전처리 | 빈 값 처리, 스케일 맞추기, 문자를 숫자로 → 성능의 대부분을 결정 |

## 2. 딥러닝 (PyTorch)

이미지, 음성, 텍스트처럼 복잡한 데이터에 써요.

```python
import torch
from torch import nn

model = nn.Sequential(
    nn.Linear(4, 16),
    nn.ReLU(),
    nn.Linear(16, 3),
)
x = torch.randn(8, 4)           # 8개 샘플, 특징 4개
print(model(x).shape)           # torch.Size([8, 3])
```

학습 루프(손실 계산 → 역전파 → 가중치 갱신)를 직접 쓰는 방식이라, 머신러닝 기초와 선형대수·미분 감각을 먼저 갖추면 좋아요. 미리 학습된 모델은 **Hugging Face**의 `transformers`로 가져다 쓸 수 있어요.

## 3. LLM API 활용

이미 만들어진 대형 언어 모델을 API로 불러서 요약, 분류, 번역, 챗봇 등을 만들어요. 예: Anthropic(Claude) Python SDK

```bash
uv add anthropic
```

```python
import os
import anthropic

client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])   # 키는 환경 변수로!

message = client.messages.create(
    model="claude-sonnet-5-6",          # 사용할 모델 이름은 공식 문서에서 최신 확인
    max_tokens=500,
    messages=[
        {"role": "user", "content": "다음 지출을 분류해 줘: 스타벅스 4500원"},
    ],
)
print(message.content[0].text)
```

**이 분야에서 배울 것**
- 프롬프트 작성: 역할·예시·출력 형식을 분명히
- 구조화된 출력: JSON으로 받아서 pydantic으로 검증
- **RAG**: 내 문서를 검색해서 모델에 같이 넣어 주기 (벡터 DB, 임베딩)
- 도구 사용(tool use)·에이전트: 모델이 함수를 호출하게 만들기
- 비용·속도·오류 처리 (재시도, 타임아웃, 토큰 수)

공식 문서: [docs.claude.com](https://docs.claude.com)

## 4. 공부 순서

**AI 서비스를 만들고 싶다면** (가장 빠른 길)
1. 파이썬 기초 + 웹 요청 + JSON
2. LLM API 호출, 프롬프트
3. FastAPI로 서비스화 (`02_web_backend.md`)
4. RAG, 도구 사용

**머신러닝 모델을 만들고 싶다면**
1. numpy, pandas, 시각화 (`01_data_analysis.md`)
2. 통계·확률 기초, 선형대수 기초
3. scikit-learn으로 분류·회귀·군집화
4. PyTorch, 딥러닝 기초
5. Kaggle 대회로 실전 연습

추천 자료: scikit-learn 공식 튜토리얼, PyTorch 공식 튜토리얼, Hugging Face 무료 강좌, Kaggle Learn

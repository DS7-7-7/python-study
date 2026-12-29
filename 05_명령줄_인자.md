# ⌨️ 명령줄 인자 (`--옵션`)

`python 파일.py --옵션 값`처럼 **실행할 때 뒤에 붙여서 설정값을 넘기는 방법**. 파이썬 문법이라기보다 실행 방식이고, 코드 안에서는 보통 `argparse`로 받음.

## 모양
```bash
python train.py --epochs 10 --lr 0.001 --verbose
pip install requests --upgrade
```
- `--epochs 10` → 이름 있는 옵션에 값을 넘김
- `--verbose` → 값 없이 켜기/끄기만 하는 스위치(플래그)
- `-v`(하이픈 하나 + 한 글자)는 짧은 버전, `--verbose`는 긴 버전

## 코드에서 받기 (argparse)
```python
# train.py
import argparse

parser = argparse.ArgumentParser(description="모델 학습")
parser.add_argument("data")                                   # 필수 인자 (-- 없음)
parser.add_argument("--epochs", type=int, default=5)         # 선택 옵션, 기본값 5
parser.add_argument("--lr", type=float, default=0.01)
parser.add_argument("-v", "--verbose", action="store_true")  # 붙이면 True
parser.add_argument("--mode", choices=["train", "test"], default="train")

args = parser.parse_args()

print(args.data, args.epochs, args.lr, args.verbose, args.mode)
```

실행 결과:
```bash
$ python train.py data.csv --epochs 10 -v
data.csv 10 0.01 True train

$ python train.py --help        # 도움말이 자동으로 만들어짐
```

## 핵심 정리
| 형태 | 의미 |
|---|---|
| `data` (하이픈 없음) | 위치 인자, 반드시 넣어야 함 |
| `--epochs 10` | 선택 옵션, 안 넣으면 `default` 값 |
| `--verbose` + `action="store_true"` | 플래그, 붙이면 True |
| `-v` | `--verbose`의 줄임말 |
| `--help` / `-h` | 자동 생성되는 사용법 안내 |

## 참고
- 가장 원시적인 방법은 `sys.argv`: `import sys; print(sys.argv)` → `['train.py', '--epochs', '10']`처럼 문자열 리스트로 들어옴. 직접 파싱해야 해서 보통 argparse를 씀.
- 더 편한 외부 라이브러리: `click`, `typer` (`typer`는 함수에 타입 힌트만 달면 옵션이 자동 생성).

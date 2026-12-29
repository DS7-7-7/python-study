# Git (버전 관리)

파이썬 문법은 아니지만, 코드를 쓰는 사람에게 **필수**예요. 코드의 "저장 지점"을 남겨서 언제든 되돌리고, 여러 사람이 같이 작업하게 해 줘요.

## 1. 기본 개념

```
작업 폴더 ──(git add)──▶ 스테이징 ──(git commit)──▶ 저장소(기록) ──(git push)──▶ GitHub
  수정 중                  이번에 저장할 것             저장 지점                  원격 백업·공유
```

| 용어 | 의미 |
|---|---|
| commit | 저장 지점 하나 (스냅샷 + 메시지) |
| branch | 독립된 작업 줄기 |
| merge | 줄기 합치기 |
| remote | 원격 저장소 (GitHub 등) |

## 2. 처음 설정 (한 번만)

```bash
git config --global user.name "홍길동"
git config --global user.email "me@example.com"
git config --global init.defaultBranch main
```

## 3. 매일 쓰는 명령

```bash
git init                         # 현재 폴더를 저장소로
git status                       # 지금 상태 (가장 자주 씀)
git diff                         # 무엇이 바뀌었나

git add main.py                  # 파일 하나 스테이징
git add .                        # 전부
git commit -m "지출 추가 기능 구현"

git log --oneline                # 기록 보기
```

## 4. 브랜치로 작업하기

```bash
git switch -c feature/report     # 새 브랜치 만들고 이동
# ... 작업, add, commit ...
git switch main                  # main으로 돌아가기
git merge feature/report         # 합치기
git branch -d feature/report     # 다 쓴 브랜치 삭제
```

```
main     ──●──●───────────●  (merge)
                \         /
feature/report   ●──●──●
```

**규칙**: `main`은 항상 돌아가는 상태로 두고, 새 기능은 브랜치에서.

## 5. GitHub과 연결

```bash
git remote add origin https://github.com/내아이디/expense-app.git
git push -u origin main          # 처음 한 번 (-u: 기본 연결 설정)
git push                         # 이후엔 이것만
git pull                         # 다른 곳의 변경 내려받기
git clone https://github.com/...  # 남의 저장소 복사
```

협업 흐름: 브랜치 push → GitHub에서 **Pull Request** → 리뷰 → merge

## 6. 되돌리기

```bash
git restore main.py              # 아직 add 안 한 수정 취소
git restore --staged main.py     # add 취소 (수정 내용은 유지)
git commit --amend               # 방금 커밋 메시지·내용 고치기 (push 전에만!)
git revert <커밋ID>              # 특정 커밋을 취소하는 새 커밋 (push 후에도 안전)
git stash / git stash pop        # 작업 중인 것 잠깐 치워 두기 / 다시 꺼내기
```

> `git reset --hard`, `git push --force`는 기록을 지워요. 무엇을 하는지 확실할 때만.

## 7. 파이썬 프로젝트 .gitignore

```gitignore
# 가상환경
.venv/
venv/

# 파이썬 캐시
__pycache__/
*.pyc

# 도구 캐시
.pytest_cache/
.mypy_cache/
.ruff_cache/
.coverage
htmlcov/

# 빌드 결과
dist/
build/
*.egg-info/

# 비밀 값, 로컬 설정
.env
*.local.toml

# 실행 데이터
data/
*.log

# 편집기
.vscode/*
!.vscode/settings.json
.idea/
.DS_Store
```

> **비밀번호·API 키가 들어간 파일은 한 번이라도 커밋하면 기록에 남아요.** 실수로 올렸다면 파일 삭제만으론 부족하고, 그 키를 **즉시 폐기·재발급**하세요.

## 8. 좋은 커밋 습관

- **작게, 자주**: 기능 하나·수정 하나 단위로
- **메시지는 무엇을 왜**: `수정` ❌ → `음수 금액 입력 시 오류 메시지 추가` ✅
- 커밋 전에 `git diff`로 확인, 테스트·ruff 통과시키기
- 자주 쓰는 형식 (Conventional Commits): `feat: 카테고리별 합계`, `fix: 빈 파일 읽기 오류`, `docs: README 실행법`

## 9. 도구

- VS Code 왼쪽 "소스 제어" 패널: add/commit/diff를 마우스로
- GitHub Desktop: 명령어 없이 쓰는 앱
- 연습: [learngitbranching.js.org](https://learngitbranching.js.org) (한국어 지원)

> 실제로 GitHub에 올리는 과정(SSH 키 등록, 첫 push, 거절됐을 때 해결)은 [09_github_upload.md](09_github_upload.md)에 정리돼 있어요.

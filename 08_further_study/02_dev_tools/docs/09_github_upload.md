# GitHub에 올리기 (Windows, SSH)

`08_git.md`에서 Git 개념을 봤다면, 여기서는 **내 컴퓨터 폴더를 GitHub 저장소에 실제로 올리는 과정**을 처음부터 끝까지 정리해요. 이 저장소를 올리면서 실제로 겪은 문제와 해결 방법도 함께 담았어요.

예시 저장소: `git@github.com:DS7-7-7/python-study.git`
예시 폴더: `C:\Users\theot\Downloads\python-study`

---

## 1. 방법 고르기

| 방법 | 설치 | 장점 | 단점 |
|---|---|---|---|
| **Git + SSH** (이 문서) | Git | 명령어를 익힘, 비밀번호 없이 안전하게 push | 처음 설정이 조금 필요 |
| GitHub Desktop | 앱 하나 (Git 내장) | 버튼으로 다 됨 | HTTPS 로그인 방식 |
| 웹 업로드 | 없음 | 가장 간단 | 한 번에 100개, 파일당 25 MiB 제한, 고칠 때마다 다시 올려야 함 |

계속 고치면서 관리할 거라면 **Git** 또는 **GitHub Desktop**을 추천해요. SSH 방식으로 올리려면 Git 설치가 필수예요 (실제로 파일을 묶어서 보내는 일을 Git이 해요).

---

## 2. 준비 (처음 한 번만)

**Git 설치 확인**

```powershell
git --version
```

안 나오면 [git-scm.com](https://git-scm.com/download/win)에서 설치하고 PowerShell을 다시 열어요.

**기본 설정**

```powershell
git config --global user.name "DS7-7-7"
git config --global user.email "GitHub에 등록한 이메일"
git config --global init.defaultBranch main
git config --global core.autocrlf true     # Windows 줄바꿈 자동 처리
git config --global core.quotepath false   # 한글 파일명이 \355\214... 처럼 안 보이게
```

---

## 3. SSH 키 만들고 GitHub에 등록 (처음 한 번만)

**① 키 만들기**

```powershell
ssh-keygen -t ed25519 -C "GitHub에 등록한 이메일"
```

질문이 나오면 Enter로 넘어가요 (저장 위치 기본값, 암호는 넣어도 되고 비워도 됨).

`C:\Users\사용자\.ssh\` 안에 두 파일이 생겨요.

| 파일 | 의미 | 취급 |
|---|---|---|
| `id_ed25519.pub` | **공개키** | GitHub에 등록 |
| `id_ed25519` | **개인키** | 절대 어디에도 붙여넣거나 올리지 않기 |

**② 공개키 복사**

```powershell
Get-Content $env:USERPROFILE\.ssh\id_ed25519.pub | Set-Clipboard
```

**③ GitHub에 등록**

GitHub → 프로필 → **Settings** → **SSH and GPG keys** → **New SSH key**
- Key type: **Authentication Key**
- Key: 붙여넣기 (Ctrl+V) → **Add SSH key**

**④ 연결 확인**

```powershell
ssh -T git@github.com
```

처음엔 `yes` 입력. 아래가 나오면 성공이에요.

```
Hi DS7-7-7! You've successfully authenticated, but GitHub does not provide shell access.
```

**"Key is invalid. You must supply a key in OpenSSH public key format" 오류가 나면**

```powershell
Get-Content $env:USERPROFILE\.ssh\id_ed25519.pub
```

| 결과 | 원인 / 해결 |
|---|---|
| `ssh-ed25519 AAAA... 이메일` 한 줄 | 정상. ②로 다시 복사해서, Key 칸을 비우고 붙여넣기 |
| 경로를 찾을 수 없음 | 키가 안 만들어짐 → ①부터 |
| `-----BEGIN OPENSSH PRIVATE KEY-----` | `.pub` 없는 **개인키**를 복사한 것. 다른 곳에 붙여넣었다면 키를 새로 만들기 |
| `SHA256:...` | 키가 아니라 지문(fingerprint)을 복사한 것 |

---

## 4. 처음 올리기

**① 폴더로 이동** (경로에 공백·괄호가 있으면 따옴표 필수)

```powershell
cd "C:\Users\theot\Downloads\python-study"
dir                     # README.md가 보이는 폴더가 맞는 위치
```

**② .gitignore 만들기** (올리면 안 되는 것 제외)

```powershell
notepad .gitignore
```

```gitignore
.venv/
__pycache__/
*.pyc
.ipynb_checkpoints/
.pytest_cache/
.env
data/
*.log
expenses.json
.vscode/
.idea/
```

> 메모장이 `.gitignore.txt`로 저장했다면: `ren .gitignore.txt .gitignore`

**③ 커밋하고 올리기**

```powershell
git init
git add .
git status                                  # .venv, .env 같은 게 없는지 확인
git commit -m "첫 업로드"
git branch -M main
git remote add origin git@github.com:DS7-7-7/python-study.git
git push -u origin main
```

GitHub 페이지를 새로고침해서 파일이 보이면 끝이에요.

---

## 5. `! [rejected] main -> main (fetch first)` 가 나올 때

GitHub 저장소를 만들 때 **README를 같이 만들었다면** GitHub 쪽에 이미 커밋이 있어서 거절돼요.

**① 무엇이 있는지 확인**

```powershell
git fetch origin
git log origin/main --oneline
git ls-tree -r --name-only origin/main
```

**② 합치기** (안전, 추천)

```powershell
git pull origin main --allow-unrelated-histories --no-rebase
```

`CONFLICT (add/add): Merge conflict in README.md` 가 나오면, 양쪽에 README가 있는 거예요. 내 쪽 README를 남기려면:

```powershell
git checkout --ours README.md      # 내 폴더 쪽 선택 (GitHub 쪽을 남기려면 --theirs)
git add README.md
git commit -m "README 병합: 로컬 목차 유지"
git push -u origin main
```

> **덮어쓰기(`git push --force`)** 는 GitHub에 있던 커밋과 파일이 모두 사라져요. ①의 결과가 지워도 되는 것뿐일 때만 쓰세요.

---

## 6. 다른 폴더의 최신 버전으로 통째로 바꾸기 (기록은 유지)

예: 이미 올린 저장소 내용을, 새로 받은 다른 폴더(구조·파일명이 바뀐 최신 버전)로 교체하고 싶을 때. `--force` 없이 할 수 있어요.

```powershell
cd "C:\Users\theot\Downloads\python-study (1)\python-study"     # 최신 버전 폴더

# .gitignore가 없으면 이전 폴더에서 복사
copy "이전 폴더 경로\.gitignore" .

git init
git branch -M main
git remote add origin git@github.com:DS7-7-7/python-study.git
git fetch origin
git reset origin/main          # GitHub 기록을 이어받음 (폴더의 파일은 그대로)
git add -A                     # 새 파일은 추가, 없어진 파일은 삭제로 처리
git status                     # deleted / new file 목록 확인
git commit -m "최신 구조로 교체"
git push -u origin main
```

```
GitHub 기록:  [첫 업로드] ── [최신 구조로 교체]
                                  ↑ 파일은 새 버전만 남음
                                    옛 버전은 기록에 남아 있어서 언제든 되돌릴 수 있음
```

이후로는 **최신 폴더에서만** 작업하고, 이전 폴더는 지워도 돼요.

---

## 7. 이후 고칠 때마다

```powershell
git status                        # 무엇이 바뀌었나
git add .
git commit -m "무엇을 바꿨는지"
git push
```

다른 컴퓨터나 GitHub 웹에서 고쳤다면, 작업 전에 먼저 받아 오기:

```powershell
git pull
```

다른 컴퓨터에서 처음 받을 때:

```powershell
git clone git@github.com:DS7-7-7/python-study.git
```

---

## 8. Git 없이 올리는 방법

**GitHub Desktop** ([desktop.github.com](https://desktop.github.com), Git 내장)

1. 앱 실행 → GitHub 계정 로그인 (브라우저 인증)
2. **File → Add local repository** → 폴더 선택
3. 저장소가 아니라고 나오면 **create a repository**
4. 커밋 메시지 입력 → **Commit to main** → **Publish repository** 또는 **Push origin**

**웹 업로드** (설치 없음)

저장소 페이지 → **Add file → Upload files** → 폴더 안 내용을 끌어다 놓기 → **Commit changes**
- 한 번에 100개까지, 파일당 25 MiB까지 → 파일이 많으면 나눠서 올리기
- 빈 폴더와 `.gitkeep`처럼 점으로 시작하는 파일은 빠질 수 있음

---

## 9. 자주 나는 오류

| 메시지 | 원인 / 해결 |
|---|---|
| `git`을 찾을 수 없음 | Git 설치 후 PowerShell 다시 열기 |
| `Permission denied (publickey)` | SSH 키 등록 안 됨 → 3번, `ssh -T git@github.com` 성공 확인 |
| `Key is invalid ... OpenSSH public key format` | `.pub` 파일 내용을 정확히 복사 → 3번 표 |
| `fatal: not a git repository` | 폴더 위치가 틀림, 경로를 따옴표로 감쌌는지 |
| `remote origin already exists` | `git remote set-url origin git@github.com:DS7-7-7/python-study.git` |
| `! [rejected] ... (fetch first)` | GitHub에 이미 커밋 있음 → 5번 |
| `CONFLICT (add/add)` | 같은 파일이 양쪽에 있음 → 5번 ② |
| `Author identity unknown` | 2번의 `user.name`, `user.email` 설정 |
| `src refspec main does not match any` | 커밋이 없음 → `git commit`부터 |
| `Repository not found` | 주소·저장소 이름·계정 확인 |

---

## 10. 꼭 지킬 것

- **개인키**(`id_ed25519`, `.pub` 없는 것)는 어디에도 붙여넣거나 올리지 않기
- `.env`, 비밀번호, API 키는 `.gitignore`에 넣기. 실수로 올렸다면 파일 삭제만으론 부족하고 **키를 폐기·재발급**
- `git push --force`는 GitHub 기록을 지움 → 확실할 때만
- 커밋 전에 `git status`로 올라갈 파일 확인하는 습관

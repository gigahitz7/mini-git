# mini-git

커밋 그래프, 위상 정렬, 최단 경로, 역색인, 정렬을 직접 구현한 명령행 Mini Git입니다. 외부 라이브러리와 표준 정렬 API(`sorted`, `list.sort`)는 쓰지 않습니다.

## 실행

Python 3.10 이상이면 설치할 것이 없습니다.

```bash
python3 main.py                  # 실행
python3 -m unittest              # 자동 테스트 14개
python3 -m benchmarks.sorting    # 정렬 성능 비교
python3 -m benchmarks.search     # 역색인과 순회 검색 비교
```

## 명령어

| 명령어 | 하는 일 |
|---|---|
| `INIT <user_name>` | 저장소, `main` 브랜치, HEAD, 사용자 설정 |
| `BRANCH <name>` / `SWITCH <name>` | 브랜치 만들기 / 옮기기 |
| `COMMIT <message>` | 지금 커밋을 부모로 새 커밋 만들기 |
| `LOG` | 부모가 항상 자식보다 먼저 나오는 로그 |
| `LOG --sort-by=date` 또는 `author` | 날짜순 / 작성자순 로그 |
| `PATH <commit1> <commit2>` | 최단 경로. 없으면 `No path` |
| `ANCESTORS <commit_hash>` | 모든 조상 |
| `SEARCH <keyword>` | 메시지의 단어로 검색 |
| `SEARCH --author=<name>` | 작성자로 검색 |
| `MERGE <branch>` | 부모가 둘인 병합 커밋 (보너스) |
| `DIFF <file1> <file2>` | 줄 단위 비교 (보너스) |
| `USER <name>` | 작성자 바꾸기 (작성자별 검색과 정렬을 해 보려고 추가) |
| `exit`, `quit` | 종료 |

명령어는 대소문자를 구분하지 않습니다. 공백이 있는 인자는 따옴표로 감쌉니다.

오류는 `Invalid args`, `Unknown branch: <name>`, `Unknown commit: <hash>`, `Unknown command: <name>` 등으로 통일했습니다.

## 실행 예시

```text
$ python3 main.py
mini-git> init Alice
Initialized repository.
Current branch: main
Current user: Alice
mini-git> commit "Initial commit"
[main 3370f86] Initial commit
mini-git> branch feature
Created branch: feature
mini-git> switch feature
Switched to branch: feature
mini-git> commit "Add login feature"
[feature 75eb867] Add login feature
mini-git> switch main
Switched to branch: main
mini-git> commit "Add payment feature"
[main c9f5d43] Add payment feature
mini-git> log
commit 3370f86 (Alice, 2026-12-25 15:21:01)
    Initial commit
commit 75eb867 (Alice, 2026-12-25 15:21:01) [feature]
    Add login feature
commit c9f5d43 (Alice, 2026-12-25 15:21:01) [HEAD -> main]
    Add payment feature
mini-git> path 75eb867 c9f5d43
Path: 75eb867 -> 3370f86 -> c9f5d43
mini-git> search login
Found 1 commit:
- 75eb867: Add login feature (Alice)
mini-git> exit
```

병합, 정렬, 오류, 파일 비교까지 담은 기록은 [docs/run.md](docs/run.md)에 있습니다.

## 구조

```mermaid
flowchart TD
  M["main.py<br>입력 반복"] --> C["cli.py<br>명령어 해석 · 출력"]
  C --> R["repository.py<br>브랜치 · HEAD · 커밋"]
  C --> S["sorting.py<br>정렬"]
  C --> D["diff.py<br>파일 비교"]
  R --> G["graph.py<br>DAG · 위상 정렬 · BFS"]
  R --> I["index.py<br>역색인"]
```

알고리즘(`graph`, `sorting`, `index`, `diff`)은 화면 출력을 모르고, `cli.py`는 알고리즘의 결과만 받아 씁니다. 그래서 알고리즘만 따로 무작위 테스트할 수 있습니다.

## 설계에서 고른 것

- **`LOG`는 모든 브랜치를 보여 줍니다.** 진짜 Git은 지금 브랜치만 보여 주지만, 여기서는 그래프 전체의 순서를 보는 것이 목적입니다.
- **`INIT`을 두 번 하면 거절합니다.** 메모리에만 저장하므로 다시 초기화하면 커밋이 모두 사라집니다.
- **`MERGE`는 빨리 감기(fast-forward)를 하지 않습니다.** 합칠 것이 있으면 항상 부모가 둘인 커밋을 만듭니다. 파일 내용을 추적하지 않으므로 충돌은 없습니다.
- **`dict` 사용:** 커밋을 hash로 O(1)에 찾기 위해 씁니다. 이번 미션은 `dict`를 허용합니다.

알고리즘 설명, 시간 복잡도, 성능 비교는 [docs/algorithms.md](docs/algorithms.md)에 정리했습니다.

# 실행 기록

Python 3.13, Linux에서 `python3 main.py`를 실행해 얻은 출력 원문입니다.

## 1. 갈라졌다가 합쳐지는 역사

```text
$ python3 main.py
mini-git> INIT "Alice Kim"
Initialized repository.
Current branch: main
Current user: Alice Kim
mini-git> commit "Initial commit"
[main 24c637f] Initial commit
mini-git> branch feature
Created branch: feature
mini-git> switch feature
Switched to branch: feature
mini-git> commit "Add login feature"
[feature 64b9370] Add login feature
mini-git> commit "Fix login bug"
[feature 552974b] Fix login bug
mini-git> switch main
Switched to branch: main
mini-git> user Bob
Current user: Bob
mini-git> commit "Add payment feature"
[main 5cb41af] Add payment feature
mini-git> log
commit 24c637f (Alice Kim, 2026-12-25 16:10:58)
    Initial commit
commit 64b9370 (Alice Kim, 2026-12-25 16:10:58)
    Add login feature
commit 5cb41af (Bob, 2026-12-25 16:10:58) [HEAD -> main]
    Add payment feature
commit 552974b (Alice Kim, 2026-12-25 16:10:58) [feature]
    Fix login bug
mini-git> merge feature
[main 0fbf833] Merge branch 'feature' into main
mini-git> log
commit 24c637f (Alice Kim, 2026-12-25 16:10:58)
    Initial commit
commit 64b9370 (Alice Kim, 2026-12-25 16:10:58)
    Add login feature
commit 5cb41af (Bob, 2026-12-25 16:10:58)
    Add payment feature
commit 552974b (Alice Kim, 2026-12-25 16:10:58) [feature]
    Fix login bug
commit 0fbf833 (Bob, 2026-12-25 16:10:58) [HEAD -> main]
    Merge: 5cb41af 552974b
    Merge branch 'feature' into main
```

`merge`는 부모가 둘인 커밋을 만듭니다. `log`의 `Merge:` 줄에 두 부모가 보입니다.

만들어지는 모양은 이렇습니다.

```mermaid
flowchart LR
  A[Initial commit] --> B[Add login feature] --> C[Fix login bug] --> E[Merge]
  A --> D[Add payment feature] --> E
```

그림의 화살표는 시간 순서입니다. 실제 자료구조에서는 자식이 부모를 가리킵니다.

## 2. 최단 경로, 조상, 검색, 정렬

```text
$ python3 main.py
mini-git> init Zoe
Initialized repository.
Current branch: main
Current user: Zoe
mini-git> commit "Initial commit"
[main c0b2f2b] Initial commit
mini-git> branch feature
Created branch: feature
mini-git> switch feature
Switched to branch: feature
mini-git> commit "Add login feature"
[feature 73e7d92] Add login feature
mini-git> commit "Fix login bug"
[feature 34beb6e] Fix login bug
mini-git> switch main
Switched to branch: main
mini-git> user Bob
Current user: Bob
mini-git> commit "Add payment feature"
[main 5fe718b] Add payment feature
mini-git> merge feature
[main 9b985b1] Merge branch 'feature' into main
mini-git> PATH c0b2f2b 9b985b1
Path: c0b2f2b -> 5fe718b -> 9b985b1
mini-git> PATH 73e7d92 5fe718b
Path: 73e7d92 -> c0b2f2b -> 5fe718b
mini-git> PATH 34beb6e 34beb6e
Path: 34beb6e
mini-git> ANCESTORS 9b985b1
Found 4 ancestors:
- 5fe718b: Add payment feature (Bob)
- 34beb6e: Fix login bug (Zoe)
- c0b2f2b: Initial commit (Zoe)
- 73e7d92: Add login feature (Zoe)
mini-git> ANCESTORS c0b2f2b
No ancestors
mini-git> SEARCH LOGIN
Found 2 commits:
- 73e7d92: Add login feature (Zoe)
- 34beb6e: Fix login bug (Zoe)
mini-git> SEARCH "login feature"
Found 1 commit:
- 73e7d92: Add login feature (Zoe)
mini-git> SEARCH nothing
Found 0 commits
mini-git> SEARCH --author=bob
Found 2 commits:
- 5fe718b: Add payment feature (Bob)
- 9b985b1: Merge branch 'feature' into main (Bob)
mini-git> LOG --sort-by=author
commit 5fe718b (Bob, 2026-12-25 16:10:59)
    Add payment feature
commit 9b985b1 (Bob, 2026-12-25 16:10:59) [HEAD -> main]
    Merge: 5fe718b 34beb6e
    Merge branch 'feature' into main
commit c0b2f2b (Zoe, 2026-12-25 16:10:59)
    Initial commit
commit 73e7d92 (Zoe, 2026-12-25 16:10:59)
    Add login feature
commit 34beb6e (Zoe, 2026-12-25 16:10:59) [feature]
    Fix login bug
mini-git> LOG --sort-by=date
commit c0b2f2b (Zoe, 2026-12-25 16:10:59)
    Initial commit
commit 73e7d92 (Zoe, 2026-12-25 16:10:59)
    Add login feature
commit 34beb6e (Zoe, 2026-12-25 16:10:59) [feature]
    Fix login bug
commit 5fe718b (Bob, 2026-12-25 16:10:59)
    Add payment feature
commit 9b985b1 (Bob, 2026-12-25 16:10:59) [HEAD -> main]
    Merge: 5fe718b 34beb6e
    Merge branch 'feature' into main
mini-git> exit
```

- 첫 커밋에서 병합 커밋까지는 결제 쪽으로 가면 2칸, 로그인 쪽으로 가면 3칸이라 2칸짜리가 나옵니다.
- `PATH 로그인 결제`는 부모 방향만으로는 갈 수 없습니다. 연결의 방향을 무시하므로 첫 커밋을 거쳐 갑니다.
- 첫 사용자는 Zoe, 나중 사용자는 Bob입니다. 작성자순에서는 Bob이 앞으로 오고, 같은 작성자끼리는 만든 순서가 유지됩니다(안정 정렬).
- `ANCESTORS`에서 첫 커밋은 두 길로 닿지만 한 번만 나옵니다.

## 3. 경로가 없는 경우

모든 커밋은 첫 커밋에서 이어지므로 명령어만으로는 끊어진 그래프가 생기지 않습니다. 그래프에 부모 없는 커밋을 하나 더 넣어 확인했습니다.

```text
$ python3 examples/no_path.py
Initialized repository.
Current branch: main
Current user: Alice
[main c4cb875] Initial commit
No path
```

## 4. 잘못된 입력

```text
$ python3 main.py
mini-git> log
Not initialized. Run: INIT <user_name>
mini-git> init Alice
Initialized repository.
Current branch: main
Current user: Alice
mini-git> log
No commits yet
mini-git> branch early
No commits yet
mini-git> commit two words
Invalid args
mini-git> commit
Invalid args
mini-git> commit "unclosed
Invalid args
mini-git> switch nope
Unknown branch: nope
mini-git> path 0000000 1111111
Unknown commit: 0000000
mini-git> log --sort-by=size
Invalid args
mini-git> search --author=
Invalid args
mini-git> push
Unknown command: push
mini-git> init Bob
Already initialized
mini-git> exit
```

## 5. 파일 비교 (보너스)

```text
$ python3 main.py
mini-git> diff examples/old.txt examples/new.txt
  우유
- 달걀
  빵
+ 치즈
  사과
공통 3줄, 삭제 1줄, 추가 1줄
mini-git> diff examples/old.txt missing.txt
Cannot read file: missing.txt
mini-git> exit
```

`-`는 삭제, `+`는 추가, 표시가 없으면 두 파일에 모두 있는 줄입니다.

## 6. 자동 테스트

```text
$ python3 -m unittest -v 2>&1 | grep -E "ok$|FAIL|ERROR|^OK" | sed -E 's/ \(tests[^)]*\)//'
test_errors ... ok
test_program ... ok
test_story ... ok
test_diff_rebuilds_both_sides ... ok
test_add_rejects_unknown_parent_and_duplicate ... ok
test_ancestors_of_diamond ... ok
test_log_order_random ... ok
test_one_search_three_directions ... ok
작은 그래프에서 가능한 모든 경로를 늘어놓고 정답과 비교한다. ... ok
test_path_picks_smallest_of_ties ... ok
같은 시각, 같은 내용이고 짧은 hash가 겹쳐도 새 값을 만든다. ... ok
test_merge ... ok
제출 코드에 표준 정렬 API가 없는지 확인한다. ... ok
test_all_algorithms_random ... ok
OK
```

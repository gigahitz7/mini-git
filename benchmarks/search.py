"""역색인 검색과 전체 순회 검색의 시간 비교. 실행: python3 -m benchmarks.search"""

import time

from minigit.repository import Repository


def measure(function):
    best = float("inf")
    for _ in range(5):
        start = time.perf_counter()
        result = function()
        best = min(best, time.perf_counter() - start)
    return best * 1_000_000, result


print("커밋 수   순회(µs)   역색인(µs)   찾은 수")
for size in (1000, 5000, 20000):
    repo = Repository("Alice")
    for number in range(size):
        repo.commit("Add login feature" if number % (size // 10) == 0 else f"Fix bug number {number}")
    scan, expected = measure(lambda: [c.hash for c in repo.graph if "login" in c.message.lower().split()])
    fast, found = measure(lambda: repo.index.find_keyword("login"))
    assert found == expected
    print(f"{size:>7} {scan:>10.0f} {fast:>12.1f} {len(found):>9}")

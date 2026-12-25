"""정렬 알고리즘 셋의 실행 시간 비교. 실행: python3 -m benchmarks.sorting"""

import random
import time

from minigit.sorting import insertion_sort, merge_sort, quick_sort

SIZES = (500, 1000, 2000, 4000)
ALGORITHMS = (("병합", merge_sort), ("퀵", quick_sort), ("삽입", insertion_sort))


def measure(function, items):
    """세 번 재서 가장 빠른 값(밀리초)을 쓴다. 다른 프로그램의 방해를 줄이기 위해서다."""
    best = float("inf")
    for _ in range(3):
        start = time.perf_counter()
        function(items, key=lambda value: value)
        best = min(best, time.perf_counter() - start)
    return best * 1000


rng = random.Random(0)
for title, make in (
    ("무작위", lambda n: [rng.random() for _ in range(n)]),
    ("이미 정렬됨", lambda n: list(range(n))),
):
    print(f"[{title}] 단위: 밀리초")
    print("개수    " + "".join(f"{name:>9}" for name, _ in ALGORITHMS))
    for size in SIZES:
        items = make(size)
        print(f"{size:<8}" + "".join(f"{measure(function, items):>10.2f}" for _, function in ALGORITHMS))

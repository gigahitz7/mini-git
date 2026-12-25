"""자동 테스트. 실행: python3 -m unittest"""

import os
import random
import re
import subprocess
import sys
import unittest
from datetime import datetime, timedelta
from itertools import permutations

from minigit.cli import Cli
from minigit.diff import diff_lines
from minigit.graph import Commit, CommitGraph, ancestors, bfs, shortest_path, topological_order
from minigit.repository import Repository
from minigit.sorting import insertion_sort, merge_sort, quick_sort

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
START = datetime(2026, 1, 1)


def build(edges):
    """{"b": "a"} 처럼 자식: 부모들 을 받아 그래프를 만든다."""
    graph = CommitGraph()
    for number, (name, parents) in enumerate(edges.items()):
        graph.add(Commit(name, name, "x", START + timedelta(minutes=number), tuple(parents)))
    return graph


def random_graph(rng, size):
    names = [f"{number:03x}" for number in rng.sample(range(4096), size)]
    edges = {}
    for position, name in enumerate(names):
        count = min(position, rng.choice((0, 1, 1, 1, 2)))
        edges[name] = rng.sample(names[:position], count)
    return build(edges)


class GraphTest(unittest.TestCase):
    def test_add_rejects_unknown_parent_and_duplicate(self):
        graph = build({"a": ""})
        for commit in (Commit("b", "", "", START, ("zz",)), Commit("a", "", "", START, ())):
            with self.assertRaises(ValueError):
                graph.add(commit)
        self.assertEqual(len(graph), 1)

    def test_log_order_random(self):
        rng = random.Random(1)
        for _ in range(100):
            graph = random_graph(rng, 30)
            order = [commit.hash for commit in topological_order(graph)]
            self.assertEqual(sorted(order), sorted(c.hash for c in graph))
            for commit in graph:
                for parent in commit.parents:
                    self.assertLess(order.index(parent), order.index(commit.hash))

    def test_ancestors_of_diamond(self):
        graph = build({"a": "", "b": "a", "c": "a", "d": "bc", "e": "d", "z": ""})
        self.assertEqual([c.hash for c in ancestors(graph, "e")], ["d", "b", "c", "a"])
        self.assertEqual(ancestors(graph, "a"), [])

    def test_one_search_three_directions(self):
        graph = build({"a": "", "b": "a", "c": "a", "d": "bc"})
        self.assertEqual(bfs("b", graph.parents), {"b": 0, "a": 1})
        self.assertEqual(bfs("b", graph.children), {"b": 0, "d": 1})
        self.assertEqual(bfs("b", graph.neighbors), {"b": 0, "a": 1, "d": 1, "c": 2})

    def test_path_picks_smallest_of_ties(self):
        graph = build({"a": "", "c": "a", "b": "a", "d": "cb", "z": ""})
        self.assertEqual(shortest_path(graph, "a", "d"), ["a", "b", "d"])
        self.assertEqual(shortest_path(graph, "c", "b"), ["c", "a", "b"])
        self.assertEqual(shortest_path(graph, "a", "a"), ["a"])
        self.assertIsNone(shortest_path(graph, "a", "z"))

    def test_path_against_brute_force(self):
        """작은 그래프에서 가능한 모든 경로를 늘어놓고 정답과 비교한다."""
        rng = random.Random(2)
        for _ in range(60):
            graph = random_graph(rng, 6)
            names = [commit.hash for commit in graph]
            start, goal = rng.sample(names, 2)
            middle = [name for name in names if name not in (start, goal)]
            paths = [
                [start, *inner, goal]
                for length in range(len(middle) + 1)
                for inner in permutations(middle, length)
            ]
            valid = [p for p in paths if all(b in graph.neighbors(a) for a, b in zip(p, p[1:]))]
            expected = min(valid, key=lambda p: (len(p), "->".join(p))) if valid else None
            self.assertEqual(shortest_path(graph, start, goal), expected)


class SortingTest(unittest.TestCase):
    def test_all_algorithms_random(self):
        rng = random.Random(3)
        for size in (0, 1, 2, 3, 17, 200):
            items = [(rng.randrange(20), number) for number in range(size)]
            expected = sorted(items, key=lambda item: item[0])  # 표준 정렬은 정답 비교에만 쓴다
            self.assertEqual(merge_sort(items, lambda item: item[0]), expected)
            self.assertEqual(insertion_sort(items, lambda item: item[0]), expected)
            self.assertEqual([i[0] for i in quick_sort(items, lambda item: item[0])], [i[0] for i in expected])


class RepositoryTest(unittest.TestCase):
    def test_hash_is_unique_even_when_everything_is_equal(self):
        """같은 시각, 같은 내용이고 짧은 hash가 겹쳐도 새 값을 만든다."""
        import minigit.repository as module
        original, module.HASH_LENGTH = module.HASH_LENGTH, 2
        try:
            repo = Repository("A", clock=lambda: START)
            hashes = [repo.commit("same").hash for _ in range(200)]
        finally:
            module.HASH_LENGTH = original
        self.assertEqual(len(set(hashes)), 200)

    def test_merge(self):
        repo = Repository("A")
        repo.commit("one")
        repo.branch("f")
        self.assertIsNone(repo.merge("f"))
        repo.switch("f")
        theirs = repo.commit("two").hash
        repo.switch("main")
        ours = repo.commit("three").hash
        merged = repo.merge("f")
        self.assertEqual(merged.parents, (ours, theirs))
        self.assertIsNone(repo.merge("f"))


class DiffTest(unittest.TestCase):
    def test_diff_rebuilds_both_sides(self):
        rng = random.Random(4)
        for _ in range(200):
            old = rng.choices("abcd", k=rng.randrange(8))
            new = rng.choices("abcd", k=rng.randrange(8))
            lines = diff_lines(old, new)
            self.assertEqual([text for mark, text in lines if mark != "+"], old)
            self.assertEqual([text for mark, text in lines if mark != "-"], new)


class CliTest(unittest.TestCase):
    def setUp(self):
        self.cli = Cli()

    def commit(self, message):
        return re.match(r"\[\S+ (\w+)\]", self.cli.execute(f'commit "{message}"'))[1]

    def test_story(self):
        run = self.cli.execute
        self.assertIn("Current user: Alice Kim", run('init "Alice Kim"'))
        first = self.commit("Initial commit")
        run("branch feature")
        run("switch feature")
        second = self.commit("Add Login feature")
        run("switch main")
        run("user Bob")
        third = self.commit("Add payment feature")
        self.assertEqual(run(f"PATH {second} {third}"), f"Path: {second} -> {first} -> {third}")
        self.assertIn("Found 1 commit:\n- " + second, run("search LOGIN"))
        self.assertIn("Found 2 commits", run("search feature"))
        self.assertIn("Found 1 commit:\n- " + third, run('search "add payment"'))
        self.assertIn("Found 2 commits", run('search --author="alice kim"'))
        self.assertEqual(run("search log"), "Found 0 commits")
        self.assertEqual(re.findall(r"commit (\w+)", run("log --sort-by=author")), [first, second, third])
        self.assertIn(f"commit {third} (Bob,", run("log"))
        self.assertIn("[HEAD -> main]", run("log"))
        self.assertIn("Found 1 ancestor:\n- " + first, run(f"ancestors {second}"))

    def test_errors(self):
        run = self.cli.execute
        self.assertIn("Not initialized", run("log"))
        run("INIT A")
        for line, expected in (
            ("INIT B", "Already initialized"), ("log", "No commits yet"), ("branch x", "No commits yet"),
            ("switch nope", "Unknown branch: nope"), ("merge nope", "Unknown branch: nope"),
            ("path aaaaaaa bbbbbbb", "Unknown commit: aaaaaaa"), ("ancestors zzz", "Unknown commit: zzz"),
            ("commit", "Invalid args"), ("commit two words", "Invalid args"), ('commit "open', "Invalid args"),
            ('commit " "', "Invalid args"), ("log --sort-by=size", "Invalid args"), ("log --sort-by", "Invalid args"),
            ("search --author=", "Invalid args"), ("search --name=a", "Invalid args"), ("push", "Unknown command: push"),
            ("diff no1 no2", "Cannot read file: no1"), ("", ""),
        ):
            self.assertEqual(run(line), expected, line)

    def test_program(self):
        done = subprocess.run([sys.executable, "main.py"], input="init A\n\nEXIT\n", capture_output=True, text=True, cwd=ROOT)
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        self.assertTrue(done.stdout.endswith("mini-git> mini-git> "))


class RuleTest(unittest.TestCase):
    def test_standard_sort_is_absent(self):
        """제출 코드에 표준 정렬 API가 없는지 확인한다."""
        for folder in ("minigit", "benchmarks"):
            for name in os.listdir(os.path.join(ROOT, folder)):
                if name.endswith(".py"):
                    with open(os.path.join(ROOT, folder, name), encoding="utf-8") as file:
                        self.assertIsNone(re.search(r"\bsorted\(|\.sort\(|heapq|bisect", file.read()), name)


if __name__ == "__main__":
    unittest.main()

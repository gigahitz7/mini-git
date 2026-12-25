"""커밋 그래프(DAG)와 탐색 알고리즘."""

from collections import deque
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Commit:
    """커밋 하나. 만든 뒤에는 바꿀 수 없다(frozen)."""

    hash: str
    message: str
    author: str
    timestamp: datetime
    parents: tuple  # 부모 커밋의 hash들. 첫 커밋은 0개, 병합 커밋은 2개


class CommitGraph:
    """hash → Commit 표와 부모·자식 연결을 보관한다."""

    def __init__(self):
        self._commits = {}
        self._children = {}

    def __len__(self):
        return len(self._commits)

    def __contains__(self, commit_hash):
        return commit_hash in self._commits

    def __iter__(self):
        """만든 순서대로 커밋을 내놓는다."""
        return iter(self._commits.values())

    def get(self, commit_hash):
        return self._commits.get(commit_hash)

    def add(self, commit):
        """커밋을 더한다.

        부모가 이미 그래프에 있어야만 받는다. 새 커밋은 항상 "과거"만 가리키고
        이미 있는 커밋은 바뀌지 않으므로, 되돌아오는 길(순환)이 생길 수 없다.
        """
        if commit.hash in self._commits:
            raise ValueError(f"duplicate hash: {commit.hash}")
        for parent in commit.parents:
            if parent not in self._commits:
                raise ValueError(f"unknown parent: {parent}")
        self._commits[commit.hash] = commit
        self._children[commit.hash] = []
        for parent in commit.parents:
            self._children[parent].append(commit.hash)

    def parents(self, commit_hash):
        """과거 방향의 이웃."""
        return self._commits[commit_hash].parents

    def children(self, commit_hash):
        """미래 방향의 이웃."""
        return self._children[commit_hash]

    def neighbors(self, commit_hash):
        """부모와 자식을 합친 이웃. 연결의 방향을 무시한다."""
        return [*self.parents(commit_hash), *self.children(commit_hash)]


def topological_order(graph):
    """부모가 항상 자식보다 먼저 나오는 순서(Kahn 알고리즘). O(V + E)

    "아직 출력하지 않은 부모 수"가 0이 된 커밋만 대기열에 넣는다.
    """
    waiting_parents = {commit.hash: len(commit.parents) for commit in graph}
    ready = deque(commit.hash for commit in graph if not commit.parents)
    order = []
    while ready:
        current = ready.popleft()
        order.append(graph.get(current))
        for child in graph.children(current):
            waiting_parents[child] -= 1
            if waiting_parents[child] == 0:
                ready.append(child)
    return order


def bfs(start, neighbors):
    """start에서 가까운 순서로 닿는 모든 커밋과 거리. {hash: 거리} O(V + E)

    neighbors는 "한 칸 옆"을 정하는 함수다. 이것만 바꾸면 탐색 방향이 바뀐다.
        graph.parents    과거로만  → 조상
        graph.children   미래로만  → 자손
        graph.neighbors  양쪽 모두 → 최단 경로
    갈라졌다 합쳐진 역사에서는 같은 커밋에 여러 길로 닿으므로, distance에 이미 있으면
    건너뛴다. 이것이 방문 표시를 겸한다.
    """
    distance = {start: 0}
    queue = deque([start])
    while queue:
        current = queue.popleft()
        for neighbor in neighbors(current):
            if neighbor not in distance:
                distance[neighbor] = distance[current] + 1
                queue.append(neighbor)
    return distance


def ancestors(graph, start):
    """부모를 따라 닿는 모든 커밋. 가까운 것부터, 자신은 뺀다. O(V + E)"""
    return [graph.get(found) for found in bfs(start, graph.parents) if found != start]


def shortest_path(graph, start, goal):
    """방향을 무시한 최단 경로. 여러 개면 사전순으로 가장 앞선 경로. 없으면 None.

    1. goal에서 BFS를 해 모든 커밋까지의 거리를 구한다.
    2. start에서 "거리가 정확히 1 줄어드는" 이웃 중 hash가 가장 작은 쪽으로 간다.
    hash 길이가 모두 같으므로 칸마다 가장 작은 것을 고르면 전체 문자열도 가장 작다.
    O(V + E)
    """
    distance = bfs(goal, graph.neighbors)
    if start not in distance:
        return None
    path = [start]
    while path[-1] != goal:
        remaining = distance[path[-1]] - 1
        path.append(min(n for n in graph.neighbors(path[-1]) if distance[n] == remaining))
    return path

"""저장소: 브랜치, HEAD, 커밋 만들기."""

import hashlib
from datetime import datetime

from minigit.graph import Commit, CommitGraph, ancestors
from minigit.index import InvertedIndex

DEFAULT_BRANCH = "main"
HASH_LENGTH = 7


class GitError(Exception):
    """사용자에게 그대로 보여 줄 오류."""


class Repository:
    """브랜치는 커밋 hash를 가리키는 이름표이고, HEAD는 지금 브랜치의 이름이다."""

    def __init__(self, user, clock=datetime.now):
        self.user = user
        self.head = DEFAULT_BRANCH
        self.branches = {DEFAULT_BRANCH: None}  # 아직 커밋이 없으면 None
        self.graph = CommitGraph()
        self.index = InvertedIndex()
        self._clock = clock

    @property
    def head_commit(self):
        """지금 브랜치가 가리키는 커밋의 hash. 없으면 None."""
        return self.branches[self.head]

    def branch(self, name):
        """지금 커밋을 가리키는 새 브랜치를 만든다. 커밋을 복사하지 않아 O(1)."""
        if name in self.branches:
            raise GitError(f"Branch already exists: {name}")
        if self.head_commit is None:
            raise GitError("No commits yet")
        self.branches[name] = self.head_commit

    def switch(self, name):
        if name not in self.branches:
            raise GitError(f"Unknown branch: {name}")
        self.head = name

    def commit(self, message):
        """지금 커밋을 부모로 하는 새 커밋을 만들고 브랜치를 옮긴다."""
        parent = self.head_commit
        return self._record(message, () if parent is None else (parent,))

    def merge(self, name):
        """두 브랜치의 끝을 부모로 갖는 병합 커밋을 만든다. 합칠 것이 없으면 None."""
        if name not in self.branches:
            raise GitError(f"Unknown branch: {name}")
        ours, theirs = self.head_commit, self.branches[name]
        if ours is None or theirs is None:
            raise GitError("No commits yet")
        if ours == theirs or any(commit.hash == theirs for commit in ancestors(self.graph, ours)):
            return None
        return self._record(f"Merge branch '{name}' into {self.head}", (ours, theirs))

    def find(self, commit_hash):
        commit = self.graph.get(commit_hash.lower())
        if commit is None:
            raise GitError(f"Unknown commit: {commit_hash}")
        return commit

    def _record(self, message, parents):
        timestamp = self._clock()
        commit = Commit(
            hash=self._new_hash(message, timestamp, parents),
            message=message,
            author=self.user,
            timestamp=timestamp,
            parents=parents,
        )
        self.graph.add(commit)
        self.index.add(commit)
        self.branches[self.head] = commit.hash
        return commit

    def _new_hash(self, message, timestamp, parents):
        """커밋 내용으로 SHA-1을 만들고 앞 7자리를 쓴다.

        7자리만 쓰면 드물게 겹칠 수 있다. 겹치면 숫자를 바꿔 다시 만들어
        세션 안에서 hash가 반드시 하나뿐이게 한다.
        """
        attempt = 0
        while True:
            content = "\0".join((*parents, self.user, timestamp.isoformat(), message, str(attempt)))
            digest = hashlib.sha1(content.encode("utf-8", "surrogatepass")).hexdigest()[:HASH_LENGTH]
            if digest not in self.graph:
                return digest
            attempt += 1

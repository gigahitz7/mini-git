"""명령어 해석과 화면 출력."""

import shlex

from minigit.diff import diff_lines
from minigit.graph import ancestors, shortest_path, topological_order
from minigit.repository import GitError, Repository
from minigit.sorting import merge_sort

INVALID = "Invalid args"
SORT_KEYS = {
    "date": lambda commit: commit.timestamp,
    "author": lambda commit: commit.author.lower(),
}


class Cli:
    """명령어 한 줄을 받아 출력할 문자열을 돌려준다."""

    def __init__(self):
        self.repo = None
        self._handlers = {  # 이름: (필요한 인자 수, 처리 함수)
            "INIT": ((1,), self._init),
            "USER": ((1,), self._user),
            "BRANCH": ((1,), self._branch),
            "SWITCH": ((1,), self._switch),
            "COMMIT": ((1,), self._commit),
            "MERGE": ((1,), self._merge),
            "LOG": ((0, 1), self._log),
            "PATH": ((2,), self._path),
            "ANCESTORS": ((1,), self._ancestors),
            "SEARCH": ((1,), self._search),
            "DIFF": ((2,), self._diff),
        }

    def execute(self, line):
        """명령어를 실행한다. 이름은 대소문자를 구분하지 않는다."""
        try:
            words = shlex.split(line)
        except ValueError:  # 따옴표를 닫지 않음
            return INVALID
        if not words:
            return ""
        name, args = words[0].upper(), words[1:]
        if name not in self._handlers:
            return f"Unknown command: {words[0]}"
        counts, handler = self._handlers[name]
        if len(args) not in counts or any(not arg.strip() for arg in args):
            return INVALID
        if self.repo is None and name not in ("INIT", "DIFF"):
            return "Not initialized. Run: INIT <user_name>"
        try:
            return handler(*args)
        except GitError as error:
            return str(error)

    # ---- 저장소와 브랜치 ----

    def _init(self, user):
        if self.repo is not None:
            return "Already initialized"  # 실수로 다시 쳐서 커밋을 모두 잃지 않게 한다
        self.repo = Repository(user)
        return f"Initialized repository.\nCurrent branch: {self.repo.head}\nCurrent user: {user}"

    def _user(self, name):
        self.repo.user = name
        return f"Current user: {name}"

    def _branch(self, name):
        self.repo.branch(name)
        return f"Created branch: {name}"

    def _switch(self, name):
        self.repo.switch(name)
        return f"Switched to branch: {name}"

    def _commit(self, message):
        return self._created(self.repo.commit(message))

    def _merge(self, name):
        commit = self.repo.merge(name)
        return "Already up to date." if commit is None else self._created(commit)

    def _created(self, commit):
        return f"[{self.repo.head} {commit.hash}] {commit.message}"

    # ---- 로그와 탐색 ----

    def _log(self, option=None):
        if option is None:
            commits = topological_order(self.repo.graph)
        else:
            name, _, field = option.partition("=")
            if name != "--sort-by" or field not in SORT_KEYS:
                return INVALID
            commits = merge_sort(self.repo.graph, SORT_KEYS[field])
        return "\n".join(self._describe(commit) for commit in commits) or "No commits yet"

    def _describe(self, commit):
        labels = [
            f"HEAD -> {name}" if name == self.repo.head else name
            for name, target in self.repo.branches.items()
            if target == commit.hash
        ]
        label = f" [{', '.join(labels)}]" if labels else ""
        merged = f"\n    Merge: {' '.join(commit.parents)}" if len(commit.parents) > 1 else ""
        return f"commit {commit.hash} ({commit.author}, {commit.timestamp:%Y-%m-%d %H:%M:%S}){label}{merged}\n    {commit.message}"

    def _path(self, first, second):
        path = shortest_path(self.repo.graph, self.repo.find(first).hash, self.repo.find(second).hash)
        return "No path" if path is None else "Path: " + " -> ".join(path)

    def _ancestors(self, commit_hash):
        found = ancestors(self.repo.graph, self.repo.find(commit_hash).hash)
        return self._listing(found, "ancestor") if found else "No ancestors"

    # ---- 검색과 비교 ----

    def _search(self, query):
        if query.startswith("--"):
            name, _, author = query.partition("=")
            if name != "--author" or not author.strip():
                return INVALID
            hashes = self.repo.index.find_author(author)
        else:
            hashes = self.repo.index.find_keyword(query)
        return self._listing([self.repo.find(h) for h in hashes], "commit")

    @staticmethod
    def _listing(commits, noun):
        title = f"Found {len(commits)} {noun}{'' if len(commits) == 1 else 's'}"
        return "\n".join([title + (":" if commits else ""), *(f"- {c.hash}: {c.message} ({c.author})" for c in commits)])

    def _diff(self, old_name, new_name):
        texts = []
        for name in (old_name, new_name):
            try:
                with open(name, encoding="utf-8") as file:
                    texts.append(file.read().splitlines())
            except (OSError, UnicodeDecodeError):
                return f"Cannot read file: {name}"
        lines = diff_lines(*texts)
        counts = {mark: sum(kind == mark for kind, _ in lines) for mark in " -+"}
        summary = f"공통 {counts[' ']}줄, 삭제 {counts['-']}줄, 추가 {counts['+']}줄"
        return "\n".join([*(f"{mark} {text}".rstrip() for mark, text in lines), summary])

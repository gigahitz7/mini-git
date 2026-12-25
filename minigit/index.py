"""역색인: 단어 → 그 단어가 들어 있는 커밋 목록."""


def tokenize(message):
    """공백으로 나누고 소문자로 바꾼다. 한 메시지 안의 중복은 한 번만 센다."""
    return list(dict.fromkeys(message.lower().split()))


class InvertedIndex:
    """키워드와 작성자로 커밋 hash를 바로 찾는다.

    커밋을 만들 때 한 번 정리해 두면, 찾을 때 모든 커밋을 읽지 않아도 된다.
    """

    def __init__(self):
        self._by_keyword = {}
        self._by_author = {}

    def add(self, commit):
        """새 커밋의 단어와 작성자를 등록한다. O(메시지 길이)"""
        for word in tokenize(commit.message):
            self._by_keyword.setdefault(word, []).append(commit.hash)
        self._by_author.setdefault(commit.author.lower(), []).append(commit.hash)

    def find_keyword(self, text):
        """단어가 여러 개면 모두 들어 있는 커밋만 돌려준다. 만든 순서를 지킨다."""
        postings = [self._by_keyword.get(word, []) for word in tokenize(text)]
        if not postings:
            return []
        rest = [set(hashes) for hashes in postings[1:]]
        return [h for h in postings[0] if all(h in hashes for hashes in rest)]

    def find_author(self, name):
        return list(self._by_author.get(name.lower(), []))

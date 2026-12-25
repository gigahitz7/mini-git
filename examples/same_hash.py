"""같은 내용과 같은 시각이면 같은 hash가, 하나라도 다르면 다른 hash가 나오는지 본다."""

import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from minigit.repository import Repository

MOMENT = datetime(2026, 1, 1, 9, 0)


def history(first_message):
    """시계를 고정하고 커밋 두 개를 만든 뒤 hash를 돌려준다."""
    repo = Repository("Alice", clock=lambda: MOMENT)
    return [repo.commit(first_message).hash, repo.commit("Add login").hash]


print("첫 번째 실행      ", history("Initial commit"))
print("똑같이 다시       ", history("Initial commit"))
print("첫 메시지만 바꾸면", history("Initial commit!"), "← 뒤의 커밋도 함께 바뀜")

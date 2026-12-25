"""이어지지 않은 두 커밋 사이에는 경로가 없음을 확인한다."""

import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from minigit.cli import Cli
from minigit.graph import Commit

cli = Cli()
print(cli.execute("init Alice"))
print(cli.execute('commit "Initial commit"'))
cli.repo.graph.add(Commit("fffffff", "Unrelated root", "Bob", datetime.now(), ()))
print(cli.execute(f"path {cli.repo.head_commit} fffffff"))

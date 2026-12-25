"""Mini Git 실행 파일. 실행: python3 main.py"""

from minigit.cli import Cli

PROMPT = "mini-git> "


def main():
    """exit, quit 또는 입력 끝(Ctrl+D)까지 명령을 읽고 실행한다."""
    cli = Cli()
    while True:
        try:
            line = input(PROMPT).strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if line.lower() in ("exit", "quit"):
            return
        output = cli.execute(line)
        if output:
            print(output)


if __name__ == "__main__":
    main()

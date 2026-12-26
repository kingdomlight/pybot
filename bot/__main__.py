"""Fixed interface: one reply per input line. Put bot logic in bot/modules/."""
import sys

from .runtime import reply


def _write_line(text):
    try:
        sys.stdout.write(text + "\n")
    except UnicodeEncodeError:
        encoding = sys.stdout.encoding or "utf-8"
        safe = text.encode(encoding, errors="backslashreplace").decode(encoding)
        sys.stdout.write(safe + "\n")
    sys.stdout.flush()


def _prepare_input():
    try:
        encoding = (sys.stdin.encoding or "").lower().replace("_", "-")
        if encoding in ("ascii", "us-ascii", "ansi-x3.4-1968"):
            sys.stdin.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, OSError, ValueError):
        pass


def main():
    _prepare_input()
    memory = {}
    for line in sys.stdin:
        try:
            answer = reply(line.rstrip("\r\n"), memory)
            answer = " ".join(str(answer).split()) or "你好！"
        except Exception:  # noqa: BLE001 - preserve the bot interface
            answer = "你好！"
        _write_line(answer)


if __name__ == "__main__":
    main()

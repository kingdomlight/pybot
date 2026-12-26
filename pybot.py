#!/usr/bin/env python3
"""Chat with PyBot in a terminal.

    python -m pybot                          interactive chat
    python -m pybot -p "your message"        one reply, then exit
    echo "your message" | python -m pybot    one reply per input line

PyBot itself is the `bot` package next to this file, exactly as the swarm of agents wrote it.
This file only adds the command line. It holds no chatbot logic of its own.
"""
import argparse
import os
import random
import re
import sys
import time

__version__ = "0.1.0"

# The commit that `bot/` was copied from.
SOURCE_COMMIT = "8765b46d680059f0315dab474e61e0b3a5587d99"

# The first lines of the interactive chat: the name in FIGlet's "slant" lettering, then one line
# saying what PyBot is.
LOGO = r"""
    ____        ____        __
   / __ \__  __/ __ )____  / /_
  / /_/ / / / / __  / __ \/ __/
 / ____/ /_/ / /_/ / /_/ / /_
/_/    \__, /_____/\____/\__/
      /____/
""".strip("\n")
TAGLINE = "一个用纯 Python 编写的聊天机器人。无需模型，无需训练，只有规则。"

# What the interactive chat puts in front of each turn.
USER_PREFIX = "你："
BOT_PREFIX = "机器人："

HINT = "输入消息后按回车。/reset 开始新对话，/exit 退出。"

HELP = """命令：
  /reset   清屏并开始新对话（机器人会忘记之前的内容）
  /help    显示帮助
  /exit    退出（也可以按 Ctrl+D）"""


def load_bot():
    """Import the bot's runtime. The first start compiles every module, so it takes longer."""
    try:
        from bot import runtime
    except ModuleNotFoundError as error:
        if error.name != "bot":
            raise
        # Run from another directory: the bot package sits next to this file.
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from bot import runtime
    return runtime


def answer(runtime, text, memory):
    """One turn: (reply, module, seconds).

    Mirrors bot/__main__.py: the reply is one non-empty line, and a turn never raises.
    """
    start = time.perf_counter()
    try:
        result = runtime.turn(text, memory)
        reply = " ".join(str(result["reply"]).split()) or "你好！"
        module = result.get("module")
    except Exception:  # noqa: BLE001 - keep the bot's interface: always one reply
        reply, module = "你好！", None
    return reply, module, time.perf_counter() - start


def details(module, seconds):
    labels = {"chat": "聊天", "answers": "知识", "memory_store": "记忆", "greeting": "问候",
              "fallback": "兜底", "arbiter": "仲裁", "chinese": "中文", "chinese_chat": "中文对话"}
    return "[模块：%s | %.0f 毫秒]" % (labels.get(module, module or "无"), seconds * 1000)


def _write_text(stream, text):
    try:
        stream.write(text)
    except UnicodeEncodeError:
        encoding = stream.encoding or "utf-8"
        safe = text.encode(encoding, errors="backslashreplace").decode(encoding)
        stream.write(safe)
    stream.flush()


def _write_line(stream, text):
    _write_text(stream, text + "\n")


def _prepare_input():
    try:
        encoding = (sys.stdin.encoding or "").lower().replace("_", "-")
        if encoding in ("ascii", "us-ascii", "ansi-x3.4-1968"):
            sys.stdin.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, OSError, ValueError):
        pass


def _input(prompt):
    encoding = sys.stdout.encoding or "utf-8"
    try:
        prompt.encode(encoding)
    except UnicodeEncodeError:
        _write_text(sys.stdout, prompt)
        return input()
    return input(prompt)


class _Parser(argparse.ArgumentParser):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._optionals.title = "选项"
        self._positionals.title = "位置参数"

    def format_usage(self):
        return "用法：%s [选项]\n" % self.prog

    def format_help(self):
        return super().format_help().replace("usage:", "用法：").replace("options:", "选项：").replace("选项:", "选项：")

    def error(self, message):
        if message.startswith("unrecognized arguments:"):
            message = "无法识别的参数：" + message.split(":", 1)[1].strip()
        elif "invalid int value" in message:
            message = re.sub(r"argument ([^:]+): invalid int value: (.+)", r"参数 \1：需要整数，而不是 \2", message)
        elif "expected one argument" in message:
            message = "缺少参数值"
        elif "the following arguments are required" in message:
            message = "缺少必需参数：" + message.split(":", 1)[-1].strip()
        self.print_usage(sys.stderr)
        self.exit(2, "%s：参数错误：%s\n" % (self.prog, message))

    def _print_message(self, message, file=None):
        if message:
            _write_text(file or sys.stderr, message)


def one_shot(runtime, args):
    """-p without -i: print the reply to one message and exit."""
    reply, module, seconds = answer(runtime, args.prompt, {})
    _write_line(sys.stdout, reply)
    if args.verbose:
        _write_line(sys.stderr, details(module, seconds))


def pipe(runtime, args):
    """Input that is not a terminal: one reply per line, like `python -m bot`."""
    memory = {}
    for line in sys.stdin:
        reply, module, seconds = answer(runtime, line.rstrip("\r\n"), memory)
        _write_line(sys.stdout, reply)
        if args.verbose:
            _write_line(sys.stderr, details(module, seconds))


def opening():
    """What the chat shows when it starts, and again after /reset."""
    _write_line(sys.stdout, LOGO + "\n")
    _write_line(sys.stdout, TAGLINE)
    _write_line(sys.stdout, HINT + "\n")


def clear_screen():
    """Wipe the terminal, including what has scrolled off the top."""
    if os.name == "nt":
        os.system("cls")
    else:
        # Cursor to the top, erase the screen, erase the scrollback.
        sys.stdout.write("\033[H\033[2J\033[3J")
        sys.stdout.flush()


def chat(runtime, args):
    """An interactive conversation in the terminal.

    Every turn is labelled with who is speaking: `user: ` in front of what you type and
    `pybot: ` in front of the reply. /reset clears the conversation: PyBot forgets it, and in a
    terminal the screen is wiped back to the opening.
    """
    try:
        import readline  # noqa: F401 - line editing and history for input()
    except ImportError:
        pass
    opening()
    memory = {}
    first = args.prompt
    while True:
        if first is not None:
            text, first = first, None
            _write_line(sys.stdout, USER_PREFIX + text)
        else:
            try:
                text = _input(USER_PREFIX)
            except (EOFError, KeyboardInterrupt):
                print()
                break
        command = text.strip().lower()
        if command in ("/exit", "/quit", "/bye", "/退出"):
            break
        if command in ("/reset", "/重置", "/重新开始"):
            memory = {}
            if args.seed is not None:
                random.seed(args.seed)
            if sys.stdout.isatty():
                clear_screen()
                opening()
            else:
                _write_line(sys.stdout, "新对话。\n")
            continue
        if command in ("/help", "/帮助"):
            _write_line(sys.stdout, HELP + "\n")
            continue
        if not command:
            continue
        reply, module, seconds = answer(runtime, text, memory)
        _write_line(sys.stdout, BOT_PREFIX + reply)
        if args.verbose:
            _write_line(sys.stdout, details(module, seconds))
        print()


def main(argv=None):
    parser = _Parser(
        prog="pybot",
        add_help=False,
        description="与 PyBot 聊天：一个用纯 Python 编写的规则型聊天机器人。",
        epilog="不带选项时启动交互式聊天；管道输入时每行输出一条回复。")
    parser.add_argument("-h", "--help", action="help", help="显示帮助并退出")
    parser.add_argument("-p", "--prompt", metavar="文本",
                        help="回复这条消息后退出")
    parser.add_argument("-i", "--interactive", action="store_true",
                        help="配合 -p，在首次回复后继续聊天")
    parser.add_argument("-s", "--seed", type=int, metavar="数字",
                        help="固定随机种子，使回复可重复")
    parser.add_argument("-v", "--verbose", action="store_true",
                        help="显示回复来自哪个模块以及耗时")
    parser.add_argument("--version", action="version",
                        help="显示版本并退出",
                        version="pybot %s（引擎提交 %s）" % (__version__, SOURCE_COMMIT[:12]))
    args = parser.parse_args(argv)
    _prepare_input()

    if args.seed is not None:
        random.seed(args.seed)
    interactive = (args.prompt is None and sys.stdin.isatty()) or (args.prompt is not None and args.interactive)
    if interactive:
        status = "正在加载 PyBot……"
        _write_text(sys.stderr, status)
    runtime = load_bot()
    if interactive:
        _write_text(sys.stderr, "\r" + " " * len(status) + "\r")
        chat(runtime, args)
    elif args.prompt is not None:
        one_shot(runtime, args)
    else:
        pipe(runtime, args)
    return 0


if __name__ == "__main__":
    sys.exit(main())

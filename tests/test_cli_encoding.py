import argparse
import io
import os
import subprocess
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import pybot  # noqa: E402


class StubRuntime:
    def turn(self, text, memory):
        return {"reply": "Cost: £10 — 你好", "module": "stub"}


class GBK(io.TextIOWrapper):
    def __init__(self):
        super().__init__(io.BytesIO(), encoding="gbk", errors="strict", write_through=True)


class DynamicOutputEncoding(unittest.TestCase):
    def output(self, call):
        stream = GBK()
        with mock.patch.object(sys, "stdout", stream):
            call(stream)
        stream.flush()
        return stream.buffer.getvalue().decode("gbk")

    def test_one_shot_escapes_characters_the_stream_cannot_encode(self):
        args = argparse.Namespace(prompt="hello", verbose=False)
        text = self.output(lambda stream: pybot.one_shot(StubRuntime(), args))
        self.assertIn(r"\xa3", text)

    def test_pipe_escapes_characters_the_stream_cannot_encode(self):
        args = argparse.Namespace(verbose=False)
        stdin = io.StringIO("hello\n")
        with mock.patch.object(sys, "stdin", stdin):
            text = self.output(lambda stream: pybot.pipe(StubRuntime(), args))
        self.assertIn(r"\xa3", text)

    def test_chat_escapes_both_user_echo_and_reply(self):
        args = argparse.Namespace(prompt="£10", interactive=True, seed=None, verbose=False)
        with mock.patch("builtins.input", side_effect=["/exit"]):
            text = self.output(lambda stream: pybot.chat(StubRuntime(), args))
        self.assertIn(pybot.USER_PREFIX + r"\xa310", text)
        self.assertIn(pybot.BOT_PREFIX + r"Cost: \xa310", text)
    def test_help_and_version_escape_on_an_ascii_stream(self):
        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "ascii"
        for option in ("--help", "--version"):
            with self.subTest(option=option):
                result = subprocess.run(
                    [sys.executable, "-B", "-m", "pybot", option],
                    capture_output=True, env=env, cwd=ROOT, timeout=120)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertTrue(result.stdout)
                self.assertIn(b"\\u", result.stdout)

    def test_bot_loop_escapes_chinese_on_an_ascii_stream(self):
        from bot.__main__ import main as bot_main

        source = io.StringIO("你好\n")
        stream = io.TextIOWrapper(io.BytesIO(), encoding="ascii", errors="strict", write_through=True)
        with mock.patch.object(sys, "stdin", source), mock.patch.object(sys, "stdout", stream):
            bot_main()
        stream.flush()
        self.assertIn(b"\\u", stream.buffer.getvalue())
    def test_real_ascii_interactive_and_pipe_paths_do_not_crash(self):
        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "ascii"
        interactive = subprocess.run(
            [sys.executable, "-B", "-m", "pybot", "-p", "hello", "-i"],
            input=b"/exit\n", capture_output=True, env=env, cwd=ROOT, timeout=120)
        self.assertEqual(interactive.returncode, 0, interactive.stderr)
        piped = subprocess.run(
            [sys.executable, "-B", "-m", "pybot"],
            input="你好\n".encode("utf-8"), capture_output=True, env=env,
            cwd=ROOT, timeout=120)
        self.assertEqual(piped.returncode, 0, piped.stderr)
        self.assertIn(b"\\u", piped.stdout)
        bot_loop = subprocess.run(
            [sys.executable, "-B", "-m", "bot"],
            input="你好\n".encode("utf-8"), capture_output=True, env=env,
            cwd=ROOT, timeout=120)
        self.assertEqual(bot_loop.returncode, 0, bot_loop.stderr)
        self.assertIn(b"\\u", bot_loop.stdout)


if __name__ == "__main__":
    unittest.main()

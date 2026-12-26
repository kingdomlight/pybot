import contextlib
import io
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from bot import runtime  # noqa: E402


class ChineseCodeSkills(unittest.TestCase):
    def say(self, text, memory=None):
        return runtime.turn(text, {} if memory is None else memory)["reply"]

    def python_code(self, reply):
        match = re.search(r"```python\n(.*?)\n```", reply, re.S)
        self.assertIsNotNone(match, reply)
        return match.group(1)

    def run_python(self, code):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            exec(code, {})
        return output.getvalue().strip()

    def test_python_hello_world_is_executable(self):
        reply = self.say("用Python写一个Hello World")
        self.assertIn("Python", reply)
        self.assertEqual("Hello, World!", self.run_python(self.python_code(reply)))

    def test_python_sum_function_has_expected_output(self):
        memory = {}
        reply = self.say("写一个Python函数计算两数之和", memory)
        self.assertIn("def add", reply)
        self.assertEqual("8", self.run_python(self.python_code(reply)))
        self.assertIn("8", self.say("运行结果是什么", memory))
        self.assertIn("参数", self.say("再解释一下", memory))

    def test_javascript_dedupe_and_language_switch(self):
        memory = {}
        reply = self.say("JavaScript写一个数组去重", memory)
        self.assertIn("```javascript", reply)
        self.assertIn("new Set", reply)
        reply = self.say("换成Python", memory)
        self.assertIn("```python", reply)
        self.assertIn("dict.fromkeys", reply)

    def test_common_algorithms_are_available(self):
        cases = (
            ("帮我写一个冒泡排序", "bubble_sort", "[1, 3, 5, 8]"),
            ("写一个斐波那契数列", "fibonacci", "13"),
            ("判断一个数是不是质数", "is_prime", "True"),
            ("写一个阶乘函数", "factorial", "120"),
            ("Python反转字符串hello", "[::-1]", "olleh"),
        )
        for text, marker, expected in cases:
            with self.subTest(text=text):
                reply = self.say(text)
                self.assertIn(marker, reply)
                self.assertEqual(expected, self.run_python(self.python_code(reply)))

    def test_file_and_json_examples_are_concrete(self):
        self.assertIn('open("data.txt"', self.say("Python怎么读取文件"))
        self.assertIn('open("output.txt", "w"', self.say("Python写入文件示例"))
        reply = self.say("用Python解析JSON")
        self.assertEqual("小明", self.run_python(self.python_code(reply)))

    def test_code_error_request_asks_for_code_and_error(self):
        reply = self.say("这段代码有语法错误")
        self.assertIn("代码", reply)
        self.assertIn("报错", reply)

    def test_code_request_uses_chinese_chat_layer(self):
        memory = {}
        result = runtime.turn("用Python写一个Hello World", memory)
        self.assertEqual("chinese_chat", result["module"])
        self.assertEqual("code", memory["zh_chat"]["skill"])
        self.assertEqual("hello:python", memory["zh_chat"]["skill_detail"])


if __name__ == "__main__":
    unittest.main()

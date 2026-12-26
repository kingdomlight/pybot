import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from bot import runtime  # noqa: E402


class ChineseExtendedSkills(unittest.TestCase):
    def say(self, text, memory=None):
        return runtime.turn(text, {} if memory is None else memory)["reply"]

    def test_brain_teaser_hints_and_rotation(self):
        memory = {}
        self.assertIn("越洗越脏", self.say("来个脑筋急转弯", memory))
        self.assertIn("洗涤", self.say("不知道", memory))
        self.assertIn("透明", self.say("再提示一下", memory))
        self.assertIn("答对了", self.say("水", memory))
        self.assertIn("走到哪", self.say("换一个", memory))

    def test_idiom_chain_validation_and_hint(self):
        memory = {}
        self.assertIn("一心一意", self.say("玩成语接龙", memory))
        self.assertIn("意气风发", self.say("意气风发", memory))
        self.assertIn("发", self.say("一心一意", memory))
        self.assertIn("发扬光大", self.say("提示", memory))

    def test_number_guessing_accepts_pure_digits(self):
        memory = {}
        self.assertIn("1 到 100", self.say("玩猜数字", memory))
        answer = int(memory["zh_chat"]["skill_detail"])
        wrong = answer + 1 if answer < 100 else answer - 1
        reply = self.say(str(wrong), memory)
        self.assertIn("偏大" if wrong > answer else "偏小", reply)
        self.assertIn("猜对了", self.say(str(answer), memory))

    def test_mock_interview_role_questions_and_exit(self):
        memory = {}
        self.assertIn("岗位", self.say("模拟面试", memory))
        self.assertIn("程序员", self.say("程序员", memory))
        self.assertIn("下一题", self.say("我做过三年后端开发，负责过两个核心项目", memory))
        self.assertIn("第 3 题", self.say("换一题", memory))
        self.assertIn("停", self.say("退出", memory))
        self.assertEqual("", memory["zh_chat"]["skill"])

    def test_mock_interview_can_start_with_a_general_question(self):
        for request in ("问我第一个问题", "先问吧", "直接开始"):
            with self.subTest(request=request):
                memory = {}
                self.assertIn("岗位", self.say("模拟面试", memory))
                reply = self.say(request, memory)
                self.assertIn("第 1 题", reply)
                self.assertIn("介绍你自己", reply)

    def test_english_speaking_accepts_pure_english_answers(self):
        memory = {}
        self.assertIn("favorite way", self.say("练英语口语", memory))
        self.assertIn("last weekend", self.say("I like reading", memory))
        self.assertIn("place", self.say("换一个", memory))

    def test_cold_facts_do_not_repeat_immediately(self):
        memory = {}
        first = self.say("讲个冷知识", memory)
        second = self.say("再讲一个", memory)
        self.assertIn("冷知识", first)
        self.assertIn("冷知识", second)
        self.assertNotEqual(first, second)

    def test_naming_uses_requested_style(self):
        memory = {}
        self.assertIn("方向", self.say("帮我起个网名", memory))
        styled = self.say("古风", memory)
        self.assertTrue(any(word in styled for word in ("清和", "云舒", "听澜", "砚舟", "南山", "沐白")), styled)
        self.assertIn("再给你", self.say("再给一个", memory))

    def test_tongue_twisters_rotate(self):
        memory = {}
        first = self.say("来个绕口令", memory)
        second = self.say("再来一个", memory)
        self.assertIn("绕口令", first)
        self.assertIn("再来一段", second)
        self.assertNotEqual(first, second)

    def test_skill_trigger_defers_direct_help_reply(self):
        result = runtime.turn("帮我起个网名", {})
        self.assertEqual("chinese_chat", result["module"])
        self.assertIn("方向", result["reply"])


if __name__ == "__main__":
    unittest.main()

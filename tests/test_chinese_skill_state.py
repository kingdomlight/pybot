import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from bot import runtime  # noqa: E402


class ChineseSkillStateIsolation(unittest.TestCase):
    def say(self, text, memory):
        return runtime.turn(text, memory)["reply"]

    def test_strong_topic_switches_clear_active_skills(self):
        cases = (
            ("用Python写一个Hello World", "你好", ("你好", "嗨")),
            ("写一首关于月亮的诗", "谢谢", ("不客气",)),
            ("写一个短故事", "我饿了", ("饮食", "吃")),
            ("模拟面试", "你好", ("你好", "嗨")),
            ("来个脑筋急转弯", "我饿了", ("饮食", "吃")),
            ("把这句话改成更礼貌的说法", "我想学英语", ("英语",)),
            ("练英语口语", "你好", ("你好", "嗨")),
        )
        for start, interruption, expected in cases:
            with self.subTest(start=start, interruption=interruption):
                memory = {}
                self.say(start, memory)
                reply = self.say(interruption, memory)
                self.assertTrue(any(word in reply for word in expected), reply)
                self.assertEqual("", memory["zh_chat"]["skill"])

    def test_new_recommendation_replaces_active_code_skill(self):
        memory = {}
        self.say("用Python写一个Hello World", memory)
        reply = self.say("推荐一本书", memory)
        self.assertIn("推荐书", reply)
        self.assertEqual("", memory["zh_chat"]["skill"])
        self.assertEqual("book", memory["zh_chat"]["recommendation_kind"])

    def test_safety_route_clears_active_skill(self):
        for start in ("写一首关于月亮的诗", "玩猜数字"):
            with self.subTest(start=start):
                memory = {}
                self.say(start, memory)
                safety = self.say("我不想活了", memory)
                self.assertIn("急救", safety)
                self.assertEqual("", memory["zh_chat"]["skill"])
                self.assertNotIn("1 到 100", self.say("为什么", memory))

    def test_direct_personal_fact_clears_active_number_skill(self):
        memory = {}
        self.say("玩猜数字", memory)
        self.say("我改住上海了", memory)
        reply = self.say("为什么", memory)
        self.assertEqual("", memory["zh_chat"]["skill"])
        self.assertNotIn("1 到 100", reply)

    def test_translation_replaces_active_code_skill(self):
        memory = {}
        self.say("用Python写一个Hello World", memory)
        reply = self.say("把hello翻译成中文", memory)
        self.assertIn("你好", reply)
        self.assertEqual("", memory["zh_chat"]["skill"])

    def test_old_skill_does_not_capture_later_why(self):
        memory = {}
        self.say("写一个短故事", memory)
        self.say("我饿了", memory)
        reply = self.say("为什么", memory)
        self.assertNotIn("结局", reply)
        self.assertNotIn("故事", reply)
        self.assertEqual("", memory["zh_chat"]["skill"])


if __name__ == "__main__":
    unittest.main()

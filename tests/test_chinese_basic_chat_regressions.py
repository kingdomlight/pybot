import datetime
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from bot import runtime  # noqa: E402


class ChineseBasicChatRegressions(unittest.TestCase):
    def say(self, text, memory=None):
        return runtime.turn(text, {} if memory is None else memory)["reply"]

    def test_reported_screenshot_sequence(self):
        memory = {}
        self.assertIn("日常", self.say("你会什么", memory))
        self.assertIn("2", self.say("1+1", memory))
        self.assertIn("2", self.say("一加一等于几", memory))
        self.assertIn("2", self.say("1+1等于几", memory))
        self.assertIn("猜谜语", self.say("我和你看个游戏吧", memory))
        self.assertIn("苹果", self.say("你不想想轻松的还是烧脑的？", memory))

    def test_reported_calendar_and_self_question_sequence(self):
        memory = {}
        now = datetime.datetime.now()
        cases = (
            ("哪一年几月？", ("%d 年" % now.year, "%d 月" % now.month)),
            ("今年是哪一年", ("%d 年" % now.year,)),
            ("你在做什么", ("消息", "回答")),
            ("你会聊天吗", ("陪你", "聊天")),
            ("？", ("问什么",)),
        )
        for text, expected in cases:
            with self.subTest(text=text):
                reply = self.say(text, memory)
                self.assertTrue(any(word in reply for word in expected), reply)
                self.assertNotIn("我可能还没理解", reply)
                self.assertNotIn("我听到了。这件事", reply)
                self.assertNotEqual(memory["zh_chat"]["awaiting"], "detail")

    def test_calendar_and_chat_question_variants(self):
        now = datetime.datetime.now()
        calendar_cases = (
            ("哪年哪月", ("%d 年" % now.year, "%d 月" % now.month)),
            ("今年几月", ("%d 月" % now.month,)),
            ("现在是几月份", ("%d 月" % now.month,)),
            ("哪一年几月几日", ("%d 年" % now.year, "%d 月" % now.month, "%d 日" % now.day)),
            ("嗯，那个，请问今年是哪一年呀", ("%d 年" % now.year,)),
        )
        chat_cases = (
            ("你在干嘛", ("消息", "回答")),
            ("你现在在做什么呢", ("消息", "回答")),
            ("你忙什么呢", ("消息", "回答")),
            ("你能聊天吗", ("陪你", "聊天")),
            ("你会不会聊天", ("陪你", "聊天")),
        )
        for text, expected in calendar_cases + chat_cases:
            with self.subTest(text=text):
                reply = self.say(text)
                self.assertTrue(any(word in reply for word in expected), reply)
                self.assertNotIn("我可能还没理解", reply)

    def test_self_question_interrupts_stale_detail_state(self):
        memory = {"zh_chat": {"topic": "clarify", "awaiting": "detail", "last_bot": "我听到了。"}}
        self.assertIn("陪你", self.say("你会聊天吗", memory))
        self.assertEqual(memory["zh_chat"]["awaiting"], "")

    def test_symbolic_arithmetic_variants(self):
        cases = (
            ("1+1", "2"), ("1 ＋ 1", "2"), ("2-1等于几", "1"),
            ("3×4", "12"), ("8/2等于几", "4"), ("一加一等于几", "2"),
        )
        for text, expected in cases:
            with self.subTest(text=text):
                reply = self.say(text)
                self.assertIn(expected, reply)
                self.assertNotIn("无法完整翻译", reply)

    def test_light_word_chain_game(self):
        memory = {}
        self.assertIn("猜谜语", self.say("我和你看个游戏吧", memory))
        self.assertIn("苹果", self.say("你不想想轻松的还是烧脑的？", memory))
        self.assertIn("果", self.say("结果", memory))
        self.assertIn("果", self.say("水果", memory))

    def test_brainy_riddle_game(self):
        memory = {}
        self.assertIn("越洗越脏", self.say("玩个烧脑的游戏", memory))
        self.assertIn("答对了", self.say("水", memory))
        self.assertIn("太阳", self.say("太阳", memory))
        self.assertIn("答对了", self.say("剪刀", memory))

    def test_coding_and_poetry_capabilities(self):
        self.assertIn("写 Python", self.say("你会写代码吗"))
        self.assertIn("不能直接执行", self.say("你会写代码吗"))
        self.assertIn("静夜思", self.say("你被一首诗"))
        self.assertIn("静夜思", self.say("背诗你会吗"))

    def test_continue_never_leaks_internal_topic_labels(self):
        memory = {"zh_chat": {"topic": "clarify"}}
        reply = self.say("继续", memory)
        self.assertNotIn("clarify", reply)
        self.assertRegex(reply, r"联想|旅行|电影|音乐|食物|城市|开心")

    def test_riddles_rotate_and_hints_progress(self):
        memory = {}
        self.assertIn("越洗越脏", self.say("玩个烧脑的游戏", memory))
        self.assertIn("答对了", self.say("水", memory))
        self.assertIn("太阳", self.say("太阳", memory))
        first_hint = self.say("不知道", memory)
        second_hint = self.say("再提示一下", memory)
        self.assertIn("嘴巴", first_hint)
        self.assertIn("张开", second_hint)
        self.assertNotEqual(first_hint, second_hint)
        self.assertIn("有脸", self.say("剪刀", memory))
        self.assertIn("走到哪", self.say("换一个", memory))

    def test_random_association_offers_a_fresh_topic(self):
        reply = self.say("随机联想")
        self.assertRegex(reply, r"联想|旅行|电影|音乐|食物|城市|开心")
        self.assertNotIn("我可能还没理解", reply)

    def test_quiz_game(self):
        memory = {}
        self.assertIn("行星", self.say("玩问答游戏", memory))
        self.assertIn("答对了", self.say("木星", memory))
        self.assertIn("太平洋", self.say("太平洋", memory))


if __name__ == "__main__":
    unittest.main()

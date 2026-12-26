import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from bot import runtime  # noqa: E402


class ChineseRecallAndRecap(unittest.TestCase):
    def say(self, text, memory):
        return runtime.turn(text, memory)["reply"]

    def test_city_change_updates_combined_personal_recall(self):
        memory = {}
        self.say("我叫小明，我住在北京，我喜欢咖啡", memory)
        reply = self.say("我改住上海了", memory)
        self.assertIn("上海", reply)
        combined = self.say("我叫什么，住哪，喜欢什么", memory)
        self.assertIn("小明", combined)
        self.assertIn("上海", combined)
        self.assertIn("咖啡", combined)
        self.assertNotIn("北京", combined)

    def test_conversation_recap_uses_recent_topics_and_user_words(self):
        memory = {}
        self.say("我想学英语", memory)
        self.say("我最近睡不好", memory)
        self.say("推荐一部电影", memory)
        recap = self.say("我们之前聊了什么", memory)
        self.assertTrue(any(word in recap for word in ("学习", "英语", "睡眠", "电影")), recap)
        self.assertTrue(any(word in recap for word in ("睡不好", "电影", "英语")), recap)
        self.assertNotIn("我可能还没理解", recap)

    def test_short_summary_after_conversation_is_a_recap(self):
        memory = {}
        self.say("我今天很累", memory)
        self.say("我想听音乐", memory)
        recap = self.say("小结一下", memory)
        self.assertTrue(any(word in recap for word in ("累", "音乐")), recap)
        self.assertNotIn("我听到了。这件事", recap)

    def test_consecutive_recaps_keep_conversation_context(self):
        memory = {}
        self.say("我想学英语", memory)
        self.say("我最近睡不好", memory)
        self.say("我们之前聊了什么", memory)
        recap = self.say("小结一下", memory)
        self.assertIn("英语", recap)
        self.assertIn("睡不好", recap)
        self.assertNotIn("我们之前聊了什么", recap)

    def test_empty_conversation_recap_is_honest(self):
        reply = self.say("我们之前聊了什么", {})
        self.assertTrue(any(word in reply for word in ("还没有", "没有聊", "具体内容")), reply)


if __name__ == "__main__":
    unittest.main()

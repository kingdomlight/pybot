import os
import random
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from bot import runtime  # noqa: E402


class ChineseRandomAssociation(unittest.TestCase):
    def setUp(self):
        random.seed(0)

    def say(self, text, memory):
        return runtime.turn(text, memory)["reply"]

    def test_association_can_be_expanded_and_continued(self):
        memory = {}
        first = self.say("随机联想", memory)
        topic = memory["zh_chat"]["association_topic"]
        self.assertTrue(topic)
        second = self.say("这个展开聊聊", memory)
        third = self.say("继续", memory)
        self.assertNotEqual(first, second)
        self.assertNotEqual(second, third)
        self.assertFalse(any(marker in second + third for marker in ("我听到了。这件事", "我可能还没理解")), second + third)

    def test_another_association_rotates_the_prompt(self):
        memory = {}
        first = self.say("发散思维", memory)
        second = self.say("再来一个", memory)
        self.assertNotEqual(first, second)
        self.assertTrue(memory["zh_chat"]["association_topic"])

    def test_music_association_keeps_focus_after_expansion(self):
        memory = {}
        prompt = "我联想到“音乐”。最近有没有一首歌，一听就让你想起某个场景？"
        with mock.patch("bot.chinese_chat.random.choice", return_value=prompt):
            self.say("随机联想", memory)
        expanded = self.say("这个展开聊聊", memory)
        continued = self.say("继续", memory)
        self.assertIn("歌", expanded)
        self.assertIn("音乐", continued)
        self.assertNotIn("我听到了。这件事", continued)

    def test_safety_route_clears_association_focus(self):
        memory = {}
        self.say("随机联想", memory)
        self.say("我不想活了", memory)
        reply = self.say("为什么", memory)
        self.assertFalse(memory["zh_chat"]["association_active"])
        self.assertNotIn("电影", reply)
        self.assertNotIn("荒岛", reply)

    def test_direct_personal_fact_clears_association_focus(self):
        memory = {}
        self.say("随机联想", memory)
        self.say("我改住上海了", memory)
        reply = self.say("为什么", memory)
        self.assertFalse(memory["zh_chat"]["association_active"])
        self.assertNotIn("荒岛", reply)
        self.assertNotIn("城市联想", reply)

    def test_boredom_can_lead_to_a_new_topic_and_expansion(self):
        memory = {}
        self.say("我好无聊", memory)
        topic = self.say("给我个新话题", memory)
        expanded = self.say("展开说说", memory)
        self.assertTrue(topic)
        self.assertNotEqual(topic, expanded)
        self.assertFalse(any(marker in topic + expanded for marker in ("我听到了。这件事", "我可能还没理解")), topic + expanded)


if __name__ == "__main__":
    unittest.main()

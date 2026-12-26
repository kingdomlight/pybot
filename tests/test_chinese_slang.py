import os
import random
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from bot import runtime  # noqa: E402


class ChineseSlang(unittest.TestCase):
    def setUp(self):
        random.seed(0)

    def say(self, text, memory=None):
        return runtime.turn(text, {} if memory is None else memory)["reply"]

    def test_contemporary_slang_gets_relevant_replies(self):
        cases = (
            ("我emo了", ("emo", "情绪")),
            ("我好emo", ("emo", "情绪")),
            ("我破防了", ("破防", "难受")),
            ("我直接破防", ("破防", "难受")),
            ("我麻了", ("累麻", "震惊")),
            ("我裂开了", ("累麻", "震惊")),
            ("我蚌埠住了", ("破防", "好笑")),
            ("我无语了", ("无语", "厉害")),
            ("我服了", ("无语", "厉害")),
            ("我心态崩了", ("破防", "难受")),
            ("我精神状态良好", ("状态", "好事")),
            ("我脑子嗡嗡的", ("脑子", "歇")),
            ("我CPU烧了", ("脑子", "卡")),
            ("我人没了", ("累麻", "震惊")),
            ("我裂开", ("累麻", "震惊")),
            ("我酸了", ("羡慕", "哪一点")),
            ("我慕了", ("羡慕", "哪一点")),
            ("我磕到了", ("磕到", "上头")),
            ("我锁死了", ("锁死", "上头")),
            ("我OMO", ("惊讶", "什么事")),
        )
        generic = ("我可能还没理解你的具体问题", "可以再说具体一点吗", "我听到了。这件事对你影响最大的是什么")
        for text, words in cases:
            with self.subTest(text=text):
                memory = {}
                reply = self.say(text, memory)
                self.assertRegex(reply, r"[\u3400-\u9fff]")
                self.assertFalse(any(marker in reply for marker in generic), reply)
                self.assertTrue(any(word in reply for word in words), reply)
                self.assertTrue(memory["zh_chat"]["topic"])

    def test_ambiguous_slang_asks_for_clarification(self):
        for text in ("我麻了", "我服了", "我蚌埠住了", "我人没了"):
            with self.subTest(text=text):
                self.assertIn("还是", self.say(text))

    def test_slang_mood_survives_followup(self):
        memory = {}
        self.assertIn("emo", self.say("我emo了", memory))
        reply = self.say("最近工作太累了", memory)
        self.assertIn("累", reply)
        self.assertNotIn("我可能还没理解", reply)

    def test_noisy_slang_inputs_keep_context(self):
        transforms = (
            lambda text: "💬" + text + "！！！",
            lambda text: "请问" + text,
            lambda text: " ".join(text),
        )
        for text in ("我emo了", "我破防了", "我麻了", "我无语了", "我酸了", "我磕到了", "我OMO"):
            for index, transform in enumerate(transforms):
                with self.subTest(text=text, variant=index):
                    reply = self.say(transform(text))
                    self.assertRegex(reply, r"[\u3400-\u9fff]")
                    self.assertNotIn("我可能还没理解", reply)


if __name__ == "__main__":
    unittest.main()

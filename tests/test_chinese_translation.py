import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from bot import chinese_chat, runtime  # noqa: E402


class ChineseTranslationSkills(unittest.TestCase):
    def say(self, text):
        result = runtime.turn(text, {})
        self.assertEqual("chinese_chat", result["module"], result)
        return result["reply"]

    def test_common_chinese_phrases_have_english_translations(self):
        cases = (
            ("你好用英文怎么说", "hello"), ("谢谢的英文是什么", "thank you"),
            ("苹果英语怎么说", "apple"), ("电脑用英语怎么说", "computer"),
            ("再见英文怎么说", "goodbye"), ("我现在很开心用英文怎么说", "i am very happy"),
            ("洗手间在哪里英文怎么说", "where is the restroom"),
            ("那个谢谢用英语怎么说", "thank you"), ("那个再见用英语怎么说", "goodbye"),
        )
        for text, expected in cases:
            with self.subTest(text=text):
                reply = self.say(text).lower()
                self.assertIn(expected, reply)
                self.assertNotIn("|", reply)

    def test_common_english_phrases_have_chinese_translations(self):
        cases = (
            ("把hello翻译成中文", "你好"),
            ("把 I love you 翻译成中文", "我爱你"),
            ("thank you中文怎么说", "谢谢"),
            ("how are you的中文是什么", "你好吗"),
        )
        for text, expected in cases:
            with self.subTest(text=text):
                self.assertIn(expected, self.say(text))

    def test_translation_without_target_infers_direction(self):
        self.assertIn("i am very happy", self.say("帮我翻译：我今天很开心").lower())
        self.assertIn("我爱你", self.say("帮我翻译：I love you"))

    def test_chinese_target_for_chinese_word_explains_both_forms(self):
        reply = self.say("咖啡中文是什么")
        self.assertIn("中文", reply)
        self.assertIn("coffee", reply.lower())

    def test_every_phrasebook_entry_round_trips(self):
        for zh, en in chinese_chat._PHRASEBOOK.items():
            with self.subTest(phrase=zh, direction="zh-en"):
                self.assertIn(en.split("|")[0], self.say(zh + "英文怎么说"))
        for en, zh in chinese_chat._PHRASEBOOK_EN.items():
            with self.subTest(phrase=en, direction="en-zh"):
                self.assertIn(zh, self.say("把" + en + "翻译成中文"))

    def test_unknown_phrase_states_the_limit_instead_of_guessing(self):
        for text in ("把“量子纠缠的拓扑语义”翻译成英文", "把“quuxnorble”翻译成中文"):
            with self.subTest(text=text):
                reply = self.say(text)
                self.assertIn("常见", reply)
                self.assertNotIn("我可能还没理解", reply)
                self.assertNotIn("暂时无法完整翻译", reply)


if __name__ == "__main__":
    unittest.main()

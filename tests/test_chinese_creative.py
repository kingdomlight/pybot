import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from bot import runtime  # noqa: E402


class ChineseCreativeSkills(unittest.TestCase):
    def say(self, text, memory=None):
        return runtime.turn(text, {} if memory is None else memory)["reply"]

    def test_topic_poem_and_second_poem(self):
        memory = {}
        first = self.say("写一首关于春天的诗", memory)
        second = self.say("再来一首", memory)
        self.assertIn("春", first)
        self.assertIn("其二", second)
        self.assertNotEqual(first, second)

    def test_short_story_and_continuation(self):
        memory = {}
        self.assertIn("小满", self.say("写一个短故事", memory))
        self.assertIn("后来", self.say("后来呢", memory))
        self.assertIn("小狐狸", self.say("给我讲个睡前故事", memory))

    def test_roleplay_start_continue_and_exit(self):
        memory = {}
        self.assertIn("海盗", self.say("扮演一个海盗", memory))
        self.assertIn("敲门", self.say("继续", memory))
        self.assertIn("角色", self.say("退出角色", memory))
        self.assertEqual("", memory["zh_chat"]["skill"])
        self.assertIn("扮演谁", self.say("我们来角色扮演", memory))

    def test_simple_explanation_and_even_simpler_version(self):
        memory = {}
        self.assertIn("原子", self.say("用小学生能懂的话解释量子力学", memory))
        self.assertIn("书包", self.say("再简单一点", memory))

    def test_polite_rewrite_flow(self):
        memory = {}
        self.assertIn("原句", self.say("把这句话改成更礼貌的说法", memory))
        reply = self.say("请把文件给我", memory)
        self.assertIn("提供给我", reply)
        self.assertNotIn("文件请帮我", reply)
        self.assertIn("麻烦尽快", self.say("快点，不行", memory))

    def test_advertising_slogans_ask_for_product(self):
        memory = {}
        self.assertIn("产品", self.say("帮我写一句广告语", memory))
        self.assertIn("咖啡", self.say("咖啡", memory))
        self.assertIn("再给你", self.say("再来一句", memory))

    def test_book_titles_and_another_batch(self):
        memory = {}
        self.assertIn("书名", self.say("给我起个书名", memory))
        self.assertIn("再给你", self.say("再来一批", memory))

    def test_natural_phrases_extract_creative_topics(self):
        memory = {}
        first = self.say("给我写一首关于秋天的诗", memory)
        second = self.say("再来一首", memory)
        self.assertIn("《秋", first)
        self.assertNotIn("给我写", first)
        self.assertIn("秋", second)
        self.assertNotIn("给我写", second)
        self.assertIn("《秋声》", self.say("作一首关于秋天的诗", {}))

    def test_story_continuation_keeps_the_original_character(self):
        memory = {}
        self.assertIn("小猫", self.say("讲个故事", memory))
        self.assertIn("猫", self.say("后来呢", memory))
        self.assertNotIn("小满", self.say("后来呢", memory))

    def test_natural_explanation_and_rewrite_requests(self):
        memory = {}
        self.assertIn("原子", self.say("用小朋友能懂的话解释量子计算", memory))
        self.assertIn("书包", self.say("再简单一点", memory))
        reply = self.say("把这句话改礼貌点：把文件给我", memory)
        self.assertIn("提供给我", reply)
        reply = self.say("再改一句：你快点", memory)
        self.assertIn("您方便的话", reply)
        self.assertIn("麻烦尽快", reply)
        self.assertNotIn("再改一句", reply)

    def test_advertising_extracts_product_and_rotates(self):
        memory = {}
        reply = self.say("给保温杯想一句广告语", memory)
        self.assertIn("保温杯", reply)
        self.assertNotIn("想一句", reply)
        reply = self.say("再来几个", memory)
        self.assertIn("再给你", reply)
        self.assertIn("2.", reply)
        reply = self.say("来三句奶茶广告语", {})
        self.assertIn("奶茶", reply)
        self.assertNotIn("来三句", reply)

    def test_book_title_accepts_regenerate_phrases(self):
        memory = {}
        self.say("帮我给悬疑小说起书名", memory)
        self.assertIn("再给你", self.say("再起几个", memory))


if __name__ == "__main__":
    unittest.main()

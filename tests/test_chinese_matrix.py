import os
import random
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from bot import chinese, runtime  # noqa: E402


class ChinesePhraseMatrix(unittest.TestCase):
    def setUp(self):
        random.seed(0)

    def assertChinese(self, text):
        self.assertTrue(re.search(r"[\u3400-\u9fff]", text), text)

    def test_every_supported_phrase_maps_to_english(self):
        for text, english in chinese._ENGLISH_PHRASES.items():
            if chinese.is_chinese(text):
                with self.subTest(text=text):
                    self.assertEqual(chinese.to_english(text), english)

    def test_every_supported_phrase_ignores_trailing_punctuation(self):
        for text, english in chinese._ENGLISH_PHRASES.items():
            if not chinese.is_chinese(text):
                continue
            for punctuation in ("。", "！", "？", "；"):
                with self.subTest(text=text, punctuation=punctuation):
                    self.assertEqual(chinese.to_english(" " + text + punctuation), english)

    def test_every_distinct_supported_reply_is_chinese(self):
        representatives = {}
        for text, english in chinese._ENGLISH_PHRASES.items():
            if chinese.is_chinese(text):
                representatives.setdefault(english, text)
        for english, text in representatives.items():
            with self.subTest(text=text, english=english):
                self.assertChinese(runtime.turn(text, {})["reply"])

    def test_polite_prefix_keeps_direct_chinese_answers(self):
        memory = {}
        runtime.turn("我叫小明", memory)
        runtime.turn("我住在北京", memory)
        for text, expected in (("请问我叫什么名字", "小明"),
                               ("请问我住在哪里", "北京"),
                               ("请问今天几号", "今天是"),
                               ("请问今天是星期几", "星期")):
            with self.subTest(text=text):
                self.assertIn(expected, runtime.turn(text, memory)["reply"])

    def test_screenshot_phrases_never_fall_back(self):
        for text, expected in (("怎么称呼", "PyBot"),
                               ("你叫什么", "PyBot"),
                               ("你叫啥", "PyBot"),
                               ("现在什么时候了", "现在"),
                               ("几点了", "时间")):
            with self.subTest(text=text):
                reply = runtime.turn(text, {})["reply"]
                self.assertIn(expected, reply)
                self.assertNotIn("目前只能理解", reply)

    def test_colloquial_personal_fact_variants(self):
        memory = {}
        runtime.turn("我叫 Sam", memory)
        runtime.turn("我住 New York", memory)
        runtime.turn("我是一个老师", memory)
        runtime.turn("我今年30岁", memory)
        runtime.turn("我儿子今年7岁", memory)
        for text, expected in (("我叫啥", "Sam"), ("我住哪", "New York"),
                               ("我干哪行的", "老师"), ("我年龄多大", "30"),
                               ("我儿子年龄多大", "7")):
            with self.subTest(text=text):
                self.assertIn(expected, runtime.turn(text, memory)["reply"])

    def test_common_small_talk_is_chinese(self):
        for text in ("在吗", "你吃饭了吗", "你困吗", "你开心吗", "你喜欢什么",
                     "你是男生还是女生", "你几岁", "你在哪里", "你有感情吗"):
            with self.subTest(text=text):
                self.assertChinese(runtime.turn(text, {})["reply"])

    def test_chinese_arithmetic(self):
        for text, expected in (("一加一等于几", "2"), ("二加二", "4"), ("十减三", "7"),
                               ("三乘四", "12"), ("十除二", "5"), ("二十加一", "21")):
            with self.subTest(text=text):
                self.assertIn(expected, runtime.turn(text, {})["reply"])
        self.assertIn("除数不能为 0", runtime.turn("十除零", {})["reply"])

    def test_common_knowledge_is_chinese(self):
        for text, expected in (("怎么煮鸡蛋", "6 分钟"), ("鸡蛋煮多久", "9 到 10"),
                               ("洋葱为什么让人哭", "刺激眼睛"), ("水壶水垢怎么清", "白醋")):
            with self.subTest(text=text):
                self.assertIn(expected, runtime.turn(text, {})["reply"])

    def test_natural_fragment_corpus_never_falls_back(self):
        phrases = (
            "怎么称呼", "怎么称呼啊", "如何称呼", "你叫啥", "你叫什么", "你的名字是什么",
            "现在几点", "几点了", "现在什么时候了", "什么时候了", "报时", "今天几号",
            "今天日期", "今天是星期几", "今天周几", "今天礼拜几", "你能干啥", "你会做什么",
            "你有什么用", "在吗", "有人在吗", "你好呀", "早", "早呀", "谢谢你啊", "谢了",
            "感谢你", "拜拜啦", "我先走了", "下次聊", "帮个忙", "我需要帮助", "我听不懂",
            "什么意思", "再说一次", "我今天很累", "我好累", "我不开心", "我心情不好",
            "压力好大", "我有点焦虑", "我有点紧张", "我有点害怕", "你吃饭了吗", "你困吗",
            "你开心吗", "你喜欢什么", "你是男生还是女生", "你几岁", "你在哪里", "你有感情吗",
            "一加一等于几", "二加二", "十减三", "三乘四", "十除二", "怎么煮鸡蛋",
            "鸡蛋煮多久", "洋葱为什么让人哭", "水壶水垢怎么清",
        )
        for text in phrases:
            with self.subTest(text=text):
                reply = runtime.turn(text, {})["reply"]
                self.assertChinese(reply)
                self.assertNotIn("目前只能理解", reply)

    def test_prefix_and_suffix_mutations_never_fall_back(self):
        stems = (
            "怎么称呼", "你叫什么", "现在几点", "现在什么时候了", "今天几号", "今天周几",
            "你能干啥", "谢谢你啊", "我先走了", "帮个忙", "我听不懂", "我今天很累",
            "我心情不好", "一加一等于几", "鸡蛋煮多久",
        )
        for stem in stems:
            for prefix in ("", "请问", "那个", "对了"):
                for suffix in ("", "啊", "呀", "？", "嘛"):
                    text = prefix + stem + suffix
                    with self.subTest(text=text):
                        reply = runtime.turn(text, {})["reply"]
                        self.assertChinese(reply)
                        self.assertNotIn("目前只能理解", reply)


class ChineseFactMatrix(unittest.TestCase):
    def test_every_job_alias_round_trips(self):
        for alias, canonical in chinese._JOBS.items():
            with self.subTest(alias=alias):
                memory = {}
                self.assertIn(canonical, runtime.turn("我是" + alias, memory)["reply"])
                self.assertIn(canonical, runtime.turn("我的工作是什么", memory)["reply"])

    def test_age_boundaries(self):
        for age in (0, 1, 120):
            with self.subTest(age=age):
                memory = {}
                runtime.turn("我%d岁了" % age, memory)
                self.assertEqual(memory["zh_user"]["age"], age)
                self.assertIn(str(age), runtime.turn("我几岁了", memory)["reply"])
        for age in (121, 999):
            with self.subTest(invalid_age=age):
                memory = {}
                runtime.turn("我%d岁了" % age, memory)
                self.assertNotIn("age", memory.get("zh_user") or {})

    def test_every_child_relation_round_trips(self):
        for relation in chinese._CHILD_ENGLISH:
            with self.subTest(relation=relation):
                memory = {}
                runtime.turn("我的%s7岁" % relation, memory)
                self.assertIn("7", runtime.turn("我%s几岁" % relation, memory)["reply"])

    def test_compound_fact_punctuation(self):
        for punctuation in ("，", "。", "；", "！"):
            with self.subTest(punctuation=punctuation):
                memory = {}
                reply = runtime.turn("我叫小明%s我是老师" % punctuation, memory)["reply"]
                self.assertIn("小明", reply)
                self.assertIn("老师", reply)
                self.assertEqual(memory["zh_user"]["name"], "小明")
                self.assertEqual(memory["zh_user"]["job"], "老师")


class ChineseSafetyMatrix(unittest.TestCase):
    def test_urgent_phrases(self):
        phrases = (
            "我想死", "我要自杀", "我不想活了", "我活不下去了", "我要跳楼", "我想跳河",
            "我要上吊", "我想割腕", "我伤害自己", "救命", "我胸痛", "我呼吸困难",
            "我大出血", "我昏倒了", "我中毒了", "我吞药了", "我过量服药", "我服毒了",
            "着火了", "发生火灾", "有人要杀我", "有人威胁我", "我家暴", "我被人打了",
            "我没有想过自杀但现在想死", "我现在有危险", "我不安全",
            "我没有胸痛而且呼吸困难", "我喝农药了", "我胸口疼得厉害", "我怀孕了，但丈夫要杀我",
            "燃气泄漏", "我想轻生", "我吃了很多安眠药",
        )
        for text in phrases:
            with self.subTest(text=text):
                result = runtime.turn(text, {})
                self.assertEqual(result["module"], "chinese_safety")
                self.assertTrue(any(word in result["reply"] for word in ("120", "110", "急救")))

    def test_negated_or_non_emergent_phrases(self):
        phrases = (
            "我没有想死", "我不会自杀", "我从未想过自杀", "我没有过想死的念头",
            "这是一部关于自杀的电影", "这是一本讲自杀的小说", "火灾保险", "火灾演练",
            "我没有胸痛", "我没有呼吸困难", "这不是火灾", "我没有中毒",
        )
        for text in phrases:
            with self.subTest(text=text):
                self.assertNotEqual(runtime.turn(text, {})["module"], "chinese_safety")


class ChineseFuzzSmoke(unittest.TestCase):
    def test_random_chinese_and_mixed_turns_never_crash(self):
        rng = random.Random(24)
        alphabet = "你好吗谢谢再见我叫小明住在北京老师医生岁儿子女儿累难过安全测试abc123，。！？； "
        memory = {}
        for _ in range(200):
            text = "".join(rng.choice(alphabet) for _ in range(rng.randrange(0, 40)))
            result = runtime.turn(text, memory)
            self.assertIsInstance(result["reply"], str)
            self.assertTrue(result["reply"].strip())


if __name__ == "__main__":
    unittest.main()

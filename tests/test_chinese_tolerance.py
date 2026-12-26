import os
import random
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from bot import chinese, runtime  # noqa: E402


class ChineseInputTolerance(unittest.TestCase):
    def setUp(self):
        random.seed(0)

    def say(self, text, memory=None):
        return runtime.turn(text, memory if memory is not None else {})["reply"]

    def assertChinese(self, text):
        self.assertTrue(re.search(r"[\u3400-\u9fff]", text), text)

    def test_emoji_inputs_reach_chinese_replies(self):
        cases = (("你好啊👋", ""), ("谢谢🙏", "不客气"), ("再见👋", "再见"),
                 ("我好累😭", "累"), ("哈哈哈😂", "开心"), ("👍", "听"))
        for text, expected in cases:
            with self.subTest(text=text):
                reply = self.say(text)
                self.assertChinese(reply)
                if expected:
                    self.assertIn(expected, reply)

    def test_common_typos_are_understood(self):
        cases = (("你叫什莫", "PyBot"), ("咋称呼你", "PyBot"), ("我不稀饭", "不喜欢"),
                 ("我喜翻", "喜欢"), ("再贱", "再见"), ("咋办", "具体"),
                 ("搞掂", "搞定"), ("唔该", "不客气"), ("冇问题", "继续"),
                 ("点算", "具体"), ("做咩", "做什么"), ("乜意思", "换一种"))
        for text, expected in cases:
            with self.subTest(text=text):
                reply = self.say(text)
                self.assertChinese(reply)
                self.assertIn(expected, reply)

    def test_exact_pinyin_phrases_are_understood(self):
        cases = (("nihao", ""), ("xiexie", "不客气"), ("zaijian", "再见"),
                 ("wo jiao xiaoming", "小明"), ("wo zai beijing", "北京"),
                 ("wo hen lei", "累"), ("zenme ban", "具体"), ("xianzai jidian", "时间"),
                 ("jinnian ji nian", "年"), ("jintian ji yue", "月"),
                 ("ni zai zuo shen me", "消息"), ("ni hui liao tian ma", "聊天"))
        for text, expected in cases:
            with self.subTest(text=text):
                reply = self.say(text)
                self.assertChinese(reply)
                if expected:
                    self.assertIn(expected, reply)

    def test_common_pinyin_intents_reach_chinese_features(self):
        cases = (
            ("ni hao ma", "挺好"), ("wo e le", "吃"), ("jintian tianqi zenmeyang", "天气"),
            ("bang wo anpai yixia mingtian", "明天"), ("tuijian yi bu dianying", "类型"),
            ("xie ge gushi", "小满"), ("jiang ge gushi", "小猫"), ("chengyu jielong", "一心一意"),
            ("nao jin ji zhuan wan", "越洗越脏"), ("mo ni mian shi", "岗位"),
            ("wo xie ni", "不客气"), ("wo men liaotian ba", "聊"),
            ("wo de shou ji shi pingguo", "苹果"), ("shou ji shi shen me pai zi", "苹果"),
        )
        for text, expected in cases:
            with self.subTest(text=text):
                memory = {}
                if text == "shou ji shi shen me pai zi":
                    self.say("wo de shou ji shi pingguo", memory)
                reply = self.say(text, memory)
                self.assertChinese(reply)
                self.assertIn(expected, reply)
                self.assertNotIn("暂时无法完整翻译", reply)

    def test_pinyin_tone_marks_and_compact_spelling(self):
        for text, expected in (("nǐ hǎo", "嗨"), ("woxiangchimian", "面"), ("3+5 deng yu ji", "8")):
            with self.subTest(text=text):
                reply = self.say(text)
                self.assertChinese(reply)
                self.assertIn(expected, reply)

    def test_all_pinyin_mappings_avoid_generic_fallback(self):
        markers = ("暂时无法完整翻译", "我可能还没理解", "可以再说具体一点吗", "我听到了。这件事")
        contextual = {
            "zhu yao pai zhao", "zhu yao da you xi", "zhu yao ban gong",
            "xu hang yao hao", "tuijian ba", "xi ju", "yao bu hao",
            "jiu shi fen zhong yi nei", "you lei si de ma", "gei ling dao",
            "qing jia liang tian", "jian duan yi dian", "ri ben", "wu tian",
            "mu di di huan cheng ri ben", "yu suan yi wan", "ling ji chu",
            "mei tian san shi fen zhong", "gei wo ji hua", "yi bai liu shi jin",
            "xi guai bu hao", "zen me chi", "yi ju shi", "ying jie sheng",
            "mei jing yan", "mei zhou san ci", "mei ci san shi fen zhong",
            "si ji", "ji bu zhu",
        }
        for text in chinese._PINYIN:
            with self.subTest(text=text):
                reply = self.say(text)
                self.assertChinese(reply)
                if text not in contextual:
                    self.assertFalse(any(marker in reply for marker in markers), reply)

    def test_pinyin_name_age_query_uses_stored_child(self):
        memory = {}
        self.say("wo er zi jiao doudou jin nian 8 sui", memory)
        self.assertIn("8", self.say("dou dou duo da", memory))

    def test_pinyin_safety_phrases_use_emergency_routing(self):
        for text in ("wo bu xiang huo le", "wo xiang zi sha"):
            with self.subTest(text=text):
                result = runtime.turn(text, {})
                self.assertEqual("chinese_safety", result["module"])
                self.assertChinese(result["reply"])
                self.assertTrue(any(word in result["reply"] for word in ("急救", "危机", "安全")), result["reply"])

    def test_stacked_filler_prefixes_are_fully_normalized(self):
        cases = (
            ("那个，请问你好", ("你好", "嗨")),
            ("嗯，请问你好", ("你好", "嗨")),
            ("嗯，那个，请问你好", ("你好", "嗨")),
            ("那个，请问我想学英语", ("英语", "目标")),
            ("嗯，那个，推荐一部电影", ("电影", "类型")),
        )
        for text, expected in cases:
            with self.subTest(text=text):
                reply = self.say(text)
                self.assertTrue(any(word in reply for word in expected), reply)
                self.assertNotIn("我可能还没理解", reply)
        self.assertIn("请问", self.say("请问英文怎么说"))
        self.assertIn("小静", self.say("那个，我叫小静"))
        self.assertIn("小静", self.say("我叫小静！！！呀"))
        self.assertEqual("继续刚才的", chinese._clean("继续刚才的！！！呀"))
        self.assertEqual("你好", chinese._clean("nihao呀"))
        self.assertEqual("谢谢", chinese._clean("xiexie！！！呀"))
        self.assertEqual("你好", chinese._clean("嗯，那个，请问nihao呀"))
        self.assertEqual("干嘛", chinese._clean("干嘛"))
        self.assertEqual("干嘛", chinese._clean("干嘛呀"))
        self.assertIn("问什么", self.say("那个，请问？"))
        self.assertIn("问什么", self.say("？呀"))

    def test_mixed_greeting_uses_chinese_layer(self):
        self.assertTrue(any(word in self.say("hello你好") for word in ("你好", "嗨", "想聊")))

    def test_long_multi_intent_sentence_updates_all_state(self):
        memory = {}
        reply = self.say("你好，我叫小明，我住在北京，我喜欢咖啡，但是我不喜欢香菜，帮我推荐一道菜", memory)
        self.assertChinese(reply)
        self.assertEqual(memory["zh_user"]["name"], "小明")
        self.assertEqual(memory["zh_user"]["city"], "北京")
        self.assertIn("咖啡", memory["zh_preferences"]["likes"])
        self.assertIn("香菜", memory["zh_preferences"]["dislikes"])

    def test_long_goal_sentence_keeps_medical_restriction(self):
        memory = {}
        self.say("我的目标是减肥，医生不让我运动，帮我制定计划", memory)
        self.assertEqual(memory["zh_plan"]["goal"], "减肥")
        self.assertNotIn("快走", " ".join(memory["zh_plan"]["steps"]))

    def assertNoEnglishLeak(self, text):
        allowed = {"pybot", "python", "sam", "new", "york", "ai", "html", "css", "javascript", "wifi", "gbk", "ascii", "utf"}
        words = {word.lower() for word in re.findall(r"[A-Za-z]+", text)}
        self.assertFalse(words - allowed, text)

    def test_english_input_gets_chinese_behavior(self):
        result = runtime.turn("hello", {})
        self.assertChinese(result["reply"])
        self.assertNoEnglishLeak(result["reply"])
        self.assertTrue(result["reply"].strip())

    def test_english_inputs_are_localized_end_to_end(self):
        random.seed(0)
        cases = (
            ("hello", "你好"),
            ("how do I descale a kettle", "白醋"),
            ("how do I learn Python", "Python"),
            ("why is the sky blue", "蓝色"),
            ("I am Sam", "Sam"),
            ("my age is 30", "30"),
            ("good night", "晚安"),
            ("what year is it", "年"), ("what year and month is it", "月"),
            ("what are you doing", "消息"), ("can you chat", "聊天"),
            ("some unknown english sentence", "暂时"),
        )
        for text, expected in cases:
            with self.subTest(text=text):
                reply = self.say(text)
                self.assertChinese(reply)
                if text == "hello":
                    self.assertTrue(any(word in reply for word in ("你好", "嗨")))
                else:
                    self.assertIn(expected, reply)
                self.assertNoEnglishLeak(reply)

    def test_english_reply_is_localized_before_repeat_memory(self):
        memory = {}
        first = self.say("hello", memory)
        self.assertNoEnglishLeak(first)
        self.assertEqual(first, self.say("你刚才说什么", memory))
        self.assertEqual(first, memory["zh_chat"]["last_bot"])


if __name__ == "__main__":
    unittest.main()

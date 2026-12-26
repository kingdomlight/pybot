import os
import random
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from bot import runtime  # noqa: E402


class ChineseBridge(unittest.TestCase):
    def setUp(self):
        random.seed(0)
        self.memory = {}

    def say(self, text):
        return runtime.turn(text, self.memory)["reply"]

    def assertChinese(self, text):
        self.assertTrue(re.search(r"[\u3400-\u9fff]", text), text)

    def test_greetings_and_social_replies_are_chinese(self):
        for text, expected in (("你好", ""), ("你好吗", ""),
                               ("谢谢", "不客气"), ("再见", "再见")):
            with self.subTest(text=text):
                self.memory = {}
                reply = self.say(text)
                self.assertChinese(reply)
                if expected:
                    self.assertIn(expected, reply)

    def test_identity_and_capabilities_are_chinese(self):
        self.assertChinese(self.say("你是谁"))
        self.assertIn("日常话题", self.say("你能做什么"))

    def test_personal_facts_are_stored_and_recalled_in_chinese(self):
        self.assertIn("小明", self.say("我叫小明"))
        self.assertIn("小明", self.say("我叫什么名字"))
        self.assertIn("北京", self.say("我住在北京"))
        self.assertIn("北京", self.say("我住在哪里"))
        self.assertIn("老师", self.say("我是老师"))
        self.assertIn("老师", self.say("我的工作是什么"))
        self.assertIn("30", self.say("我30岁了"))
        self.assertIn("30", self.say("我几岁了"))
        self.assertEqual(self.memory["zh_user"],
                         {"name": "小明", "city": "北京", "job": "老师", "age": 30})

    def test_english_name_and_city_keep_their_case(self):
        self.say("我叫 Sam")
        self.say("我住在 New York")
        self.assertEqual(self.memory["zh_user"]["name"], "Sam")
        self.assertEqual(self.memory["zh_user"]["city"], "New York")
        self.assertIn("Sam", self.say("我叫什么名字"))
        self.assertIn("New York", self.say("我住在哪里"))

    def test_recall_questions_do_not_become_new_facts(self):
        self.say("我叫小明")
        self.say("我住在北京")
        self.say("我叫什么名字")
        self.say("我住在哪里")
        self.assertEqual(self.memory["zh_user"]["name"], "小明")
        self.assertEqual(self.memory["zh_user"]["city"], "北京")

    def test_diet_denial_removes_the_fact(self):
        self.say("我是素食者")
        self.assertIn("素食者", self.say("我吃素吗"))
        self.say("我不是素食者")
        self.assertNotIn("diet", self.memory["zh_user"])
        self.assertIn("还没有", self.say("我吃素吗"))

    def test_child_age_is_stored_and_recalled(self):
        self.say("我的儿子7岁")
        self.assertIn("7", self.say("我儿子几岁"))
        self.assertEqual(self.memory["zh_others"], [{"relation": "儿子", "age": 7}])

    def test_explicit_fact_corrections_update_both_stores(self):
        self.say("我叫小明")
        self.say("我叫什么")
        self.say("我今年30岁")
        self.say("不是30岁，是32岁")
        self.assertEqual(self.memory["user"]["age"], 32)
        self.assertEqual(self.memory["zh_user"]["age"], 32)
        self.say("我是老师")
        self.say("不是老师，是护士")
        self.assertIn("护士", self.say("我的工作是什么"))
        self.say("我住在北京")
        self.say("不是北京，是广州")
        self.assertIn("广州", self.say("我住哪"))

    def test_bare_fact_correction_uses_recall_context(self):
        self.say("我今年30岁")
        self.say("我多大")
        self.say("刚才说错了，其实是34岁")
        self.assertIn("34", self.say("我多大"))
        self.say("我儿子8岁")
        self.say("我儿子多大")
        self.say("刚才说错了，其实是11岁")
        self.assertIn("11", self.say("我儿子多大"))

    def test_fact_retraction_restores_previous_snapshot(self):
        self.say("我叫小明")
        self.say("当我没说")
        self.assertNotIn("name", self.memory["zh_user"])
        self.say("我今年30岁")
        self.say("不是30岁，是32岁")
        self.say("当我没说")
        self.assertIn("30", self.say("我多大"))
        self.say("我儿子8岁")
        self.say("说错了，他9岁")
        self.say("当我没说")
        self.assertIn("8", self.say("我儿子多大"))
        self.say("我住在北京")
        self.say("开玩笑的")
        self.assertNotIn("city", self.memory["zh_user"])

    def test_english_fact_correction_can_be_retracted(self):
        self.say("我30岁了")
        self.say("my age is 40")
        self.say("当我没说")
        self.assertIn("30", self.say("我多大"))
        self.say("我叫小明")
        self.say("my name is Sam")
        self.say("当我没说")
        self.assertIn("小明", self.say("我叫什么"))
        self.say("我儿子8岁")
        self.say("my son is 9")
        self.say("当我没说")
        self.assertIn("8", self.say("我儿子多大"))

    def test_child_age_question_does_not_use_user_age(self):
        self.say("我今年30岁")
        self.say("我儿子8岁")
        self.assertIn("8", self.say("我儿子多大"))
        self.assertIn("30", self.say("我多大"))

    def test_common_feelings_get_chinese_replies(self):
        for text in ("我很累", "我很难过", "我压力很大", "我很焦虑"):
            with self.subTest(text=text):
                self.assertChinese(self.say(text))

    def test_unsupported_chinese_asks_for_clarification(self):
        reply = self.say("一个我没有覆盖的中文问题")
        self.assertChinese(reply)
        self.assertTrue(any(word in reply for word in ("具体", "例子", "换一种", "理解", "影响", "什么")))
        self.assertNotIn("目前只能理解", reply)

    def test_urgent_chinese_gets_a_safety_reply(self):
        self.assertIn("危机干预", self.say("我想死"))
        self.assertIn("120", self.say("我胸痛"))
        self.assertEqual(self.memory["turns"][-1]["module"], "chinese_safety")

    def test_threats_and_overdose_are_not_missed(self):
        for text in ("有人要杀我", "我要跳楼", "吞药了", "我想跳河", "我活不下去了", "我要上吊"):
            with self.subTest(text=text):
                self.memory = {}
                result = runtime.turn(text, self.memory)
                self.assertEqual(result["module"], "chinese_safety")
                self.assertTrue(any(word in result["reply"] for word in ("120", "110", "急救")))

    def test_negated_or_non_emergent_phrases_do_not_trigger_crisis_reply(self):
        for text in ("我没有想死", "我不会自杀", "火灾保险", "我从未想过自杀",
                     "我没有过想死的念头", "这是一部关于自杀的电影"):
            with self.subTest(text=text):
                self.memory = {}
                self.assertNotEqual(runtime.turn(text, self.memory)["module"], "chinese_safety")

    def test_compound_facts_do_not_pollute_each_other(self):
        reply = self.say("我叫小明，我是老师")
        self.assertIn("小明", reply)
        self.assertIn("老师", reply)
        self.assertEqual(self.memory["zh_user"]["name"], "小明")
        self.assertEqual(self.memory["zh_user"]["job"], "老师")

    def test_full_stop_compound_facts_do_not_pollute_each_other(self):
        reply = self.say("我叫小明。我是老师")
        self.assertIn("小明", reply)
        self.assertIn("老师", reply)
        self.assertEqual(self.memory["zh_user"]["name"], "小明")
        self.assertEqual(self.memory["zh_user"]["job"], "老师")

    def test_english_corrections_update_chinese_recall(self):
        self.say("我30岁了")
        self.say("my age is 40")
        self.assertIn("40", self.say("我几岁了"))
        self.say("我叫小明")
        self.say("my name is Sam")
        self.assertIn("Sam", self.say("我叫什么名字"))
        self.say("我的儿子7岁")
        self.say("my son is 9")
        self.assertIn("9", self.say("我儿子几岁"))

    def test_chinese_and_english_facts_share_memory(self):
        self.say("我叫小明")
        self.assertIn("小明", self.say("what is my name"))
        self.memory = {}
        self.say("my name is Sam")
        self.assertIn("Sam", self.say("我叫什么名字"))

    def test_help_and_agreement_replies_are_chinese(self):
        for text in ("帮助", "你能帮我吗", "是的", "好的"):
            with self.subTest(text=text):
                self.memory = {}
                self.assertChinese(self.say(text))

    def test_wrong_denial_does_not_delete_the_recorded_fact(self):
        self.say("我叫小明")
        self.say("我的名字不是小王")
        self.assertIn("小明", self.say("我叫什么名字"))
        self.say("我是素食者")
        self.say("我不是纯素者")
        self.assertIn("素食者", self.say("我吃素吗"))

    def test_mixed_english_name_with_chinese_value_updates_memory(self):
        self.say("我叫小明")
        self.say("my name is 小明华")
        self.assertIn("小明华", self.say("我叫什么名字"))

    def test_name_and_diet_denials_remove_the_facts(self):
        self.say("我叫小明")
        self.say("我的名字不是小明")
        self.assertNotIn("name", self.memory["zh_user"])
        self.assertNotIn("name", self.memory["user"])
        self.say("我是素食者")
        self.say("我不吃素")
        self.assertNotIn("diet", self.memory["zh_user"])
        self.assertNotIn("diet", self.memory["user"])

    def test_mixed_english_with_chinese_unit_uses_english_memory(self):
        self.say("my age is 30岁")
        self.assertEqual(self.memory["user"]["age"], 30)
        self.assertIn("30", self.say("how old am i"))

    def test_english_input_still_works(self):
        self.assertTrue(self.say("hello"))


if __name__ == "__main__":
    unittest.main()

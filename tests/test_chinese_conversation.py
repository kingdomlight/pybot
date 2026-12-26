import os
import random
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from bot import runtime  # noqa: E402


class ChineseConversation(unittest.TestCase):
    def setUp(self):
        random.seed(0)
        self.memory = {}

    def say(self, text):
        result = runtime.turn(text, self.memory)
        self.assertTrue(result["reply"].strip())
        self.assertNotIn("目前只能理解", result["reply"])
        return result["reply"]

    def assertChinese(self, text):
        self.assertTrue(re.search(r"[\u3400-\u9fff]", text), text)

    def test_work_stress_conversation_keeps_context(self):
        self.say("你好")
        self.say("我今天很累")
        self.say("工作上的事")
        why = self.say("为什么")
        advice = self.say("我该怎么办")
        self.assertChinese(why)
        self.assertChinese(advice)
        self.assertTrue(any(word in why for word in ("任务", "边界", "反馈")))
        self.assertTrue(any(word in advice for word in ("优先", "沟通", "记录")))
        self.assertEqual(self.memory["zh_chat"]["topic"], "work")

    def test_repeated_advice_avoids_immediate_repeat(self):
        first = self.say("我该选哪个")
        second = self.say("我该选哪个")
        self.assertNotEqual(first, second)

    def test_family_conflict_follows_the_child_topic(self):
        self.say("我和孩子吵架了")
        self.say("他总是玩手机")
        advice = self.say("我该怎么办")
        self.assertTrue(any(word in advice for word in ("平静", "边界", "沟通", "具体", "纪律", "安全", "孩子")))
        self.assertEqual(self.memory["zh_chat"]["topic"], "family")

    def test_emotion_then_reason_then_advice(self):
        self.say("我最近很焦虑")
        reply = self.say("因为考试")
        self.assertChinese(reply)
        self.assertTrue(any(word in reply for word in ("担心", "考试", "压力", "学习")))
        self.assertEqual(self.memory["zh_chat"]["topic"], "study")

    def test_negated_life_events_are_not_celebrated_or_mourned(self):
        self.assertNotIn("真替你高兴", self.say("我没有升职"))
        self.assertNotIn("不好受", self.say("我没有失业"))

    def test_repeat_recall_works_after_an_english_turn(self):
        english = self.say("hello")
        self.assertIn(english, self.say("你刚才说什么"))

    def test_safety_mode_does_not_capture_unrelated_topics(self):
        self.say("燃气泄漏了")
        reply = self.say("护照过期了怎么办")
        self.assertTrue(any(word in reply for word in ("护照", "签证", "证件", "行李")))
        self.assertEqual(self.memory["zh_chat"]["topic"], "travel")

    def test_safety_confirmation_stays_in_safety_mode(self):
        self.say("有人要杀我")
        reply = self.say("我现在安全吗")
        self.assertTrue(any(word in reply for word in ("110", "紧急", "危险")))
        self.assertEqual(self.memory["zh_chat"]["topic"], "safety")

    def test_negated_and_contrast_moods_keep_negative_polarity(self):
        self.assertNotIn("值得记住", self.say("我不难过"))
        reply = self.say("我很开心，但是工作压力很大")
        self.assertTrue(any(word in reply for word in ("压力", "焦虑", "担心", "工作")))

    def test_compound_greeting_interrupts_pending_advice(self):
        self.say("我最近很焦虑")
        self.say("因为考试")
        reply = self.say("你好呀，在吗")
        self.assertTrue(any(word in reply for word in ("你好", "嗨", "想聊")))
        self.assertNotIn("一套题", reply)

    def test_greeting_interrupts_a_pending_question(self):
        self.say("我最近很焦虑")
        self.say("因为考试")
        reply = self.say("你好")
        self.assertTrue(any(word in reply for word in ("你好", "嗨", "想聊")))
        self.assertNotIn("一套题", reply)

    def test_happy_reason_is_not_answered_with_stress_advice(self):
        self.say("我今天很开心")
        reply = self.say("因为工作上升了")
        self.assertTrue(any(word in reply for word in ("好事", "开心", "顺利", "工作")))
        self.assertNotIn("减压", reply)

    def test_explicit_topic_switch_leaves_the_old_waiting_state(self):
        self.say("我最近很焦虑")
        self.say("因为考试")
        reply = self.say("我想聊聊工作")
        self.assertEqual(self.memory["zh_chat"]["topic"], "work")
        self.assertIn("工作", reply)

    def test_negative_feeling_is_not_misread_as_happy(self):
        reply = self.say("我一点都不开心")
        self.assertTrue(any(word in reply for word in ("难过", "失落", "难受", "不开心")))

    def test_reason_without_topic_word_keeps_previous_context(self):
        self.say("我工作压力很大")
        self.say("事情太多")
        why = self.say("为什么")
        advice = self.say("我该怎么办")
        self.assertEqual(self.memory["zh_chat"]["topic"], "work")
        self.assertTrue(any(word in why for word in ("工作", "任务", "边界")))
        self.assertTrue(any(word in advice for word in ("工作", "优先", "沟通", "记录")))

    def test_breakup_reason_keeps_relationship_context(self):
        self.say("我今天很难过")
        self.say("因为失恋")
        why = self.say("为什么")
        advice = self.say("我该怎么办")
        self.assertEqual(self.memory["zh_chat"]["topic"], "relationship")
        self.assertTrue(any(word in why for word in ("关系", "感情", "安全感", "需求")))
        self.assertTrue(any(word in advice for word in ("边界", "行为", "安全感", "沟通")))

    def test_happy_news_invites_detail(self):
        reply = self.say("我今天很开心")
        self.assertTrue(any(word in reply for word in ("开心", "什么", "发生")))

    def test_unknown_question_asks_for_clarification(self):
        reply = self.say("量子纠缠到底是什么")
        self.assertChinese(reply)
        self.assertTrue(any(word in reply for word in ("具体", "例子", "结果", "换一种")))

    def test_natural_personal_recall(self):
        self.say("我叫小明")
        self.assertIn("小明", self.say("你还记得我叫什么吗"))
        self.say("我住在北京")
        self.assertIn("北京", self.say("我家在哪里"))

    def test_small_talk_is_contextual(self):
        self.assertChinese(self.say("在吗"))
        self.assertIn("你", self.say("你怎么样"))
        self.assertChinese(self.say("你吃饭了吗"))
        self.assertChinese(self.say("你有感情吗"))

    def test_confusion_gets_a_simpler_next_step(self):
        self.say("我压力很大")
        self.say("工作")
        reply = self.say("我不明白")
        self.assertChinese(reply)
        self.assertTrue(any(word in reply for word in ("简单", "换一种", "哪一句")))

    def test_misunderstanding_repair_switches_to_asserted_topic(self):
        self.say("我工作压力很大")
        reply = self.say("你理解错了，我不是工作压力大，是家里的事")
        self.assertIn("家庭", reply)
        self.assertEqual(self.memory["zh_chat"]["topic"], "family")
        reply = self.say("你搞错了")
        self.assertIn("哪一句", reply)

    def test_negated_mood_uses_the_asserted_feeling(self):
        reply = self.say("我不是焦虑，是生气")
        self.assertIn("生气", reply)
        self.assertNotIn("焦虑的时候", reply)
        reply = self.say("我没有压力，家里挺和睦的")
        self.assertIn("重新理解", reply)
        self.assertNotIn("压力不小", reply)

    def test_non_safety_reassurance_does_not_trigger_emergency_reply(self):
        self.say("我工作压力很大")
        result = runtime.turn("算了没事", self.memory)
        self.assertNotEqual(result["module"], "chinese_safety")
        self.assertNotIn("110", result["reply"])
        self.assertIn("放一放", result["reply"])

    def test_reported_basic_social_sequence(self):
        greeting = self.say("你好")
        self.assertTrue(any(word in greeting for word in ("你好", "嗨")))
        self.assertIn("机器人", self.say("你是地球人吗"))
        self.assertIn("聊", self.say("你会做什么"))
        reply = self.say("你可以和我说说话吗")
        self.assertTrue(any(word in reply for word in ("当然", "可以", "聊")))
        self.assertIn("问什么", self.say("？"))
        reply = self.say("你很蠢")
        self.assertIn("抱歉", reply)
        self.assertIn("具体", reply)

    def test_identity_companionship_and_insult_variants(self):
        cases = (
            ("你是人类吗", "机器人"),
            ("你是外星人吗", "不是"),
            ("能陪我聊聊吗", "聊"),
            ("陪我说话", "听"),
            ("你太笨了", "抱歉"),
            ("垃圾机器人", "具体"),
        )
        for text, expected in cases:
            with self.subTest(text=text):
                self.memory = {}
                self.assertIn(expected, self.say(text))

    def test_punctuation_only_input_asks_for_a_question(self):
        for text in ("？", "？？", "!", "...", "？ ？"):
            with self.subTest(text=text):
                self.memory = {}
                reply = self.say(text)
                self.assertIn("问什么", reply)
                self.assertNotIn("翻译", reply)

    def test_common_topic_statements_get_contextual_replies(self):
        reply = self.say("我老板又让我加班")
        self.assertTrue(any(word in reply for word in ("工作", "加班", "优先级")))
        reply = self.say("给我建议")
        self.assertTrue(any(word in reply for word in ("工作", "任务", "优先级")))
        self.memory = {}
        reply = self.say("我和男朋友吵架了")
        self.assertTrue(any(word in reply for word in ("关系", "沟通", "冲突")))

    def test_family_reason_and_continue_keep_the_family_topic(self):
        self.say("我最近很焦虑")
        self.assertIn("家庭", self.say("因为家里"))
        reply = self.say("继续")
        self.assertTrue(any(word in reply for word in ("家庭", "沟通", "边界", "平静")))
        self.assertNotIn("还没有计划", reply)

    def test_finance_followups_do_not_drift_to_generic_decisions(self):
        self.assertIn("记录", self.say("我想存钱"))
        reply = self.say("怎么开始")
        self.assertTrue(any(word in reply for word in ("收入", "支出", "预算")))
        reply = self.say("有什么建议")
        self.assertTrue(any(word in reply for word in ("预算", "记录", "储蓄")))
        self.assertNotIn("选项", reply)

    def test_topic_specific_why_answers_are_available(self):
        self.say("我房东不退押金")
        self.say("我该怎么办")
        self.assertTrue(any(word in self.say("为什么") for word in ("押金", "合同", "协商")))
        self.memory = {}
        self.say("如果明天下雨，就把旅行推迟")
        self.assertTrue(any(word in self.say("为什么") for word in ("旅行", "季节", "预算")))

    def test_acute_and_specific_intents_use_primary_advice(self):
        reply = self.say("我家猫不吃饭")
        self.assertTrue(any(word in reply for word in ("兽医", "观察")))
        self.assertNotIn("绝育", reply)
        self.memory = {}
        reply = self.say("我房东不退押金")
        self.assertTrue(any(word in reply for word in ("合同", "协商")))
        self.assertNotIn("维修问题", reply)
        self.memory = {}
        first = self.say("我手机坏了")
        second = self.say("它开不了机")
        self.assertNotEqual(first, second)
        self.memory = {}
        reply = self.say("我孩子最近不听话")
        reply = self.say("我该怎么办")
        self.assertNotIn("老师", reply)

    def test_thanks_and_goodbye_close_naturally(self):
        self.say("你好")
        self.assertChinese(self.say("谢谢"))
        self.assertChinese(self.say("再见"))


if __name__ == "__main__":
    unittest.main()

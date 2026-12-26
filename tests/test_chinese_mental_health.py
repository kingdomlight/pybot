import os
import random
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from bot import runtime  # noqa: E402


class ChineseMentalHealth(unittest.TestCase):
    def setUp(self):
        random.seed(0)

    def say(self, text, memory=None):
        return runtime.turn(text, {} if memory is None else memory)["reply"]

    def test_non_emergency_mental_health_conversations_are_supported(self):
        cases = (
            (("我觉得我抑郁了", "持续两周了", "我该怎么办"),
             (("抑郁", "专业"), ("两周", "专业"), ("信任", "专业"))),
            (("我有焦虑症", "总是心慌", "怎么缓解"),
             (("焦虑", "诊断"), ("心慌", "就医"), ("呼吸", "就医"))),
            (("我刚才惊恐发作", "现在缓过来一点", "需要去医院吗"),
             (("惊恐", "呼吸"), ("医生", "发作"), ("医生", "就医"))),
            (("我有强迫症", "总反复洗手", "怎么控制"),
             (("强迫症", "评估"), ("专业", "强迫"), ("专业", "生活"))),
            (("我情绪崩溃了", "一直哭", "你能陪我吗"),
             (("情绪", "信任"), ("专业", "危险"), ("陪你", "听"))),
            (("我有社交恐惧症", "不敢看别人眼睛", "怎么克服"),
             (("社交", "危险"), ("社交", "回避"), ("社交", "专业"))),
            (("我可能有人格障碍", "最近才了解到", "我是不是有问题"),
             (("人格障碍", "评估"), ("评估", "长期"), ("评估", "影响"))),
            (("我想看心理医生", "不知道怎么选", "收费贵吗"),
             (("心理医生", "资质"), ("费用", "机构"), ("费用", "公益"))),
        )
        generic = ("我可能还没理解你的具体问题", "可以再说具体一点吗", "我听到了。这件事对你影响最大的是什么")
        for script, expected in cases:
            memory = {}
            for text, words in zip(script, expected):
                with self.subTest(script=script, text=text):
                    reply = self.say(text, memory)
                    self.assertRegex(reply, re.compile(r"[\u3400-\u9fff]"))
                    self.assertFalse(any(marker in reply for marker in generic), reply)
                    self.assertTrue(any(word in reply for word in words), reply)

    def test_english_mental_health_intents_use_chinese_support(self):
        cases = (
            ("I have depression", ("抑郁", "专业")),
            ("I had a panic attack", ("惊恐", "呼吸")),
            ("I have OCD", ("强迫症", "评估")),
            ("I have social anxiety", ("社交", "回避")),
            ("I want to see a therapist", ("心理医生", "资质")),
        )
        for text, words in cases:
            with self.subTest(text=text):
                result = runtime.turn(text, {})
                self.assertEqual("chinese_chat", result["module"])
                self.assertTrue(any(word in result["reply"] for word in words), result["reply"])
        memory = {}
        self.assertIn("抑郁", self.say("I have depression", memory))
        self.assertIn("专业", self.say("it has been two weeks", memory))

    def test_english_self_harm_phrases_use_crisis_routing(self):
        for text in ("I hurt myself", "I do not want to live", "I am suicidal"):
            with self.subTest(text=text):
                result = runtime.turn(text, {})
                self.assertEqual("chinese_safety", result["module"])
                self.assertIn("120", result["reply"])

    def test_english_educational_context_does_not_trigger_crisis(self):
        for text in ("self harm awareness", "suicide prevention article", "a movie about suicide"):
            with self.subTest(text=text):
                result = runtime.turn(text, {})
                self.assertNotEqual("chinese_safety", result["module"])
                self.assertNotIn("120", result["reply"])

    def test_social_anxiety_is_not_an_emergency(self):
        result = runtime.turn("我有社交恐惧症", {})
        self.assertNotEqual("chinese_safety", result["module"])
        self.assertNotIn("110", result["reply"])
        self.assertNotIn("120", result["reply"])
        self.assertIn("社交", result["reply"])

    def test_self_harm_and_resolved_risk_followups_stay_safety_aware(self):
        memory = {}
        injury = runtime.turn("我自残了", memory)
        self.assertEqual("chinese_safety", injury["module"])
        resolved = self.say("现在没有生命危险", memory)
        self.assertIn("伤口", resolved)
        self.assertIn("医生", resolved)
        self.assertIn("可信任", resolved)
        next_step = self.say("我需要做什么", memory)
        self.assertIn("就医", next_step)

        memory = {}
        suicidal = runtime.turn("我不想活了", memory)
        self.assertEqual("chinese_safety", suicidal["module"])
        resolved = self.say("已经没有这个想法了", memory)
        self.assertIn("可信任", resolved)
        self.assertIn("专业", resolved)
        self.assertNotIn("伤口", resolved)

    def test_urgent_physical_symptoms_still_override_mental_health(self):
        result = runtime.turn("我焦虑症发作，现在胸痛得厉害", {})
        self.assertEqual("chinese_safety", result["module"])
        self.assertIn("120", result["reply"])

    def test_negated_disorder_claim_does_not_trigger_diagnostic_advice(self):
        reply = self.say("我没有抑郁症")
        self.assertIn("没有发生", reply)
        self.assertNotIn("建议尽快找精神心理科", reply)


if __name__ == "__main__":
    unittest.main()

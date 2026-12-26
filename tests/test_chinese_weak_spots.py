import datetime
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from bot import chinese, runtime  # noqa: E402


class ChineseWeakSpotRegressions(unittest.TestCase):
    def say(self, text):
        return runtime.turn(text, {})["reply"]

    def test_resignation_without_money_details_still_gets_advice(self):
        reply = self.say("我想辞职")
        self.assertTrue(any(word in reply for word in ("辞职", "经济", "风险", "生活")), reply)
        self.assertNotIn("可以再说具体一点吗", reply)

    def test_weak_math_gets_a_concrete_study_plan(self):
        reply = self.say("我数学不好")
        self.assertTrue(any(word in reply for word in ("基础", "错题", "薄弱")), reply)
        self.assertNotIn("我听到了。这件事", reply)

    def test_currency_conversion_is_honest_about_live_rates(self):
        reply = self.say("100美元等于多少人民币")
        self.assertIn("实时汇率", reply)
        self.assertIn("720", reply)
        reverse = self.say("100人民币等于多少美元")
        self.assertIn("实时汇率", reverse)
        self.assertIn("13.89", reverse)

    def test_currency_conversion_can_use_a_user_supplied_rate(self):
        reply = self.say("按7.2算，100美元等于多少人民币")
        self.assertIn("你提供的汇率", reply)
        self.assertIn("720", reply)

    def test_music_typo_still_gets_a_quiet_song(self):
        reply = self.say("我想听安静的哥")
        self.assertIn("安静", reply)
        self.assertIn("歌曲", reply)
        self.assertNotIn("我听到了。这件事", reply)

    def test_pronoun_without_context_asks_for_the_person(self):
        reply = self.say("他喜欢什么")
        self.assertTrue(any(word in reply for word in ("指的是谁", "哪位朋友", "告诉我名字")), reply)
        self.assertNotIn("我可能还没理解", reply)

    def test_unknown_named_child_age_states_what_is_missing(self):
        reply = self.say("豆豆多大")
        self.assertIn("豆豆", reply)
        self.assertTrue(any(word in reply for word in ("还没有记录", "没有记录", "告诉我")), reply)
        self.assertNotIn("可以再说具体一点吗", reply)

    def test_acute_everyday_health_questions_get_safe_advice(self):
        diarrhea = self.say("拉肚子了")
        self.assertTrue(any(word in diarrhea for word in ("补液", "水分", "就医")), diarrhea)
        tooth = self.say("牙疼怎么办")
        self.assertTrue(any(word in tooth for word in ("牙医", "漱口", "肿胀")), tooth)

    def test_verification_code_text_gets_fraud_safety_advice(self):
        reply = self.say("收到验证码短信怎么办")
        self.assertIn("验证码", reply)
        self.assertTrue(any(word in reply for word in ("官方", "不要提供", "核实")), reply)

    def test_health_support_does_not_capture_later_unrelated_topics(self):
        memory = {}
        runtime.turn("拉肚子了", memory)
        self.assertIn("牙", runtime.turn("牙疼怎么办", memory)["reply"])
        self.assertIn("验证码", runtime.turn("收到验证码短信怎么办", memory)["reply"])
        self.assertIn("酵母", runtime.turn("面包怎么做", memory)["reply"])
        self.assertIn("配料表", runtime.turn("酸奶怎么选", memory)["reply"])

    def test_bread_and_yogurt_questions_get_concrete_answers(self):
        bread = self.say("面包怎么做")
        self.assertTrue(any(word in bread for word in ("面粉", "酵母", "发酵")), bread)
        yogurt = self.say("酸奶怎么选")
        self.assertTrue(any(word in yogurt for word in ("配料表", "糖", "生牛乳")), yogurt)

    def test_spring_festival_countdown_uses_a_known_date_table(self):
        reply = self.say("还有几天过年")
        self.assertIn("春节", reply)
        self.assertIn("天", reply)
        today = datetime.date.today()
        self.assertTrue(any(target >= today for target in chinese._SPRING_FESTIVALS.values()))

    def test_birthday_countdown_accepts_natural_phrasing(self):
        memory = {}
        runtime.turn("我的生日是3月1日", memory)
        reply = runtime.turn("我生日还有多少天", memory)["reply"]
        target = chinese._next_birthday("03-01", datetime.date.today())
        self.assertIn(str((target - datetime.date.today()).days), reply)

    def test_take_a_nickname_trigger_matches_naming_skill(self):
        reply = self.say("取个网名")
        self.assertIn("方向", reply)
        self.assertNotIn("可以再说具体一点吗", reply)


if __name__ == "__main__":
    unittest.main()

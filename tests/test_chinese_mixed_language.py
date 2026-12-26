import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from bot import chinese, runtime  # noqa: E402


class ChineseMixedLanguage(unittest.TestCase):
    def test_embedded_english_keywords_reach_chinese_scenarios(self):
        cases = (
            ("我company不交social insurance", ("社保", "劳动合同")),
            ("我们公司要layoff我", ("裁员", "简历")),
            ("加班没有overtime pay", ("加班", "考勤")),
            ("我的landlord不退deposit", ("押金", "合同")),
            ("我的phone进水了", ("手机", "关机")),
            ("手机battery不耐用了", ("电池", "健康度")),
            ("账号被异地login了", ("异地登录", "双重验证")),
            ("我收到scam短信了", ("验证码", "链接")),
            ("my flight cancelled了", ("航司", "退改签")),
            ("我的visa被拒了", ("签证", "拒签信")),
            ("passport在国外丢了", ("护照", "使领馆")),
            ("我的dog疫苗晚了", ("疫苗", "兽医")),
            ("电脑files删了", ("文件", "磁盘")),
            ("我有点emo了", ("emo", "情绪")),
            ("我直接破防了bro", ("破防", "难受")),
            ("I lost my护照了", ("护照", "警方")),
            ("my bank card被盗刷了", ("银行卡", "冻结")),
            ("我被scam了", ("诈骗", "止付")),
        )
        for text, words in cases:
            with self.subTest(text=text):
                result = runtime.turn(text, {})
                self.assertEqual("chinese_chat", result["module"])
                self.assertTrue(any(word in result["reply"] for word in words), result["reply"])

    def test_normalization_only_applies_when_chinese_is_present(self):
        self.assertIn("公司", chinese._clean("我company不交社保"))
        self.assertEqual("my phone", chinese._clean("my phone"))

    def test_pure_english_mappings_still_work(self):
        result = runtime.turn("I have depression", {})
        self.assertEqual("chinese_chat", result["module"])
        self.assertIn("抑郁", result["reply"])

    def test_english_followups_continue_creative_skills_in_chinese(self):
        cases = (
            ("写一首关于月亮的诗", "another poem", "其二", "poem"),
            ("写一个关于猫的故事", "what happened next", "小猫", "story"),
            ("写一个关于猫的故事", "what happened next 谢谢", "小猫", "story"),
            ("给保温杯想一句广告语", "more slogans", "再给你", "advert"),
            ("给保温杯想一句广告语", "more slogans 谢谢", "再给你", "advert"),
            ("帮我给悬疑小说起书名", "more titles", "再给你", "book_title"),
            ("来个冷知识", "another fact", "冷知识", "cold"),
            ("来个绕口令", "one more", "再来一段", "tongue"),
            ("帮我起个网名", "another name", "再给你", "naming"),
            ("用小学生能懂的话解释量子计算", "continue", "书包", "explain"),
            ("把这句话改礼貌点：把文件给我", "one more", "下一句", "rewrite"),
        )
        for start, follow_up, expected, skill in cases:
            with self.subTest(follow_up=follow_up):
                memory = {}
                runtime.turn(start, memory)
                result = runtime.turn(follow_up, memory)
                self.assertEqual("chinese_chat", result["module"])
                self.assertIn(expected, result["reply"])
                self.assertNotRegex(result["reply"], r"[A-Za-z]")
                self.assertEqual(skill, memory["zh_chat"]["skill"])
                if skill == "advert":
                    self.assertEqual("保温杯", memory["zh_chat"]["skill_detail"])

    def test_english_followups_continue_games_and_interviews(self):
        cases = (
            ("来个脑筋急转弯", "hint", "提示", "brain"),
            ("来个脑筋急转弯", "next one", "下一题", "brain"),
            ("模拟面试", "next question", "第 1 题", "interview"),
            ("模拟程序员面试", "next question", "第 2 题", "interview"),
        )
        for start, follow_up, expected, skill in cases:
            with self.subTest(follow_up=follow_up):
                memory = {}
                runtime.turn(start, memory)
                result = runtime.turn(follow_up, memory)
                self.assertEqual("chinese_chat", result["module"])
                self.assertIn(expected, result["reply"])
                self.assertNotRegex(result["reply"], r"[A-Za-z]")
                self.assertEqual(skill, memory["zh_chat"]["skill"])

    def test_english_stop_command_exits_active_skill(self):
        memory = {}
        runtime.turn("写一首关于月亮的诗", memory)
        result = runtime.turn("stop", memory)
        self.assertEqual("chinese_chat", result["module"])
        self.assertIn("停", result["reply"])
        self.assertEqual("", memory["zh_chat"]["skill"])


if __name__ == "__main__":
    unittest.main()

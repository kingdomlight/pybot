import datetime
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from bot import chinese, runtime  # noqa: E402


class ChineseDates(unittest.TestCase):
    def ask(self, text, now, memory=None):
        return chinese._date_reply(chinese._clean(text), now, "一二三四五六日", memory)

    def test_relative_dates_and_weekdays(self):
        now = datetime.datetime(2026, 11, 29, 12, 0)
        cases = (
            ("明天几号", "2026 年 11 月 30 日"),
            ("后天星期几", "2026 年 12 月 1 日，星期二"),
            ("昨天几号", "2026 年 11 月 28 日"),
            ("下周一几号", "2026 年 11 月 30 日"),
            ("下周五星期几", "2026 年 12 月 4 日，星期五"),
        )
        for text, expected in cases:
            with self.subTest(text=text):
                self.assertIn(expected, self.ask(text, now))
        monday = datetime.datetime(2026, 11, 30, 12, 0)
        self.assertIn("2026 年 12 月 7 日", self.ask("下周一几号", monday))

    def test_current_year_and_month_questions(self):
        now = datetime.datetime(2026, 11, 29, 12, 0)
        cases = (
            ("今年是哪一年", "2026 年"),
            ("哪一年几月", "2026 年 11 月"),
            ("哪一年几月几日", "2026 年 11 月 29 日"),
            ("今年几月", "2026 年 11 月"),
            ("现在是几月份", "2026 年 11 月"),
        )
        for text, expected in cases:
            with self.subTest(text=text):
                self.assertIn(expected, self.ask(text, now))

    def test_leap_years_and_month_lengths(self):
        now = datetime.datetime(2026, 11, 29, 12, 0)
        cases = (
            ("今年是闰年吗", "2026 年是平年"),
            ("2024年是闰年吗", "2024 年是闰年"),
            ("2025年是闰年吗", "2025 年是平年"),
            ("这个月有多少天", "本月有 30 天"),
            ("上个月有多少天", "2026 年 10 月有 31 天"),
            ("下个月有多少天", "2026 年 12 月有 31 天"),
            ("2月有多少天", "2026 年 2 月有 28 天"),
        )
        for text, expected in cases:
            with self.subTest(text=text):
                self.assertIn(expected, self.ask(text, now))

    def test_year_end_and_new_year_countdowns(self):
        now = datetime.datetime(2026, 11, 29, 12, 0)
        self.assertIn("32 天", self.ask("今年还剩几天", now))
        self.assertIn("33 天", self.ask("距离元旦还有几天", now))
        new_year = datetime.datetime(2027, 1, 1, 12, 0)
        self.assertIn("今天就是元旦", self.ask("距离元旦还有几天", new_year))

    def test_birthday_memory_countdown_and_summary(self):
        memory = {}
        self.assertIn("3 月 1 日", runtime.turn("我的生日是3月1日", memory)["reply"])
        self.assertIn("3 月 1 日", runtime.turn("我的生日是什么时候", memory)["reply"])
        countdown = runtime.turn("今天距离我生日还有几天", memory)["reply"]
        self.assertRegex(countdown, r"\d+ 天|今天就是你的生日")
        summary = runtime.turn("你记得我什么", memory)["reply"]
        self.assertIn("3月1日", summary)

    def test_english_birthday_is_normalized_for_chinese_memory(self):
        memory = {}
        reply = runtime.turn("my birthday is 3rd of may", memory)["reply"]
        self.assertIn("5 月 3 日", reply)
        self.assertEqual("05-03", memory["zh_user"]["birthday"])
        self.assertIn("5月3日", runtime.turn("你记得我什么", memory)["reply"])
        self.assertIn("5 月 3 日", runtime.turn("when is my birthday", memory)["reply"])

    def test_legacy_english_birthday_does_not_crash_summary(self):
        memory = {"user": {"birthday": "3rd of may"}, "zh_user": {}}
        summary = runtime.turn("你记得我什么", memory)["reply"]
        self.assertIn("3rd of may", summary)
        query = runtime.turn("我的生日是什么时候", memory)["reply"]
        self.assertIn("3rd of may", query)
        countdown = runtime.turn("今天距离我生日还有几天", memory)["reply"]
        self.assertIn("3月1日", countdown)

    def test_birthday_correction_and_denial_update_memory(self):
        memory = {}
        runtime.turn("我的生日是3月1日", memory)
        corrected = runtime.turn("我生日不是3月1日，是5月3日", memory)["reply"]
        self.assertIn("5 月 3 日", corrected)
        self.assertEqual("05-03", memory["zh_user"]["birthday"])
        self.assertIn("5月3日", runtime.turn("你记得我什么", memory)["reply"])

        memory = {}
        runtime.turn("我的生日是3月1日", memory)
        runtime.turn("我说错了，我生日是5月3日", memory)
        self.assertIn("5 月 3 日", runtime.turn("我的生日是什么时候", memory)["reply"])

        memory = {}
        runtime.turn("我的生日是3月1日", memory)
        denied = runtime.turn("我生日不是3月1日", memory)["reply"]
        self.assertIn("忘掉", denied)
        self.assertNotIn("birthday", memory["zh_user"])

        memory = {}
        runtime.turn("我的生日是3月1日", memory)
        wrong = runtime.turn("我生日不是5月3日", memory)["reply"]
        self.assertIn("3月1日", wrong)
        self.assertEqual("03-01", memory["zh_user"]["birthday"])

    def test_invalid_birthday_is_rejected(self):
        reply = runtime.turn("我的生日是2月30日", {})["reply"]
        self.assertIn("日期看起来不对", reply)


if __name__ == "__main__":
    unittest.main()

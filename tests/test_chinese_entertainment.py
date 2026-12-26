import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from bot import runtime  # noqa: E402


class ChineseEntertainmentRecommendations(unittest.TestCase):
    def say(self, text, memory=None):
        return runtime.turn(text, {} if memory is None else memory)["reply"]

    def test_books_rotate_and_explain_the_choice(self):
        memory = {}
        first = self.say("推荐一本书", memory)
        second = self.say("换一个", memory)
        reason = self.say("为什么推荐这个", memory)
        self.assertIn("书", first)
        self.assertNotEqual(first, second)
        self.assertTrue(any(word in reason for word in ("故事", "适合", "阅读", "这部")), reason)
        self.assertEqual("book", memory["zh_chat"]["recommendation_kind"])

    def test_movie_genre_filter_and_selection_advice(self):
        memory = {}
        first = self.say("我想看科幻电影", memory)
        self.assertIn("科幻", first)
        self.assertIn("类型", first)
        self.assertIn("时长", first)
        advice = self.say("怎么选", memory)
        self.assertTrue(any(word in advice for word in ("类型", "评分", "时长")), advice)
        self.assertIn("一个人", self.say("适合一个人看吗", memory))

    def test_music_style_and_rotation(self):
        memory = {}
        first = self.say("推荐一首歌", memory)
        second = self.say("换一个", memory)
        self.assertIn("风格", first)
        self.assertIn("流行", first)
        self.assertNotEqual(first, second)
        self.assertEqual("music", memory["zh_chat"]["recommendation_kind"])

    def test_series_can_switch_to_light_genre(self):
        memory = {}
        self.say("推荐个电视剧", memory)
        reply = self.say("有没有轻松的", memory)
        self.assertIn("轻松", reply)
        self.assertIn("治愈", memory["zh_chat"]["entertainment_genre"])

    def test_additional_movie_genres_return_matching_titles(self):
        for genre in ("纪录片", "家庭", "恐怖", "犯罪"):
            with self.subTest(genre=genre):
                memory = {}
                reply = self.say("我想看%s电影" % genre, memory)
                self.assertIn(genre, reply)
                self.assertEqual("movie", memory["zh_chat"]["recommendation_kind"])

    def test_non_recommendation_phrases_do_not_trigger_entertainment(self):
        for text, expected in (("你会唱歌吗", "唱歌"), ("我收到音乐会邀请", "音乐会"), ("帮我起草倡议书", "倡议书")):
            with self.subTest(text=text):
                memory = {}
                reply = self.say(text, memory)
                self.assertIn(expected, reply)
                self.assertNotIn("推荐歌曲", reply)
                self.assertNotIn("推荐书", reply)

    def test_genre_switch_updates_movie_and_series(self):
        memory = {}
        self.say("推荐一部电影", memory)
        reply = self.say("换成科幻", memory)
        self.assertIn("科幻", reply)
        self.assertIn("星际穿越", reply)
        self.assertIn("类型", self.say("怎么选", memory))
        memory = {}
        self.say("推荐个电视剧", memory)
        reply = self.say("换成喜剧", memory)
        self.assertIn("喜剧", reply)
        self.assertEqual("series", memory["zh_chat"]["recommendation_kind"])

    def test_genre_only_followup_and_scifi_book_rotation(self):
        memory = {}
        self.say("推荐一本书", memory)
        reply = self.say("我想看历史", memory)
        self.assertIn("历史", reply)
        memory = {}
        self.say("推荐一本书", memory)
        first = self.say("有没有科幻", memory)
        second = self.say("换一个", memory)
        self.assertIn("三体", first)
        self.assertIn("科幻", second)
        self.assertNotEqual(first, second)

    def test_recommendation_focus_clears_after_an_unrelated_turn(self):
        for interruption in ("你好", "我饿了", "谢谢", "我想学英语"):
            with self.subTest(interruption=interruption):
                memory = {}
                self.say("推荐一本书", memory)
                title = memory["zh_chat"]["recommendation"]
                self.say(interruption, memory)
                reply = self.say("为什么", memory)
                self.assertNotIn(title, reply)
                self.assertNotIn("推荐《", reply)

    def test_programming_book_recommendation_is_beginner_friendly(self):
        memory = {}
        reply = self.say("推荐一本编程书", memory)
        self.assertIn("编程", reply)
        self.assertIn("新手", self.say("适合新手吗", memory))
        self.assertEqual("programming_book", memory["zh_chat"]["recommendation_kind"])


if __name__ == "__main__":
    unittest.main()

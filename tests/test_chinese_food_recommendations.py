import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from bot import runtime  # noqa: E402


class ChineseFoodRecommendations(unittest.TestCase):
    def say(self, text, memory=None):
        return runtime.turn(text, {} if memory is None else memory)["reply"]

    def test_common_food_requests_get_concrete_recommendations(self):
        cases = (
            ("推荐零食", ("零食", "坚果")),
            ("推荐甜点", ("甜点", "酸奶")),
            ("推荐早餐", ("早餐", "燕麦")),
            ("推荐汤", ("汤", "番茄")),
            ("推荐素食", ("素食", "时蔬")),
            ("推荐低糖", ("低糖", "无糖")),
            ("有什么低糖零食", ("低糖", "坚果")),
            ("推荐下午茶", ("下午茶", "无糖茶")),
        )
        for text, words in cases:
            with self.subTest(text=text):
                reply = self.say(text)
                self.assertRegex(reply, r"[\u3400-\u9fff]")
                self.assertNotIn("我可能还没理解", reply)
                self.assertTrue(any(word in reply for word in words), reply)

    def test_dietary_guards_override_default_recommendations(self):
        memory = {}
        self.say("我血糖高", memory)
        reply = self.say("推荐甜点", memory)
        self.assertIn("避免高糖", reply)
        self.assertNotIn("红豆汤", reply)
        memory = {}
        self.say("我对花生过敏", memory)
        reply = self.say("推荐零食", memory)
        self.assertIn("过敏", reply)
        self.assertIn("配料表", reply)


if __name__ == "__main__":
    unittest.main()

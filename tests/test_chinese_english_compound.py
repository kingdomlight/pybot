import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from bot import chinese, runtime  # noqa: E402


class ChineseEnglishCompound(unittest.TestCase):
    def test_compound_english_facts_use_chinese_memory(self):
        memory = {}
        reply = runtime.turn("my name is Sam, I live in Beijing", memory)["reply"]
        self.assertIn("Sam", reply)
        self.assertIn("Beijing", reply)
        self.assertEqual("Sam", memory["zh_user"]["name"])
        self.assertEqual("Beijing", memory["zh_user"]["city"])

    def test_compound_english_fact_and_mental_health_hands_off(self):
        memory = {}
        reply = runtime.turn("my name is Sam, I have depression", memory)["reply"]
        self.assertIn("抑郁", reply)
        self.assertEqual("Sam", memory["zh_user"]["name"])
        reply = runtime.turn("I am 30, I have social anxiety", memory)["reply"]
        self.assertIn("社交", reply)
        self.assertEqual(30, memory["zh_user"]["age"])

    def test_compound_english_travel_and_fraud_followups(self):
        memory = {}
        reply = runtime.turn("my flight was cancelled, I want a refund", memory)["reply"]
        self.assertIn("投诉", reply)
        reply = runtime.turn("my bank card was used without permission, I won't call the police", memory)["reply"]
        self.assertIn("风险", reply)

    def test_compound_english_listening_request_is_respected(self):
        memory = {}
        reply = runtime.turn("I have depression, but I don't want advice", memory)["reply"]
        self.assertIn("我在听", reply)
        self.assertEqual("listen", memory["zh_chat"]["awaiting"])

    def test_supported_clauses_are_joined_and_unknown_clause_defers(self):
        self.assertEqual("我叫 Sam，我觉得我抑郁了", chinese.from_english("my name is Sam, I have depression"))
        self.assertIsNone(chinese.from_english("my name is Sam, explain quantum entanglement"))


if __name__ == "__main__":
    unittest.main()

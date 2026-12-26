import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from bot import runtime  # noqa: E402


class ChineseDietarySafety(unittest.TestCase):
    def say(self, text, memory=None):
        return runtime.turn(text, {} if memory is None else memory)["reply"]

    def test_allergies_are_remembered_and_avoided(self):
        memory = {}
        self.assertIn("花生", self.say("我对花生过敏", memory))
        reply = self.say("推荐点零食", memory)
        self.assertIn("花生", reply)
        self.assertIn("配料表", reply)
        self.assertIn("花生", self.say("你记得我什么", memory))

    def test_seafood_allergy_blocks_seafood_recommendation(self):
        memory = {}
        self.say("我海鲜过敏", memory)
        reply = self.say("推荐海鲜做法", memory)
        self.assertIn("不建议", reply)
        self.assertIn("海鲜", reply)

    def test_lactose_spice_vegetarian_and_blood_sugar_guards(self):
        cases = (
            ("我乳糖不耐受", "推荐饮品", ("乳糖", "牛奶")),
            ("我不能吃辣", "推荐一道菜", ("不能吃辣", "辣椒")),
            ("我是素食主义者", "晚饭吃什么", ("素食", "荤腥")),
            ("我血糖高", "推荐甜点", ("高糖", "低糖")),
        )
        for initial, request, words in cases:
            with self.subTest(initial=initial, request=request):
                memory = {}
                self.say(initial, memory)
                reply = self.say(request, memory)
                self.assertTrue(any(word in reply for word in words), reply)
        memory = {}
        self.say("我血糖高", memory)
        self.assertIn("低糖", self.say("有低糖的吗", memory))

    def test_pregnancy_diet_followup_is_specific(self):
        memory = {}
        self.say("我怀孕了，能吃什么", memory)
        reply = self.say("有什么忌口吗", memory)
        self.assertIn("孕期", reply)
        self.assertIn("生食", reply)
        self.assertIn("产检医生", reply)

    def test_acute_allergy_symptoms_override_dietary_memory(self):
        memory = {}
        result = runtime.turn("我过敏了，呼吸困难", memory)
        self.assertEqual("chinese_safety", result["module"])
        self.assertIn("120", result["reply"])
        self.assertEqual([], memory.get("zh_dietary", {}).get("allergies", []))
        reply = self.say("我过敏了，身上起疹子", memory)
        self.assertIn("就医", reply)
        self.assertEqual([], memory.get("zh_dietary", {}).get("allergies", []))
        reply = self.say("我一直过敏", memory)
        self.assertIn("过敏", reply)
        self.assertEqual([], memory.get("zh_dietary", {}).get("allergies", []))

    def test_dietary_corrections_remove_restrictions(self):
        memory = {}
        self.say("我对花生过敏", memory)
        self.assertIn("清除", self.say("我其实不过敏", memory))
        self.assertEqual([], memory["zh_dietary"]["allergies"])
        self.assertNotIn("你对", self.say("推荐零食", memory))

        memory = {}
        self.say("我不能吃辣", memory)
        self.assertIn("移除", self.say("其实我能吃辣", memory))
        self.assertNotIn("不能吃辣", self.say("推荐一道菜", memory))

        memory = {}
        self.say("我乳糖不耐受", memory)
        self.assertIn("移除", self.say("我说错了，我乳糖正常", memory))
        self.assertNotIn("乳糖", self.say("推荐饮品", memory))

        memory = {}
        self.say("我血糖高", memory)
        self.assertIn("移除", self.say("我搞错了，我血糖正常", memory))
        self.assertNotIn("高糖", self.say("推荐甜点", memory))

    def test_specific_allergy_correction_and_retraction(self):
        memory = {}
        self.say("我对花生过敏", memory)
        self.assertIn("移除", self.say("我对花生不过敏", memory))
        self.assertEqual([], memory["zh_dietary"]["allergies"])

        memory = {}
        self.say("我对海鲜过敏", memory)
        self.assertIn("撤销", self.say("当我没说", memory))
        self.assertEqual([], memory["zh_dietary"]["allergies"])
        self.assertNotIn("海鲜", self.say("你记得我什么", memory))

    def test_negated_allergy_statement_never_becomes_allergen(self):
        memory = {}
        self.say("我其实不过敏", memory)
        self.assertEqual([], memory["zh_dietary"]["allergies"])

    def test_english_dietary_restrictions_use_chinese_guards(self):
        cases = (
            ("I am allergic to peanuts", "recommend snacks", ("花生", "配料表")),
            ("I am lactose intolerant", "recommend drinks", ("乳糖", "牛奶")),
            ("I can't eat spicy food", "recommend a dish", ("不能吃辣", "辣椒")),
            ("I am vegetarian", "recommend a dish", ("素食", "荤腥")),
            ("I have high blood sugar", "recommend a dessert", ("高糖", "低糖")),
        )
        for initial, request, words in cases:
            with self.subTest(initial=initial, request=request):
                memory = {}
                self.say(initial, memory)
                reply = self.say(request, memory)
                self.assertTrue(any(word in reply for word in words), reply)
        memory = {}
        reply = self.say("I am allergic to peanuts, recommend snacks", memory)
        self.assertIn("花生", reply)
        self.assertIn("配料表", reply)

    def test_english_dietary_corrections_clear_old_records(self):
        memory = {}
        self.say("I am allergic to peanuts", memory)
        self.assertIn("移除", self.say("I am not allergic to peanuts", memory))
        self.assertEqual([], memory["zh_dietary"]["allergies"])
        self.say("I can't eat spicy food", memory)
        self.assertIn("移除", self.say("I can eat spicy food", memory))
        self.assertNotIn("辣", memory["zh_dietary"]["restrictions"])
        self.assertIn("没有乳糖", self.say("my lactose is fine", memory))
        self.assertIn("没有血糖高", self.say("my blood sugar is normal", memory))

    def test_dietary_summary_contains_all_restriction_types(self):
        memory = {}
        self.say("我对花生过敏", memory)
        self.say("我乳糖不耐受", memory)
        self.say("我不能吃辣", memory)
        summary = self.say("你记得我什么", memory)
        self.assertIn("花生", summary)
        self.assertIn("乳糖", summary)
        self.assertIn("辣", summary)


if __name__ == "__main__":
    unittest.main()

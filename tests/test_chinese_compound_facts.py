import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from bot import runtime  # noqa: E402


class ChineseCompoundFacts(unittest.TestCase):
    def say(self, text, memory):
        return runtime.turn(text, memory)["reply"]

    def test_fact_plus_listening_hands_off_without_losing_fact(self):
        memory = {}
        reply = self.say("我叫小明，我欠钱了，你先听我说", memory)
        self.assertIn("我在听", reply)
        self.assertEqual("小明", memory["zh_user"]["name"])
        self.assertIn("我在听", self.say("我每天晚上都睡不着", memory))
        self.assertIn("银行", self.say("还是给我建议吧", memory))

    def test_fact_plus_work_scenario_hands_off_without_losing_fact(self):
        memory = {}
        reply = self.say("我住在北京，我公司不交社保", memory)
        self.assertIn("社保", reply)
        self.assertEqual("北京", memory["zh_user"]["city"])
        self.assertIn("证据", self.say("我该怎么办", memory))

    def test_fact_plus_slang_hands_off_without_losing_fact(self):
        memory = {}
        reply = self.say("我今年30岁，我有点emo", memory)
        self.assertIn("emo", reply)
        self.assertEqual(30, memory["zh_user"]["age"])
        self.assertIn("累", self.say("工作太累了", memory))

    def test_birthday_plus_flight_hands_off_without_losing_fact(self):
        memory = {}
        reply = self.say("我的生日是3月1日，我机票取消了", memory)
        self.assertIn("航司", reply)
        self.assertEqual("03-01", memory["zh_user"]["birthday"])
        self.assertIn("投诉", self.say("我想退款", memory))

    def test_job_plus_learning_hands_off_without_losing_fact(self):
        memory = {}
        reply = self.say("我是程序员，我想学吉他", memory)
        self.assertIn("吉他", reply)
        self.assertEqual("程序员", memory["zh_user"]["job"])
        self.assertIn("手指", self.say("怎么开始", memory))

    def test_entity_plus_pet_scenario_does_not_pollute_entity(self):
        memory = {}
        reply = self.say("我朋友小红喜欢猫，我家狗生病了", memory)
        self.assertIn("宠物", reply)
        entity = memory["zh_entities"][0]
        self.assertEqual("小红", entity["name"])
        self.assertEqual(["猫"], entity["likes"])
        self.assertIn("兽医", self.say("它不吃饭怎么办", memory))

    def test_name_plus_fraud_hands_off_and_respects_decline(self):
        memory = {}
        reply = self.say("我叫小明，我银行卡被盗刷了", memory)
        self.assertIn("冻结", reply)
        self.assertEqual("小明", memory["zh_user"]["name"])
        self.assertIn("风险", self.say("我不报警", memory))

    def test_city_plus_family_listening_hands_off_without_losing_fact(self):
        memory = {}
        reply = self.say("我住北京，我父母催婚，我不想听建议", memory)
        self.assertIn("我在听", reply)
        self.assertEqual("北京", memory["zh_user"]["city"])
        self.assertIn("我在听", self.say("他们一直说", memory))

    def test_pure_compound_facts_still_return_direct_replies(self):
        memory = {}
        reply = self.say("我叫小明，我住在北京", memory)
        self.assertIn("小明", reply)
        self.assertIn("北京", reply)
        self.assertEqual("小明", memory["zh_user"]["name"])
        self.assertEqual("北京", memory["zh_user"]["city"])


if __name__ == "__main__":
    unittest.main()

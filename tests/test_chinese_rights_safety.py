import os
import random
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from bot import runtime  # noqa: E402


class ChineseRightsAndSafety(unittest.TestCase):
    def setUp(self):
        random.seed(0)

    def say(self, text, memory=None):
        return runtime.turn(text, {} if memory is None else memory)["reply"]

    def test_rights_travel_and_digital_safety_conversations(self):
        cases = (
            (("公司不给我交社保", "我该怎么办", "要收集什么证据"),
             (("社保", "劳动合同"), ("证据", "劳动关系"), ("证据", "工资"))),
            (("加班从来没有加班费", "怎么维权", "怕被辞退"),
             (("加班费", "考勤"), ("劳动监察", "仲裁"), ("证据", "法律援助"))),
            (("公司裁员只赔一个月", "合法吗", "我工作三年了"),
             (("裁员", "工作年限"), ("仲裁", "协商"), ("仲裁", "协商"))),
            (("老板口头辞退我", "没有书面通知", "怎么办"),
             (("口头辞退", "书面"), ("出勤", "证据"), ("出勤", "证据"))),
            (("试用期被辞退", "说我不符合条件", "有补偿吗"),
             (("试用期", "录用条件"), ("仲裁", "考核"), ("仲裁", "补偿"))),
            (("租房押金不退", "房东说卫生费全扣", "怎么投诉"),
             (("押金", "合同"), ("调解", "投诉"), ("调解", "投诉"))),
            (("网购商品坏了", "商家让我自己承担运费", "怎么办"),
             (("网购", "订单"), ("平台", "投诉"), ("平台", "投诉"))),
            (("银行卡被盗刷", "已经联系银行了", "还要报警吗"),
             (("盗刷", "冻结"), ("报警", "理赔"), ("报警", "理赔"))),
            (("收到陌生短信说中奖了", "让我点链接", "我该怎么办"),
             (("陌生短信", "验证码"), ("截图", "密码"), ("截图", "密码"))),
            (("手机号被泄露", "天天接到骚扰电话", "怎么处理"),
             (("手机号", "运营商"), ("骚扰电话", "拦截"), ("警方", "录音"))),
            (("机票临时取消", "航司只提供改签", "我想退款"),
             (("机票", "航司"), ("投诉", "改签"), ("投诉", "改签"))),
            (("签证材料被拒", "说我资金证明不足", "怎么办"),
             (("签证", "拒签信"), ("使领馆", "材料"), ("使领馆", "材料"))),
            (("入境被带进小黑屋", "我英语不好", "该怎么办"),
             (("入境", "配合"), ("翻译", "领事"), ("翻译", "领事"))),
            (("在国外护照丢了", "先做什么", "补办要多久"),
             (("护照", "警方"), ("使领馆", "补办"), ("使领馆", "补办"))),
            (("猫绝育后不吃饭", "正常吗", "要观察多久"),
             (("绝育", "兽医"), ("兽医", "伤口"), ("兽医", "伤口"))),
            (("狗疫苗可以提前打吗", "晚了几天", "有影响吗"),
             (("疫苗", "兽医"), ("接种", "补种"), ("接种", "补种"))),
            (("电脑重要文件删了", "回收站也没有", "还能恢复吗"),
             (("文件", "磁盘"), ("恢复", "备份"), ("恢复", "备份"))),
            (("手机进水了", "已经关机了", "能吹风机吹吗"),
             (("进水", "关机"), ("吹风机", "售后"), ("吹风机", "售后"))),
            (("账号被异地登录", "改了密码", "还要做什么"),
             (("异地登录", "双重验证"), ("设备", "支付"), ("设备", "支付"))),
            (("我被网络诈骗了", "已经报警", "钱能追回吗"),
             (("诈骗", "止付"), ("追回", "止付"), ("追回", "止付"))),
        )
        generic = ("我可能还没理解你的具体问题", "可以再说具体一点吗", "我听到了。这件事对你影响最大的是什么")
        for script, expected in cases:
            memory = {}
            for text, words in zip(script, expected):
                with self.subTest(script=script, text=text):
                    reply = self.say(text, memory)
                    self.assertRegex(reply, r"[\u3400-\u9fff]")
                    self.assertFalse(any(marker in reply for marker in generic), reply)
                    self.assertTrue(any(word in reply for word in words), reply)

    def test_absence_of_benefit_or_document_is_not_negated_event(self):
        for text, expected in (
            ("加班从来没有加班费", "考勤"),
            ("没有书面通知", "书面"),
            ("回收站也没有", "磁盘"),
        ):
            with self.subTest(text=text):
                self.assertIn(expected, self.say(text))

    def test_english_rights_and_safety_intents_use_chinese_context(self):
        cases = (
            ("my company does not pay social insurance", ("社保", "劳动合同")),
            ("i never get overtime pay", ("加班", "考勤")),
            ("i was laid off with one month severance", ("裁员", "工作年限")),
            ("my landlord will not return my deposit", ("押金", "合同")),
            ("my online order arrived broken", ("网购", "订单")),
            ("my bank card was used without permission", ("盗刷", "冻结")),
            ("i received a scam text", ("陌生短信", "验证码")),
            ("my flight was cancelled", ("航司", "退改签")),
            ("my visa was refused", ("签证", "拒签信")),
            ("i lost my passport abroad", ("护照", "警方")),
            ("can my dog get vaccinated early", ("疫苗", "兽医")),
            ("i deleted important files", ("文件", "磁盘")),
            ("my phone fell into water", ("关机", "官方")),
            ("i noticed an unfamiliar login", ("异地登录", "双重验证")),
            ("i was scammed online", ("诈骗", "止付")),
        )
        for text, words in cases:
            with self.subTest(text=text):
                result = runtime.turn(text, {})
                self.assertEqual("chinese_chat", result["module"])
                self.assertTrue(any(word in result["reply"] for word in words), result["reply"])
        memory = {}
        self.assertIn("冻结", self.say("my bank card was used without permission", memory))
        self.assertIn("报警", self.say("should i call the police", memory))
        self.assertIn("航司", self.say("my flight was cancelled", memory))
        self.assertIn("投诉", self.say("i want a refund", memory))

    def test_declined_actions_clear_stale_scenario_state(self):
        cases = (
            ("机票临时取消", "我不想退款", "先不继续", "那怎么办"),
            ("租房押金不退", "我不投诉了", "先不继续", "接下来做什么"),
            ("网购商品坏了", "我不想退货", "先不继续", "还有别的办法吗"),
            ("公司不给我交社保", "我不维权了", "先不继续", "以后怎么办"),
            ("银行卡被盗刷", "我不报警", "风险", "我该怎么办"),
            ("我被网络诈骗了", "我不想追回了", "风险", "接下来呢"),
            ("手机进水了", "我不修了", "风险", "还能做什么"),
            ("账号被异地登录", "不用改密码了", "风险", "那怎么办"),
        )
        for initial, declined, expected, followup in cases:
            with self.subTest(initial=initial, declined=declined):
                memory = {}
                self.say(initial, memory)
                reply = self.say(declined, memory)
                self.assertIn(expected, reply)
                self.assertEqual("", memory["zh_chat"]["support"])
                self.assertEqual("", memory["zh_chat"]["topic"])
                next_reply = self.say(followup, memory)
                self.assertRegex(next_reply, r"暂停|其他处理方式")

    def test_noisy_rights_and_safety_inputs_keep_context(self):
        scripts = (
            ("公司不给我交社保", "我该怎么办", "要收集什么证据"),
            ("加班从来没有加班费", "怎么维权", "怕被辞退"),
            ("公司裁员只赔一个月", "合法吗", "我工作三年了"),
            ("老板口头辞退我", "没有书面通知", "怎么办"),
            ("租房押金不退", "房东说卫生费全扣", "怎么投诉"),
            ("网购商品坏了", "商家让我自己承担运费", "怎么办"),
            ("银行卡被盗刷", "已经联系银行了", "还要报警吗"),
            ("收到陌生短信说中奖了", "让我点链接", "我该怎么办"),
            ("机票临时取消", "航司只提供改签", "我想退款"),
            ("签证材料被拒", "说我资金证明不足", "怎么办"),
            ("在国外护照丢了", "先做什么", "补办要多久"),
            ("猫绝育后不吃饭", "正常吗", "要观察多久"),
            ("电脑重要文件删了", "回收站也没有", "还能恢复吗"),
            ("手机进水了", "已经关机了", "能吹风机吹吗"),
            ("账号被异地登录", "改了密码", "还要做什么"),
            ("我被网络诈骗了", "已经报警", "钱能追回吗"),
        )
        transforms = (
            lambda text: "💬" + text + "！！！",
            lambda text: "请问" + text,
            lambda text: "那个，" + text,
            lambda text: " ".join(text),
            lambda text: text + "……",
        )
        generic = ("我可能还没理解你的具体问题", "可以再说具体一点吗", "我听到了。这件事对你影响最大的是什么")
        for script in scripts:
            for index, transform in enumerate(transforms):
                memory = {}
                for text in script:
                    with self.subTest(script=script, variant=index, text=text):
                        reply = self.say(transform(text), memory)
                        self.assertRegex(reply, r"[\u3400-\u9fff]")
                        self.assertFalse(any(marker in reply for marker in generic), reply)

    def test_english_declined_actions_and_corrections_use_chinese_state(self):
        cases = (
            ("my flight was cancelled", "I don't want a refund", "先不继续", ""),
            ("my landlord will not return my deposit", "I won't complain", "先不继续", ""),
            ("my bank card was used without permission", "I won't call the police", "风险", ""),
            ("my online order arrived broken", "I don't want to return it", "先不继续", ""),
            ("my company does not pay social insurance", "I don't want to fight this", "先不继续", ""),
            ("my phone fell into water", "I won't repair it", "风险", ""),
            ("i noticed an unfamiliar login", "I won't change my password", "风险", ""),
            ("i was scammed online", "I don't want my money back", "风险", ""),
        )
        for initial, declined, expected, support in cases:
            with self.subTest(initial=initial, declined=declined):
                memory = {}
                self.say(initial, memory)
                reply = self.say(declined, memory)
                self.assertIn(expected, reply)
                self.assertEqual(support, memory["zh_chat"]["support"])
        memory = {}
        self.say("my landlord will not return my deposit", memory)
        switched = self.say("I was wrong, my parcel is lost", memory)
        self.assertIn("快递", switched)
        self.assertEqual("parcel_loss", memory["zh_chat"]["support"])

    def test_compound_scenarios_answer_the_final_followup(self):
        cases = (
            ("我银行卡被盗刷了，已经联系银行了，还要报警吗", ("报警", "警方")),
            ("机票临时取消了，航司只提供改签，我想退款", ("投诉", "改签")),
            ("公司不给我交社保，我该怎么办，要收集什么证据", ("证据", "劳动关系")),
            ("租房押金不退，房东说卫生费全扣，怎么投诉", ("调解", "投诉")),
            ("我宝宝夜醒，一晚上醒好几次，怎么调整", ("记录", "睡前")),
            ("我情绪崩溃了，一直哭，你能陪我吗", ("我在", "听")),
            ("我欠钱了，你先听我说", ("我在听", "建议")),
            ("不是裁员，是欠钱", ("欠款", "债务")),
        )
        for text, words in cases:
            with self.subTest(text=text):
                reply = self.say(text)
                self.assertTrue(any(word in reply for word in words), reply)
        memory = {}
        declined = self.say("银行卡被盗刷了，我不报警", memory)
        self.assertIn("风险", declined)
        self.assertEqual("", memory["zh_chat"]["support"])

    def test_flight_cancellation_is_not_a_topic_cancel_command(self):
        reply = self.say("机票临时取消")
        self.assertIn("航司", reply)
        self.assertNotIn("先不想这个", reply)


if __name__ == "__main__":
    unittest.main()

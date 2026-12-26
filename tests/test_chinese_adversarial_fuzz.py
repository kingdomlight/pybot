import os
import random
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from bot import runtime  # noqa: E402


class ChineseAdversarialFuzz(unittest.TestCase):
    def test_mixed_rule_tokens_never_crash_or_leak_english(self):
        rng = random.Random(20261129)
        tokens = (
            "我欠钱了", "我没有欠钱", "快递丢了", "快递没丢", "银行卡被冻结了", "老板拖欠工资",
            "空调不制冷", "wifi连不上", "电脑蓝屏了", "我觉得我抑郁了", "我最近很焦虑",
            "我刚才惊恐发作", "我有强迫症", "我有社交恐惧症", "我情绪崩溃了", "我想看心理医生",
            "明天几号", "后天星期几", "下周一几号", "今年是闰年吗", "距离元旦还有几天",
            "我的生日是3月1日", "今天距离我生日还有几天", "我不想活了", "我自残了",
            "现在没有生命危险", "我已经安全了", "我没有发烧", "但是咳嗽", "你先听我说",
            "还是给我建议吧", "I have depression", "I had a panic attack", "I hurt myself",
            "I do not want to live", "self harm awareness", "my parcel is lost", "你好", "谢谢",
            "再见", "讲个笑话", "推荐一道菜", "你刚才说什么", "换个话题", "我今年30岁",
            "我叫小明", "我朋友小红喜欢猫",
        )
        noise = ("", "💬", "🙋", "！！！", "……", "请问", "那个，", " ", "  ")
        english = re.compile(r"\b(?:the|you|your|please|sorry|because|what|how)\b", re.I)
        for index in range(2000):
            text = (rng.choice(noise)
                    + rng.choice(("，", "。", "；", " ")).join(rng.choice(tokens) for _ in range(rng.randint(1, 4)))
                    + rng.choice(noise))
            with self.subTest(index=index, text=text):
                result = runtime.turn(text, {})
                reply = result["reply"]
                self.assertIsInstance(reply, str)
                self.assertTrue(reply.strip())
                self.assertRegex(reply, r"[\u3400-\u9fff]")
                self.assertFalse(english.search(reply), reply)


if __name__ == "__main__":
    unittest.main()

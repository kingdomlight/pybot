import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from bot import runtime  # noqa: E402


class ChineseSmallTalk(unittest.TestCase):
    def say(self, text, memory=None):
        return runtime.turn(text, {} if memory is None else memory)["reply"]

    def test_common_daily_statements_get_relevant_replies(self):
        cases = (
            ("今天老板夸我了", ("高兴", "开心")),
            ("我最近有点奇怪", ("细节", "在意")),
            ("我也不知道怎么说", ("细节", "在意")),
            ("我遇到一件挺奇怪的事", ("细节", "在意")),
            ("我今天路上看到一只猫", ("细节", "难忘")),
            ("我升职了", ("高兴", "好事")),
            ("我找到新工作了", ("高兴", "开心")),
            ("我搬新家了", ("高兴", "开心")),
            ("我拿到驾照了", ("高兴", "开心")),
            ("我和女朋友复合了", ("高兴", "开心")),
            ("我昨天做了个梦", ("梦", "画面")),
            ("我梦见自己会飞", ("梦", "画面")),
            ("我最近总忘事", ("睡眠", "压力")),
            ("我做事越来越拖延", ("习惯", "目标", "任务")),
            ("我有点选择困难", ("选项", "收益")),
            ("今天天气让我很舒服", ("天气", "舒服")),
            ("我刚跑完步", ("水", "放松")),
            ("我健身房办了卡", ("高兴", "开心")),
            ("我想开始读书", ("目标", "步骤")),
            ("我买了一本书", ("变化", "感觉")),
            ("我们公司来了新同事", ("变化", "感觉")),
            ("我项目终于上线了", ("高兴", "开心")),
            ("我代码写完了", ("高兴", "开心")),
            ("我考试考砸了", ("打击", "难受")),
            ("我面试挂了", ("打击", "难受")),
            ("我爸妈最近关系不太好", ("打击", "担心")),
            ("我姐要结婚了", ("高兴", "好事")),
            ("我朋友生孩子了", ("高兴", "好事")),
            ("我邻居搬走了", ("变化", "感觉")),
            ("我房东来修东西了", ("变化", "感觉")),
        )
        generic = ("我可能还没理解你的具体问题", "可以再说具体一点吗", "我听到了。这件事对你影响最大的是什么")
        for text, words in cases:
            with self.subTest(text=text):
                reply = self.say(text)
                self.assertRegex(reply, r"[\u3400-\u9fff]")
                self.assertFalse(any(marker in reply for marker in generic), reply)
                self.assertTrue(any(word in reply for word in words), reply)

    def test_daily_event_followups_keep_context(self):
        memory = {}
        self.assertIn("高兴", self.say("今天老板夸我了", memory))
        self.assertRegex(self.say("他说我方案做得好", memory), r"工作|任务|优先级")
        memory = {}
        self.assertIn("梦", self.say("我昨天做了个梦", memory))
        self.assertIn("画面", self.say("我梦见自己会飞", memory))
        memory = {}
        self.assertIn("选项", self.say("我有点选择困难", memory))
        self.assertRegex(self.say("两个工作选哪个", memory), r"选项|收入|收益")


if __name__ == "__main__":
    unittest.main()

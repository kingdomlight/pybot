import os
import random
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from bot import runtime  # noqa: E402


class ChineseLifeSupport(unittest.TestCase):
    def setUp(self):
        random.seed(0)

    def say(self, text, memory=None):
        return runtime.turn(text, {} if memory is None else memory)["reply"]

    def test_real_life_conversations_keep_relevant_context(self):
        cases = (
            (("我养的绿萝叶子黄了", "怎么办", "是不是水浇多了"),
             (("绿萝", "盆土"), ("积水", "浇水"), ("浇水", "根"))),
            (("我们公司要裁员", "我有点害怕", "该更新简历吗"),
             (("裁员", "补偿"), ("简历", "岗位"), ("简历", "成果"))),
            (("我不会用洗衣机", "能不能教我", "步骤太多记不住"),
             (("洗衣机", "电源"), ("说明书", "滤网"), ("说明书", "售后"))),
            (("我父母催婚", "我很烦", "他们一直说"),
             (("催婚", "节奏"), ("边界", "关心"), ("节奏", "关心"))),
            (("我忘带钥匙了", "进不去家", "房东在出差"),
             (("钥匙", "开锁"), ("开锁", "物业"), ("房东", "授权"))),
            (("我想学吉他", "怎么开始", "手指疼"),
             (("吉他", "和弦"), ("手指", "放松"), ("手指", "放松"))),
            (("手机电池不耐用了", "要不要换", "能用一天"),
             (("电池", "健康度"), ("售后", "续航"), ("售后", "耗电"))),
            (("我们装修房子", "预算超了", "怎么省钱"),
             (("装修", "报价"), ("水电", "软装"), ("水电", "装饰"))),
            (("我拿到驾照了", "但是不敢开车", "上路紧张"),
             (("驾照", "教练"), ("新手", "停车"), ("紧张", "停车"))),
            (("我想养猫", "有什么建议", "白天上班"),
             (("养猫", "猫砂"), ("喂食", "陪伴"), ("上班", "喂食"))),
            (("领导批评我了", "有点难受", "是不是针对我"),
             (("批评", "期望"), ("改进", "反馈"), ("改进", "反馈"))),
            (("我欠钱了", "信用卡还不上了", "不敢告诉家人"),
             (("欠款", "到期日"), ("银行", "分期"), ("银行", "分期"))),
            (("考研还是工作", "我拿不定主意", "两个都有顾虑"),
             (("考研", "职业目标"), ("考研", "招聘"), ("成本", "收益"))),
            (("我明天搬家", "东西太多", "怎么收拾"),
             (("搬家", "证件"), ("打包", "房间"), ("打包", "房间"))),
            (("我家狗生病了", "不吃东西", "精神也不好"),
             (("狗", "食欲"), ("兽医", "呕吐"), ("兽医", "精神"))),
            (("电脑蓝屏了", "怎么修", "重启也没用"),
             (("蓝屏", "代码"), ("蓝屏", "售后"), ("蓝屏", "售后"))),
            (("我想学做饭", "从哪开始", "总是做糊"),
             (("做饭", "简单"), ("做糊", "火"), ("做糊", "火"))),
            (("我孩子厌学", "不愿写作业", "说上学没意思"),
             (("厌学", "老师"), ("厌学", "老师"), ("厌学", "老师"))),
            (("我和伴侣吵架了", "谁也不想理谁", "怎么和好"),
             (("吵架", "感受"), ("冷静", "感受"), ("消息", "谈"))),
            (("朋友借钱", "我不好意思拒绝", "怕伤感情"),
             (("借钱", "边界"), ("拒绝", "能力"), ("拒绝", "借"))),
        )
        generic = (
            "我可能还没理解你的具体问题", "可以再说具体一点吗",
            "我听到了。这件事对你影响最大的是什么", "我听到了。这件事里最让你在意的部分是什么",
        )
        for script, expected in cases:
            memory = {}
            for text, words in zip(script, expected):
                with self.subTest(script=script, text=text):
                    reply = self.say(text, memory)
                    self.assertRegex(reply, r"[\u3400-\u9fff]")
                    self.assertFalse(any(marker in reply for marker in generic), reply)
                    self.assertTrue(any(word in reply for word in words), reply)

    def test_additional_everyday_conversations_keep_relevant_context(self):
        cases = (
            (("银行卡被冻结了", "怎么解冻", "银行要我说明"),
             (("银行卡", "银行"), ("身份证", "司法"), ("身份证", "说明"))),
            (("快递丢了", "找谁赔", "只有单号"),
             (("快递", "运单号"), ("理赔", "签收"), ("理赔", "退款"))),
            (("WiFi连不上", "手机也连不上", "路由器灯正常"),
             (("光猫", "路由器"), ("宽带", "运营商"), ("光猫", "指示灯"))),
            (("电脑很卡", "打开软件都慢", "怎么清理"),
             (("内存", "磁盘"), ("磁盘", "启动项"), ("启动项", "临时文件"))),
            (("空调不制冷", "外机在转", "怎么办"),
             (("滤网", "室外机"), ("制冷剂", "售后"), ("制冷剂", "售后"))),
            (("热水器不热", "冷水是热的", "怎么修"),
             (("热水器", "燃气"), ("售后", "型号"), ("售后", "燃气"))),
            (("马桶堵了", "家里没有皮搋子", "怎么办"),
             (("马桶", "冲水"), ("疏通", "腐蚀"), ("疏通", "物业"))),
            (("楼上漏水", "找物业还是邻居", "泡坏衣柜了"),
             (("漏水", "物业"), ("赔偿", "损失"), ("赔偿", "损失"))),
            (("邻居太吵", "半夜还在装修", "怎么沟通"),
             (("噪音", "物业"), ("噪音", "装修"), ("音量", "物业"))),
            (("老板拖欠工资", "两个月了", "怎么要回来"),
             (("工资", "证据"), ("劳动监察", "仲裁"), ("劳动监察", "仲裁"))),
            (("同事抢功", "领导以为是他做的", "怎么办"),
             (("贡献", "记录"), ("领导", "文档"), ("领导", "项目文档"))),
            (("我不想上班", "每天都很累", "但又不敢辞职"),
             (("上班", "疲劳"), ("睡眠", "简历"), ("睡眠", "简历"))),
            (("论文不会写", "开题通过了", "怎么开始"),
             (("论文", "研究问题"), ("提纲", "初稿"), ("提纲", "初稿"))),
            (("我四级没过", "下次什么时候考", "怎么复习"),
             (("四级", "听力"), ("官方", "听力"), ("真题", "阅读"))),
            (("我想留学申请", "需要准备什么", "还没考雅思"),
             (("留学", "预算"), ("语言考试", "网申"), ("语言考试", "雅思"))),
            (("我宝宝夜醒", "一晚上醒好几次", "怎么调整"),
             (("宝宝", "作息"), ("儿科", "喂养"), ("儿科", "喂养"))),
            (("我父母住院了", "我需要陪护", "工作也忙"),
             (("住院", "医生"), ("轮班表", "陪护"), ("轮班表", "陪护"))),
            (("朋友生日送什么", "预算两百", "她喜欢读书"),
             (("生日", "预算"), ("书签", "卡片"), ("书签", "卡片"))),
            (("随礼多少合适", "同事结婚", "不太熟"),
             (("随礼", "习俗"), ("同事", "礼金"), ("同事", "祝福"))),
            (("表白被拒绝了", "还能做朋友吗", "每天都能见到"),
             (("拒绝", "空间"), ("朋友", "礼貌"), ("朋友", "礼貌"))),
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

    def test_negated_events_do_not_trigger_affirmative_advice(self):
        cases = (
            "我没有欠钱", "我没丢快递", "快递没丢", "我们公司没有裁员", "我没有被裁员",
            "我父母不住院", "我没有装修", "我不想随礼", "我不是不想上班", "我没有银行卡冻结",
        )
        for text in cases:
            with self.subTest(text=text):
                reply = self.say(text)
                self.assertIn("没有发生", reply)
                self.assertNotIn("先把每笔欠款", reply)
                self.assertNotIn("更新简历", reply)
        for text in ("我没发烧", "我没怀孕", "我没有感冒"):
            with self.subTest(text=text):
                self.assertIn("没有这些症状", self.say(text))
        mixed = self.say("我没有发烧，但是咳嗽")
        self.assertIn("咳嗽", mixed)
        self.assertNotIn("你提到发烧", mixed)

    def test_noisy_life_support_inputs_keep_context(self):
        scripts = (
            ("银行卡被冻结了", "怎么解冻", "银行要我说明"),
            ("快递丢了", "找谁赔", "只有单号"),
            ("空调不制冷", "外机在转", "怎么办"),
            ("老板拖欠工资", "两个月了", "怎么要回来"),
            ("论文不会写", "开题通过了", "怎么开始"),
            ("我宝宝夜醒", "一晚上醒好几次", "怎么调整"),
            ("朋友生日送什么", "预算两百", "她喜欢读书"),
            ("表白被拒绝了", "还能做朋友吗", "每天都能见到"),
            ("我欠钱了", "信用卡还不上了", "不敢告诉家人"),
            ("我养的绿萝叶子黄了", "怎么办", "是不是水浇多了"),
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

    def test_corrections_retract_or_switch_life_support(self):
        cases = (
            (("我欠钱了", "其实我没有欠钱"), "没有发生", ""),
            (("快递丢了", "我搞错了，快递没丢"), "没有发生", ""),
            (("我们公司要裁员", "不是裁员，是欠钱"), "欠款", "debt"),
            (("我宝宝夜醒", "我说错了，宝宝没有夜醒"), "没有发生", ""),
            (("领导批评我了", "你理解错了，是同事抢功"), "同事", "credit_claim"),
            (("银行卡被冻结了", "我搞错了，是快递丢了"), "快递", "parcel_loss"),
        )
        for script, expected, support in cases:
            with self.subTest(script=script):
                memory = {}
                self.say(script[0], memory)
                reply = self.say(script[1], memory)
                self.assertIn(expected, reply)
                self.assertEqual(support, memory["zh_chat"]["support"])

    def test_listening_requests_are_respected_until_advice_is_requested(self):
        cases = (
            (("我欠钱了，你先听我说", "我每天晚上都睡不着", "还是给我建议吧"), ("银行", "分期")),
            (("我孩子厌学，我不想听建议", "他在学校被同学笑", "你给点建议吧"), ("孩子", "纪律")),
            (("朋友借钱，我只想静静", "我不知道怎么拒绝", "还是告诉我怎么说"), ("拒绝", "借你")),
            (("我最近很焦虑，先别给建议", "工作堆太多了", "我想听建议"), ("工作", "优先级")),
        )
        for script, advice_words in cases:
            with self.subTest(script=script):
                memory = {}
                first = self.say(script[0], memory)
                self.assertIn("我在听", first)
                self.assertEqual("listen", memory["zh_chat"]["awaiting"])
                second = self.say(script[1], memory)
                self.assertIn("我在听", second)
                self.assertEqual("listen", memory["zh_chat"]["awaiting"])
                advice = self.say(script[2], memory)
                self.assertNotEqual("listen", memory["zh_chat"]["awaiting"])
                self.assertTrue(any(word in advice for word in advice_words), advice)
        memory = {}
        self.say("我欠钱了，先听我说", memory)
        self.assertIn("离开刚才的话题", self.say("换个话题", memory))
        self.assertIn("Oct", self.say("讲个笑话", memory))

    def test_english_life_intents_use_chinese_context(self):
        cases = (
            ("my bank card is frozen", ("银行卡", "银行")),
            ("my parcel is lost", ("快递", "运单号")),
            ("my boss has not paid me", ("工资", "证据")),
            ("my baby wakes up at night", ("宝宝", "作息")),
            ("I want to study abroad", ("留学", "预算")),
            ("I was rejected when I confessed", ("拒绝", "空间")),
            ("my air conditioner is not cooling", ("空调", "滤网")),
        )
        for text, words in cases:
            with self.subTest(text=text):
                result = runtime.turn(text, {})
                self.assertEqual("chinese_chat", result["module"])
                self.assertTrue(any(word in result["reply"] for word in words), result["reply"])
        memory = {}
        reply = self.say("I owe money and I do not want advice", memory)
        self.assertIn("我在听", reply)
        self.assertEqual("listen", memory["zh_chat"]["awaiting"])

    def test_greeting_and_goodbye_clear_stale_support(self):
        for boundary in ("你好", "再见"):
            with self.subTest(boundary=boundary):
                memory = {}
                self.assertIn("欠款", self.say("我欠钱了", memory))
                self.say(boundary, memory)
                self.assertNotIn("银行", self.say("怎么办", memory))
                self.assertEqual("", memory["zh_chat"]["support"])

    def test_topic_switch_and_meta_command_clear_life_support(self):
        memory = {}
        self.assertIn("绿萝", self.say("我养的绿萝叶子黄了", memory))
        self.assertIn("Oct", self.say("讲个笑话", memory))
        self.assertRegex(self.say("我家猫咪不吃饭", memory), r"兽医|食欲")


if __name__ == "__main__":
    unittest.main()

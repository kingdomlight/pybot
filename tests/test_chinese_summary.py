import random
import re
import unittest

from bot import runtime

NAMES = ("小明", "小红", "阿强", "小丽", "老王", "小华", "阿杰", "小芳", "大伟", "美玲")
CITIES = ("北京", "上海", "广州", "深圳", "成都", "杭州", "南京", "武汉", "西安", "重庆")
JOBS = ("老师", "医生", "护士", "程序员", "工程师", "律师", "设计师", "产品经理", "运营", "销售")
BRANDS = ("苹果", "华为", "小米", "三星", "联想", "戴尔", "惠普", "华硕")
PROJECTS = ("网站", "App", "小程序", "数据平台", "营销页面", "管理系统")
GENERIC = (
    "我可能还没理解你的具体问题",
    "可以再说具体一点吗",
    "我听到了。这件事里最让你在意的部分是什么",
    "我听到了。这件事对你影响最大的是什么",
    "听起来这件事对你影响不小",
    "我暂时无法完整翻译这条回复",
)


class ChinesePersonalSummary(unittest.TestCase):
    def test_summary_contains_all_memory_categories(self):
        rng = random.Random(20261202)
        failures = []
        generic_count = 0
        english_count = 0
        signatures = set()

        for index in range(500):
            name = rng.choice(NAMES)
            city = rng.choice(CITIES)
            job = rng.choice(JOBS)
            age = rng.randrange(18, 66)
            son_age, daughter_age = rng.sample(range(3, 18), 2)
            friend = rng.choice([item for item in NAMES if item != name])
            phone, computer = rng.sample(BRANDS, 2)
            first, second = rng.sample(PROJECTS, 2)
            setup = (
                "我叫%s" % name, "我住在%s" % city, "我是%s" % job, "我今年%d岁" % age,
                "我是素食者", "我儿子%d岁" % son_age, "我女儿%d岁" % daughter_age,
                "我朋友%s喜欢猫" % friend, "我的手机是%s" % phone, "我的电脑是%s" % computer,
                "第一个项目是%s" % first, "第二个项目是%s" % second, "我的目标是学会英语",
            )
            question = rng.choice(("你记得我什么", "我之前告诉你什么", "你还记得我吗", "总结一下我的信息"))
            signatures.add(setup + (question,))
            memory = {}
            for text in setup:
                runtime.turn(text, memory)
            result = runtime.turn(question, memory)
            reply = result["reply"]
            expected = (name, city, job, str(age), "素食", str(son_age), str(daughter_age),
                        friend, "猫", phone, computer, first, second, "英语")
            missing = [item for item in expected if item not in reply]
            if missing:
                failures.append((index, question, reply, missing))
            if any(marker in reply for marker in GENERIC):
                generic_count += 1
                failures.append((index, question, reply, "generic"))
            if not re.search(r"[\u3400-\u9fff]", reply):
                english_count += 1
                failures.append((index, question, reply, "no-chinese"))
            if len(reply) > 1200:
                failures.append((index, question, reply, "too-long"))
            if len(failures) >= 30:
                break

        print("summary audit: dialogues=%d unique=%d generic=%d english=%d failures=%d" % (
            index + 1, len(signatures), generic_count, english_count, len(failures)))
        self.assertFalse(failures, "\n".join(str(failure) for failure in failures[:30]))
        self.assertGreaterEqual(index + 1, 500)
        self.assertGreaterEqual(len(signatures), 300)
        self.assertEqual(generic_count, 0)
        self.assertEqual(english_count, 0)


if __name__ == "__main__":
    unittest.main()

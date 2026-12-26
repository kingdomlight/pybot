import random
import re
import unittest

from bot import runtime

NAMES = ("小明", "小红", "阿强", "小丽", "老王", "小华", "阿杰", "小芳", "大伟", "美玲")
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


def _children(rng):
    son_age, daughter_age = rng.sample(range(3, 18), 2)
    new_son_age = rng.randrange(3, 18)
    return (
        ("我儿子%d岁" % son_age, "我女儿%d岁" % daughter_age, "我儿子%d岁" % new_son_age,
         "我儿子多大", "我女儿多大"),
        ((str(son_age),), (str(daughter_age),), (str(new_son_age),),
         (str(new_son_age),), (str(daughter_age),)),
    )


def _friends(rng):
    first, second = rng.sample(NAMES, 2)
    return (
        ("我朋友%s喜欢猫" % first, "我朋友%s喜欢狗" % second,
         "%s喜欢什么" % first, "%s喜欢什么" % second,
         "%s不喜欢猫了，喜欢鱼" % first, "%s喜欢什么" % first),
        ((first, "猫"), (second, "狗"), (first, "猫"), (second, "狗"),
         (first, "鱼"), (first, "鱼")),
    )


def _devices(rng):
    phone, computer = rng.sample(BRANDS, 2)
    return (
        ("我的手机是%s" % phone, "我的电脑是%s" % computer,
         "手机是什么牌子", "电脑是什么牌子", "我的手机坏了", "我的电脑没坏"),
        ((phone,), (computer,), (phone,), (computer,), ("手机", "维修", "售后"), ("电脑", "没坏", "正常")),
    )


def _projects(rng):
    first, second = rng.sample(PROJECTS, 2)
    new_second = rng.choice([item for item in PROJECTS if item != second])
    return (
        ("第一个项目是%s" % first, "第二个项目是%s" % second,
         "第一个项目是什么", "第二个项目是什么", "第二个项目改成%s" % new_second,
         "第二个项目是什么", "第一个项目是什么"),
        ((first,), (second,), (first,), (second,), (new_second,), (new_second,), (first,)),
    )


BUILDERS = (_children, _friends, _devices, _projects)


class ChineseEntityMemory(unittest.TestCase):
    def test_friend_pronoun_and_colleague_preferences(self):
        memory = {}
        runtime.turn("我朋友小王喜欢猫", memory)
        runtime.turn("小王不喜欢猫了，喜欢鱼", memory)
        self.assertIn("鱼", runtime.turn("他喜欢什么", memory)["reply"])
        runtime.turn("我同事小李喜欢狗", memory)
        self.assertIn("狗", runtime.turn("小李喜欢什么", memory)["reply"])

    def test_device_brand_correction_and_pronoun(self):
        memory = {}
        runtime.turn("我的手机是苹果", memory)
        reply = runtime.turn("手机不是苹果，是华为", memory)["reply"]
        self.assertIn("华为", reply)
        self.assertIn("华为", runtime.turn("手机是什么牌子", memory)["reply"])
        self.assertIn("华为", runtime.turn("它是什么牌子", memory)["reply"])

    def test_named_children_keep_name_and_age(self):
        memory = {}
        runtime.turn("我儿子叫豆豆，今年8岁", memory)
        runtime.turn("我女儿叫朵朵，今年5岁", memory)
        self.assertIn("8", runtime.turn("豆豆多大", memory)["reply"])
        self.assertIn("5", runtime.turn("朵朵多大", memory)["reply"])
        runtime.turn("豆豆9岁了", memory)
        self.assertIn("9", runtime.turn("豆豆多大", memory)["reply"])
        summary = runtime.turn("你记得我什么", memory)["reply"]
        self.assertIn("豆豆", summary)
        self.assertIn("朵朵", summary)

    def test_compound_named_child_fact_can_be_retracted(self):
        memory = {}
        runtime.turn("我儿子叫豆豆，今年8岁", memory)
        runtime.turn("当我没说", memory)
        self.assertEqual([], memory["zh_others"])
        self.assertEqual([], memory["others"])

    def test_multi_entity_memory_isolation(self):
        rng = random.Random(20261129)
        failures = []
        generic_count = 0
        english_count = 0
        total_turns = 0
        signatures = set()

        for index in range(500):
            builder = BUILDERS[index % len(BUILDERS)]
            turns, expected = builder(rng)
            signatures.add(tuple(turns))
            memory = {}
            for turn_index, text in enumerate(turns):
                total_turns += 1
                result = runtime.turn(text, memory)
                reply = result["reply"]
                if not any(word in reply for word in expected[turn_index]):
                    failures.append((index, builder.__name__, text, reply, expected[turn_index]))
                if any(marker in reply for marker in GENERIC):
                    generic_count += 1
                    failures.append((index, builder.__name__, text, reply, "generic"))
                if not re.search(r"[\u3400-\u9fff]", reply):
                    english_count += 1
                    failures.append((index, builder.__name__, text, reply, "no-chinese"))
                if len(failures) >= 50:
                    break
            if len(failures) >= 50:
                break

        print("entity audit: dialogues=%d turns=%d unique=%d generic=%d english=%d failures=%d" % (
            index + 1, total_turns, len(signatures), generic_count, english_count, len(failures)))
        self.assertFalse(failures, "\n".join(str(failure) for failure in failures[:50]))
        self.assertGreaterEqual(index + 1, 500)
        self.assertGreaterEqual(len(signatures), 300)
        self.assertEqual(generic_count, 0)
        self.assertEqual(english_count, 0)


if __name__ == "__main__":
    unittest.main()

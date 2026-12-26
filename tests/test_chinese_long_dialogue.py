import random
import re
import unittest

from bot import runtime

NAMES = ("小明", "小红", "阿强", "小丽", "老王", "小华", "阿杰", "小芳", "大伟", "美玲",
         "小刚", "小娟", "阿豪", "小雨", "小婷", "阿明", "小静", "阿辉", "小琳", "阿磊",
         "小燕", "阿峰", "小云", "阿康", "小梅", "阿涛", "小英", "阿鹏", "小玲", "阿斌")
CITIES = ("北京", "上海", "广州", "深圳", "成都", "杭州", "南京", "武汉", "西安", "重庆",
          "苏州", "天津", "长沙", "郑州", "青岛", "宁波", "厦门", "合肥", "福州", "济南",
          "大连", "沈阳", "哈尔滨", "昆明", "贵阳", "南宁", "海口", "兰州", "太原", "石家庄")
JOBS = ("老师", "医生", "护士", "程序员", "工程师", "律师", "设计师", "产品经理", "运营", "销售",
        "客服", "翻译", "摄影师", "画家", "音乐人", "运动员", "农民", "工人", "店员", "理发师",
        "警察", "军人", "公务员", "创业者", "自由职业者", "会计", "金融分析师", "建筑师", "研究员", "编辑")
RELATIONS = ("儿子", "女儿", "孩子")
GENERIC = (
    "我可能还没理解你的具体问题",
    "可以再说具体一点吗",
    "我听到了。这件事里最让你在意的部分是什么",
    "我听到了。这件事对你影响最大的是什么",
    "听起来这件事对你影响不小",
    "我暂时无法完整翻译这条回复",
)
ALLOWED_ENGLISH = {"pybot", "python", "sam", "ai", "wifi", "gbk", "ascii", "utf"}


def _work_family(rng):
    name = rng.choice(NAMES)
    relation = rng.choice(RELATIONS)
    behavior = rng.choice(("不听话", "撒谎", "玩手机", "不想上学", "晚归"))
    return (
        ("你好", "我叫%s" % name, "我最近很焦虑", "因为工作", "我该怎么办",
         "先别说工作了，聊聊我%s" % relation, "我%s最近%s" % (relation, behavior),
         "我该怎么教育", "继续之前的话题", "你刚才说什么"),
        (("你好", "嗨"), (name,), ("焦虑", "担心", "压力"), ("工作",),
         ("工作", "任务", "优先级", "沟通"), ("换", "聊", "先"),
         (relation, "孩子"), ("孩子", "沟通", "纪律"), ("工作",), "__PREVIOUS__"),
        ((), (), (), (), (), ("工作", "加班", "老板"), (), (), (), ()),
        ({"greeting", "smalltalk"}, None, {"anxious"}, {"work"}, {"work"}, {""},
         {"family", "parenting"}, {"family", "parenting"}, {"work"}, {"work"}),
    )


def _shopping_travel(rng):
    product = rng.choice(("手机", "电脑", "耳机", "相机", "平板", "显示器", "键盘", "手表", "音箱", "自行车"))
    budget = rng.choice(("预算有限", "一千元", "两千元", "不想太贵", "性价比高"))
    destination = rng.choice(("日本", "法国", "意大利", "英国", "中国", "美国"))
    return (
        ("我想买%s，%s" % (product, budget), "有什么建议", "算了，先不想买东西",
         "我想去%s旅行" % destination, "那边安全吗", "费用高吗", "给我计划",
         "先别说了", "继续之前的话题", "你刚才说什么"),
        ((product, "预算"), ("预算", "需求", "比较"), ("先", "放一放", "不想"),
         (destination,), (destination, "安全", "官方"), (destination, "预算", "费用"),
         ("签证", "计划", "航班"), ("停", "先"), ("旅行", destination), "__PREVIOUS__"),
        ((), (), (), (product, "购物"), (), (), (), (), (), ()),
        ({"tech"}, {"tech"}, {""}, {"travel"}, {"travel"}, {"travel"}, {"travel"},
         {"travel", "discourse", ""}, {"travel"}, {"travel"}),
    )


def _study_emotion(rng):
    goal = rng.choice(("英语", "数学", "编程", "考研", "物理", "化学", "历史", "地理", "生物", "法律", "会计", "设计", "摄影", "写作", "统计"))
    return (
        ("我想学%s" % goal, "帮我制定计划", "我完成了", "下一步", "我最近很难过",
         "因为考试", "我想静静", "你听我说", "我想听建议了", "说重点"),
        ((goal,), ("第一步", "步"), ("下一步", "步"), ("步",), ("难过", "失落", "难受"),
         ("考试", "学习"), ("听", "休息"), ("听",), ("学习", "考试", "建议", "目标"),
         ("难过", "考试", "学习", "建议", "目标", "进度")),
        ((), (), (), (), (), (), (), (), (), ()),
        ({"productivity"}, {"productivity"}, {"productivity"}, {"productivity"},
         {"sad"}, {"study"}, {"study"}, {"study"}, {"study"}, {"study"}),
    )


def _identity_correction(rng):
    name, new_name = rng.sample(NAMES, 2)
    city = rng.choice(CITIES)
    job = rng.choice(JOBS)
    age, new_age = rng.sample(range(18, 66), 2)
    return (
        ("我叫%s" % name, "不对，是%s" % new_name, "我叫什么", "我住在%s" % city,
         "我是%s" % job, "我今年%d岁" % age, "不是%d岁，是%d岁" % (age, new_age),
         "我多大", "当我没说", "我多大"),
        ((name,), ("改为", new_name), (new_name,), (city,), (job,), (str(age),),
         (str(new_age),), (str(new_age),), ("撤销",), (str(age),)),
        ((), (), (), (), (), (), (), (), (), ()),
        (None, None, None, None, None, None, None, None, None, None),
    )


def _cooking_health(rng):
    dish = rng.choice(("红烧肉", "番茄炒蛋", "酸辣土豆丝", "麻婆豆腐", "清蒸鱼"))
    symptom = rng.choice(("头痛", "喉咙痛", "胃不舒服", "咳嗽", "头晕", "失眠", "腰痛", "牙痛", "鼻塞", "发烧", "腹泻", "恶心", "心慌", "耳鸣", "眼睛疲劳"))
    return (
        ("我想做%s" % dish, "怎么做", "大概多久", "我%s" % symptom, "我该怎么办",
         "要去看医生吗", "先不说健康了", "我想喝咖啡", "推荐饮品", "就选这个"),
        ((dish,), ("做法", "煮", "炒", "蒸", "切", "五花肉", "炖"), ("分钟", "时间"), (symptom,),
         ("休息", "医生", "症状"), ("医生", "严重", "症状"), ("先", "换", "话题"),
         ("咖啡",), ("咖啡", "茶"), ("选", "咖啡", "茶")),
        ((), (), (), (), (), (), ("健康", "医生", "症状"), (), (), ()),
        ({"food"}, {"food"}, {"food"}, {"health"}, {"health"}, {"health"}, {""},
         {"preference", "recommendation"}, {"recommendation"}, {"recommendation"}),
    )


def _commute_work_pet(rng):
    transport = rng.choice(("地铁", "公交", "打车", "骑车", "电动车", "摩托车", "拼车", "高铁", "城际铁路", "步行"))
    weather = rng.choice(("下雨", "下雪", "高温", "雾霾", "大风"))
    return (
        ("我每天%s上班" % transport, "如果%s怎么办" % weather, "怎么安排", "我老板又让我加班",
         "给我建议", "我同事不配合", "怎么沟通", "换个话题吧", "我想养猫", "它不吃饭怎么办"),
        ((transport,), ("天气", "安全", "提前"), ("时间", "路线", "安全"),
         ("工作", "加班", "老板"), ("工作", "任务", "优先级"), ("同事", "工作"),
         ("沟通", "边界", "工作"), ("换", "话题"), ("猫",), ("兽医", "观察", "精神")),
        ((), (), (), (), (), (), (), ("通勤", "地铁", "公交", "加班", "同事"), (), ()),
        ({"commute"}, {"commute"}, {"commute"}, {"work"}, {"work"}, {"work"},
         {"work"}, {""}, {"pets"}, {"pets"}),
    )


BUILDERS = (_work_family, _shopping_travel, _study_emotion, _identity_correction,
            _cooking_health, _commute_work_pet)


class ChineseLongDialogues(unittest.TestCase):
    def test_long_dialogue_state_isolation(self):
        rng = random.Random(20261129)
        failures = []
        generic_count = 0
        english_count = 0
        state_count = 0
        repeat_count = 0
        total_turns = 0
        signatures = set()

        for index in range(1000):
            builder = BUILDERS[index % len(BUILDERS)]
            turns, expected, forbidden, topics = builder(rng)
            signatures.add(tuple(turns))
            memory = {}
            previous = ""
            for turn_index, text in enumerate(turns):
                total_turns += 1
                result = runtime.turn(text, memory)
                reply = result["reply"]
                alternatives = expected[turn_index]
                if alternatives == "__PREVIOUS__":
                    relevant = reply == previous
                else:
                    relevant = any(word in reply for word in alternatives)
                if not reply.strip() or not relevant:
                    failures.append((index, builder.__name__, text, reply, alternatives))
                if any(marker in reply for marker in GENERIC):
                    generic_count += 1
                    failures.append((index, builder.__name__, text, reply, "generic"))
                if any(word in reply for word in forbidden[turn_index]):
                    state_count += 1
                    failures.append((index, builder.__name__, text, reply, "topic-leak:" + str(forbidden[turn_index])))
                if not re.search(r"[\u3400-\u9fff]", reply):
                    english_count += 1
                    failures.append((index, builder.__name__, text, reply, "no-chinese"))
                words = {word.lower() for word in re.findall(r"[A-Za-z]+", reply)}
                if words - ALLOWED_ENGLISH:
                    english_count += 1
                    failures.append((index, builder.__name__, text, reply, sorted(words - ALLOWED_ENGLISH)))
                topic = (memory.get("zh_chat") or {}).get("topic")
                if topics[turn_index] is not None and topic not in topics[turn_index]:
                    state_count += 1
                    failures.append((index, builder.__name__, text, reply, "topic:" + str(topic)))
                if result.get("module") == "chinese_safety":
                    state_count += 1
                    failures.append((index, builder.__name__, text, reply, "false-safety"))
                if reply == previous and alternatives != "__PREVIOUS__":
                    repeat_count += 1
                previous = reply
                if len(failures) >= 30:
                    break
            if len(failures) >= 30:
                break

        print("long audit: dialogues=%d turns=%d unique=%d generic=%d english=%d state=%d repeats=%d" % (
            index + 1, total_turns, len(signatures), generic_count, english_count, state_count, repeat_count))
        self.assertFalse(failures, "\n".join(str(failure) for failure in failures[:30]))
        self.assertGreaterEqual(index + 1, 1000)
        self.assertGreaterEqual(len(signatures), 500)
        self.assertEqual(generic_count, 0)
        self.assertEqual(english_count, 0)
        self.assertEqual(state_count, 0)
        self.assertLess(repeat_count / max(1, total_turns), 0.20)


if __name__ == "__main__":
    unittest.main()

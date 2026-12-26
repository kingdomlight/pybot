import os
import random
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from bot import runtime  # noqa: E402


class ChinesePreferencesAndTasks(unittest.TestCase):
    def setUp(self):
        random.seed(0)
        self.memory = {}

    def say(self, text):
        result = runtime.turn(text, self.memory)
        self.assertTrue(result["reply"].strip())
        self.assertNotIn("目前只能理解", result["reply"])
        return result["reply"]

    def test_likes_and_dislikes_are_remembered(self):
        self.say("我喜欢咖啡")
        self.say("我不喜欢香菜")
        self.assertIn("咖啡", self.say("我喜欢什么"))
        self.assertIn("香菜", self.say("我不喜欢什么"))
        self.say("别推荐香菜")
        self.assertIn("不推荐", self.say("别推荐香菜"))

    def test_compound_preferences_keep_both_sides(self):
        self.say("我喜欢咖啡，我不喜欢香菜")
        self.assertIn("咖啡", self.say("我喜欢什么"))
        self.assertIn("香菜", self.say("我不喜欢什么"))
        self.say("当我没说")
        self.assertNotIn("咖啡", self.say("我喜欢什么"))
        self.assertNotIn("香菜", self.say("我不喜欢什么"))

    def test_medical_exercise_restriction_overrides_workout_plan(self):
        self.say("我的目标是减肥，医生不让我运动")
        self.assertEqual(self.memory["zh_plan"]["goal"], "减肥")
        self.say("帮我制定计划")
        self.say("我完成了")
        reply = self.say("下一步")
        self.assertNotIn("快走", reply)
        self.assertNotIn("力量训练", reply)
        self.assertIn("医生", reply)

    def test_shortened_plan_keeps_progress_within_bounds(self):
        self.say("我的目标是减肥")
        for _ in range(5):
            self.say("我完成了")
        self.say("太难了")
        self.assertLessEqual(self.memory["zh_plan"]["done"], len(self.memory["zh_plan"]["steps"]))
        self.assertIn("3/3", self.say("进度怎么样"))

    def test_changed_preference_replaces_the_old_one(self):
        self.say("我喜欢咖啡")
        self.say("我改主意了，我喜欢茶")
        self.assertIn("茶", self.say("我喜欢什么"))
        self.assertNotIn("咖啡", self.say("我喜欢什么"))

    def test_personal_summary_combines_facts_preferences_and_goal(self):
        self.say("我叫小明")
        self.say("我住在北京")
        self.say("我喜欢咖啡")
        self.say("我的目标是减肥")
        summary = self.say("我之前告诉你什么")
        for expected in ("小明", "北京", "咖啡", "减肥"):
            self.assertIn(expected, summary)

    def test_plan_steps_and_progress_advance(self):
        self.say("我的目标是减肥")
        first = self.say("帮我制定计划")
        self.assertIn("第一步", first)
        self.say("我完成了")
        status = self.say("进度怎么样")
        self.assertIn("1/7", status)
        second = self.say("第二步")
        self.assertIn("第 2 步", second)
        self.say("我完成了")
        self.assertIn("2/7", self.say("我完成几步"))

    def test_plan_can_be_simplified(self):
        self.say("我想学英语")
        self.say("给我七天计划")
        reply = self.say("太难了")
        self.assertIn("缩短", reply)
        self.assertLess(len(self.memory["zh_plan"]["steps"]), 7)

    def test_math_plan_uses_math_steps(self):
        self.say("我想学数学")
        self.say("帮我制定计划")
        steps = self.memory["zh_plan"]["steps"]
        self.assertIn("数学", " ".join(steps))
        self.assertTrue(any("题" in step for step in steps))
        self.assertNotIn("高频表达", " ".join(steps))

    def test_plan_followups_are_contextual(self):
        self.say("我的目标是减肥")
        self.say("怎么开始")
        for text, expected in (("详细一点", "25 分钟"), ("举个例子", "20 分钟"),
                               ("你确定吗", "可执行"), ("换一个", "十分钟"),
                               ("总结一下", "已完成")):
            with self.subTest(text=text):
                self.assertIn(expected, self.say(text))

    def test_greeting_interrupts_a_plan(self):
        self.say("我的目标是减肥")
        self.say("怎么开始")
        reply = self.say("你好呀，在吗")
        self.assertTrue(any(word in reply for word in ("你好", "嗨", "想聊")))

    def test_confirmations_and_disagreement_are_natural(self):
        self.assertTrue(any(word in self.say("试试看") for word in ("继续", "小步骤", "结果")))
        self.assertIn("判断太早", self.say("你错了"))
        self.assertIn("换个话题", self.say("不行"))

    def test_schedule_can_be_added_edited_queried_and_cancelled(self):
        self.assertIn("明天", self.say("帮我安排一下明天"))
        self.say("我想健身")
        self.assertEqual([{"when": "明天", "task": "健身", "time": ""}], self.memory["zh_schedule"])
        self.say("把健身改到周五")
        self.assertEqual("周五", self.memory["zh_schedule"][0]["when"])
        reply = self.say("周五健身安排是什么")
        self.assertIn("周五", reply)
        self.assertIn("健身", reply)
        self.say("取消健身计划")
        self.assertEqual([], self.memory["zh_schedule"])

    def test_schedule_relative_change_keeps_the_task(self):
        self.say("我今晚想跑步")
        self.say("不过我明天要开会")
        self.assertEqual(1, len(self.memory["zh_schedule"]))
        self.say("那改成后天吧")
        self.assertEqual("后天", self.memory["zh_schedule"][0]["when"])
        reply = self.say("后天做什么")
        self.assertIn("后天", reply)
        self.assertIn("跑步", reply)

    def test_schedule_time_change_is_recalled(self):
        self.say("我明天要给妈妈打电话")
        self.say("改到晚上八点")
        self.assertEqual("晚上八点", self.memory["zh_schedule"][0]["time"])
        reply = self.say("明天几点给妈妈打电话")
        self.assertIn("晚上八点", reply)
        self.assertIn("妈妈", reply)

    def test_schedule_does_not_capture_a_social_event_name(self):
        reply = self.say("我想邀请朋友参加周末聚会")
        self.assertIn("周末聚会", reply)
        self.assertEqual([], self.memory["zh_schedule"])

    def test_schedule_can_be_retracted_and_summarized(self):
        self.say("我明天要给妈妈打电话")
        self.assertIn("妈妈", self.say("你记得我什么"))
        self.say("当我没说")
        self.assertEqual([], self.memory["zh_schedule"])

    def test_changed_drink_preference_updates_recommendations(self):
        self.say("我喜欢喝美式咖啡")
        self.assertIn("美式", self.say("推荐一杯咖啡"))
        self.say("我改喝拿铁了")
        self.assertIn("拿铁", self.memory["zh_preferences"]["likes"])
        self.assertNotIn("美式", " ".join(self.memory["zh_preferences"]["likes"]))
        self.assertIn("拿铁", self.say("再推荐一杯咖啡"))

    def test_food_dislike_correction_updates_recommendations(self):
        self.say("记住我不吃香菜")
        self.assertIn("香菜", self.memory["zh_preferences"]["dislikes"])
        self.assertIn("香菜", self.say("推荐个晚饭"))
        self.say("其实我能吃一点香菜")
        self.assertNotIn("香菜", self.memory["zh_preferences"]["dislikes"])
        self.assertNotIn("不放香菜", self.say("再推荐个晚饭"))

    def test_preference_and_task_phrase_matrix_avoids_generic_fallback(self):
        phrases = """
        我喜欢咖啡 我不喜欢香菜 我爱吃辣 我偏好早睡 我更习惯早上运动 我喜欢什么 我不喜欢什么
        你还记得我喜欢什么吗 我改主意了 我喜欢茶 别推荐香菜 我的目标是减肥 我想三个月瘦十斤
        帮我制定计划 给我七天计划 我的计划是什么 进度怎么样 我完成了 我坚持不下去了 调整计划
        太难了 简单一点 详细一点 举个例子 你确定吗 换一个 还有吗 总结一下 好的 没问题 可以 不行
        先这样 试试看 我不同意 你错了 不对 算了 我叫什么 我住哪 我说过喜欢什么 我之前告诉你什么
        你记得我的目标吗 我完成几步 我想学英语 每天半小时 怎么开始 给我安排 第一周 第二周
        一个月后 我考试过了 更新目标 我想休息
        """.split()
        generic = (
            "我可能还没理解你的具体问题", "可以再说具体一点吗",
            "我听到了。这件事对你影响最大的是什么", "听起来这件事对你影响不小",
        )
        for text in phrases:
            with self.subTest(text=text):
                self.memory = {}
                reply = self.say(text)
                self.assertTrue(re.search(r"[\u3400-\u9fff]", reply), reply)
                self.assertFalse(any(marker in reply for marker in generic), reply)


if __name__ == "__main__":
    unittest.main()

import os
import random
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from bot import runtime  # noqa: E402


class ChineseDiscourse(unittest.TestCase):
    def setUp(self):
        random.seed(0)
        self.memory = {}

    def say(self, text):
        result = runtime.turn(text, self.memory)
        reply = result["reply"]
        self.assertTrue(reply.strip())
        self.assertNotIn("目前只能理解", reply)
        return reply

    def test_food_craving_and_mild_followup(self):
        self.say("我饿了")
        self.assertIn("酸辣", self.say("我想吃辣的"))
        self.say("推荐一道菜")
        self.assertIn("清淡", self.say("不要太辣"))
        self.assertIn("番茄鸡蛋面", self.say("换个清淡的"))
        self.assertIn("番茄鸡蛋面", self.say("就这个"))

    def test_disliked_spiciness_changes_recommendation(self):
        self.say("我不喜欢辣")
        reply = self.say("我想吃辣的")
        self.assertIn("番茄鸡蛋面", reply)
        self.assertNotIn("酸辣土豆丝", reply)

    def test_drink_recommendation_uses_preference(self):
        self.say("我喜欢咖啡")
        self.assertIn("咖啡", self.say("推荐饮品"))
        self.assertIn("换", self.say("还有吗"))
        self.assertIn("茶", self.say("换茶"))

    def test_preference_retraction_restores_previous_state(self):
        self.say("我喜欢咖啡")
        self.say("我不喜欢咖啡了")
        self.assertNotIn("咖啡", self.say("我喜欢什么"))
        self.say("当我没说")
        self.assertIn("咖啡", self.say("我喜欢什么"))

    def test_identity_ellipsis_and_recall(self):
        self.say("我叫小明")
        self.assertIn("小明", self.say("就是我"))
        self.assertIn("小明", self.say("你说我是谁"))
        self.assertIn("小明", self.say("我叫什么"))

    def test_plan_can_switch_to_walking_and_advance(self):
        self.say("我的目标是减肥")
        self.say("我不想运动")
        self.assertIn("散步", self.say("继续"))
        self.say("我完成了")
        self.assertIn("散步", self.say("下一步"))

    def test_negated_destination_is_not_selected(self):
        self.say("我不想去日本")
        self.assertEqual(self.memory["zh_chat"]["destination"], "")
        self.assertNotIn("日本", self.say("给我计划"))

    def test_latest_recommendation_wins_over_stale_destination(self):
        self.say("去日本")
        self.say("推荐一道菜")
        self.assertIn("番茄鸡蛋面", self.say("就选这个"))
        self.assertNotIn("日本", self.say("就选这个"))

    def test_travel_destination_demonstratives_and_plan(self):
        self.say("我想去旅行")
        self.say("去日本")
        self.assertIn("日本", self.say("那个不错"))
        self.assertIn("日本", self.say("就选这个"))
        self.assertIn("日本", self.say("为什么推荐日本"))
        self.assertIn("签证", self.say("给我计划"))

    def test_repeat_and_summary_use_last_reply(self):
        first = self.say("我想去旅行")
        self.assertEqual(first, self.say("你刚刚说什么"))
        self.say("去日本")
        summary = self.say("说重点")
        self.assertIn("日本", summary)

    def test_pause_and_resume_keep_topic(self):
        self.say("我最近很焦虑")
        self.say("因为考试")
        self.say("别管了")
        reply = self.say("继续之前的话题")
        self.assertIn("学习", reply)

    def test_recommendation_followups_refine_the_current_dish(self):
        self.say("推荐一道菜")
        first = self.memory["zh_chat"]["recommendation"]
        reply = self.say("我不想吃这个")
        self.assertIn("换", reply)
        self.assertNotEqual(first, self.memory["zh_chat"]["recommendation"])
        self.assertIn("番茄鸡蛋面", self.say("便宜一点"))
        self.assertIn("番茄炒蛋", self.say("荤的"))
        self.assertIn("少量加盐", self.say("不要太咸"))
        self.assertIn("做法", self.say("怎么做"))
        self.assertIn("番茄鸡蛋面", self.say("为什么推荐这个"))

    def test_plan_progress_can_be_corrected_and_restarted(self):
        self.say("我想学英语")
        self.assertIn("3/7", self.say("我做到第三步了"))
        self.assertEqual(self.memory["zh_plan"]["done"], 3)
        self.assertIn("1/7", self.say("前面两步还没完成"))
        self.assertEqual(self.memory["zh_plan"]["done"], 1)
        self.assertIn("归零", self.say("重新开始"))
        self.assertEqual(self.memory["zh_plan"]["done"], 0)
        self.assertIn("还剩 7 步", self.say("还要多久"))

    def test_listening_request_is_respected_until_advice_is_requested(self):
        self.say("我工作压力很大")
        reply = self.say("能不能别给我建议")
        self.assertIn("听", reply)
        self.assertEqual(self.memory["zh_chat"]["awaiting"], "listen")
        reply = self.say("今天开会又被批评了")
        self.assertIn("听", reply)
        self.assertNotIn("先把工作", reply)
        reply = self.say("我想听建议了")
        self.assertTrue(any(word in reply for word in ("工作", "任务", "优先级")))
        self.say("我想静静")
        self.assertIn("番茄鸡蛋面", self.say("推荐一道菜"))

    def test_explicit_topic_reset_allows_a_new_topic(self):
        self.say("我孩子最近不听话")
        self.say("先别说孩子了，聊聊我吧")
        reply = self.say("我最近睡不好")
        self.assertIn("睡眠", reply)
        self.assertNotIn("家庭", reply)
        self.assertEqual(self.memory["zh_chat"]["topic"], "sleep")
        self.assertIn("睡眠", self.say("我们说到哪了"))

    def test_interview_preparation_and_timing_follow_context(self):
        self.say("我明天要考试")
        self.say("不是考试，是面试")
        reply = self.say("面试前要做什么")
        self.assertIn("自我介绍", reply)
        self.assertIn("提前", self.say("什么时候"))

    def test_travel_recommendations_support_budget_and_season_followups(self):
        self.say("推荐旅行目的地")
        self.assertEqual(self.memory["zh_chat"]["recommendation_kind"], "travel")
        self.assertIn("成都", self.say("不想出国"))
        self.assertIn("成都", self.say("便宜一点"))
        self.assertIn("青岛", self.say("海边呢"))
        self.assertIn("天气", self.say("什么时候去合适"))
        self.assertIn("证件", self.say("要准备什么"))
        self.assertIn("签证", self.say("签证怎么办"))
        self.assertIn("青岛", self.say("就选这个"))

    def test_compound_travel_request_keeps_budget_constraint(self):
        reply = self.say("推荐旅行目的地，便宜一点")
        self.assertIn("成都", reply)
        self.assertEqual(self.memory["zh_chat"]["recommendation"], "成都")
        self.assertIn("国内", self.say("我想去旅行，不想出国"))

    def test_name_introductions_and_corrections_keep_one_identity(self):
        self.assertIn("小李", self.say("叫我小李"))
        self.assertEqual(self.memory["user"]["name"], "小李")
        self.assertIn("老王", self.say("不对，是老王"))
        self.assertEqual(self.memory["zh_user"]["name"], "老王")
        self.assertIn("大王", self.say("也不是，叫我大王"))
        self.assertEqual(self.memory["user"]["name"], "大王")
        self.assertIn("大王", self.say("你怎么称呼我"))

    def test_plan_can_be_shortened_with_natural_phrases(self):
        self.say("我想学英语")
        self.assertIn("缩短", self.say("少一点"))
        self.assertLess(len(self.memory["zh_plan"]["steps"]), 7)

    def test_incidental_device_does_not_replace_person_subject(self):
        self.say("我和孩子吵架了")
        self.say("他总是玩手机")
        self.assertEqual(self.memory["zh_chat"]["subject"], "孩子")
        reply = self.say("我该怎么办")
        self.assertTrue(any(word in reply for word in ("平静", "边界", "沟通", "具体", "纪律", "安全", "孩子")))

    def test_pronoun_followup_uses_the_current_subject(self):
        self.say("我朋友失恋了，她很难过")
        reply = self.say("我该怎么安慰她")
        self.assertTrue(any(word in reply for word in ("听", "陪伴", "建议")))
        self.assertEqual(self.memory["zh_chat"]["subject"], "朋友")
        self.assertIn("听", self.say("她一直哭怎么办"))

    def test_device_switch_keeps_the_latest_subject(self):
        self.say("我电脑坏了")
        self.say("它开不了机")
        self.say("后来我手机也丢了")
        self.assertIn("挂失", self.say("它怎么办"))
        reply = self.say("刚才说的是电脑还是手机")
        self.assertIn("手机", reply)
        self.assertIn("电脑", reply)
        self.assertIn("电脑", self.say("回到电脑"))
        self.assertEqual(self.memory["zh_chat"]["subject"], "电脑")

    def test_repeat_question_and_generic_resume_keep_topic(self):
        self.say("我工作压力很大")
        previous = self.say("能不能具体说说")
        self.assertEqual(previous, self.say("你刚才问的是什么"))
        reply = self.say("继续刚才的")
        self.assertIn("工作", reply)
        self.assertEqual(self.memory["zh_chat"]["topic"], "work")

    def test_travel_demonstratives_follow_the_destination(self):
        self.say("我想去日本旅行")
        self.assertIn("日本", self.say("那边安全吗"))
        self.assertIn("日本", self.say("费用高吗"))
        old = self.memory["zh_chat"]["destination"]
        self.say("换一个地方")
        new = self.memory["zh_chat"]["destination"]
        self.assertNotEqual(old, new)
        self.assertIn(new, self.say("就去刚才那个"))

    def test_multiple_project_reference_and_resume(self):
        self.say("我同时有两个项目")
        self.say("一个很急，另一个没钱")
        self.assertIn("第二个项目", self.say("它指哪个"))
        self.assertIn("第一个项目", self.say("回到第一个"))
        self.assertEqual(self.memory["zh_chat"]["subject"], "第一个项目")

    def test_ambiguous_person_reference_asks_for_clarification(self):
        self.say("我儿子最近不听话")
        self.say("他老师昨天给我打电话")
        self.say("他说孩子欺负同学")
        reply = self.say("他到底指谁")
        self.assertIn("可能", reply)
        self.assertIn("补充", reply)

    def test_book_reference_can_move_to_friend_and_back(self):
        self.say("我最近在看一本书")
        self.say("它很难懂")
        self.say("我朋友推荐给我的")
        self.assertIn("这本书", self.say("她说很好看"))
        self.assertIn("书", self.say("继续说那本书"))
        self.assertEqual(self.memory["zh_chat"]["subject"], "书")

    def test_concession_uses_the_main_clause_intent(self):
        cases = (
            ("虽然我很累，但是我想把作业写完", "作业"),
            ("我生病了，不过还是要上班", "负责人"),
            ("我没钱，但是想买新手机", "预算"),
            ("我不喜欢加班，可是舍不得这份工作", "工作"),
            ("今天很冷，然而我还是想跑步", "热身"),
        )
        for text, expected in cases:
            with self.subTest(text=text):
                self.memory = {}
                self.assertIn(expected, self.say(text))

    def test_negated_intention_keeps_the_affirmative_meaning(self):
        cases = (
            ("我不是不想帮你，只是今天没时间", "愿意帮"),
            ("我不是不爱你，我只是需要空间", "空间"),
            ("我没有不想吃饭，只是没胃口", "胃口"),
            ("不是不喜欢旅行，是没钱", "预算"),
        )
        for text, expected in cases:
            with self.subTest(text=text):
                self.memory = {}
                self.assertIn(expected, self.say(text))

    def test_conditional_results_are_not_lost(self):
        cases = (
            ("如果我有空，我就去运动", "运动"),
            ("如果你不想出门，我们可以在家做饭", "做饭"),
            ("如果明天下雨，就把旅行推迟", "推迟"),
            ("要是预算不够，就选便宜一点", "预算"),
            ("只要每天半小时，我就能学会英语", "半小时"),
        )
        for text, expected in cases:
            with self.subTest(text=text):
                self.memory = {}
                self.assertIn(expected, self.say(text))

    def test_choice_structure_does_not_force_a_destination(self):
        self.assertIn("两个选项", self.say("要么加班，要么换工作"))
        self.assertIn("面", self.say("要么吃面，要么吃饭"))
        self.assertIn("休息", self.say("你要么现在休息，要么明天请假"))
        reply = self.say("不是去日本，就是去法国")
        self.assertIn("不必", reply)
        self.assertEqual(self.memory["zh_chat"]["destination"], "")

    def test_cause_and_result_keep_travel_negation(self):
        reply = self.say("因为下雨，所以取消旅行")
        self.assertIn("取消", reply)
        self.assertEqual(self.memory["zh_chat"]["destination"], "")
        self.assertIn("预算", self.say("我不想旅行，因为没钱"))

    def test_implicit_conditions_have_concrete_responses(self):
        self.assertIn("番茄鸡蛋面", self.say("预算少一点，吃清淡的"))
        self.assertIn("室内", self.say("天气不好，待在室内"))
        self.assertIn("先休息", self.say("我先睡觉，再工作"))
        self.assertIn("周末", self.say("可以的话，我们周末见面"))

    def test_compound_constraints_keep_the_limiting_condition(self):
        self.assertIn("预算", self.say("我想买手机，但是预算不够，你推荐什么"))
        self.assertIn("国内", self.say("我能去旅行，但是只能国内，有什么建议"))
        self.assertIn("十五分钟", self.say("我想学习，可是没时间，怎么安排"))
        self.assertIn("优先级", self.say("我不想加班，但是必须完成，怎么办"))

    def test_retraction_and_joke_reset_state(self):
        self.say("我喜欢咖啡")
        self.say("我开玩笑的")
        self.assertIn("咖啡", self.say("我喜欢什么"))
        self.say("当我没说")
        self.assertNotIn("咖啡", self.say("我喜欢什么"))


if __name__ == "__main__":
    unittest.main()

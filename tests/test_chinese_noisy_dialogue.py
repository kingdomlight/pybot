import random
import re
import unittest

from bot import runtime
from tests.test_chinese_long_dialogue import BUILDERS, GENERIC, ALLOWED_ENGLISH

TYPO_PAIRS = (
    ("我们", "我门"), ("怎么", "杂么"), ("什么", "什莫"), ("手机", "手鸡"),
    ("电脑", "电闹"), ("咖啡", "咖非"), ("工作", "工做"), ("学习", "学洗"),
    ("旅行", "旅形"), ("健康", "建康"), ("孩子", "孩纸"), ("老师", "老思"),
    ("朋友", "朋有"), ("建议", "见议"), ("继续", "继续"), ("之前", "之钱"),
    ("话题", "话提"), ("推荐", "推见"), ("鸡蛋", "鸡但"), ("土豆", "土逗"),
    ("预算", "预真"), ("安全", "安荃"), ("医生", "医深"), ("休息", "修息"),
    ("天气", "天汽"), ("下雨", "下与"),
)
PINYIN = {
    "你好": "nihao", "谢谢": "xiexie", "再见": "zaijian",
    "我饿了": "wo e le", "我很难过": "wo hen nan guo", "现在几点": "xianzai jidian",
}


def _mutate(text, rng):
    kind = rng.randrange(7)
    if kind == 0:
        return text + rng.choice(("👋", "🙏", "😭", "😂", "👍"))
    if kind == 1:
        candidates = [(wrong, right) for wrong, right in TYPO_PAIRS if wrong in text]
        if candidates:
            wrong, right = rng.choice(candidates)
            return text.replace(wrong, right, 1)
        return text + "啊"
    if kind == 2:
        return text.replace("，", "，，").replace("。", "。。") + "！"
    if kind == 3:
        return " ".join(text)
    if kind == 4:
        return PINYIN.get(text, rng.choice(("那个", "对了", "嗯")) + text)
    if kind == 5:
        if "你好" in text:
            return "hello " + text
        if "谢谢" in text:
            return "thanks " + text
        return text + " 🙋"
    return rng.choice(("那个", "对了", "嗯", "请问")) + text


class ChineseNoisyDialogues(unittest.TestCase):
    def test_noisy_long_dialogue_quality(self):
        rng = random.Random(20261130)
        failures = []
        generic_count = 0
        english_count = 0
        state_count = 0
        repeat_count = 0
        total_turns = 0
        clean_turns = 0
        noisy_turns = 0
        signatures = set()
        clean_topic_hits = 0
        noisy_topic_hits = 0

        for index in range(500):
            builder = BUILDERS[index % len(BUILDERS)]
            turns, expected, forbidden, topics = builder(rng)
            mutated_turns = tuple(_mutate(text, rng) for text in turns)
            signatures.add(mutated_turns)
            for mode, script in (("clean", turns), ("noisy", mutated_turns)):
                memory = {}
                previous = ""
                for turn_index, text in enumerate(script):
                    total_turns += 1
                    if mode == "clean":
                        clean_turns += 1
                    else:
                        noisy_turns += 1
                    result = runtime.turn(text, memory)
                    reply = result["reply"]
                    topic = (memory.get("zh_chat") or {}).get("topic")
                    topic_ok = topics[turn_index] is None or topic in topics[turn_index]
                    if topic_ok:
                        if mode == "clean":
                            clean_topic_hits += 1
                        else:
                            noisy_topic_hits += 1
                    if mode == "noisy":
                        if not reply.strip() or not re.search(r"[\u3400-\u9fff]", reply):
                            failures.append((index, builder.__name__, text, reply, "empty-or-english"))
                        if any(marker in reply for marker in GENERIC):
                            generic_count += 1
                            failures.append((index, builder.__name__, text, reply, "generic"))
                        if any(word in reply for word in forbidden[turn_index]):
                            state_count += 1
                            failures.append((index, builder.__name__, text, reply, "topic-leak:" + str(forbidden[turn_index])))
                        if not topic_ok:
                            state_count += 1
                            failures.append((index, builder.__name__, text, reply, "topic:" + str(topic)))
                        words = {word.lower() for word in re.findall(r"[A-Za-z]+", reply)}
                        if words - ALLOWED_ENGLISH:
                            english_count += 1
                            failures.append((index, builder.__name__, text, reply, sorted(words - ALLOWED_ENGLISH)))
                        if result.get("module") == "chinese_safety":
                            state_count += 1
                            failures.append((index, builder.__name__, text, reply, "false-safety"))
                        if reply == previous:
                            repeat_count += 1
                        previous = reply
                    if len(failures) >= 30:
                        break
                if len(failures) >= 30:
                    break
            if len(failures) >= 30:
                break

        clean_rate = clean_topic_hits / max(1, clean_turns)
        noisy_rate = noisy_topic_hits / max(1, noisy_turns)
        print("noisy audit: dialogues=%d turns=%d unique=%d generic=%d english=%d state=%d repeats=%d clean_topic=%.3f noisy_topic=%.3f" % (
            index + 1, total_turns, len(signatures), generic_count, english_count, state_count,
            repeat_count, clean_rate, noisy_rate))
        self.assertFalse(failures, "\n".join(str(failure) for failure in failures[:30]))
        self.assertGreaterEqual(index + 1, 500)
        self.assertGreaterEqual(len(signatures), 400)
        self.assertEqual(generic_count, 0)
        self.assertEqual(english_count, 0)
        self.assertEqual(state_count, 0)
        self.assertGreaterEqual(noisy_rate, clean_rate - 0.10)
        self.assertLess(repeat_count / max(1, noisy_turns), 0.25)


if __name__ == "__main__":
    unittest.main()

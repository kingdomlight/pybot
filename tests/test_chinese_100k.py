import random
import re
import unittest

try:
    from tests import test_chinese_10k as base
except ImportError:
    import test_chinese_10k as base

from bot import runtime


VARIANT_COUNT = 512


def _variant(text, mask):
    if mask & 1:
        text = "💬" + text + "🙋"
    if mask & 2:
        text += "！！！"
    if mask & 4:
        text = re.sub(r"(?<=[\u3400-\u9fff])(?=[\u3400-\u9fff])", " ", text)
    if mask & 8:
        text = "请问" + text
    if mask & 16:
        text = "那个，" + text
    if mask & 32:
        text += "呀"
    if mask & 64:
        text = "嗯，" + text
    if mask & 128:
        text += "呢"
    if mask & 256:
        text += "啊"
    return text


def build_pool(size=10000, seed=20261129):
    rng = random.Random(seed)
    pool = []
    seen = set()
    attempt = 0
    while len(pool) < size:
        builder = base.BUILDERS[attempt % len(base.BUILDERS)]
        attempt += 1
        turns, expected = builder(rng)
        key = tuple(turns)
        if key not in seen:
            seen.add(key)
            pool.append((turns, expected, builder.__name__))
    return pool


class ChineseHundredThousandDialogues(unittest.TestCase):
    def test_common_dialogue_quality(self):
        pool = build_pool()
        failures = []
        failure_count = 0
        generic_count = 0
        english_count = 0
        state_count = 0
        repeat_count = 0
        total_turns = 0
        signatures = set()
        variant_failures = {}

        for index in range(100000):
            base_turns, expected, builder_name = pool[index % len(pool)]
            variant = (index // len(pool)) % 48
            turns = tuple(_variant(text, variant) for text in base_turns)
            signatures.add(turns)
            memory = {}
            previous = ""
            for turn_index, text in enumerate(turns):
                total_turns += 1
                result = runtime.turn(text, memory)
                reply = result["reply"]
                alternatives = expected[turn_index]

                def fail(reason):
                    nonlocal failure_count
                    failure_count += 1
                    variant_failures[variant] = variant_failures.get(variant, 0) + 1
                    if len(failures) < 50:
                        failures.append((index, variant, builder_name, text, reply, reason))

                if not reply.strip() or not any(word in reply for word in alternatives):
                    fail(alternatives)
                if any(marker in reply for marker in base.GENERIC):
                    generic_count += 1
                    fail("generic")
                if not re.search(r"[\u3400-\u9fff]", reply):
                    english_count += 1
                    fail("no-chinese")
                words = {word.lower() for word in re.findall(r"[A-Za-z]+", reply)}
                if words - base.ALLOWED_ENGLISH:
                    english_count += 1
                    fail(sorted(words - base.ALLOWED_ENGLISH))
                if result.get("module") == "chinese_safety":
                    state_count += 1
                    fail("false-safety")
                state = memory.get("zh_chat") or {}
                history = state.get("subject_history") or []
                plan = memory.get("zh_plan") or {}
                age_values = [(memory.get(store) or {}).get("age") for store in ("user", "zh_user")]
                if (len(history) > 5 or len(history) != len(set(history))
                        or (plan and not 0 <= plan.get("done", 0) <= len(plan.get("steps") or []))
                        or any(age is not None and not isinstance(age, int) for age in age_values)
                        or any(age is not None and not 0 <= age <= 120 for age in age_values)):
                    state_count += 1
                    fail("state")
                if reply == previous:
                    repeat_count += 1
                previous = reply

        print("100k audit: dialogues=%d turns=%d unique=%d failures=%d generic=%d english=%d state=%d repeats=%d" % (
            index + 1, total_turns, len(signatures), failure_count, generic_count, english_count, state_count, repeat_count))
        if variant_failures:
            print("100k variant failures:", sorted(variant_failures.items()))
        self.assertFalse(failures, "\n".join(str(failure) for failure in failures))
        self.assertEqual(failure_count, 0)
        self.assertEqual(generic_count, 0)
        self.assertEqual(english_count, 0)
        self.assertEqual(state_count, 0)
        self.assertGreaterEqual(len(signatures), 95000)
        self.assertLess(repeat_count / max(1, total_turns), 0.15)


if __name__ == "__main__":
    unittest.main()

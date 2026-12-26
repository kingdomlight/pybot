import hashlib
import re
import unittest

try:
    from tests import test_chinese_100k as audit
except ImportError:
    import test_chinese_100k as audit

from bot import runtime


class ChineseMillionDialogues(unittest.TestCase):
    def test_million_unique_utterances(self):
        pool = audit.build_pool()
        failures = []
        failure_count = 0
        generic_count = 0
        english_count = 0
        state_count = 0
        repeat_count = 0
        total_turns = 0
        signatures = set()
        utterances = set()
        variant_failures = {}

        def fail(index, variant, builder_name, text, reply, reason):
            nonlocal failure_count
            failure_count += 1
            variant_failures[variant] = variant_failures.get(variant, 0) + 1
            if len(failures) < 50:
                failures.append((index, variant, builder_name, text, reply, reason))

        candidate = 0
        dialogue_count = 0
        max_candidates = len(pool) * audit.VARIANT_COUNT
        while dialogue_count < 1_000_000 or len(utterances) < 1_000_000:
            if candidate >= max_candidates:
                break
            variant = candidate % audit.VARIANT_COUNT
            base_turns, expected, builder_name = pool[(candidate // audit.VARIANT_COUNT) % len(pool)]
            candidate += 1
            turns = tuple(audit._variant(text, variant) for text in base_turns)
            signature = hashlib.blake2b("\x1f".join(turns).encode("utf-8"), digest_size=16).digest()
            if signature in signatures:
                continue
            signatures.add(signature)
            dialogue_count += 1
            index = dialogue_count - 1
            memory = {}
            previous = ""
            for turn_index, text in enumerate(turns):
                total_turns += 1
                utterances.add(hashlib.blake2b(text.encode("utf-8"), digest_size=16).digest())
                result = runtime.turn(text, memory)
                reply = result["reply"]
                alternatives = expected[turn_index]

                if not reply.strip() or not any(word in reply for word in alternatives):
                    fail(index, variant, builder_name, text, reply, alternatives)
                if any(marker in reply for marker in audit.base.GENERIC):
                    generic_count += 1
                    fail(index, variant, builder_name, text, reply, "generic")
                if not re.search(r"[\u3400-\u9fff]", reply):
                    english_count += 1
                    fail(index, variant, builder_name, text, reply, "no-chinese")
                words = {word.lower() for word in re.findall(r"[A-Za-z]+", reply)}
                if words - audit.base.ALLOWED_ENGLISH:
                    english_count += 1
                    fail(index, variant, builder_name, text, reply, sorted(words - audit.base.ALLOWED_ENGLISH))
                if result.get("module") == "chinese_safety":
                    state_count += 1
                    fail(index, variant, builder_name, text, reply, "false-safety")
                state = memory.get("zh_chat") or {}
                slots = memory.get("zh_slots") or {}
                slot_state_bad = bool(slots) and (
                    not isinstance(slots, dict)
                    or slots.get("kind") not in ("phone", "movie", "email", "travel", "coding", "fitness", "rent", "job", "gym", "words")
                    or len(slots) > 12
                    or any(not isinstance(value, str) for value in slots.values())
                )
                history = state.get("subject_history") or []
                plan = memory.get("zh_plan") or {}
                age_values = [(memory.get(store) or {}).get("age") for store in ("user", "zh_user")]
                if (slot_state_bad
                        or len(history) > 5 or len(history) != len(set(history))
                        or (plan and not 0 <= plan.get("done", 0) <= len(plan.get("steps") or []))
                        or any(age is not None and not isinstance(age, int) for age in age_values)
                        or any(age is not None and not 0 <= age <= 120 for age in age_values)):
                    state_count += 1
                    fail(index, variant, builder_name, text, reply, "state")
                if reply == previous:
                    repeat_count += 1
                previous = reply

            if dialogue_count % 100_000 == 0:
                print("1m progress: dialogues=%d turns=%d unique_utterances=%d failures=%d" % (
                    dialogue_count, total_turns, len(utterances), failure_count), flush=True)

        print("1m audit: candidates=%d dialogues=%d turns=%d unique_dialogues=%d unique_utterances=%d failures=%d generic=%d english=%d state=%d repeats=%d" % (
            candidate, dialogue_count, total_turns, len(signatures), len(utterances), failure_count,
            generic_count, english_count, state_count, repeat_count), flush=True)
        if variant_failures:
            print("1m variant failures:", sorted(variant_failures.items()), flush=True)
        self.assertFalse(failures, "\n".join(str(failure) for failure in failures))
        self.assertEqual(failure_count, 0)
        self.assertEqual(generic_count, 0)
        self.assertEqual(english_count, 0)
        self.assertEqual(state_count, 0)
        self.assertGreaterEqual(dialogue_count, 1_000_000)
        self.assertGreaterEqual(len(signatures), 1_000_000)
        self.assertGreaterEqual(len(utterances), 1_000_000)
        self.assertLess(repeat_count / max(1, total_turns), 0.15)


if __name__ == "__main__":
    unittest.main()

"""Fixed module interface. Edit bot/modules/, never this file.

Every turn runs the modules in bot/modules/ in descending PRIORITY (default 0), then by
filename, in three phases:

1. observe(text, memory): remember things (a name, a fact, the topic). It never replies.
2. respond(text, memory): propose a reply (a string) or pass (None). Every module proposes;
   each one works on its own copy of memory, so a reply that is not chosen leaves no trace.
3. choose(text, memory, candidates) in bot/modules/arbiter.py picks one candidate, and the
   chosen module's copy of memory becomes the conversation's memory. A candidate is
   {"module": name, "priority": PRIORITY, "reply": text}; they arrive in the order above.
   Without a working arbiter, the first candidate (the highest PRIORITY) is chosen.

Then after(text, reply, memory) runs in every module that defines it, and the runtime appends
{"user": text, "bot": reply, "module": name} to memory["turns"] (read it, never change it).
A module that fails is skipped; a turn never fails.
"""
import copy
import importlib
import pkgutil

from . import modules

ARBITER = "arbiter"
FALLBACK = "你好！"


def load_modules():
    """[(name, priority, module)], highest PRIORITY first, then by filename."""
    loaded = []
    for entry in pkgutil.iter_modules(modules.__path__):
        try:
            module = importlib.import_module(f"{modules.__name__}.{entry.name}")
        except Exception:  # noqa: BLE001, S112 - preserve the bot interface
            continue
        priority = getattr(module, "PRIORITY", 0)
        if isinstance(priority, bool) or not isinstance(priority, (int, float)):
            priority = 0
        loaded.append((priority, entry.name, module))
    loaded.sort(key=lambda item: (-item[0], item[1]))
    return [(name, priority, module) for priority, name, module in loaded]


def _hooks(name):
    return [(module_name, priority, getattr(module, name)) for module_name, priority, module in _MODULES
            if callable(getattr(module, name, None))]


_MODULES = load_modules()
_OBSERVERS = _hooks("observe")
_HANDLERS = _hooks("respond")
_AFTER = _hooks("after")
_ARBITER = next((getattr(module, "choose", None) for name, _, module in _MODULES if name == ARBITER), None)


def _copy(memory):
    """A module's own copy of memory. memory["turns"] is shared: only the runtime writes it."""
    try:
        return {key: value if key == "turns" else copy.deepcopy(value) for key, value in memory.items()}
    except Exception:  # noqa: BLE001 - a value that cannot be copied: share memory instead
        return memory


def _choose(text, memory, candidates):
    """The arbiter's pick, as an index into candidates; 0 when it fails or returns nonsense."""
    if _ARBITER is None or len(candidates) < 2:
        return 0
    views = [dict(c) for c in candidates]
    try:
        picked = _ARBITER(text, memory, views)
    except Exception:  # noqa: BLE001 - preserve the bot interface
        return 0
    if isinstance(picked, int) and not isinstance(picked, bool) and 0 <= picked < len(views):
        return picked
    if isinstance(picked, dict):
        for i, view in enumerate(views):
            if view is picked or view["module"] == picked.get("module"):
                return i
    return 0


def _turn_english(text, memory):
    """One turn: {"reply", "module", "candidates"}. Updates memory in place."""
    for _, _, observe in _OBSERVERS:
        try:
            observe(text, memory)
        except Exception:  # noqa: BLE001, S112 - preserve the bot interface
            continue
    candidates, copies = [], []
    for name, priority, respond in _HANDLERS:
        mine = _copy(memory)
        try:
            answer = respond(text, mine)
        except Exception:  # noqa: BLE001, S112 - preserve the bot interface
            continue
        if isinstance(answer, str) and answer.strip():
            candidates.append({"module": name, "priority": priority, "reply": answer})
            copies.append(mine)
    if candidates:
        index = _choose(text, memory, candidates)
        reply, module = candidates[index]["reply"], candidates[index]["module"]
        if copies[index] is not memory:
            memory.clear()
            memory.update(copies[index])
    else:
        reply, module = FALLBACK, None
    for _, _, after in _AFTER:
        try:
            after(text, reply, memory)
        except Exception:  # noqa: BLE001, S112 - preserve the bot interface
            continue
    turns = memory.get("turns")
    if not isinstance(turns, list):
        turns = memory["turns"] = []
    turns.append({"user": text, "bot": reply, "module": module})
    return {"reply": reply, "module": module, "candidates": candidates}


def _record(text, memory, reply, module, candidates):
    turns = memory.get("turns")
    if not isinstance(turns, list):
        turns = memory["turns"] = []
    turns.append({"user": text, "bot": reply, "module": module})
    return {"reply": reply, "module": module, "candidates": candidates}


def _localize_english_result(result):
    from . import chinese

    result["reply"] = chinese.to_chinese(result.get("reply"), result.get("module"))
    for candidate in result.get("candidates") or []:
        candidate["reply"] = chinese.to_chinese(candidate.get("reply"), candidate.get("module"))
    return result


def turn(text, memory):
    """Run the Chinese bridge, then localize all user-visible engine output."""
    from . import chinese, chinese_chat

    safety = chinese.urgent_reply(text)
    if safety:
        chinese_chat.remember(text, safety, memory, "chinese_safety")
        return _record(text, memory, safety, "chinese_safety", [])
    slot_request = chinese_chat.is_slot_request(text, memory)
    compound_request = chinese_chat.is_compound_task_request(text, memory)
    format_request = chinese_chat.is_format_request(text, memory)
    active_skill_command = bool((memory.get("zh_chat") or {}).get("skill")) and chinese_chat.is_english_skill_command(text, memory) and not slot_request and not compound_request and not format_request
    normalized = chinese._clean(text)
    english_command = not chinese.is_chinese(normalized) and normalized in chinese._FROM_ENGLISH
    if chinese.mostly_english(text) or active_skill_command or english_command:
        if (memory.get("zh_chat") or {}).get("skill") and not slot_request and not compound_request and not format_request:
            chat = chinese_chat.respond(text, memory)
            if chat:
                chinese_chat._state(memory)["last_user"] = str(text or "")
                return _record(text, memory, chat, "chinese_chat", [])
        mapped = chinese.from_english(text)
        if not mapped and normalized != text:
            mapped = chinese.from_english(normalized)
        if mapped:
            if slot_request or compound_request or format_request:
                chat = chinese_chat.respond(mapped, memory)
                if chat:
                    chinese_chat._state(memory)["last_user"] = str(text or "")
                    return _record(text, memory, chat, "chinese_chat", [])
            direct = chinese.direct_reply(mapped, memory)
            if direct:
                chinese_chat.remember(text, direct, memory, "chinese")
                return _record(text, memory, direct, "chinese", [])
            chat = chinese_chat.respond(mapped, memory)
            if chat:
                chinese_chat._state(memory)["last_user"] = str(text or "")
                return _record(text, memory, chat, "chinese_chat", [])
        before = chinese.snapshot_facts(memory)
        result = _turn_english(text, memory)
        chinese.remember_english_fact_change(before, memory)
        result = _localize_english_result(result)
        chinese_chat.remember(text, result["reply"], memory, result.get("module"))
        return result
    if chinese_chat.is_direct_fact_followup(text, memory):
        chat = chinese_chat.respond(text, memory)
        if chat:
            chinese_chat._state(memory)["last_user"] = str(text or "")
            return _record(text, memory, chat, "chinese_chat", [])
    if slot_request:
        chat = chinese_chat.respond(text, memory)
        if chat:
            chinese_chat._state(memory)["last_user"] = str(text or "")
            return _record(text, memory, chat, "chinese_chat", [])
    if chinese_chat.is_compound_task_request(text, memory):
        chat = chinese_chat.respond(text, memory)
        if chat:
            chinese_chat._state(memory)["last_user"] = str(text or "")
            return _record(text, memory, chat, "chinese_chat", [])
    if format_request:
        chat = chinese_chat.respond(text, memory)
        if chat:
            chinese_chat._state(memory)["last_user"] = str(text or "")
            return _record(text, memory, chat, "chinese_chat", [])
    if chinese_chat.is_meta_request(text, memory):
        chat = chinese_chat.respond(text, memory)
        if chat:
            chinese_chat._state(memory)["last_user"] = str(text or "")
            return _record(text, memory, chat, "chinese_chat", [])
    if chinese_chat.is_task_request(text, memory):
        chat = chinese_chat.respond(text, memory)
        if chat:
            chinese_chat._state(memory)["last_user"] = str(text or "")
            return _record(text, memory, chat, "chinese_chat", [])
    direct = chinese.direct_reply(text, memory)
    if direct:
        if chinese_chat.is_guide_personalization(text, memory):
            chat = chinese_chat.respond(text, memory)
            if chat:
                chinese_chat._state(memory)["last_user"] = str(text or "")
                return _record(text, memory, chat, "chinese_chat", [])
        state = chinese_chat._state(memory)
        if chinese._clean(text) in ("你好", "您好", "嗨", "哈喽", "谢谢", "多谢", "再见", "拜拜", "换个话题", "先不聊了"):
            state["previous_topic"] = state.get("topic") or ""
            state["topic"] = ""
            state["awaiting"] = ""
            state["everyday_focus"] = ""
            state["support"] = ""
            state["support_detail"] = ""
            state["support_topic"] = ""
            state["scenario"] = ""
            state["scenario_detail"] = ""
            state["scenario_subtype"] = ""
            state["quiz_hint"] = 0
        if state.get("topic") == "safety":
            state["topic"] = ""
            state["awaiting"] = ""
            state["mood"] = ""
            state["scenario"] = ""
        topic = chinese_chat._topic(chinese._clean(text))
        if topic:
            state["topic"] = topic
        chinese_chat.remember(text, direct, memory, "chinese")
        return _record(text, memory, direct, "chinese", [])
    chat = chinese_chat.respond(text, memory)
    if chat:
        return _record(text, memory, chat, "chinese_chat", [])
    english = chinese.to_english(text)
    if english is None:
        return _record(text, memory, chinese.unsupported_reply(), "chinese", [])
    before = chinese.snapshot_facts(memory)
    result = _turn_english(english, memory)
    chinese.remember_english_fact_change(before, memory)
    result = _localize_english_result(result)
    chinese_chat.remember(text, result["reply"], memory, result.get("module"))
    return result


def reply(text, memory):
    return turn(text, memory)["reply"]

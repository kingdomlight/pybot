# PyBot 中文版仓库说明

这是 [huggingface/pybot](https://github.com/huggingface/pybot) 的中文版分支（`feature/chinese-version`）：保留原有英文规则引擎作为内部理解与知识检索后端，用户可见回复统一经过中文桥接层。

## 架构

- `pybot.py`：中文命令行入口（`-p`、`-i`、`-s`、`-v`、`/reset`、`/exit` 等），不含聊天逻辑。
- `bot/runtime.py`：`turn(text, memory)` 总入口。顺序：安全路由 → 槽位/复合任务/格式/元请求/任务请求 → `chinese.direct_reply` → `chinese_chat.respond` → `chinese.to_english` → 英文引擎 `_turn_english` → `chinese.to_chinese` 本地化。
- `bot/chinese.py`：中文桥接层——文本清洗、拼音/英文意图映射、个人资料与实体记忆、日期/汇率/算术、安全兜底、`to_chinese` 回复本地化、`unsupported_reply` 兜底。
- `bot/chinese_chat.py`：上下文对话层——话题/情绪状态机、生活场景、心理健康、倾听、修正、推荐、计划、日程、个人摘要等。
- `bot/understanding/`、`bot/memory/`、`bot/knowledge/`、`bot/compose/`、`bot/modules/`：原英文规则引擎，尽量不改语义。

## 约定

- 用户可见回复必须是中文，不泄漏英文（测试白名单 `ALLOWED_ENGLISH` 除外）；未知内容返回中文兜底，不返回英文长句。
- 新能力优先在中文层补映射、模板或知识，并配对应测试；不要重写英文引擎。
- 修改后至少跑快速回归：
  `python -m unittest tests.test_cli tests.test_cli_encoding tests.test_chinese_gap_matrix tests.test_chinese_10k`
- 完整回归：`python -m unittest discover -s tests`（含 1m 审计，约 25–90 分钟，单独跑，不要放进快速回归）。
- 不提交 `.idea/`、`*.log`、`build/`、`.venv/`、`__pycache__/`、`*.egg-info/`。

## 覆盖率审计

- `tests/test_chinese_coverage.py`：主口径 687 条（gap matrix `PHRASES` 187 条 + 500 条新场景问句），full 2,310 条作诊断；明确的英语练习提示单独统计为 `english_practice`，不计入英文泄漏，其余英文仍按 `ALLOWED_ENGLISH` 判定。

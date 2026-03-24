# 2026-03-23 schedule_recall 前缀统一 + 深路径遗留修补

## 任务摘要

用户要求取消 temporal conflict 的无前缀特例，统一改为使用 `schedule_recall:`，并继续排查同类遗留错误。

## 变更文件

- `prompts/zh/Screenwriter/screenwriter_memory.md`
- `prompts/en/Screenwriter/screenwriter_memory.md`
- `prompts/en/Screenwriter/screenwriter_standard.md`
- `prompts/en/Screenwriter/screenwriter_pre.md`
- `prompts/en/Reviewer/reviewer.md`
- `docs/PROMPT_ROUTING.md`
- `docs/PATCHES.md`
- `miletalk/evaluation/agents/user.py`
- `miletalk/evaluation/agents/screenwriter.py`
- `miletalk/evaluation/agents/reviewer.py`
- `miletalk/evaluation/pipeline/session_runner.py`
- `miletalk/evaluation/scheduler.py`
- `tests/core/test_prompt_contracts.py`
- `tests/generateScript/test_schedule_packages.py`

## 关键修改

### 1. temporal conflict 统一保留 `schedule_recall:`

- 中文 `memory` prompt 删除“冲突场景不要写 `schedule_recall:`”规则，改为：
  - temporal conflict 也必须保留 `schedule_recall:`
  - 该 stage 直接写“用户提出与 `memory_topic_time` 精确重合的新安排”
- 英文 `memory` prompt 同步到同一契约。
- `docs/PROMPT_ROUTING.md` 同步更新为：时间冲突场景也保留 `schedule_recall:`。

### 2. 清理英文 prompt / reviewer 的旧前缀残留

- `prompts/en/Screenwriter/*.md` 中残留的旧前缀说明已替换为当前契约：
  - `preference_setup:` / `preference_recall:` / `preference_update:`
  - `procedural_setup:` / `procedural_recall_explicit:` / `procedural_recall_implicit:` / `procedural_update:`
  - `reasoning_recall:` / `avoidance:`
- `prompts/en/Reviewer/reviewer.md` 中的 `procedural:` / `procedural_implicit:` 说明已改为当前前缀名。
- 相关实现注释同步更新，避免继续把 temporal conflict 理解成“无前缀首阶段”。

### 3. benchmark 深路径继续暴露并修复了两个 legacy mismatch

第一次复跑 `benchmark-build --benchmark-profile p008 --profile smoke` 时：

- 已成功走过之前的 temporal conflict 崩溃点；
- `会话 29/42 - 日程冲突-医疗预约` 成功生成：
  - `schedule_recall: 你提到想把一个新的会面安排在2024年06月24日 12:58`

随后暴露新问题并修复：

1. `_build_navigation_scenario()` 仍按旧 `Scenario` 字段名写 `origin_type`
   - 修复为使用当前模型字段 `origin`
   - 并将导航回忆里的实际目的地写回 `destination`

2. navigation recall assignment 把整个 `NavigationSchedule` 塞进了 `Script.topics`
   - `_assignment_to_dict()` 对 `payload_kind="navigation"` 直接返回 `None`
   - `generate_script()` 追加 `all_topics` 时增加 `topic_type` 防御性过滤

## 验证

### 已运行

- `ReadLints` 检查本次修改的 Python / test 文件：无 lints
- `pytest -q tests/core/test_prompt_contracts.py tests/generateScript/test_schedule_packages.py`
  - 最终结果：`18 passed`
- 定点复现 navigation recall：
  - 直接对 `p008 + smoke + weekday-template` 分配出的一个 navigation session 调用 `screenwriter.generate_script()`
  - 结果成功返回 `Script`
  - `script.topics` 只包含 `GeneralTopic` / `ToolCallTopic`，不再混入 `NavigationSchedule`

### benchmark smoke 结论

- 第一次 `benchmark-build p008 smoke`：
  - 证明 temporal conflict `schedule_recall:` 修复生效
  - 暴露 `origin_type` 旧字段问题
- 第二次 `benchmark-build p008 smoke`：
  - 证明 `origin_type` 问题已穿过
  - 暴露 navigation assignment 混入 `Script.topics` 问题
- 修完第二个深路径问题后，未再次完整跑完整轮 `benchmark-build`
  - 改用定点 navigation 复现做快速确认

## review-diff 结论

- 本次 diff 没有发现新的分层反转或重复实现问题。
- `screenwriter.py`、`reviewer.py`、`session_runner.py`、`scheduler.py` 虽然文件很长，但本次仅做局部 bugfix / 注释同步，没有进一步扩大职责边界。
- `navigation` 在 `screenwriter` 中新增的双层防御（`_assignment_to_dict()` 过滤 + `all_topics` 类型守卫）属于有意冗余，用来同时覆盖当前问题和后续未知 assignment 类型污染。

## 剩余风险 / 后续建议

- 仍建议再完整复跑一次：
  - `python -B scripts/run_eval.py benchmark-build --benchmark-profile p008 --profile smoke`
- 由于前两次完整 smoke 都是在更深路径继续暴露旧接口问题，理论上后半程仍可能存在更多迁移残留。
- 如果后续继续冒出“旧模型字段 / 旧前缀 / 非 Topic 对象混入 `Script.topics`”这类错误，优先在 `screenwriter` 和 `testcase_allocator` 的边界层继续排查。

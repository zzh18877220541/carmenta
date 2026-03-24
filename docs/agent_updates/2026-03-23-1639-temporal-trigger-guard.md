# 2026-03-23 temporal conflict trigger 收口修补

## 任务摘要

接着 `2026-03-23-1624-schedule-recall-prefix-sync.md` 这批改动继续做测试和 review，重点确认：

- `schedule_recall:` 前缀统一后，temporal conflict 深路径是否还存在遗留兼容问题
- reviewer / pipeline 是否会把非触发阶段误判成 trigger
- 这批变更是否引入新的类型边界或回归风险

## 变更文件

- `miletalk/evaluation/testchain/resolver.py`
- `miletalk/evaluation/agents/reviewer.py`
- `miletalk/evaluation/pipeline/session_runner.py`
- `tests/generateScript/test_memory_update_reviewer.py`

## 关键修改

### 1. 收紧 temporal conflict 的历史兼容边界

之前 `resolver.is_trigger_stage()` 和 reviewer 的同类逻辑只要看到 `scene_temporal_*`，就会把整场 session 都当成 trigger。

这会导致：

- temporal conflict 的后续闲聊 / 工具阶段也被送去 review
- pipeline 误把非触发阶段追加到 `confirmed_memories`
- 新 prompt 契约已经统一成 `schedule_recall:` 后，旧兼容逻辑反而过宽

修复后改为：

- 优先识别当前正式契约：`schedule_recall:`
- 仅对**历史 workload 的首个无前缀冲突 stage**保留兼容
- 后续阶段即使仍在 `scene_temporal_*` 下，也不再自动视为 trigger

### 2. reviewer 与 pipeline 共用同一触发判定

- `reviewer.py` 不再保留一套独立的 temporal conflict trigger 判定分支
- reviewer 改为复用 `resolver.is_trigger_stage(...)`
- `session_runner.py` 在运行时显式传入 `first_stage_desc`，保证历史兼容只作用于第一阶段

### 3. 新增回归测试覆盖

新增测试验证：

- legacy temporal conflict 的首个无前缀 stage 仍然会被识别为 trigger
- 后续非 trigger stage 不会再被 reviewer / resolver 误判

## 验证

### 已运行

- `ReadLints`
  - 目标文件无 lints
- `pytest -q tests/core/test_prompt_contracts.py tests/generateScript/test_schedule_packages.py`
  - 结果：`18 passed`
- `pytest -q tests/generateScript/test_memory_update_reviewer.py tests/generateScript/test_conflict_builder.py`
  - 结果：`9 passed`
- `pytest -q tests/evaluation/test_scheduler_weekday_template.py`
  - 结果：`3 passed`
- `PYTHONPATH=. pytest -q tests/evaluation/test_compiled_workload.py`
  - 结果：`18 passed`
- 定点脚本复现 temporal conflict trigger 误判
  - 修复前：`extract_trigger_turns_count=2`，`second_stage_is_trigger=True`
  - 修复后：`extract_trigger_turns_count=1`，`second_stage_is_trigger=False`

### 未完成

- `python -B scripts/run_eval.py benchmark-build --benchmark-profile p008 --profile smoke --audit`
  - 进程持续约 6 分钟无终端输出
  - `lsof` 显示 Python 进程卡在一个对外 `443` 连接上
  - 为避免继续空耗，已手动停止，退出码 `143`

## review-diff 结论

- 在本轮 review 范围内，确认存在一个**真实 correctness 回归**：
  - temporal conflict 的历史兼容分支过宽，导致非触发阶段被当作 trigger
- 该问题已修复并补上回归测试
- 修复后，未再发现新的分层反转、重复实现或明显类型边界问题

## 剩余风险 / 后续建议

- `benchmark-build p008 smoke` 仍需在网络 / LLM 调用链路稳定时再补跑一次，当前只能给出“尝试过但被外部阻塞”的结论
- `tests/evaluation/test_compiled_workload.py` 目前需要显式带 `PYTHONPATH=.` 才能在当前环境运行；这属于测试入口问题，后续可单独整理

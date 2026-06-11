# Reasoning Replay Fallback Cleanup

## 承接关系

- 前序 handoff：
  [`2026-03-27-2038-reasoning-truth-pack-test-handoff.md`](2026-03-27-2038-reasoning-truth-pack-test-handoff.md)
- 本说明新增内容：
  前序文档主要停在 bug 定位和修复建议；本说明补的是“本轮实际完成的 fallback 清理、对应测试、以及一条未完成 CLI smoke 的状态说明”。

## 本次任务摘要

用户要求：

1. 修掉 reasoning replay 中 binding payload fallback 抢跑、把 raw evidence IDs 注入 user-side truth 的 bug
2. 顺便清理这条链上最脏的 fallback

本轮实际完成的是：

- 修复 `resolve_ground_truth_for_user()` 中 reasoning payload 抢跑
- 清理 reviewer 侧同类 reasoning payload fallback
- 把 reasoning live 文案从旧的“超类别”措辞收拢到现在的 `label` 语义
- 补三组针对 resolver / pipeline / reviewer 的回归测试

## 改动文件

- `miletalk/evaluation/testchain/resolver.py`
- `miletalk/evaluation/agents/reviewer.py`
- `tests/evaluation/test_compiled_workload.py`
- `tests/generateScript/test_memory_update_pipeline.py`
- `tests/generateScript/test_memory_update_reviewer.py`

## 关键修改

### 1. 不再让 reasoning binding payload 抢跑 user-side truth

在 `miletalk/evaluation/testchain/resolver.py` 中：

- reasoning 分支现在只在 `AnswerStore` 里存在 live `PreferenceReasoningAnswer` 时返回 truth summary
- 如果 replay 模式下没有 live reasoning answer，明确返回 `None`
- 这样 `SessionRunnerMixin._detect_trigger_and_accumulate()` 就会自然回退到已有的 `CompiledAnswerSpec` 路径

结果：

- `confirmed_memories` 不再吃到 `IDs: reasoning_music_...`
- reasoning replay 的 user prompt 不再被内部 evidence IDs 污染

### 2. reviewer 不再从 reasoning binding payload 直接拼 ground truth

在 `miletalk/evaluation/agents/reviewer.py` 中：

- reasoning ground truth 现在优先读 `AnswerStore`
- 如果 live reasoning answer 缺失，直接返回 `None`
- 后续由 reviewer 现有的 compiled-spec fallback 接手

结果：

- reviewer 输入里不再出现 `线索 evidence IDs: ...`
- replay 模式下 reviewer 和 user-side truth 的回退语义更一致

### 3. 兼容字段仍保留，但不再把旧措辞往外扩散

本轮没有删除：

- `expected_super_category`
- `selected_topic_ids`

这些兼容字段仍保留在模型 / payload / workload 里，避免打破已有 bundle 读取。

但本轮已经避免继续在新渲染文案里强化旧语义：

- user-side reasoning summary 改成“线索 -> 更偏向某个 label”
- reviewer 说明改成“期望标签”，不再强调“超类别”

## 验证

### 已运行

- `PYTHONPATH=. pytest -q tests/evaluation/test_compiled_workload.py tests/generateScript/test_memory_update_pipeline.py tests/generateScript/test_memory_update_reviewer.py tests/evaluation/test_scoring.py`
  - 结果：`80 passed`
- `ReadLints`
  - 目标文件：
    - `miletalk/evaluation/testchain/resolver.py`
    - `miletalk/evaluation/agents/reviewer.py`
    - `tests/evaluation/test_compiled_workload.py`
    - `tests/generateScript/test_memory_update_pipeline.py`
    - `tests/generateScript/test_memory_update_reviewer.py`
  - 结果：无新增 lints

### 新增/覆盖到的关键测试点

- `tests/evaluation/test_compiled_workload.py`
  - reasoning 缺少 live answer 时，`resolve_ground_truth_for_user()` 不再从 binding payload 生成 user truth
- `tests/generateScript/test_memory_update_pipeline.py`
  - reasoning trigger 在 replay 下会让 `confirmed_memories` 使用 compiled spec summary，而不是 payload IDs
- `tests/generateScript/test_memory_update_reviewer.py`
  - reviewer 在 reasoning replay 下优先使用 compiled spec ground truth，不再显示 evidence IDs

### 未完成

- `PYTHONPATH=. python scripts/run_eval.py benchmark-replay --workload output/workloads/2026-03-27-20-00-29/replay_probe_reasoning_music/workload.json --assistant-type carmenta`
  - 我重新启动过一条 probe replay，输出目录是 `output/runs/2026-03-27-21-25-26`
  - 这条 run 停留在初始化后的极早期，没有推进到可验证 reasoning trigger 的阶段，我随后手动停止了它
  - 因此这条 CLI smoke **不能**当成“本轮 replay 已经完整通过”的证据

## review-diff 结论

- 结论：本轮 diff 没发现新的 correctness 或 layering 问题
- 这次清理是“删掉 reasoning payload fallback 的抢跑路径”，不是再引入一套新的 fallback
- `resolver.py` / `reviewer.py` 原本就存在 replay compiled-spec fallback，本轮只是把 reasoning 分支改成与既有主路径对齐
- 没有新增模型，也没有新增跨层依赖

## 剩余风险 / 后续建议

- 这次只清了 reasoning 这条链上最脏的 payload fallback，没有顺手扩大到其他 memory 类型
- `expected_super_category` / `selected_topic_ids` 这些兼容字段仍在，短期内仍会继续出现在 workload/payload/schema 中
- 如果后续还要继续“去 fallback 化”，优先检查：
  - `miletalk/evaluation/testchain/resolver.py`
  - `miletalk/evaluation/agents/reviewer.py`
  - `miletalk/presentation/workload_report.py`
  看哪些地方还在对外暴露旧字段名或 raw IDs

## 下一位接手人建议顺序

1. 先读：
   - 本文件
   - `docs/agent_updates/2026-03-27-2038-reasoning-truth-pack-test-handoff.md`
2. 先看代码：
   - `miletalk/evaluation/testchain/resolver.py`
   - `miletalk/evaluation/agents/reviewer.py`
   - `miletalk/evaluation/pipeline/session_runner.py`
3. 先跑：
   - `PYTHONPATH=. pytest -q tests/evaluation/test_compiled_workload.py tests/generateScript/test_memory_update_pipeline.py tests/generateScript/test_memory_update_reviewer.py tests/evaluation/test_scoring.py`
4. 如果要继续补 CLI 证据，优先重跑：
   - `PYTHONPATH=. python scripts/run_eval.py benchmark-replay --workload output/workloads/2026-03-27-20-00-29/replay_probe_reasoning_music/workload.json --assistant-type carmenta`
5. 本轮不要盲信的产物：
   - `output/runs/2026-03-27-21-25-26`
   - 这条 run 是我中途停止的初始化卡住样本，只能证明“命令启动过”，不能证明 replay correctness

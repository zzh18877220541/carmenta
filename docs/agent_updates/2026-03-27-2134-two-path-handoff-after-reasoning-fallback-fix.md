# Two-Path Handoff After Reasoning Fallback Fix

## 承接关系

- 前序 handoff：
  [`2026-03-27-2129-reasoning-replay-fallback-cleanup.md`](2026-03-27-2129-reasoning-replay-fallback-cleanup.md)
- 本说明新增内容：
  前序文档已经记录“这次具体改了什么”；本说明补的是“当时讨论的两条路径分别是什么、哪条已经做完、另一条还要不要做，以及下一步到底该继续收当前线还是另开新路径”。

## 当时的两条路径

我在接到 `reasoning replay fallback` 这个问题后，实际上给过两条后续路线：

### 路径 1：最短路径修 bug

目标：

- 不再让 reasoning replay 的 binding payload fallback 抢跑
- 不再把 raw evidence IDs 注入 `confirmed_memories`
- 用最小代码改动把 user-side truth 和 reviewer truth 都拉回 compiled-spec 主路径

落点：

- `miletalk/evaluation/testchain/resolver.py`
- `miletalk/evaluation/pipeline/session_runner.py`
- `miletalk/evaluation/agents/reviewer.py`
- 最近的 replay / resolver / reviewer 测试

特点：

- 短路径
- correctness first
- 不试图一次性清完整个仓库的 fallback

### 路径 2：继续纯探索消费端边界

目标：

- 不急着改代码
- 继续系统梳理 `reviewer / scoring / presentation` 三个消费端
- 识别 reasoning truth 现在到底在哪些地方还在混用：
  - compiled spec
  - AnswerStore
  - binding payload
  - legacy 兼容字段

落点：

- `miletalk/evaluation/agents/reviewer.py`
- `miletalk/evaluation/scoring.py`
- `miletalk/presentation/workload_report.py`
- 相关报告/展示测试

特点：

- 更像架构梳理和后续 cleanup 预研
- 不是当时那个 user-side IDs 泄露 bug 的最短阻断修法

## 已完成的是哪一条

已经完成的是：

- **路径 1：最短路径修 bug**

没有继续做的是：

- **路径 2：消费端边界深挖**

## 路径 1 已经做了什么

### 代码侧

- 在 `miletalk/evaluation/testchain/resolver.py` 中：
  - reasoning 分支不再从 binding payload 拼 user-side truth
  - replay 下如果没有 live `PreferenceReasoningAnswer`，直接返回 `None`
  - 让 `session_runner` 现有的 compiled-spec fallback 自然接手
- 在 `miletalk/evaluation/agents/reviewer.py` 中：
  - reasoning ground truth 不再从 payload 直接拼 reviewer 输入
  - replay 下缺 live answer 时直接回退到 compiled spec
- 把 reasoning 文案从旧的“超类别”措辞，收拢到了当前 `label` 语义

### 测试侧

补了三类回归：

- resolver 级
  - reasoning replay 缺少 live answer 时，`resolve_ground_truth_for_user()` 不再从 payload 生成 user truth
- pipeline 级
  - `confirmed_memories` 不再混入 `IDs: reasoning_...`
- reviewer 级
  - reviewer 在 replay 下优先吃 compiled spec，不再显示 raw evidence IDs

已跑验证：

- `PYTHONPATH=. pytest -q tests/evaluation/test_compiled_workload.py tests/generateScript/test_memory_update_pipeline.py tests/generateScript/test_memory_update_reviewer.py tests/evaluation/test_scoring.py`
- 结果：`80 passed`

## 路径 2 现在还需要做吗

### 如果目标只是“修掉这次 bug”

**不需要立刻做。**

原因：

- 本次最核心的 correctness 问题已经被路径 1 阻断
- user-side truth 和 reviewer truth 这两个最敏感入口已经不再让 reasoning payload 抢跑
- 继续开路径 2，不会改变“这个 bug 现在是否已修复”的结论

### 如果目标升级成“系统性清理 fallback / 兼容脏口径”

**那路径 2 值得做，但它已经不是 bugfix 收尾，而是新的 cleanup 任务。**

路径 2 真正要解决的是：

- `presentation` 层是否还在对外展示旧字段名或 raw IDs
- `scoring` / `report` / `reporting` 是否还残留旧命名或兼容口径
- reasoning 兼容字段：
  - `expected_super_category`
  - `selected_topic_ids`
  是否还能继续删、继续内收，还是暂时必须保留

也就是说：

- 路径 2 不是“必须马上接着做”的尾巴
- 路径 2 更像“开一条新的去 fallback 化清理线”

## 我对下一步的建议

### 建议结论

**优先继续收当前工作，不建议立刻开新路径。**

理由：

1. 路径 1 已经把最关键的 correctness 问题修掉了
2. 现有单测已经覆盖到 resolver / pipeline / reviewer / scoring
3. 当前更缺的是一条更有价值的 replay 级证据，而不是继续扩 scope
4. 如果现在马上切路径 2，很容易把这次“修 bug”任务变成“顺手做仓库级 cleanup”，范围会失控

### 当前线还剩什么可收

如果还要继续收当前线，优先级建议是：

1. 补一条更可信的 replay 级验证
   - 重点不是长跑完整 scoring
   - 而是拿到 reasoning trigger 附近的真实 user/reviewer 产物，确认没有 raw evidence IDs
2. 再决定是否要把这次改动提交/归档
   - 当前我没有提交 git commit
3. 如果用户继续强调“我讨厌 fallback”，再单独开新任务做路径 2

### 什么时候才该开路径 2

只有在下面任一条件成立时，再开：

- 用户明确说要“继续清 fallback”
- 需要系统梳理 `reviewer / scoring / presentation` 剩余兼容口径
- 需要评估 reasoning 兼容字段能不能进一步内收或删除

否则，不建议现在立刻开。

## 当前状态判断

### 可以认为已经完成的部分

- 路径 1 的目标已经完成
- reasoning replay 的 payload 抢跑 bug 已修
- user-side / reviewer-side 最脏的 reasoning payload fallback 已清
- 最近的核心测试已经通过

### 还没有完全签字的部分

- 没有拿到一条高质量、直达 reasoning trigger 的 replay CLI 证据
- `output/runs/2026-03-27-21-25-26` 是一条我手动停止的初始化卡住样本，不能当最终通过证据

## 下一位接手人建议顺序

1. 先读：
   - 本文件
   - `docs/agent_updates/2026-03-27-2129-reasoning-replay-fallback-cleanup.md`
   - `docs/agent_updates/2026-03-27-2038-reasoning-truth-pack-test-handoff.md`
2. 先确认当前目标：
   - 如果你要的是“确认 bug 已修”，继续收当前线
   - 如果你要的是“系统清 fallback”，那是新路径，不是当前线的尾巴
3. 先跑：
   - `PYTHONPATH=. pytest -q tests/evaluation/test_compiled_workload.py tests/generateScript/test_memory_update_pipeline.py tests/generateScript/test_memory_update_reviewer.py tests/evaluation/test_scoring.py`
4. 如果继续收当前线，优先补：
   - 一条更短、更可观测的 replay 级 reasoning 证据
5. 如果另开路径 2，优先看：
   - `miletalk/evaluation/agents/reviewer.py`
   - `miletalk/evaluation/scoring.py`
   - `miletalk/presentation/workload_report.py`
6. 当前不要盲信的产物：
   - `output/runs/2026-03-27-21-25-26`
   - 这条 run 只说明命令启动过，不说明 replay correctness 已经完整验证

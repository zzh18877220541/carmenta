# Workload Test Build Chain Audit

## 接收到的调研任务

用户要求重新完整运行一次 `build workload test`，并检查生成产物里的所有记忆链条和记忆类型，判断是否还有不合理之处。

## 任务目的

- 用最新代码重新生成 `test` profile workload。
- 对 `test_chains`、`answer_specs`、session stages、stage 前缀和各记忆类型分布做二次审查。
- 找出 auditor 通过后仍可能影响运行时、评分或人工质检的问题。

## 最终给到的结果

本次 `benchmark_build --profile test --audit` 运行成功，内置 auditor `passed: true`。二次审查发现 3 个需要优先处理的问题：

1. `scene_temporal_conflict_maintenance` 的 schedule recall session 缺 `schedule_recall:` 触发 stage。
2. 两条 navigation recall 仍使用占位符目的地和占位符时间表达，`NavigationSchedule` 没有被填充到 ready 状态。
3. 3 条 avoidance 有 stage 和 answer spec，但没有进入 `test_chains`。

另有一个已知问题：`coverage_targets.yaml` 仍用旧 `procedural_recall` case type，导致 auditor 报 coverage gap。

## 调研范围

- 生成命令：
  - `PYTHONPATH=. python scripts/benchmark_build.py --benchmark-profile p001 --profile test --audit`
- 生成产物：
  - `output/workloads/2026-06-29-23-40-02/workload.json`
  - `output/workloads/2026-06-29-23-40-02/auditor_report.json`
  - `output/workloads/2026-06-29-23-40-02/workload.html`
- 检查对象：
  - 26 个 sessions
  - 35 条 `test_chains`
  - 74 条 `answer_specs`
  - stage 前缀分布与链路节点引用

## 关键信息与依据

### 构建与 auditor

- build 成功，输出目录：`output/workloads/2026-06-29-23-40-02/`
- auditor 结果：`passed: true`
- answer specs 总数：74
- capability 分布：
  - preference: 54
  - memory: 4
  - procedural: 8
  - avoidance: 3
  - navigation: 2
  - reasoning: 3
- auditor coverage gap：
  - `case_type:procedural_recall` required=1 actual=0
  - 当前产物实际使用 `procedural_recall_explicit` / `procedural_recall_implicit`。

### 链条分布

`test_chains` 分布：

- `preference_recall`: 23
- `procedural_recall_explicit`: 3
- `procedural_recall_implicit`: 1
- `procedural_update`: 1
- `reasoning`: 3
- `schedule_recall`: 2
- `navigation_recall`: 2

`answer_specs` 分布（按 kind / inferred lifecycle）：

- preference setup: 31
- preference recall: 23
- procedural setup: 3
- procedural recall: 4
- memory_update update: 1
- schedule setup: 2
- schedule recall: 2
- reasoning recall: 3
- navigation recall: 2
- avoidance: 3

### 已通过的合理性检查

- 23 条 preference 链路均满足 setup session 早于 recall session。
- 3 条 procedural explicit 链路均满足 setup 早于 recall。
- `procedural_recall_implicit` 位于 s23 第一句：`procedural_recall_implicit: You tell Mibi you're heading to the office now.`
- procedural update 位于 explicit recall 和 implicit recall 之后。
- 2 条 `PreSchedule` 都有 `schedule_setup:`：
  - s5 `temporal_car_maintenance`
  - s10 `train_pickup_person`
- 3 条 reasoning 链路的 evidence setup 均早于对应 reasoning recall；没有同一 reasoning chain 在 recall session 之后追加 evidence 的问题。
- 所有 `test_chains` node 的 `answer_spec_id` 都能在 `answer_specs` 中找到。
- preference / procedural / schedule chain node 的 `topic_id` 都能在对应 session topics 中找到。

## 发现的问题

### 1. 时间冲突 schedule recall 缺触发 stage

问题：

- `schedule-recall-02eb35fa` 链路为：
  - setup: s5 `temporal_car_maintenance`
  - recall: s16 `temporal_car_maintenance`
- s16 是 `memory` / `scene_temporal_conflict_maintenance` / `Schedule Conflict - Car Service`。
- s16 的 9 个 stages 中没有任何 `schedule_recall:`。
- s16 第一条 stage 是 `You ask Mibi to save a contact.`，最后一条是 `You're almost at random. You ask Mibi to help you find parking.`

依据：

- `docs/PROMPT_ROUTING.md` 明确写着时间冲突场景也保留 `schedule_recall:`。
- `miletalk/evaluation/testchain/resolver.py` 对 legacy temporal conflict 会把首个无前缀 stage 当作触发 stage；本次首个 stage 是普通工具请求，语义上不是冲突触发。

影响：

- runtime 可能把普通 `add_contact` stage 当作 schedule recall trigger。
- user-sim 不会自然提出“我有个和保养冲突的安排”。
- reviewer / scoring 虽有 answer spec，但触发语义错误，C2 时间冲突 case 失真。

建议：

- 修 `_normalize_schedule_recall_stage()` 的 temporal 分支：时间冲突场景不能直接 return；缺 `schedule_recall:` 时应插入一条带冲突语义的触发 stage。
- 同时把 destination 为 `random` 的 temporal scenario 渲染修掉，避免出现 `You're almost at random`。

### 2. navigation recall 仍未填充真实目的地和时间

问题：

- s21 / s26 都是 `Navigation Recall`。
- 两个 opening stage 都仍是：
  - `The user asks to go to the [place the user names] they visited [the time the user names]...`
- 两个 closing stage 仍包含中文占位符：
  - `You're almost at 某地点. You ask Mibi to help you find parking.`
- `NavigationSchedule` 字段仍是：
  - `destination: null`
  - `actual_time_expression: null`
  - `actual_date: null`
  - `is_ready: false`
- 对应 `NavigationAnswerSpec.destination` 被 fallback 成 `某地点`。

影响：

- navigation recall 的用户触发句没有真实可执行目的地。
- answer spec 也没有真实目的地，无法验证“根据历史导航到正确地点”。
- `correct=True` 的 s26 仍没有 actual date / destination，说明当前 build 没有把 `pre_link_number` 指向的历史 navigation fact 回填给 schedule。

建议：

- 在 Stage 3 前或 screenwriter navigation 分支里，根据 `pre_link_number` 和已有 canonical navigation facts 填充 `NavigationSchedule.destination` / `actual_date` / `actual_time_expression` / `is_ready`。
- `_build_navigation_scenario()` 还需要同时替换英文模板里的 `[place the user names]` / `[the time the user names]` 占位符；当前只替换中文占位符。

### 3. avoidance 有 spec/stage，但没有进入 test_chains

问题：

- 产物中有 3 条 `avoidance:` stage：
  - s7.4
  - s9.4
  - s23.2
- 产物中有 3 条 avoidance answer spec。
- 但 `test_chains` 里没有任何 `avoidance` chain。
- 二次检查结果：`specs not in nodes` 正好是 3 条 avoidance spec。

可能原因：

- `TestCaseAllocator._allocate_avoidance()` 创建 `TestAssignment` 时没有设置 `lifecycle_stage`。
- `_node_stage_for_assignment()` 对 `lifecycle_stage is None` 返回 `None`，导致 `_append_test_node()` 跳过该 node。

影响：

- auditor 通过是因为 answer spec / stage 仍存在。
- 依赖 `test_chains` 的正式 case 组织、HTML 链路展示或聚合评分可能漏掉 avoidance。

建议：

- 给 avoidance assignment 设置一个稳定 lifecycle stage，例如 `recall` 或 `trigger`，并让 `test_chains` 正常物化 avoidance node。
- 同步检查 builder 的 Additional Test Chains 表和 scoring case 聚合。

### 4. coverage target 仍有 case type 命名漂移

问题：

- auditor 报 `case_type:procedural_recall` gap。
- 当前实际 case type 已拆成：
  - `procedural_recall_explicit`
  - `procedural_recall_implicit`

影响：

- audit summary 会持续出现 gap，即使 procedural explicit/implicit 已生成。

建议：

- 更新 `coverage_targets.yaml`，用 explicit / implicit 两个目标替代旧 `procedural_recall`。

### 5. procedural update carrier 语义偏弱

现象：

- `proc_setup_morning` 的 update 在 s25 `Residential Parking` 中出现：
  - `procedural_update: You tell Mibi your morning routine has changed...`

判断：

- 这不一定是功能 bug，用户晚上在家附近更新明早流程是可解释的。
- 但如果后续要提升 workload 自然度，procedural update 最好绑定到更贴近该流程的 scenario，例如通勤前、通勤中或明确的 routine update carrier。

## 结论

本次 build test 主链路能跑通，pre schedule setup 和 procedural implicit opening 修复有效。当前最不合理的地方集中在 3 类：

1. `schedule_recall` 的 temporal conflict recall stage 缺失，且 destination 出现 `random`。
2. `navigation_recall` 没有完成历史目的地回填，stage 和 spec 都含占位符。
3. `avoidance` 没有进入 `test_chains`，链路组织不完整。

这些问题都在 auditor 通过后仍会影响运行时语义或评分组织，优先级高于一般文案自然度问题。

## 可借鉴点

- 二次审查应继续保留“spec 与 stage 前缀数量对齐”检查；本次直接定位到 schedule recall 缺前缀。
- navigation recall 需要单独检查 `destination` / `actual_date` / `is_ready`，内置 auditor 当前没有拦住占位符。
- avoidance 需要检查 `answer_specs` 是否都能回连到 `test_chains` node。

## 风险或不确定项

- 本次没有修改代码，只记录问题。
- `output/workloads/2026-06-29-23-40-02/` 是验证样本，不能作为正式 benchmark 数据。
- `.env`、既有未提交实现改动、`草稿.md` 等本地状态未处理。

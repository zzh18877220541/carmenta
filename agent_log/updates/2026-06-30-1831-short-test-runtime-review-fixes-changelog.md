# Short Test Runtime Review Fixes

## 接收到的任务

用户要求把真实 run `output/runs/2026-06-30-17-19-45/` 当成完整内容逐轮审查对话，继续找 benchmark 侧 bug，并一并修复。用户同时强调：本项目做 benchmark，本轮不优化被测 assistant，只保证 user-simulator、reviewer、score 与报告链路正确。

## 最终实现的结果

完成对 `2026-06-30-17-19-45` 的完整产物审查，并修复本轮确认的 benchmark 侧问题：

- compact multi-primary scoring 现在按 primary binding / test chain case type 派生 capability，avoidance / procedural_update / reasoning 不会被 session scenario 统一压到 C2。
- compact multi-primary 的 `content_tags`、`difficulty_tags` 和 `scoring_dimensions` 现在按 case 粒度派生，避免 schedule、reasoning、avoidance 被同 session 的 navigation/procedural trigger 污染成 `action_required`。
- reasoning 的 user-simulator / reviewer frozen truth 会把 supporting evidence canonical 文本一起渲染，避免用户模拟器否认自己已 setup 的 NBA highlights、pickup games、Curry 等证据。
- User prompt 明确：assistant 提到的细节若出现在 `ground_truth_summary`，用户模拟器必须视为自己说过。
- `reviews.json > overall_statistics.memory_success_rates` 支持从 session 内 `case_scores` 逐 case 聚合，覆盖 navigation / preference_update / procedural_update / reasoning 等 compact buckets。
- `read_latest_message` 世界知识工具读取 `user_profile`，提示词禁止编造与档案冲突的 spouse / child / parent-child sender。
- 电话工具接受英文虚拟本地号码，并把 contacts 默认路径修到项目级 `data/runtime/contacts.json`，保存前自动创建 runtime 目录。
- runtime review metadata 保留 `primary_capabilities` / `primary_case_types` 多值列表，同时保留旧单值字段兼容。

## 承接关系

- 前序任务记录：`agent_log/updates/2026-06-30-1653-short-test-runtime-replay-changelog.md`
- 本记录在前序“short-test runtime 可完整跑通但 scoring 覆盖和工具环境有问题”的基础上，继续审查后一个真实 run `2026-06-30-17-19-45`，把可归因到 benchmark harness 的问题落成代码、prompt、文档和测试修复。

## 本轮审查范围

- 真实 run：`output/runs/2026-06-30-17-19-45/`
- 对应 workload：`output/workloads/2026-06-30-16-03-54/workload.json`
- 核查文件：
  - `conversation.json`
  - `reviews.json`
  - `case_scores.json`
  - `scoring_report.json`
  - `run_manifest.json`
  - `user_profile.json`

逐轮结论：

- Session 1 / 2 暴露了 `read_latest_message` 编造 wife/mom sender，以及 reminder 工具不可用时 assistant 的错误尝试；前者属 benchmark 世界知识生成问题，已修。后者属被测 assistant 或工具集缺口，本轮保留给评分暴露。
- Session 3 的 `make_phone_call` 暴露 `555-0198` 被非法拒绝，以及联系人保存路径指向 `miletalk/data/runtime/contacts.json`；两者均已修。
- Session 4 的 sports reasoning 中，assistant 提到 NBA highlights、Curry、pickup games，这些证据在 Session 3 确实由用户 setup；旧 user-simulator / reviewer 因 frozen truth 只给 label 而误判为幻觉，已修为传入 supporting evidence 文本。
- Session 5 暴露 navigation recall 错地点、film/TV reasoning 错偏好、avoidance 正确拒答；assistant 错误保留在评分中。旧 scoring 把 avoidance / procedural_update / film_tv reasoning 错映射到 C2，已修。

## 修改的具体内容

- `miletalk/evaluation/review/scoring.py`
  - case type → capability 优先级提升到 scenario capability 之前。
  - 同一 session 多个 primary binding 时逐 binding 生成 `ScoreableCase`。
  - per-case review 只消费对应 trigger turn。
  - 新增 case type → content/action/implicit tag 规则，防止 compact session 标签和维度串扰。
- `miletalk/evaluation/cases/resolver.py`
  - `render_spec_truth_for_user(..., compiled_specs=...)` 支持 reasoning spec 回连 supporting `PreferenceAnswerSpec` 并渲染 evidence 文本。
- `miletalk/evaluation/runtime/session_runner.py`
  - user-simulator trigger feedback 调用 compiled-spec truth 时传入完整 compiled specs。
  - session 初始化向工具世界上下文注入 `user_profile`。
- `miletalk/evaluation/review/reviewer.py`
  - reviewer compiled-spec ground truth 同样传入完整 compiled specs。
- `miletalk/evaluation/runtime/orchestrator.py`
  - review metadata 增加 `case_ids`、`primary_capabilities`、`primary_case_types` 和逐 case `case_scores`。
- `miletalk/presentation/output_manager.py`
  - `memory_success_rates` 优先从 `case_scores` 逐 case 聚合，并补齐 compact case buckets。
- `miletalk/environment/tools/context.py`
  - 世界上下文保存 user profile。
  - 电话号码校验接受 7-15 位虚拟号码。
  - contacts 路径改为 `miletalk.configs.RUNTIME_DIR / "contacts.json"`，保存前创建目录。
- `miletalk/environment/tools/communication.py`
  - `read_latest_message` 调用 world knowledge 时传入 user profile。
- `miletalk/environment/external_world.py`
  - world knowledge prompt 参数包含 user profile。
- `prompts/en/User/user_standard.md`、`prompts/en/User/user_pre.md`
  - 约束 setup hint 与 verified memory feedback。
- `prompts/en/WorldKnowledge/read_latest_message.md`
  - 要求 sender 与 user profile 兼容。
- `docs/EVALUATION_SYSTEM.md`、`docs/PROMPT_ROUTING.md`、`docs/ARCHITECTURE.md`
  - 同步 frozen truth、multi-primary scoring、review/report 聚合和 prompt 行为事实。
- `tests/README.md`
  - 同步新增和变更的测试清单。

## 验证方式

已运行：

```bash
python -m py_compile miletalk/evaluation/review/scoring.py miletalk/environment/tools/context.py miletalk/evaluation/cases/resolver.py miletalk/evaluation/runtime/session_runner.py miletalk/evaluation/review/reviewer.py miletalk/evaluation/runtime/orchestrator.py miletalk/presentation/output_manager.py miletalk/environment/tools/communication.py miletalk/environment/external_world.py

PYTHONPATH=. pytest -q tests/evaluation/test_scoring.py tests/presentation/test_reporting.py tests/core/test_shared_tools_validation.py tests/evaluation/test_static_data_contracts.py tests/generateScript/test_memory_update_pipeline.py tests/generateScript/test_memory_update_reviewer.py tests/evaluation/test_compiled_workload.py tests/evaluation/test_workload_bundle.py

git diff --check -- miletalk/evaluation/review/scoring.py miletalk/environment/tools/context.py tests/evaluation/test_scoring.py tests/core/test_shared_tools_validation.py tests/README.md docs/EVALUATION_SYSTEM.md miletalk/evaluation/cases/resolver.py miletalk/evaluation/runtime/session_runner.py miletalk/evaluation/review/reviewer.py miletalk/evaluation/runtime/orchestrator.py miletalk/presentation/output_manager.py miletalk/environment/tools/communication.py miletalk/environment/external_world.py prompts/en/User/user_standard.md prompts/en/User/user_pre.md prompts/en/WorldKnowledge/read_latest_message.md
```

结果：

- `py_compile` 通过。
- pytest 合并近邻套件：`164 passed`。
- `git diff --check` 通过。
- 对 `2026-06-30-17-19-45` 离线重算当前评分后：
  - `case_count = 10`
  - capability 分布：C1=2、C2=1、C3=1、C4=3、C5=2、C7=1
  - `missing_capabilities = ["C6"]`
  - response_type 分桶：`text_only=6`、`action_required=4`

## review-diff 结论

- 没有发现仍需本轮继续修的 correctness 问题。
- 长文件仍然存在：`output_manager.py` 1021 行、`resolver.py` 924 行、`scoring.py` 872 行、`session_runner.py` 815 行、`reviewer.py` 781 行、`orchestrator.py` 679 行。它们大多是前序结构现状；本轮改动集中在已有职责内，未建议在这个 bugfix 中拆文件。
- 已处理一处重复逻辑：`_infer_primary_case_type_from_bindings()` 收敛为调用单 binding helper，避免 case type 分支重复维护。
- 新增 contacts 路径逻辑复用 `miletalk.configs.RUNTIME_DIR`，没有引入新的路径实现。

## 剩余风险或未完成项

- `short-test` workload 本身没有 C6 proactive service case；当前离线重算只剩 C6 缺失，这是 workload coverage 事实，scoring 已正确暴露。
- Session 2 reminder 相关错误、Session 5 navigation 错地点、assistant 记忆/工具错误仍保留为被测 assistant 暴露问题，本轮没有优化 assistant。
- 曾启动的 `output/runs/2026-06-30-18-05-03/` replay 已被中断，不能当作完整验证依据。
- 本轮没有重跑完整 benchmark replay；原因是 replay 成本高，用户要求优先审旧 run。替代验证为旧 run 离线重算 + 近邻测试。
- 工作区仍有大量前序重构与未跟踪文件，不要把所有 dirty diff 都归入本轮修复。

## 下一位接手人建议顺序

1. 先读本记录和 `agent_log/updates/2026-06-30-1653-short-test-runtime-replay-changelog.md`。
2. 首先用离线重算脚本确认 `2026-06-30-17-19-45` 当前评分分布只缺 C6。
3. 若继续修 runtime，优先看 `miletalk/evaluation/runtime/session_runner.py`、`miletalk/evaluation/review/reviewer.py`、`miletalk/evaluation/review/scoring.py`、`miletalk/presentation/output_manager.py`。
4. 若要验证真实 replay，请新开完整 run；不要信任已中断的 `output/runs/2026-06-30-18-05-03/`。
5. 若要补 C6，需要回到 workload build / allocator 增加 proactive service case，不能靠 scoring 伪造覆盖。

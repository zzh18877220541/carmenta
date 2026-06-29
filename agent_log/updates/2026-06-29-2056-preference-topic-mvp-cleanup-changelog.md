# Preference Topic MVP Cleanup

## 接收到的任务

用户要求把 `data/preference_topic.yaml` 收敛到 MVP 字段：删除 preference 的 fallback 渲染逻辑、删除 `linked_recall_topic` 冗余字段、删除静态 `is_unlocked` 等运行态字段，并把 `reasoning_group` 相关内容迁移到 reasoning 自己的静态来源。

## 最终实现的结果

- `data/preference_topic.yaml` 只保留普通 preference topic；每条 topic 保留 `category`、`answer_kind`、`user_line`、`update_user_line`、可选 `expected_action` / `requires`，recall 子项只保留 `id` 和 `user_line`。
- `preference` stage 渲染删除 name fallback；setup / recall / update 缺 `user_line` 直接 fail-fast。
- C4 reasoning label 留在 `data/benchmark/reasoning_taxonomy.yaml`；setup evidence/topic 蓝图拆到 `data/reasoning_topic.yaml`，并通过 `build_reasoning_evidence_topic()` 合成可渲染 setup evidence。
- 删除未调用的旧 `create_preference_reasoning_group()`，调度入口统一走 `_plan_reasoning_case()`。
- 相关测试和 `docs/ARCHITECTURE.md` 已同步当前静态数据边界。

## 承接关系

- 相关历史记录：[2026-03-27 reasoning truth pack handoff](agent_log/updates/2026-03-27-2038-reasoning-truth-pack-test-handoff.md)
- 本记录补充：把当时仍遗留在 preference 静态数据和测试夹具中的 reasoning evidence 迁移到独立 reasoning topic 口径，taxonomy 只保留 domain/label。

## 修改计划

1. 收敛 preference topic YAML 字段和模型字段。
2. 删除 preference fallback 台词，改为 `user_line` 必填。
3. 将 reasoning evidence/topic 生成改到 `reasoning_topic.yaml`，保留 `reasoning_taxonomy.yaml` 作为 domain/label taxonomy。
4. 更新测试和 canonical 文档。
5. 跑近邻测试、workload round-trip、benchmark build smoke。

## 修改的具体内容

- `miletalk/core/models.py`：`PreferenceTopic` 移除 `reasoning_group` / `reasoning_super_category`，新增 `category` / `answer_kind`。
- `miletalk/registry.py`：静态 preference runtime state 字段剥离 `is_unlocked`。
- `miletalk/evaluation/workload_build/screenwriter.py`：preference setup / recall / update 统一要求 `topic.user_line`。
- `data/reasoning_topic.yaml`：新增 18 条 reasoning setup evidence 蓝图，每条绑定 `domain_id` / `label_id` / `user_line` / `canonical_value`。
- `data/benchmark/reasoning_taxonomy.yaml`：删除 `evidence_pool`，只保留 domain/label。
- `miletalk/evaluation/benchmark/profile_truth_pack.py`：新增 `ReasoningTopicCatalog` 与 `build_reasoning_evidence_topic()`，统一 catalog evidence 到 setup topic 的转换。
- `miletalk/evaluation/workload_build/scheduler.py`：reasoning groups 从 taxonomy + reasoning topic catalog 构造，删除旧 preference reasoning group planner。
- `miletalk/evaluation/workload_build/testcase_allocator.py`：reasoning setup evidence 使用 reasoning topic catalog，普通 preference catalog 不再按 `reasoning_group` 过滤。
- `miletalk/evaluation/testchain/topic_lifecycle.py`：recall/update/verify 合成 topic 继承 `category` / `answer_kind` / `expected_action` / `requires`。
- `data/benchmark/preference_answers.yaml`：删除旧 `pref_reasoning_*` answer block。
- `tests/`：新增/更新字段锁定、stage fail-fast、reasoning topic/taxonomy 分离、presentation fixture 等测试。
- `docs/ARCHITECTURE.md`、`docs/EVALUATION_SYSTEM.md`：说明 preference topic 只承载普通偏好蓝图，reasoning label 与 setup evidence 分别由 taxonomy/topic 文件维护。

## 验证方式

- `PYTHONPATH=. pytest tests/evaluation/test_benchmark_answer_bank.py tests/evaluation/test_compiled_workload.py tests/evaluation/test_testcase_allocator.py tests/generateScript/test_test_stage_render.py tests/generateScript/test_test_stages_assembly.py tests/generateScript/test_memory_update_models.py tests/generateScript/test_schedule_packages.py tests/presentation/test_workload_report.py -q`
- `PYTHONPATH=. python scripts/benchmark_build.py --benchmark-profile p001 --profile smoke --audit`
- `PYTHONPATH=. python - <<'PY' ...` registry/taxonomy/catalog smoke：确认 preference topics/blueprints 为 24/24，`pref_reasoning_topics` 为空，reasoning domains 为 `film_tv` / `music` / `sports`，reasoning topics 为 18 条。

## 验证或测试结果

- 近邻测试：`128 passed in 0.95s`
- benchmark build smoke：通过，生成 workload 并通过 BenchmarkAuditor；本次 smoke 覆盖到 reasoning setup + reasoning recall，输出 evidence topic ID 为 `reasoning_*`。
- 初次按旧文档入口跑 `scripts/run_eval.py benchmark-build ...` 时，脚本提示入口已拆分；随后按提示改用 `scripts/benchmark_build.py` 通过。

## Review-Diff 结论

- 已删除未调用的旧 `create_preference_reasoning_group()`，避免和 `_plan_reasoning_case()` 双实现。
- 已把 scheduler / allocator 中重复的 reasoning evidence topic 合成逻辑收口到 `profile_truth_pack.py`。
- 长文件 `scheduler.py`、`testcase_allocator.py`、`screenwriter.py` 仍超过 600 行，但本次改动在既有职责内，没有新增跨层依赖或新的拆分边界。

## 剩余风险或未完成项

- `ReasoningTopic` / `ReasoningAnswerSpec` 仍保留 `reasoning_group`、`selected_topic_ids`、`expected_super_category` 等兼容字段，用于旧 workload / 旧 payload 读取，不再作为 preference 静态数据来源。
- `data/runtime_*` 下仍有历史运行快照引用旧 `pref_reasoning_*` topic，本轮未删除这些运行态样本，因为它们不是 benchmark build 的静态权威来源。
- `docs/TESTING_GUIDE.md` 仍描述 `run_eval.py` 为统一入口，但当前脚本提示入口已经拆分；本轮只记录该发现，未扩大到 CLI 文档迁移。

## 下一位接手人建议顺序

1. 先读 `data/preference_topic.yaml`、`data/reasoning_topic.yaml`、`data/benchmark/reasoning_taxonomy.yaml`、`miletalk/evaluation/benchmark/profile_truth_pack.py`。
2. 再跑 `PYTHONPATH=. pytest tests/evaluation/test_benchmark_answer_bank.py tests/evaluation/test_testcase_allocator.py tests/generateScript/test_test_stage_render.py -q`。
3. 如果继续清理 compatibility 字段，优先评估旧 workload replay、`ReasoningTopic` / `ReasoningAnswerSpec` round-trip 和 presentation fixture。
4. 不要盲信 `data/runtime_*` 的旧快照；它们包含历史 `pref_reasoning_*`，当前 benchmark build 不再依赖。

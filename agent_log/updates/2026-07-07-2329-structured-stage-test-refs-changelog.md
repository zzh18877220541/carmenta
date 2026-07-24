# Structured stage test refs

- 接收到的任务：用户同意抛弃脆弱的前缀匹配，前缀只用于展示；正式归因改用结构化方案，并要求先搞清楚 binding 逻辑后再实现。
- 最终实现的结果：新增 `Stage.test_refs` / `Turn.stage_test_refs` 作为 stage/turn 到 `TestChain/TestNode` 的结构化归因主路径；runtime、reviewer、user-simulator feedback 和 auditor 均优先使用结构化 refs，前缀只保留为旧 workload fallback。

## 承接关系

- 承接实现记录：`agent_log/updates/2026-07-07-1651-unsupported-realtime-lookup-cleanup-changelog.md`
- 承接调研记录：`agent_log/discovery/2026-07-07-1550-mem0-carmenta-context-diff.md`
- 本记录新增内容：把用户确认的“前缀只展示，正式匹配走结构化数据”落到核心模型、workload build、runtime、reviewer 和 auditor，并补齐回归验证。

## 前续实现工作

- 前序已清理 unsupported realtime lookup 场景，避免把无工具能力场景混入普通记忆测试。
- 前序已把 mem0 改为全量当前 session 历史，同时削减城市/位置进入 LLM 上下文的特权。
- 本轮在这些基础上修正评测归因机制，避免 reviewer / feedback 继续依赖 stage 文本前缀。

## 借鉴的调研成果

- `TestChain/TestNode` 已经是 session 级测试主干，适合作为 case 与 answer spec 的 source of truth。
- 前缀仍有展示价值，但不应承担正式匹配；旧 workload 兼容可以保留前缀 fallback。
- compact benchmark 允许一个 session 内多个 primary trigger，因此 runtime/reviewer 必须按 binding 粒度处理。

## 修改计划

1. 在 core 层增加轻量 `StageTestRef`，只携带定位字段，不泄漏 `case_payload` / `expected_action`。
2. Screenwriter 在生成测试 stage 时挂结构化 ref，compiler 之后回填 `answer_spec_id`。
3. Runtime 复制当前 stage refs 到 user/assistant turn。
4. Reviewer 和 runtime feedback 优先用 `stage_test_refs` 找 primary trigger，旧 workload 才走前缀 fallback。
5. Auditor 校验每个 `TestNode` 在对应 session 的 `Stage.test_refs` 中有唯一落点。
6. 用测试和真实 short-test workload audit 验证。

## 修改的具体内容

- `miletalk/core/testchain_types.py`
  - 新增 `StageTestRef`，字段包括 `test_id`、`role`、`is_primary`、`topic_id`、`payload_kind`、`lifecycle_stage`、`trigger_mode`、`answer_spec_id`。
- `miletalk/core/models.py`
  - `Stage` 新增 `test_refs`。
  - `Turn` 新增 `stage_index`、`stage_test_refs`，并保留 assistant metadata。
- `miletalk/evaluation/workload_build/screenwriter.py`
  - 规则生成测试 stage 时挂 `StageTestRef`。
  - 对 schedule/navigation 这类 native stage 补挂结构化 ref。
- `miletalk/evaluation/cases/resolver.py`
  - 新增 `stage_ref_matches_binding()`、`find_binding_for_stage_ref()`、`sync_stage_test_refs_for_script()`。
  - 匹配时同时比较 `role/is_primary`，避免同一 `test_id` 下误配 binding。
- `miletalk/evaluation/runtime/session_runner.py`
  - user/assistant turn 复制当前 stage refs。
  - trigger feedback 和 setup/update hint 注入优先使用 refs。
- `miletalk/evaluation/review/reviewer.py`
  - `_extract_trigger_turns()` 优先从 `turn.stage_test_refs` 提取 trigger；无 refs 时再使用 legacy 前缀逻辑。
- `miletalk/data_catalog/auditor.py`
  - 新增 `missing_stage_test_ref` / `duplicate_stage_test_ref` hard validation。
- `docs/EVALUATION_SYSTEM.md`
  - 记录 `TestChain/TestNode` 与 `Stage/Turn test_refs` 的职责分层。
- `tests/README.md` 和相关测试
  - 增加 stage refs assembly、reviewer extraction、auditor validation 和 role/is_primary 匹配测试。

## 验证方式

- `PYTHONPATH=. pytest -q tests/generateScript/test_test_stage_render.py tests/generateScript/test_test_stages_assembly.py tests/generateScript/test_memory_update_reviewer.py tests/evaluation/test_benchmark_auditor.py tests/evaluation/test_compiled_workload.py tests/generateScript/test_memory_update_pipeline.py tests/evaluation/test_scoring.py`
- `PYTHONPATH=. pytest -q tests/generateScript/test_test_stages_assembly.py tests/generateScript/test_memory_update_reviewer.py tests/evaluation/test_benchmark_auditor.py tests/evaluation/test_compiled_workload.py tests/generateScript/test_memory_update_pipeline.py tests/evaluation/test_scoring.py`
- `PYTHONPATH=. pytest -q tests/generateScript/test_test_stage_render.py tests/generateScript/test_test_stages_assembly.py`
- `PYTHONPATH=. python scripts/benchmark_build.py --benchmark-profile p001 --profile short-test --audit`
- `git diff --check`

## 验证或测试结果

- 扩展目标测试：159 passed。
- 收紧 `role/is_primary` 后相关回归：144 passed。
- stage render/assembly 局部验证：22 passed。
- short-test benchmark build + auditor：passed。
- 最新 workload：`output/workloads/2026-07-07-23-29-20/workload.json`。
- `git diff --check`：通过。

## Review-diff 结论

- 当前结构化归因链路没有发现阻断问题。
- `screenwriter.py`、`session_runner.py`、`reviewer.py`、`auditor.py` 都超过 600 行，但本轮改动只是在既有职责内接线结构化 ref；拆分会扩大无关重构面，暂不建议在本轮做。
- 新增 `StageTestRef` 与旧 `SessionTestBinding` 有字段重叠，但职责不同：前者是 stage/turn 级定位引用，后者是 session 级 binding 兼容壳。当前保留重叠可降低迁移风险。
- `answer_flag` 仍在 reviewer/HTML 里作为旧字段存在；本轮没有删除。后续可以单独清理 `Turn.answer`、reviewer 输出里的 `answer_flag` 和 HTML badge。

## 剩余风险或未完成项

- 旧 workload 仍依赖前缀 fallback；删除 fallback 需要先确认不再需要 replay 历史产物。
- `answer_flag` 删除尚未做，不能把本轮结构化 refs 视为旧字段清理完成。
- 本轮验证覆盖 workload build/audit 和 reviewer/runtime 单元路径，尚未基于最新 workload 跑完整 mem0/full-context/RAG 正式评分。

## 下一位接手人建议顺序

1. 先读本记录、`docs/EVALUATION_SYSTEM.md` 的 Primary Binding 小节，以及 `miletalk/evaluation/cases/resolver.py` 的 stage ref 匹配函数。
2. 第一条验证命令建议跑：`PYTHONPATH=. pytest -q tests/generateScript/test_test_stages_assembly.py tests/generateScript/test_memory_update_reviewer.py tests/evaluation/test_benchmark_auditor.py`。
3. 若继续做 `answer_flag` 清理，先用 `rg -n "answer_flag|Turn\\.answer|answer=True|answer=False"` 找全依赖，再决定 reviewer prompt、HTML report 和 legacy run 兼容怎么处理。
4. 若开始正式 mem0/RAG/full-context 评分，优先使用本轮最新通过 auditor 的 workload：`output/workloads/2026-07-07-23-29-20/workload.json`。
5. `.env` 含 mem0 key，不能打印 diff 或提交 secret。

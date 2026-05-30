# Phase3 Runtime Recall Unification

## 任务摘要

- 请求：开始 phase3，把 runtime / reviewer / scoring 主路径统一到 recall，不再在新逻辑里继续扩展 verify。
- 范围约束：本次不处理 avoidance 泄露，也不处理 weekday-template 的容量失败。

## 本次改动文件

- `miletalk/evaluation/testchain/resolver.py`
- `miletalk/evaluation/testchain/registry.py`
- `miletalk/evaluation/pipeline/orchestrator.py`
- `miletalk/evaluation/agents/reviewer.py`
- `miletalk/evaluation/scoring.py`
- `tests/generateScript/test_memory_update_answer_store.py`
- `tests/generateScript/test_memory_update_reviewer.py`
- `tests/evaluation/test_scoring.py`
- `tests/evaluation/test_compiled_workload.py`
- `docs/ARCHITECTURE.md`
- `docs/EVALUATION_SYSTEM.md`
- `docs/PROMPT_ROUTING.md`

## 关键变更

- `resolver.py`
  - 新增 `test_chains` 运行时 registry。
  - 支持从 `test_chains` 为 replay script 派生 compat bindings。
  - `determine_trigger_type()` 优先按 chain `case_type` 判断 update / recall。
  - `find_compiled_spec_for_script()` 在 post-update recall 场景下优先回链到 update spec。
  - `render_spec_truth_for_user()` 允许 `memory_update` spec 在 recall 语义下渲染“当前值 / 当前流程”。
  - `resolve_ground_truth_for_user()` 对 update-followup recall 使用版本感知 truth，而不是普通 recall truth。
- `orchestrator.py`
  - replay 加载 workload 时恢复 `test_chains` registry。
  - 每个 script materialize 后都会从 `test_chains` 派生 compat bindings，供未迁移模块继续工作。
- `reviewer.py`
  - preference / procedural 的 post-update recall 不再落回普通 recall truth，而是走版本感知 truth。
- `scoring.py`
  - `primary_case_type` 优先按 chain `case_type` 推断。
  - `verify_mode` 不再依赖 `_verify` 话题后缀作为主来源；post-update recall / post-update2 recall 分别映射 `u1` / `u2`。
- 测试
  - 旧 `memory_update_verify` 主路径测试已改成 recall 语义。
  - 新增了 post-update recall 直接回链到 update spec 的断言。

## 已做验证

- `ReadLints`：改动代码与文档均无诊断问题
- `PYTHONPATH=. pytest -q tests/generateScript/test_memory_update_answer_store.py tests/generateScript/test_memory_update_reviewer.py tests/evaluation/test_scoring.py tests/generateScript/test_memory_update_pipeline.py tests/evaluation/test_compiled_workload.py`
- `PYTHONPATH=. pytest -q tests/core/test_testchain_v2_contracts.py tests/evaluation/test_testcase_allocator.py tests/generateScript/test_memory_update_answer_store.py tests/generateScript/test_memory_update_reviewer.py tests/evaluation/test_scoring.py tests/generateScript/test_memory_update_pipeline.py tests/evaluation/test_compiled_workload.py tests/core/test_prompt_contracts.py`
- 结果：`94 passed`

## Review-diff 结论

- Phase3 已把“更新后的检查点在新主路径里一律叫 recall”这件事贯通到 resolver / reviewer / scoring。
- `test_chains + answer_specs` 现在不再只是 build/export 事实，也进入了 replay 消费路径。
- 未发现需要立即返工的高风险正确性问题。

## 剩余风险 / 后续

- `resolver.py`、`reviewer.py`、`scoring.py`、`orchestrator.py` 仍然偏长，且带有迁移期 compat 逻辑；phase4 删除 legacy 路径时适合顺手拆分。
- 旧 `memory_update_verify` / `lifecycle_stage="verify"` 兼容分支尚未完全删除，只是已退居非主路径。
- avoidance 泄露与 benchmark-build 容量失败仍在，本次按要求未处理。

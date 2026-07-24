# Independent Oracle Assistant

- 接收到的任务：用户要求直接增加一个 `oracle` assistant，不从 Carmenta 做分支。
- 最终实现的结果：新增独立 `oracle` assistant type；runtime 仅在 `assistant_type == "oracle"` 时向 `AssistantContext.metadata` 注入当前 case 的 compiled ground truth；普通助手不收到 oracle truth。

## 前续实现工作

- 承接本轮调研 `agent_log/discovery/2026-07-07-1509-carmenta-oracle-status.md`：确认当前 Carmenta 不是 oracle，gold truth 只进入 user-sim/reviewer 路径。
- 本次实现把 oracle 做成独立 baseline，避免污染 Carmenta 含义。

## 借鉴的调研成果

- 使用 compiled answer specs 作为 oracle truth 源。
- 避免复用 `confirmed_memories`，因为该字段属于 user-sim feedback / setup hint 机制。

## 修改计划

1. 注册独立 `oracle` assistant type。
2. 新增不继承 Carmenta 的 `OracleAssistant`。
3. runtime 为 oracle 构造当前 case truth metadata。
4. 增加 TDD 测试并同步测试索引和配置文档。

## 修改的具体内容

- 新增 `miletalk/assistants/oracle/assistant.py` 与 `miletalk/assistants/oracle/__init__.py`。
- `miletalk/assistants/registry.py` 注册 `AssistantType.ORACLE`，CLI 可见类型名为 `oracle`。
- `miletalk/assistants/__init__.py` 支持 `create_assistant(AssistantType.ORACLE)`。
- `miletalk/evaluation/runtime/orchestrator.py` 新增 `_build_oracle_metadata()`，基于当前 script primary bindings 和 compiled specs 渲染 `oracle_ground_truth`。
- `tests/core/test_assistant_registry.py` 覆盖独立 oracle 创建。
- `tests/generateScript/test_memory_update_pipeline.py` 覆盖 oracle-only truth 注入，普通助手不泄漏。
- `tests/README.md` 与 `docs/CONFIGURATION_GUIDE.md` 同步新增 `oracle` 说明。

## 验证方式

- `pytest tests/core/test_assistant_registry.py -q`
- `pytest tests/generateScript/test_memory_update_pipeline.py::test_pipeline_injects_current_case_truth_for_oracle_only -q`
- `pytest tests/generateScript/test_memory_update_pipeline.py::test_pipeline_injects_procedural_truth_into_recall_context_from_compiled_spec tests/generateScript/test_memory_update_pipeline.py::test_pipeline_replay_injects_supporting_setup_spec_hint tests/generateScript/test_memory_update_pipeline.py::test_assistant_response_metadata_is_preserved_on_turn -q`
- `pytest tests/cli/test_run_all_cli.py::TestIndividualScriptsHelp::test_eval_workload_help tests/cli/test_run_all_cli.py::TestIndividualScriptsHelp::test_benchmark_replay_help tests/cli/test_run_all_cli.py::TestIndividualScriptsHelp::test_batch_eval_help -q`
- `python -m py_compile miletalk/assistants/oracle/assistant.py miletalk/assistants/registry.py miletalk/assistants/__init__.py miletalk/evaluation/runtime/orchestrator.py`
- `git diff --check -- <oracle-related files>`
- 手动确认 `python scripts/eval_workload.py --help | rg "oracle|assistant-type"` 显示 `oracle`。

## 验证或测试结果

- 注册表测试：8 passed。
- oracle metadata 目标测试：1 passed。
- runtime 近邻测试：3 passed。
- CLI help 测试：3 passed。
- `py_compile`、`git diff --check` 均通过。

## Review-diff 结论

- 本次新增文件较小；`orchestrator.py` 和 `test_memory_update_pipeline.py` 已超过 600 行，但本次只新增窄范围 helper 与测试，不在本任务中拆分，避免混入无关重构。
- 没发现 oracle 逻辑重复实现；它复用现有 `find_compiled_spec_for_binding()` 与 `render_spec_truth_for_user()`。

## 剩余风险或未完成项

- 当前 oracle 粒度是 `current_case_truth`，不会暴露全 workload 未来答案。若需要 full-workload oracle，应新增明确类型或模式，避免混淆。
- OracleAssistant 当前直接输出 truth 文本，不做工具调用；它适合作为 recall/truth upper bound，不适合作为动作策略上界。

## 下一位接手人建议顺序

1. 先读 `miletalk/assistants/oracle/assistant.py` 和 `EvaluationPipeline._build_oracle_metadata()`。
2. 再跑 `pytest tests/core/test_assistant_registry.py -q` 和 oracle metadata 目标测试。
3. 如要扩展到 full-workload oracle，先决定是否新建 `oracle_full`，不要复用当前 `oracle` 语义。
4. 工作区还有多处用户/前序未提交改动，不要盲目回滚。

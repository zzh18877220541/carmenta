# Workload Build Nonblocking Cleanup

## 接收到的任务

用户确认 `origin_type: random` 没问题，要求把其它 workload build 非阻塞项继续处理掉。

## 最终实现的结果

- 保留 `origin_type: random` 作为“任意当前位置出发”的合法设计行为。
- `script.log` 改为 build 侧延迟写入，并按 session id 顺序记录；最新产物 `output/workloads/2026-06-30-10-15-14/script.log` 已验证为 `Script #1` 到 `Script #27` 顺序。
- `builder.py` 从 760 行降到 415 行；navigation recall fill 抽到 `navigation_fill.py`，console 渲染抽到 `build_console.py`。
- 最新完整 test build：`output/workloads/2026-06-30-10-15-14/workload.json`。
- 官方 auditor 通过，`total specs: 79`。
- 自定义语义审计通过：`semantic problems: 0`，`navigation problems: 0`，79 个 `answer_specs` 全部由 `test_chains` 节点引用。

## 承接关系

- 前序实现：[Workload Build Semantic Audit Fix](2026-06-30-0030-workload-build-semantic-audit-changelog.md)
- 本记录补充：前序记录中剩余的 `script.log` 批次顺序和 `builder.py` 长文件非阻塞项；`random` 按用户意见保留。

## 修改的具体内容

- `miletalk/evaluation/workload_build/builder.py`
  - 取消 `_handle_session_result()` 中的即时 `output_manager.log_script()`。
  - 收集已完成的 `Script` 对象，在 build 收尾 `finally` 中通过 `_log_scripts_in_session_order()` 按 session id 写入 `script.log`。
  - 使用 `navigation_fill.fill_navigation_schedules_from_facts()` 和 `extract_nav_fact_to_value()`。
  - 使用 `build_console` 中的 console 渲染 helper。
- `miletalk/evaluation/workload_build/navigation_fill.py`
  - 承载 navigation recall 的 build-time fact 筛选、correct/incorrect 时间填充和 nav fact 提取。
- `miletalk/evaluation/workload_build/build_console.py`
  - 承载 skeleton tree、allocator table 和 stage prefix 高亮渲染。
- `tests/evaluation/test_compiled_workload.py`
  - navigation fill 测试导入新模块。
  - 新增 `test_log_scripts_in_session_order_sorts_completed_scripts` 锁定日志顺序。
- `tests/generateScript/test_stage_highlight.py`
  - stage prefix 高亮测试改为从 `build_console.py` 导入。
- 文档与索引
  - `docs/ARCHITECTURE.md` 记录 `navigation_fill.py` 和 `script.log` session 顺序契约。
  - `docs/AGENT_WORKFLOW.md` 的 workload 路由表加入 `navigation_fill.py`。
  - `tests/README.md` 加入新的日志顺序测试条目。

## 验证方式

- `python -m py_compile miletalk/evaluation/workload_build/builder.py miletalk/evaluation/workload_build/build_console.py miletalk/evaluation/workload_build/navigation_fill.py`
- `PYTHONPATH=. pytest tests/evaluation/test_compiled_workload.py tests/generateScript/test_stage_highlight.py -q`
- `PYTHONPATH=. pytest tests/generateScript/test_schedule_packages.py tests/evaluation/test_testcase_allocator.py tests/evaluation/test_compiled_workload.py tests/generateScript/test_memory_update_pipeline.py tests/core/test_sandbox_map.py tests/generateScript/test_stage_highlight.py -q`
- `PYTHONPATH=. python scripts/benchmark_build.py --benchmark-profile p001 --profile test --audit`
- `PYTHONPATH=. python scripts/benchmark_audit.py --workload output/workloads/2026-06-30-10-15-14/workload.json`
- `rg -n "^Script #" output/workloads/2026-06-30-10-15-14/script.log`
- 自定义 JSON 语义审计：检查 pre/memory 前缀、implicit opening、placeholder、stage location/coordinates、answer spec 链接、navigation correct/incorrect 时间与落点。
- `git diff --check`

## 验证或测试结果

- 编译检查：通过。
- 近邻测试：`42 passed`。
- 目标测试：`109 passed`。
- 完整 build：通过，输出 `output/workloads/2026-06-30-10-15-14/`。
- BenchmarkAuditor：通过，`total specs: 79`。
- `script.log` 顺序：`Script #1` 到 `Script #27`。
- 自定义语义审计：`semantic problems: 0`，`navigation problems: 0`。
- `git diff --check`：通过。

## Review-Diff 结论

- 文件长度：本次新增/主要重构文件均低于 600 行；`builder.py` 415 行、`build_console.py` 217 行、`navigation_fill.py` 154 行。`tests/evaluation/test_compiled_workload.py` 仍是既有长测试文件，本次只沿用其 workload round-trip 分组补充一个近邻断言，后续可单独拆测试文件。
- 模块耦合：新增依赖仍在 `evaluation/workload_build` 内部；`build_console.py` 继续复用既有 `presentation._console` 输出路径，没有引入新的反向依赖。
- 模型简化：没有新增 Pydantic/dataclass 字段。
- 冗余逻辑：navigation 时间表达继续复用 `scheduler.navigation_time_expression_for_link()`；未发现新增重复实现。
- 兼容风险：移除了 builder 内部 navigation fill 私有 helper 的实现体，当前仓库调用方已切到 `navigation_fill.py`；外部若依赖 builder 下划线私有函数，需要改用新模块。

## 剩余风险或未完成项

- `origin_type: random` 保留为合法设计行为；它仍会出现在 JSON 中，但 stage location 已解析到具体 POI。
- `tests/evaluation/test_compiled_workload.py` 仍偏长，属于测试组织技术债，不影响本次行为。
- 本次没有创建 commit，也没有处理 `.env`、`草稿.md` 等无关本地改动。

## 下一位接手人建议顺序

1. 先读 `docs/ARCHITECTURE.md` 的 Build 阶段契约，再看 `miletalk/evaluation/workload_build/builder.py`、`navigation_fill.py`、`build_console.py`。
2. 若继续验证 workload 语义，优先运行 `PYTHONPATH=. python scripts/benchmark_audit.py --workload output/workloads/2026-06-30-10-15-14/workload.json`，再复用本记录的自定义 JSON 审计。
3. 若要继续降技术债，优先拆 `tests/evaluation/test_compiled_workload.py`，不要动 `.env` 或未跟踪 `草稿.md`。
4. 不要把 `origin_type: random` 当作 unresolved destination；它是任意当前位置起点。

# Retire WorldKnowledge Tool Generator

## 接收到的任务

用户要求继续解决本轮 subagent / 前序审查提出的问题，重点是取缔 WorldAgent 的剩余职责：工具返回值逐个规则化，环境描述与无必要旁路已删除。

## 最终实现的结果

- `query_traffic`、`get_weather`、`ip_location`、`express_tracking`、`read_latest_message` 全部改为 deterministic 沙盒规则生成。
- 删除 legacy `miletalk/environment/external_world.py`。
- 清空 `prompts/en/WorldKnowledge/*.md`，不再保留 WorldKnowledge prompt。
- `.env` 修正了 `GROK` 行后面误拼接的重复 `API_KEY` 片段，dotenv 不再报警；当前有效 key 未回显。

## 前续实现工作

- 承接 `agent_log/discovery/2026-06-30-2034-world-agent-role-audit.md`。
- 承接 `agent_log/updates/2026-06-30-2048-remove-world-agent-surfaces-changelog.md`，上一轮已删除 runtime 环境描述、`take_picture` 和 `world_fixtures`。

## 承接关系

- 前序任务记录：`agent_log/updates/2026-06-30-2048-remove-world-agent-surfaces-changelog.md`
- 本记录新增内容：把前序记录中剩余的 5 个 legacy LLM-backed tool-result generator 全部迁移为 deterministic 沙盒规则，并删除 legacy WorldKnowledge 模块本体。

## 修改计划

1. 保留现有红灯测试，确认剩余工具仍走 LLM 且输出不确定。
2. 在工具实现层替换 WorldKnowledge 调用。
3. 删除 WorldKnowledge prompt 和 legacy agent 文件。
4. 更新测试索引和任务记录。
5. 跑近邻测试、smoke build，并采样真实工具输出。

## 修改的具体内容

- `miletalk/environment/tools/navigation.py`
  - `query_traffic`：优先使用当前 route roads；显式 road_name 直接生成该道路路况；无 route 时生成 `{City} Sandbox ...` 虚构道路。
  - `get_weather`：按城市、日期和 forecast_type 生成 current/daily/hourly 天气结构。
  - `ip_location`：私网返回 LAN；公网返回 `SyntheticNet`、沙盒城市和虚构 ISP。
  - `express_tracking`：返回虚构承运商、虚构 hub 和按当前时间推导的追踪轨迹。
- `miletalk/environment/tools/deterministic_results.py`
  - 新增稳定 hash helper 和上述环境查询工具的 deterministic 规则生成函数。
- `miletalk/environment/tools/communication.py`
  - `read_latest_message` 改为 profile-safe 中性 sender，避免 single/no children 档案出现 spouse/child/parent 类关系。
- `miletalk/environment/tools/context.py`
  - 删除 `_get_world_knowledge_agent()` 和模块级 `_world_knowledge_agent`。
- `miletalk/environment/tools/catalog.py`
  - 工具分类说明从 WorldKnowledge 改为 sandbox environment query。
- `tests/README.md`
  - 追加 5 个工具确定性测试条目，并替换旧 prompt 兼容测试条目。

## 验证方式

- 红灯确认：
  - `PYTHONPATH=. pytest -q tests/core/test_shared_tools_validation.py::test_query_traffic_road_name_is_deterministic_without_world_agent ... tests/evaluation/test_static_data_contracts.py::test_world_knowledge_prompt_directory_is_retired`
  - 修改前结果：`7 failed`，耗时 `36.18s`。
- 定向转绿：
  - 同一组测试修改后结果：`7 passed in 0.12s`。
- 近邻 pytest：
  - `PYTHONPATH=. pytest -q tests/core/test_shared_tools_validation.py tests/evaluation/test_static_data_contracts.py`
  - 结果：`53 passed in 0.34s`。
- 扩展近邻回归：
  - `PYTHONPATH=. pytest -q tests/core/test_shared_tools_validation.py tests/evaluation/test_static_data_contracts.py tests/evaluation/test_workload_bundle.py tests/presentation/test_workload_report.py tests/generateScript/test_memory_update_pipeline.py`
  - 结果：`95 passed in 0.80s`。
- py_compile：
  - `python -m py_compile miletalk/environment/tools/navigation.py miletalk/environment/tools/communication.py miletalk/environment/tools/context.py miletalk/environment/tools/catalog.py miletalk/environment/tools/deterministic_results.py`
  - 结果：通过。
- benchmark smoke build：
  - `PYTHONPATH=. python scripts/benchmark_build.py --benchmark-profile p001 --profile smoke --audit`
  - 结果：通过，最新产物 `output/workloads/2026-06-30-21-19-33/workload.json`。
- 产物残留检查：
  - `rg "WorldKnowledge|external_world|world_fixtures|environment_description|take_picture|World Fixtures" output/workloads/2026-06-30-21-19-33/workload.json output/workloads/2026-06-30-21-19-33/workload.html`
  - 结果：无命中。
- 工具采样：
  - 直接调用 5 个工具，两次同输入结果完全一致。
  - 样例确认：路况使用 `Mosswell Way` / `Bramleigh` 沙盒道路；IP 使用 `SyntheticNet`；快递使用 `MileExpress` 和虚构 hub；消息 sender 为 `Maya Chen` 与 `Bramleigh Property Desk`。

## review-diff 结论

- 已检查本轮改动文件的长度、导入方向、重复实现和 WorldKnowledge 残留。
- 发现 `navigation.py` 已超过 600 行；已把本轮新增的 deterministic 规则抽到 `deterministic_results.py`，避免继续扩大主工具文件。
- `navigation.py` 仍有 894 行，属于既有工具聚合文件偏长问题；本轮不继续拆分 `start_navigation` / POI / history query 旧逻辑，避免扩大改动面。
- 未发现剩余 `external_world` import、`_get_world_knowledge_agent` 调用或 active prompt 依赖。

## 剩余风险或未完成项

- `smoke` profile 本身不保证 coverage 完整，最新 audit 仍有 schedule / navigation / avoidance coverage gaps；这属于 smoke 档设计，不是本轮工具返回值问题。
- 未跑完整 runtime replay；本轮用工具采样和 workload build 验证 WorldKnowledge 移除，真实多 session 对话可在下一轮按 `benchmark_replay --max-sessions` 做更细审查。

## 下一位接手人建议顺序

1. 先读 `miletalk/environment/tools/deterministic_results.py` 和 `tests/core/test_shared_tools_validation.py` 中 5 个 deterministic 工具测试。
2. 首个验证命令建议跑 `PYTHONPATH=. pytest -q tests/core/test_shared_tools_validation.py tests/evaluation/test_static_data_contracts.py`。
3. 若要验证真实 runtime，对最新 workload 用 `PYTHONPATH=. python scripts/benchmark_replay.py --workload output/workloads/2026-06-30-21-19-33/workload.json --assistant-type carmenta --max-sessions 1` 做前缀采样。
4. 不要盲信 `smoke` 的 coverage gaps；它是快速档，覆盖完整性请改跑 `short-test` 或 `test`。
5. 工作区包含大量前序未提交重构和输出产物，继续改动时只处理与当前任务相关的文件。

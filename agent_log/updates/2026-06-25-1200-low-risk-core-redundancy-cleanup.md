# 低风险 core 冗余原地清理（map_types / address_provider）

## 任务摘要

- 接收到的任务：在大重构前先固化未提交改动，然后原地删除已自证冗余的低风险项（不移动文件）。
- 最终实现的结果：
  - 第一步把工作区 49 改动 + 31 新文件固化为 6 个干净逻辑 commit（不含 `.env`）。
  - 第二步删除 `map_types` 的未用路况类型、`address_provider` 的单实现 ABC 与未用方法，并清理过时注释与未用 import。

## 承接关系

- 承接调研记录：`agent_log/discovery/2026-06-24-1658-core-and-frozen-workload-redundancy.md` 第 9、8 项。
- 承接前序实现记录：`agent_log/updates/2026-06-24-1800-output-patches-api-cleanup-changelog.md`（output_patches 已先行清理）。
- 本记录补充实际删除范围、对 codex 建议的修正，以及为何 `map_provider` 不在本步处理。

## 对 codex 建议的核实与修正

- codex 把 `map_provider` thin wrapper 列为"可删/收敛"的低风险项。实测 `get_map_provider` / `is_map_available` 被 11 个文件大量调用（location_planner、navigation_runtime、helpers、profile_generator、tools_navigation、address_provider、tests）。收敛它需要改 11 处 import，属于中风险重构，**本步不处理**。
- codex 建议未用方法"逐步删或转 fixture"。本步逐个用 `rg` 确认零调用后直接删除（`to_full_address` / `Address.to_dict` / `search_poi_candidates` / `AddressProviderInterface`），未保留 fixture。

## 修改的具体内容

- `miletalk/core/map_types.py`
  - 删除 `TrafficRoadInfo`、`TrafficResult` 两个 dataclass（除自身外零引用）。
  - 更新文件头 docstring，移除已过时的"TrafficResult / TrafficRoadInfo 目前仅路况链路使用"。
  - 保留 `List` import（`RouteResult` 仍用）。
- `miletalk/core/address_provider.py`
  - 删除 `AddressProviderInterface` 抽象基类（单实现 `SandboxAddressProvider`）。
  - `SandboxAddressProvider` 不再继承 ABC。
  - 删除 `Address.to_full_address`、`Address.to_dict`（消费方 profile_generator 只用 `to_named_address` / `.name`）。
  - 删除 `SandboxAddressProvider.search_poi_candidates` 及其 docstring 示例（零调用）。
  - 移除 `abc.ABC/abstractmethod` import 与不再使用的 `typing.List` import。
  - 保留 public `get_category_display_name` / `CATEGORY_DISPLAY_NAMES`（public API，未超出已自证冗余边界）。

## 验证或测试结果

- `python -c "from miletalk.core import map_types, address_provider"`：import OK。
- `pytest -q tests/core/`：81 passed。
- `pytest -q tests/world/test_generator.py`：12 passed。
- `pytest -q tests/core/test_sandbox_map.py`：19 passed。
- `rg` 确认被删符号除定义处外无任何引用。

## 已固化的 6 个 commit（第一步产出）

1. `1b9b089` Remove unused legacy JSON-fixing compatibility APIs
2. `ad0f5a2` Split run_eval.py monolith into standalone CLI scripts
3. `99b4b98` Converge truth resolution onto compiled answer specs
4. `cff0378` Add LLM answer generator and Persona-Hub profile seeding
5. `d331cb4` Regenerate benchmark truth pack and world assets
6. `276dc56` Sync docs and agent logs with truth-chain and CLI changes

第二步产出：`9506edf` Drop unused traffic types and address provider abstraction

## 剩余风险或未完成项

- `.env` 仍被 git 跟踪且含真实 key，且在 `.gitignore` 中——需单独 `git rm --cached .env` 并轮换 key（本次完全未碰）。
- pre-existing failure：`tests/evaluation/test_testcase_allocator.py::TestPreferenceRecallAllocation::test_benchmark_profile_allocates_only_answer_backed_preferences` 在本次工作开始前（HEAD~6）即已失败，因 `profile_truth_pack.yaml` 再生成后 `pref_setup_water_brand` 有了 answer backing 而测试预期过时。需独立修测试预期。
- `map_provider` thin wrapper 收敛留待大重构（中风险，需改 11 处 import）。

## 下一位接手人建议顺序

1. 先读本记录与 `agent_log/discovery/2026-06-24-1658-core-and-frozen-workload-redundancy.md`。
2. 验证：`pytest -q tests/core/ tests/world/test_generator.py`。
3. 若继续低风险清理，下一候选是 `core.models` 的旧别名（需先迁移 screenwriter 类型注解）与 `output_patches` 之外的 compat shim。
4. 进入大重构前先处理 `.env` 安全问题与那个过时的 allocator 测试。

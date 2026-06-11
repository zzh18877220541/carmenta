# 车辆状态单独集成

## 接收到的任务

用户要求不要合入完整 `feat/worldbox`，而是把其中车辆状态相关改动单独拆到主分支测试。

## 最终实现的结果

新增 session 级 `VehicleState`，让车辆控制、座椅、音乐和媒体工具在参数校验成功后写入本地车辆状态；`get_system_status` 改为读取该状态。每个 session 初始化时会根据 schedule conditions 重置车辆状态。

## 前续实现工作

- 参考了 `feat/worldbox` 工作树中的车辆状态实现。
- 没有带入地图 sandbox、profile anchor resolver、离线地图 seed 或导航 seam。

## 承接关系

本任务承接当前对话中对 `feat/worldbox` 的拆分决策：先把车辆状态单独落到主线测试，再处理地图 sandbox。当前主分支没有已归档的 WorldBox predecessor note；本记录补充的是车辆状态可独立集成的实现与验证结果。

## 修改计划

- 只摘取车辆状态运行态和必要工具接线。
- 保持地图和导航搜索实现不变。
- 补充车辆状态单元测试和文档索引。

## 修改的具体内容

- 新增 `miletalk/core/vehicle_state.py`。
- `miletalk/core/tools_runtime.py` 维护 session 级车辆状态实例，并暴露 reset / status / navigation status helper。
- `miletalk/core/tools_vehicle.py` 在成功校验后写入车控、座椅、音乐和媒体状态。
- `miletalk/core/tools_navigation.py` 中的 `get_system_status` 改为读取 `VehicleState`。
- `miletalk/evaluation/pipeline/session_runner.py` 在每个 session 开始时初始化车辆状态。
- `miletalk/core/tools_communication.py` 补齐 `order_takeout(options=...)` 兼容，匹配现有共享工具校验。
- 新增 `tests/core/test_vehicle_state.py`。
- 更新 `docs/ARCHITECTURE.md`、`docs/TESTING_GUIDE.md` 和 `docs/CHANGELOG.md`。

## 验证方式

```bash
pytest -q tests/core/test_vehicle_state.py tests/core/test_shared_tools_validation.py tests/evaluation/test_compiled_workload.py tests/generateScript/test_memory_update_pipeline.py
env -u AMAP_API_KEY python scripts/run_eval.py build-workload --profile smoke
```

## 验证结果

- `pytest` 组合验证通过：69 passed。
- 无 `AMAP_API_KEY` 的 workload smoke 通过，输出到 `output/workloads/2026-05-09-15-31-37/workload.json`。

## 剩余风险或未完成项

- 车辆状态当前仍是进程内 session 级状态，不跨 session 或跨用户生命周期持久化。
- `start_navigation` 仍沿用原有导航实现；本分支没有引入 WorldBox 离线地图 sandbox。

## review-diff 结论

- 已检查当前 diff 的文件长度、层级依赖、模型职责、冗余接口和重复实现。
- 删除了未接入真实调用方的未来预留接口，保留当前任务需要的最小车辆状态边界。
- `tools_navigation.py` 和 `session_runner.py` 本身超过 600 行，但本次只做窄接线，不建议在该分支拆文件。

## 下一位接手人建议顺序

1. 先读 `miletalk/core/vehicle_state.py`、`miletalk/core/tools_vehicle.py`、`miletalk/core/tools_navigation.py` 中的 `get_system_status`。
2. 先跑 `pytest -q tests/core/test_vehicle_state.py tests/core/test_shared_tools_validation.py`。
3. 如果继续做地图 sandbox，不要基于本分支假设 `start_navigation` 已经写入 `navigation_status`。
4. 不要把本地未跟踪截图文件纳入提交。

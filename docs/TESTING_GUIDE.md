# MileTalk 测试与验证入口

本文档是静态参考手册，只回答这些问题：

- 现在有哪些测试入口
- 每个命令或套件覆盖什么
- 产物写到哪里
- 出问题时先看什么文件

如果你需要为一次具体改动决定“现在该跑哪些验证”，请执行 `./.cursor/skills/test-changes/SKILL.md`。

当前统一入口是 `scripts/run_eval.py`。
不再使用 `scripts/run_pipeline.py`、`checkpoint`、`rewind`、`live-eval` 或已删除的专项脚本。

---

## 1. CLI 验证入口

### 1.1 只生成 workload

```bash
python scripts/run_eval.py build-workload --profile smoke
```

用途：

- 验证 profile 是否可用
- 验证 workload 三阶段构建是否能跑通
- 验证 `workload.json` / `workload.html` 是否正常生成

### 1.2 基于 workload 回放一个助手

```bash
python scripts/run_eval.py eval --workload output/workloads/<id>/workload.json --assistant-type carmenta
```

用途：

- 验证 workload replay 入口
- 验证 assistant 适配层与 pipeline 执行
- 验证 run 产物写盘

### 1.3 同一 workload 跑多个助手

```bash
python scripts/run_eval.py batch-eval --workload output/workloads/<id>/workload.json --assistants carmenta,mem0
```

用途：

- 验证多助手运行路径
- 验证不同助手的 run 结果是否可并列比较

### 1.4 比较多个 run

```bash
python scripts/run_eval.py compare --runs output/runs/<id1>,output/runs/<id2>
```

用途：

- 验证对比入口是否可用
- 检查 run 汇总与展示链路

### 1.5 生成 benchmark profiles

```bash
python scripts/run_eval.py benchmark-generate-profiles --count 10
```

用途：

- 验证 benchmark profile 生成逻辑
- 检查 `data/benchmark/profiles.yaml` 的追加与编号行为

### 1.6 构建固定 benchmark workload

```bash
python scripts/run_eval.py benchmark-build --benchmark-profile p001 --profile smoke --audit
```

用途：

- 验证固定 benchmark profile 的 workload 生成
- 验证 `weekday-template` 或其他 schedule layout 的展开
- 验证 build 后自动 audit

补充：

- 当前 `smoke` profile 是快速反馈档，优先覆盖 `preference` / `procedural` / `reasoning` 主链路。
- `smoke` 下出现 `coverage gaps` 不一定代表 build 失败；先看 `validation errors` 是否为 0。
- 如果你需要更广 coverage，而不是更快反馈，改用 `--profile test` 或 `--profile production`。

### 1.7 回放 benchmark workload

```bash
python scripts/run_eval.py benchmark-replay --workload output/workloads/<id>/workload.json --assistant-type mem0
```

用途：

- 验证 benchmark replay 路径
- 检查助手在冻结 workload 上的表现

### 1.8 审计 benchmark workload

```bash
python scripts/run_eval.py benchmark-audit --workload output/workloads/<id>/workload.json
```

用途：

- 检查 workload 结构、case 分布和审计输出
- 在不跑 assistant 的情况下验证 benchmark workload

### 1.9 生成离线世界沙盒数据

```bash
python scripts/run_eval.py world-build --city all --seed 42 --sample
```

用途：

- 重新生成所有 14 个城市的合成路网 + POI（写入 `data/world/<slug>/`）
- 单城重生成：`--city 杭州` 或 `--city hangzhou`
- 覆盖现有数据：加 `--force`
- 打印 30 个 POI + 10 个道路样本：加 `--sample`

注意：

- 世界数据已经冻结进 git，**只在改了生成器代码或词库时才需要重生成**。
- 重生成会改变 content hash → 影响所有引用合成地址的 workload；改完务必跑 `benchmark-build` 重新固化 workload。

---

## 2. 常用 `pytest` 套件

### 2.1 CLI 契约

```bash
pytest -q tests/cli/test_run_eval_cli.py
```

覆盖：

- 子命令是否存在
- 必填参数是否正确
- 历史参数是否已经移除

### 2.2 Workload round-trip

```bash
pytest -q tests/evaluation/test_compiled_workload.py
pytest -q tests/evaluation/test_workload_bundle.py
pytest -q tests/evaluation/test_testcase_allocator.py
```

覆盖：

- workload 序列化 / 反序列化
- `test_chains`、`answer_specs` 等冻结结构兼容性
- allocator 的 Stage 2 分配结果与 `test_chains` 物化
- replay 读取冻结产物时的关键字段

### 2.3 Core 工具状态与参数校验

```bash
pytest -q tests/core/test_vehicle_state.py
pytest -q tests/core/test_shared_tools_validation.py
```

覆盖：

- 车辆控制、座椅、音乐和媒体工具是否写入 `VehicleState`
- `get_system_status` 是否读取 session 级车辆状态
- 工具参数校验、错误返回和虚拟工具 API 契约

### 2.4 评分与 case 聚合

```bash
pytest -q tests/evaluation/test_scoring.py
```

覆盖：

- `primary_capability` 与 `primary_case_type` 派生
- `answer_correctness`、`action_correctness`、`proactivity` 映射
- Per-Case、Per-Capability、Overall 的聚合公式
- `coverage_complete`、分桶统计和序列化结果

### 2.5 Weekday-template 调度

```bash
pytest -q tests/evaluation/test_scheduler_weekday_template.py
```

覆盖：

- day / gap / navigation 的模板语义
- benchmark schedule layout 展开行为

### 2.6 Workload 展示与输出契约

```bash
pytest -q tests/presentation/test_workload_report.py
pytest -q tests/presentation/test_output_contract.py
```

覆盖：

- workload HTML / CLI 展示
- `OutputManager` 的目录、文件名和模式约定

### 2.7 Memory update 流程

```bash
pytest -q tests/generateScript/test_memory_update_pipeline.py
```

覆盖：

- answer capture
- memory update
- pipeline 时序

### 2.8 离线世界沙盒

```bash
pytest -q tests/world/ tests/core/test_sandbox_map.py
```

覆盖：

- 世界生成器：确定性（同 seed 双跑 hash 一致）、路网连通性、POI 类型覆盖、名称唯一、anchor manifest 有效
- 沙盒地图客户端：四类查询语义、polyline 采样、跨城路由（合成高速段）、`build_stage_locations_from_route` 兼容、确定性

---

## 3. 输出产物位置

### 3.1 Workload 构建产物

`build-workload` 和 `benchmark-build` 默认写到：

```text
output/workloads/<timestamp>/
```

重点文件：

- `workload.json`
- `workload.html`
- `script.log`

### 3.2 Run 产物

`eval`、`batch-eval`、`benchmark-replay` 默认写到：

```text
output/runs/<timestamp>/
```

重点文件：

- `conversation.json`
- `conversation.html`
- `reviews.json`
- `answers.json`
- `user_profile.json`
- `run_manifest.json`
- `scoring_report.json`
- `case_scores.json`
- `case_annotations.json`
- `script.log`

---

## 4. 常用调试命令

### 4.1 看脚本日志中的关键 stage

```bash
rg "schedule_recall|schedule_setup|preference|avoidance|procedural" output/runs/<timestamp>/script.log
```

### 4.2 看 Reviewer 汇总结果

```bash
python -c "
import json
data = json.load(open('output/runs/<timestamp>/reviews.json'))
print(data.get('overall_statistics', {}))
"
```

### 4.3 看正式评分报告

```bash
python -c "
import json
data = json.load(open('output/runs/<timestamp>/scoring_report.json'))
print(data.get('overall_score'), data.get('coverage_complete'))
"
```

### 4.4 看对话里的 stage 标记

```bash
python -c "
import json
conv = json.load(open('output/runs/<timestamp>/conversation.json'))
for sess in conv['sessions']:
    print('---', sess['id'], '---')
    for turn in sess['turns']:
        print(turn['speaker'], turn.get('stage_description', '(none)')[:80])
"
```

### 4.5 看 answers 快照

```bash
python -c "
import json
answers = json.load(open('output/runs/<timestamp>/answers.json'))
for key, value in answers.items():
    print(key, len(value) if hasattr(value, '__len__') else type(value).__name__)
"
```

---

## 5. 当前测试心智模型

### 5.1 Build 和 Eval 是两个阶段

- `build-workload` / `benchmark-build` 负责生成冻结 workload
- `eval` / `batch-eval` / `benchmark-replay` 负责消费 workload

不要再按旧的“在线随机生成并立即评测”心智理解当前系统。

### 5.2 `reviews.json` 和 `scoring_report.json` 不是一回事

- `reviews.json` 保留 reviewer 的逐 session 输出和 session 级统计
- `scoring_report.json`、`case_scores.json`、`case_annotations.json` 是正式 case 评分产物

### 5.3 `NUMBER_OF_GROUPS` 只限制执行长度

它不决定 workload 构建出来有多少天或多少 schedule。
如果你想改 workload 规模，请去 `miletalk/configs/pipeline.py` 调 profile 字段。

# workload replay 入口去重

接收到的任务：去重 `scripts/benchmark_replay.py` 和 `scripts/eval_workload.py`，保留一个 canonical eval/replay 入口，另一个改成薄兼容 wrapper；不改变 benchmark replay 行为，继续记录 `benchmark_profile_id`、`answer_bank_version`、`run_mode` 或等价 manifest。

最终实现的结果：将 workload eval/replay 的公共 parser、metadata 读取、面板输出和 pipeline 调用收敛到 `scripts/_shared.py`；`scripts/eval_workload.py` 成为普通 workload eval 的薄入口；`scripts/benchmark_replay.py` 保留命令兼容，只传入 `run_mode="benchmark-replay"` 与 benchmark manifest 开关。

## 承接关系

- 无直接实现 handoff。
- 背景参考：`agent_log/discovery/2026-06-24-1721-eval-workload-runtime-organization.md`，其中已记录 eval/replay 都消费 frozen workload，且当前 CLI 入口已拆成独立脚本。

## 前续实现工作

- 当前工作区已有并行 worker 的未提交改动，包括 `tests/cli/test_run_eval_cli.py`、`agent_log/changelog.md` 和多个 `scripts/` 新文件。
- 本轮只在相关脚本和 CLI 测试上叠加去重，不回滚或整理无关改动。

## 借鉴的调研成果

- `WorkloadBundle` 是 build/eval 之间的冻结契约。
- `EvaluationPipeline.run(workload_path)` 已经承担 frozen workload replay 语义。
- benchmark replay 的额外差异只在 CLI 展示和 run manifest 元数据。

## 修改计划

1. 把重复的 workload 路径解析、assistant 解析、`OutputManager` 创建、panel 输出和 `run_pipeline()` 调用抽到共享函数。
2. 让 `benchmark_replay.py` 只保留命令名、帮助文本和 benchmark mode 配置。
3. 补最小 CLI 契约测试，验证 wrapper 继续传递 benchmark manifest 字段。

## 修改的具体内容

- `scripts/_shared.py`
  - 新增 `build_workload_eval_parser()`。
  - 新增 `load_workload_metadata()`。
  - 新增 `run_workload_eval()`，支持普通 `eval` 与 `benchmark-replay` 两种 mode。
- `scripts/eval_workload.py`
  - 改为调用共享 parser 和 `run_workload_eval()`。
- `scripts/benchmark_replay.py`
  - 改为薄 wrapper，调用共享 eval/replay 函数。
  - 继续传 `run_mode="benchmark-replay"`、`include_benchmark_manifest=True`，从 workload metadata 写入 manifest。
- `tests/cli/test_run_eval_cli.py`
  - 增加 `benchmark_replay.py --help` 覆盖。
  - 增加 wrapper 参数转发测试。
  - 增加共享 replay 函数读取 `benchmark_profile_id` / `answer_bank_version` 并传入 pipeline 的测试。
  - 补齐既有 benchmark profile 生成测试的 `persona_hub=False` 参数，适配当前脚本参数契约。

## 验证方式

- `python -m py_compile scripts/_shared.py scripts/eval_workload.py scripts/benchmark_replay.py`
- `pytest -q tests/cli/test_run_eval_cli.py`
- `python scripts/eval_workload.py --help`
- `python scripts/benchmark_replay.py --help`

## 验证或测试结果

- `py_compile` 通过。
- `pytest -q tests/cli/test_run_eval_cli.py`：`16 passed in 1.77s`。
- 两个 `--help` 命令均返回 0，并显示 `--workload` / `--assistant-type`。

## review-diff 结论

- 未发现 high/medium/low 级阻塞问题。
- 文件长度检查通过：`scripts/_shared.py` 357 行，`eval_workload.py` 19 行，`benchmark_replay.py` 36 行，CLI 测试 361 行。
- 无新增模型。
- 新增共享逻辑位于 `scripts/_shared.py`，调用方向仍是 script 层内部复用。
- `benchmark_replay.py` 是有兼容价值的薄 wrapper，建议保留。

## 剩余风险或未完成项

- 本轮没有跑真实 assistant 端到端 replay；验证范围限定为 CLI glue、metadata 传递和脚本语法。
- 文档中 `scripts/run_eval.py` 仍有既有漂移描述。本轮没有改变 CLI 对外事实，因此没有扩大为文档入口迁移。
- 工作区存在其他 worker 的未提交/未跟踪改动，不应把本记录视为全仓干净状态证明。

## 下一位接手人建议顺序

1. 先读 `scripts/_shared.py` 中 `run_workload_eval()` 和 `scripts/benchmark_replay.py`。
2. 首先运行 `pytest -q tests/cli/test_run_eval_cli.py`，确认 CLI glue 仍绿。
3. 如果要提升 replay 置信度，再选一个已有 frozen workload 跑 `python scripts/benchmark_replay.py --workload <path> --assistant-type <type>`。
4. 不要盲信当前 `docs/ARCHITECTURE.md` / `docs/CONFIGURATION_GUIDE.md` 里的 `run_eval.py` 统一入口说法；那是既有文档漂移，需单独收口。

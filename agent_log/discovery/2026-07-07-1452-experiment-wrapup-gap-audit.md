# Experiment wrap-up gap audit

- 接收到的调研任务：用户想对当前项目做一次小收束，暂定使用 mem0、full-context、RAG 得到一个结果，并询问目前还差什么；用户强调主要担心 bug，而不是能否跑起来。
- 任务目的：判断当前仓库离一组可信 baseline 结果还差哪些验证、修复或重跑，重点识别会污染结论的 bug 风险。
- 最终给到的结果：当前缺口集中在可评分产物与结果可信性，而不是 baseline 类型注册；本地没有 mem0 / RAG / fullcontext 的当前可评分 run，旧 carmenta run 也受 workload format 与评分覆盖问题限制，不能直接作为当前代码的结果依据。

## 调研范围

- 门禁与工作流：`docs/README.md`、`docs/AGENT_WORKFLOW.md`、`agent_log/discovery.md`。
- 最近产物：`output/workloads/`、`output/runs/`。
- baseline 接入：`miletalk/assistants/registry.py`、`miletalk/assistants/__init__.py`、`miletalk/assistants/generic/adapter.py`、`miletalk/assistants/mem0/server.py`、`miletalk/assistants/rag/server.py`、`miletalk/assistants/fullcontext/server.py`。
- runtime 与评分：`scripts/_shared.py`、`scripts/benchmark_replay.py`、`scripts/benchmark_rescore.py`、`miletalk/evaluation/runtime/orchestrator.py`、`miletalk/evaluation/runtime/session_runner.py`、`miletalk/evaluation/review/scoring.py`。
- 近邻测试：`tests/core/test_assistant_registry.py`、`tests/cli/test_run_all_cli.py`、`tests/evaluation/test_scoring.py`。

## 关键信息与依据

1. baseline 类型注册存在，但本地没有三条 baseline 的当前结果。
   - `registry.py` 注册了 `mem0`、`rag`、`fullcontext`，并配置了本地 server、端口和 auto-launch。
   - `output/runs/*/run_manifest.json` 当前全部是 `assistant_type=carmenta`，没有 mem0 / rag / fullcontext 的 run manifest。

2. 最近可用完整 replay 仍是 carmenta short-test。
   - `2026-06-30-17-19-45` 有 conversation、reviews、case_scores、scoring_report。
   - 该报告 `total_cases=10`，`overall_score=null`，缺 `C3/C6/C7`。
   - `2026-07-07-14-48-55` 只有 `script.log`、`token_usage.log`、`user_profile.json`，缺 `run_manifest.json`、conversation、review、scoring，像是中途失败或未走完整输出链路。

3. 旧产物不能直接用当前代码离线复核。
   - `python scripts/benchmark_rescore.py --run output/runs/2026-06-30-17-19-45 --workload output/workloads/2026-06-30-16-03-54/workload.json --output-dir ...` 失败。
   - 报错：`Unsupported workload format version '2.0'. Expected '2.1'. Legacy bundles are not supported.`
   - 结论：要么重新生成当前格式 workload 并重跑，要么先做 workload 2.0 -> 2.1 迁移/兼容；否则旧 run 不能当作当前评分逻辑依据。

4. 评分覆盖仍是可信结果的硬门槛。
   - 本地所有 `scoring_report.json` 的 `overall_score` 都是 `null`。
   - 6 月 30 日最佳 run 仍缺 `C3/C6/C7`，后续两个 run `total_cases=0`。
   - 如果论文/汇报只需要小收束，可以先报告 per-capability/per-case 结果；如果要 overall，则必须先让 workload 与 scoring 覆盖所有 C1-C7。

5. baseline server 的核心风险在状态与协议边界。
   - `GenericAPIAdapter.reset_user_data("all")` 会在 workload 开始前清理外部助手状态，这是必要的。
   - `/session/start` 没有传 `current_time`，RAG/fullcontext 的 session separator 时间可能用真实当前时间兜底；对记忆内容影响有限，但会污染日志与时间可复现性。
   - `mem0` 使用远端 Mem0 `MemoryClient`，依赖 `MEM0_API_KEY`，其 reset/search/add 失败会降级成无记忆但不中断；这会产生“跑完但实际不是 mem0”的结果风险。
   - RAG embedding 默认走 OpenAI-compatible embedding，若 embedding 配置不可用，server 可能启动失败或检索空；需要 health/capabilities 后再跑。

6. 近邻静态测试通过。
   - `pytest tests/core/test_assistant_registry.py tests/cli/test_run_all_cli.py tests/evaluation/test_scoring.py -q`：`67 passed`。
   - 说明注册、CLI help、当前评分单测没有明显红灯；这不能替代端到端 baseline replay。

## 结论

当前小收束最短路径不是继续补新 baseline，而是做一组“同 workload、同 reviewer、同 scoring”的重新生成与重跑：

1. 重新生成当前格式 `short-test` 或更小但覆盖 C1-C7 的 workload，并通过 auditor。
2. 先跑 carmenta 作为 sanity baseline，确认 conversation/reviews/case_scores/scoring_report 完整，且 `total_cases` 与 `answer_specs/test_chains` 对齐。
3. 再跑 `fullcontext`、`rag`、`mem0`，每条 run 都检查 reset、health/capabilities、conversation 完整性、review error、case coverage、工具调用分类。
4. 若只要一个“当前阶段结果”，优先报告 per-case/per-capability，不要用 `overall_score`，除非 coverage_complete 为 true。

## 可借鉴点

- `short-test` 适合作为收束用高密度小样本，但旧的 `2026-06-30-16-03-54` workload 已因 format 2.0 不能直接用于当前 rescore。
- `fullcontext` 应作为第一条外部 baseline，因为它没有外部 memory/embedding 依赖，能更快暴露协议与工具 bug。
- `RAG` 应在固定 `RAG_PERSIST_DIR` 到每次 run 独立目录后再跑，避免历史索引串样。
- `mem0` 跑前必须确认 MEM0 reset 真成功，否则不同实验之间会串记忆。

## 风险或不确定项

- 没有实际启动三条 baseline server 跑端到端，因此 baseline-specific runtime bug 仍需实跑暴露。
- `.env` 当前是本地脏文件，调研未读取或修改 secret 内容。
- `tests/README.md` 中有一个 CLI 测试条目名与实际 pytest 节点不一致；本次改用文件级测试绕过。
- 若目标是论文主实验，当前 case 数和覆盖仍不足；若目标是阶段性 demo，短测可接受，但必须明确不代表 production coverage。


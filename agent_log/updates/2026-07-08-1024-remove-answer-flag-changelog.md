# Remove legacy answer flag

- 接收到的任务：用户要求开始删除 `answer_flag` / `Turn.answer`，删除后验证修改，并先用 carmenta 做真实运行。
- 最终实现的结果：活动代码、Reviewer payload/prompt、展示层和新 run 产物已不再依赖 `answer_flag` / `Turn.answer`；相关单元回归通过；carmenta 在最新 short-test workload 上完成 5 个 session replay，但 session 5 reviewer 超时，当前 run 只能作为 smoke 结果，不能作为正式总分。

## 承接关系

- 承接实现记录：`agent_log/updates/2026-07-07-2329-structured-stage-test-refs-changelog.md`
- 本记录新增内容：在结构化 `stage_test_refs` 已落地的基础上，清理 legacy `answer_flag` / `Turn.answer`，并记录真实 carmenta replay 暴露出的 reviewer 超时与 rescore 解释风险。

## 前续实现工作

- 前序已把正式测试归因切到 `Stage.test_refs` / `Turn.stage_test_refs`。
- 前序已说明 `answer_flag` 是结构化归因完成后的遗留字段，需要单独删除。
- 本轮按该边界清理旧字段，没有继续扩大到 reviewer retry 或异步 review 架构。

## 修改计划

1. 删除 `Turn.answer` 字段和 runtime 创建 `Turn(..., answer=False)` 的调用。
2. 删除 reviewer 输入/输出中的 `answer_flag`，prompt 改用 `turns_to_review`、`trigger_turns`、`ground_truth` 与 `known_preferences`。
3. 删除 console / HTML 的 legacy answer badge。
4. 更新评测文档和测试清单。
5. 补回归测试确认 reviewer payload 不再发出 `answer_flag`。
6. 用 pytest、py_compile、字段扫描和真实 carmenta replay 验证。

## 修改的具体内容

- `miletalk/core/models.py`
  - 删除 `Turn.answer`。
- `miletalk/evaluation/runtime/session_runner.py`
  - assistant turn 创建时不再写 `answer=False`。
- `miletalk/evaluation/review/reviewer.py`
  - `_extract_all_assistant_turns()` 和 `_extract_trigger_turns()` 不再输出 `answer_flag`。
  - Reviewer payload 字段从 `answer_turns` 收敛为 `turns_to_review`。
- `prompts/en/Reviewer/reviewer.md`
  - 删除基于 `answer=True/False` 的评审说明，改为基于 trigger、truth 和已知偏好判断记忆使用。
- `miletalk/presentation/html_report.py`
  - 删除 turn / review 里的 `badge-answer` 展示。
- `miletalk/presentation/formatters/console.py`
  - 删除 console turn flag 中的“回答”标记，并更新无审核回复提示。
- `tests/generateConversation/test_conversation.py`
  - 删除测试展示脚本中的 legacy answer flag。
- `tests/generateScript/test_memory_update_reviewer.py`
  - 新增 `test_reviewer_payloads_do_not_emit_legacy_answer_flag`。
- `docs/EVALUATION_SYSTEM.md`
  - 记录 Reviewer 不再接收或输出 `answer_flag` / `Turn.answer`。
- `tests/README.md`
  - 登记新增 reviewer 回归测试。

## 验证方式

- `PYTHONPATH=. pytest -q tests/generateScript/test_memory_update_reviewer.py tests/generateScript/test_memory_update_pipeline.py tests/evaluation/test_compiled_workload.py tests/evaluation/test_scoring.py tests/presentation/test_workload_report.py tests/presentation/test_output_contract.py`
- `PYTHONPATH=. pytest -q tests/generateScript/test_test_stage_render.py tests/generateScript/test_test_stages_assembly.py tests/evaluation/test_benchmark_auditor.py tests/core/test_assistant_registry.py tests/core/test_protocol_scaffold.py`
- `python -m py_compile miletalk/core/models.py miletalk/evaluation/review/reviewer.py miletalk/evaluation/runtime/session_runner.py miletalk/presentation/html_report.py miletalk/presentation/formatters/console.py`
- `git diff --check`
- `PYTHONPATH=. python scripts/benchmark_replay.py --workload output/workloads/2026-07-07-23-29-20/workload.json --assistant-type carmenta`
- `PYTHONPATH=. python scripts/benchmark_rescore.py --run output/runs/2026-07-08-00-02-20`
- `rg -n "answer_flag|\"answer\"\\s*:\\s*(true|false)|badge-answer|Turn\\.answer|answer=True|answer=False" ...`

## 验证或测试结果

- 第一组 pytest：`134 passed`。
- 第二组 pytest：`59 passed`。
- `py_compile`：通过。
- `git diff --check`：通过。
- carmenta replay：
  - run 目录：`output/runs/2026-07-08-00-02-20`
  - 状态：5 个 session 对话均完成，`run_manifest.json` 写入 `status=completed`
  - 总耗时：6092.5s，约 101m33s
  - token：input 6,367,608，output 397,094，总费用 `$7.5589`
  - reviewer：session 1-4 成功，session 5 失败，错误为 `Request timed out.`
  - 已生成：`conversation.json`、`reviews.json`、`case_scores.json`、`case_annotations.json`、`scoring_report.json`、`conversation.html`、`token_usage.log`
- 当前 `scoring_report.json`：
  - `total_cases=6`
  - C1=0.50，C4=1.00，C5=0.75
  - `overall_score=null`
  - missing：C2、C3、C6、C7
  - 该报告缺 C2/C3/C7 的直接原因是 session 5 reviewer 超时。
- 离线 rescore probe：
  - `case_count=10`
  - C1=2、C2=1、C3=1、C4=3、C5=2、C7=1
  - missing 仅 C6
  - session 5 的 C2/C3/C4/C7 case 被建出，但 `scores={}`、`per_case_score=None`，因此不能当正式分数使用。
- 字段残留：
  - 活动代码和新 run 产物没有发现 legacy `answer_flag` / boolean `answer` turn 字段依赖。
  - `tests/generateConversation/output_*/*.json` 仍是旧样本产物，保留大量 `"answer": true/false`；本轮未清理这些历史 fixture。

## Review-diff 结论

- `answer_flag` 删除链路没有发现阻断问题；删除后 reviewer prompt/payload 能跑通，真实 replay 至少完成 session 1-4 的 reviewer 与 scoring。
- 文件长度：`session_runner.py`、`reviewer.py`、`html_report.py`、`console.py` 和 reviewer 测试均超过 600 行。本轮只是删除旧字段和更新现有接线，拆文件会扩大任务范围，暂不建议在本轮处理。
- 冗余/遗留：
  - 旧 `tests/generateConversation/output_*/*.json` 仍带 `"answer"` 字段。建议后续单独决定删除、重生成或标记为历史样本。
- 框架 follow-up：
  - `ReviewerAgent.review()` 单次 LLM 超时后无重试，导致一个 session 失败会直接丢掉该 session 的全部 case 分数。
  - `run_manifest.json` 标记 `status=completed`，但没有记录 review completion count；对含 reviewer 失败的 run 来说，这个状态不够精确。
  - `benchmark_rescore.py` 对 reviewer 失败 session 会建出空分数 case，`case_count` 变完整但 `per_case_score=None`。报告层需要更清楚地区分“case 存在但未评分”和“case 得 0 分”。

## 剩余风险或未完成项

- 当前 carmenta run 不是正式分数，只能说明 rollout 主流程和 `answer_flag` 删除后的前 4 个 reviewer session 可用。
- 要拿完整 carmenta short-test 结果，需要补跑 session 5 reviewer 或实现 review retry / review-only 入口，再离线 rescore。
- C6 仍未覆盖，这是 workload coverage 问题，不是这次 `answer_flag` 删除引入的问题。
- replay 观察到的 carmenta 行为问题需要按被测对象能力单独分析，例如 POI 首次缺 city、程序更新先导航到错误 POI 后自恢复、部分泛化记忆引用不够克制。

## 下一位接手人建议顺序

1. 先读本记录、`agent_log/updates/2026-07-07-2329-structured-stage-test-refs-changelog.md` 和 `docs/EVALUATION_SYSTEM.md` 的 Primary Binding / Reviewer 小节。
2. 第一条验证命令建议跑：`PYTHONPATH=. python scripts/benchmark_rescore.py --run output/runs/2026-07-08-00-02-20`，确认 session 5 case 当前仍为空分数。
3. 若继续修框架，优先做 reviewer 超时重试和 review-only 补跑入口；这会直接影响正式分数产出可信度。
4. 若清理旧 fixture，先查 `tests/generateConversation/output_*` 是否还有测试读取，再决定删除或重生成。
5. `.env` 含真实 key，不能打印或提交。

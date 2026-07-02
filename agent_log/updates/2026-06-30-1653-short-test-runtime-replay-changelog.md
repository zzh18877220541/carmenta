# Short Test Runtime Replay Review

## 接收到的任务

用户补充要求：`short-test` 不能只生成 workload，还要基于该 workload 跑 runtime，生成真实模拟对话产物，并检查内容质量和需要修改的地方。

## 最终实现的结果

基于 `output/workloads/2026-06-30-16-03-54/workload.json` 完成一次真实 `benchmark_replay`，产物目录为 `output/runs/2026-06-30-16-11-53/`。本次 replay 完整生成 5 个 session、75 轮 user/assistant 对话、27 个含 tool call 的 assistant turn、review/scoring/HTML/token trace 等 runtime 产物。

## 承接关系

- 前序任务记录：`agent_log/updates/2026-06-30-1604-short-test-real-product-review-changelog.md`
- 本记录补充前序 short-test workload 的 runtime 验证；前序确认 build 侧 5-session workload 通过 auditor，本次确认该 workload 能进入 runtime 并生成完整模拟对话与评审产物。

## 运行命令

```bash
PYTHONPATH=. python scripts/benchmark_replay.py --workload output/workloads/2026-06-30-16-03-54/workload.json --assistant-type carmenta
```

## 真实产物

- Workload：`output/workloads/2026-06-30-16-03-54/workload.json`
- Runtime run：`output/runs/2026-06-30-16-11-53/`
- 关键文件：
  - `conversation.json`
  - `conversation.html`
  - `reviews.json`
  - `case_scores.json`
  - `scoring_report.json`
  - `run_manifest.json`
  - `token_usage.log`
  - `agents/*/*.md`

## 产物审查结果

- 产物完整性：
  - `conversation.json/html`、`reviews.json`、`case_scores.json`、`scoring_report.json` 均已生成。
  - 5 个 session 均 `terminated_early=false`，无 session 级崩溃。
  - `conversation.json` 共 150 条 turn，其中 user 75、assistant 75。
- Workload 覆盖：
  - 5 scripts / 10 test chains / 21 answer specs / 3 navigation facts。
  - case types 包含 `schedule_recall`、`navigation_recall`、`preference_recall`、`procedural_recall_explicit`、`procedural_recall_implicit`、`procedural_update`、`avoidance`、`reasoning`。
- Review 统计：
  - `total_sessions_reviewed=5`
  - tool scenes：29
  - correct calls：26
  - error calls：1
  - missed calls：2
  - tool accuracy：89.7%
- Scoring 统计：
  - `total_cases=3`
  - `coverage_complete=false`
  - `overall_score=null`
  - C1 preference recall：1.00
  - C2 avoidance / false-memory resistance：1.00
  - C5 procedural learning：0.75
  - missing capabilities：C3、C4、C6、C7

## 主要质量问题

1. Runtime scoring 未覆盖全部 short-test answer specs。
   - Workload 有 21 个 answer specs，但 `case_scores.json` 只有 3 个 case。
   - `reviews.json` 的 memory success rate 只统计到 preference、procedural explicit、avoidance；schedule、implicit procedural、reasoning 等为 N/A。
   - 需要检查 `runtime/answer_capture.py`、`evaluation/review/scoring.py` 与 test chain/case annotation 的映射规则。

2. 工具调用存在 fake execution 和错误工具选择。
   - Session 1 turn 8：助手声称播放 Radiohead，但未调用 `music_play`，并忽略 TV series 问题。
   - Session 2 turn 2：用户要求设置提醒，助手错误调用 `start_navigation`、`calculate_date`、多次 `add_contact`，最终空回复。
   - Session 4 turn 11：助手口头确认执行 morning routine，但未调用 `car_control`、`music_play`、`control_media`、`start_navigation`。

3. 地图/POI 解析仍有真实对话质量问题。
   - 用户要求 `Oakmere Pavilion`，工具结果落到 `Heathrow Pavilion`。
   - 后续用户自然追问该异常，说明 runtime 对话能暴露真实问题。
   - `search_poi_around` / `query_traffic` 曾以地址字符串作为 coordinate 调用，出现 `Invalid coordinate format`。

4. 工具环境与数据路径存在缺口。
   - `make_phone_call` 最终报错：缺少 `miletalk/data/runtime/contacts.json`。
   - 电话工具还要求 11 位中国手机号格式，但当前 benchmark 对话里出现 `555-0198` 这类英文/美式示例，工具约束与场景语言不一致。

5. Memory hallucination 有效暴露，但评分覆盖不足。
   - Reviewer 抓到 Session 4 中 Beatles/Queen、NBA/Steph Curry、Linkin Park 等被错误带入的偏好。
   - Memory manager 随后能删除这些被用户否认的记忆。
   - 这些问题进入 reviewer session summary，但没有形成正式 case score。

## 验证方式

- 完整 runtime replay：成功，耗时约 38m60s。
- 产物完整性检查：
  - `find output/runs/2026-06-30-16-11-53 -maxdepth 3 -type f`
  - `wc -c conversation.html conversation.json reviews.json scoring_report.json case_scores.json`
- JSON 指标审查：
  - `conversation.json` session/turn/tool call 汇总
  - `reviews.json` tool/memory/problem turn 汇总
  - `scoring_report.json` capability/dimension/case score 汇总
- 记录文件检查：
  - `git diff --check -- agent_log/changelog.md agent_log/updates/2026-06-30-1653-short-test-runtime-replay-changelog.md`
  - 关键产物路径 `test -f` 检查通过。
  - 本地无 `ReadLints` 可执行命令，未运行该项。
- 本次无代码改动，未执行 pytest。

## review-diff 结论

本次只新增任务记录并更新 changelog 索引，没有修改 runtime 代码、测试或 canonical 文档。`agent_log/changelog.md` 已超过 600 行，但这是既有时间索引文件，本次仅追加一条索引，不建议在本任务中拆分。当前变更的主要风险来自运行产物本身暴露的问题，不来自本次记录文件。

## 剩余风险或未完成项

- `short-test` runtime 可以完整跑通，但正式 scoring 只覆盖 3/21 answer specs，这应作为进入 runtime 开发前的优先修复项。
- reminder/schedule setup 缺少明确 runtime tool 或 assistant 策略，导致错误工具调用和空回复。
- 工具数据路径、手机号格式、POI 解析与英文 benchmark 场景仍不一致。
- 工作区仍有大量前序改动和生成产物；不要回滚或重跑覆盖无关文件。

## 下一位接手人建议顺序

1. 先读本记录和 `agent_log/updates/2026-06-30-1604-short-test-real-product-review-changelog.md`。
2. 第一条验证命令建议运行：

   ```bash
   PYTHONPATH=. python scripts/benchmark_replay.py --workload output/workloads/2026-06-30-16-03-54/workload.json --assistant-type carmenta
   ```

3. 若要修评分覆盖，先读 `miletalk/evaluation/runtime/answer_capture.py`、`miletalk/evaluation/review/scoring.py`、`miletalk/evaluation/cases/resolver.py`、`miletalk/core/answer_store.py`。
4. 若要修工具质量，优先检查 reminder/schedule tool 策略、`make_phone_call` 数据路径、POI name resolver 和 coordinate 参数规范。
5. 不要盲信 `answers.json`，本次 run 中该文件分类为空；以 `reviews.json`、`case_scores.json`、`scoring_report.json` 和 `conversation.json` 交叉判断。

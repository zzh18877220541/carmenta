# Unsupported realtime lookup cleanup

- 接收到的任务：用户确认 `search web` 类场景需要清理，并要求继续扫描有没有相关问题。
- 最终实现的结果：清理普通话题与 Screenwriter 示例中的实时新闻/赛事比分/网页搜索暗示；修正 `ip_location` 非测试 stage 的泛化措辞；新增静态合同测试防止 unsupported realtime lookup 回流；重新生成 short-test workload 并通过 auditor，新 workload 无 unsupported 命中。

## 承接关系

- 承接调研记录：`agent_log/discovery/2026-07-07-1550-mem0-carmenta-context-diff.md`
- 承接实现记录：`agent_log/updates/2026-07-07-1614-mem0-full-session-context-changelog.md`
- 本记录新增内容：把“场景问题”从结论落到数据和 prompt 源头清理，并产出新的可用于正式测试的 workload。

## 修改计划

1. 扫描 data / prompts / workload_build，定位 `search web/latest/news/sports score` 等 unsupported realtime lookup 来源。
2. 清理普通聊天话题和 Screenwriter 示例，保留有工具支持的 weather/traffic/latest-message 场景。
3. 修正 `ip_location` 的非测试 stage 短语，避免 “look something up” 被用户 agent 扩写成网页搜索。
4. 增加静态合同测试，防止普通话题和示例 prompt 再引入未支持实时查询。
5. 重新生成 short-test workload 并扫描新产物。

## 修改的具体内容

- `data/topics.yaml`
  - `sports/esports/games/music/movies/anime/tech_news/ai_robotics/cars_ev/finance_investing/local_events/jokes_fun/science_space` 改成常识、偏好、经历或概念聊天口径。
  - `tech_news` 的 name 改为 `Technology`，避免 stage 显示 `Tech News`。
- `prompts/en/Screenwriter/screenwriter_standard.md`
- `prompts/en/Screenwriter/screenwriter_memory.md`
- `prompts/en/Screenwriter/screenwriter_pre.md`
  - 示例中的 `recent NBA events/performance` 改成篮球练习习惯和喜欢的球员。
- `miletalk/evaluation/workload_build/screenwriter.py`
  - `ip_location` 非测试 stage 短语从 `look something up` 改为 `check the approximate location of an IP address`。
- `tests/evaluation/test_static_data_contracts.py`
  - 新增普通话题不得要求 unsupported realtime lookup 的合同测试。
  - 新增 Screenwriter 示例不得暗示 web/news/sports lookup 的合同测试。
- `tests/generateScript/test_nontest_stage_render.py`
  - 新增 `ip_location` 短语不得泛化为 web lookup 的测试。
- `tests/README.md`
  - 同步新增测试条目。

## 验证方式

- `pytest tests/evaluation/test_static_data_contracts.py::test_general_topics_do_not_require_unsupported_realtime_lookup tests/evaluation/test_static_data_contracts.py::test_screenwriter_examples_do_not_imply_web_or_sports_lookup tests/generateScript/test_nontest_stage_render.py::test_ip_location_phrase_does_not_imply_general_web_lookup -q`
- `pytest tests/evaluation/test_static_data_contracts.py tests/generateScript/test_nontest_stage_render.py -q`
- `pytest tests/evaluation/test_static_data_contracts.py tests/generateScript/test_nontest_stage_render.py tests/evaluation/test_compiled_workload.py -q`
- 源头扫描：`data/`、`prompts/en/Screenwriter/`、`miletalk/evaluation/workload_build/`。
- `PYTHONPATH=. python scripts/benchmark_build.py --benchmark-profile p001 --profile short-test --audit`
- 新 workload 扫描 unsupported realtime lookup 关键词。
- `git diff --check` 覆盖本轮修改文件。

## 验证或测试结果

- 新增目标测试：3 passed。
- 静态与非测试 stage 回归：26 passed。
- 扩展相关回归：67 passed。
- 新 workload：`output/workloads/2026-07-07-16-50-29/workload.json`
- Auditor：passed，validation error count = 0。
- 新 workload unsupported realtime lookup 扫描：0 hits。
- 旧 workload `output/workloads/2026-07-07-15-09-10/workload.json` 仍残留 `Tech News`，不能作为清理后的正式评分输入。

## Review-diff 结论

- 本轮主要修改静态数据、prompt 示例和一个工具意图短语，没有新增跨层依赖。
- `miletalk/evaluation/workload_build/screenwriter.py` 已超过 600 行，但本轮只改常量，不建议借此拆分。
- 新增测试均是静态合同和纯规则测试，不依赖 LLM 或网络。

## 剩余风险或未完成项

- 清理后已生成新 workload，但尚未基于新 workload 跑完整 mem0/fullcontext/RAG 正式评分。
- `pref_setup_news_category` 仍作为用户“新闻偏好”记忆存在；它本身是偏好文本，不要求助手实时查新闻。若后续程序流程要求“播放新闻”，需要确认工具边界是否支持或改为媒体/播客类可执行动作。

## 下一位接手人建议顺序

1. 正式评分请使用新 workload：`output/workloads/2026-07-07-16-50-29/workload.json`。
2. 不要继续使用旧 workload `2026-07-07-15-09-10` 得分，它包含清理前的 `Tech News` stage。
3. 先跑 mem0 完整 replay，再按同一 workload 跑 fullcontext/RAG。
4. 跑完后检查 `scoring_report.json` 的 `total_cases`、`coverage_complete`、`overall_score` 和 `case_scores.json`。

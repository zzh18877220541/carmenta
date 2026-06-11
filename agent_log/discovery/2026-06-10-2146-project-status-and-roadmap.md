# 项目现状全面盘点与推进路线图（沙盒迁移 / 测试 / 论文 / 仓库卫生 / 实验就绪度）

---
接收到的任务：用户询问"目前我这个项目应该如何继续推进"
任务目的：在沙盒迁移当天落地 4 个 commit 之后，全面核查仓库真实状态，找出论文关键路径上的阻塞点，给出按优先级排序的推进路线图
最终的成果：判定项目处于"基建期收尾、实验期未开局"交界；核心阻塞是历史上从未产出过一份 overall_score 非空的完整评分（C6 无生产者 + 最新 run total_cases=0）；高危项是 .env 含 14 个真实 key 已进 codeup 远端历史；给出"本周止血+解阻塞 → 2-4 周主实验通路 → 论文前可信性实验"三层路线图与砍单清单
---

## 调查方式

5 个并行只读调查员（沙盒迁移完成度 / 测试套件实跑 / 论文材料盘点 / git 卫生 / 实验就绪度）+ 1 个综合规划，全部基于代码实据与实测，非文档声明。

## 一、沙盒迁移真实完成度（P0/P1 已落地，P2 两项被跳过）

已确认完成：
- `data/world/` 14 城（6 主城 + 8 老家城）合成世界数据，seed/version/content_hash 治理齐全；生成器 `miletalk/world/generator.py`（679 行）+ `schema.py`；CLI `world-build`
- `amap_client.py` 已删除（commit 40c9ce9），13 个调用方全部切到 `get_map_provider()`；`AMapAddressProvider` 已改名 `SandboxAddressProvider`
- `profiles.yaml` 10 档案 34 个地址全部为合成地名，实测沙盒 geocode 34/34 成功
- polyline 位置仿真接沙盒可用：实测北京→大连跨城路由 584km / 77 个 polyline 点 / 确定性 via_roads，成功构建 stage Location

未完成（提案 3.4 的两个 P2 项，commit 序列 1/2/3/6 缺 4/5 即此二项，无书面记录）：
- `query_traffic` 仍走 WorldKnowledgeAgent LLM 模拟（`tools_navigation.py` L426-480），确定性拥堵场未实现，episode_seed 缺位——提案"可审计路况"论文卖点未兑现
- anchor manifest（每城 18 条 confusable_pairs + road_names）已生成但 screenwriter/testchain 零消费

其他偏差：世界规模（主城 144 节点/548 POI）低于提案建议（1-2k 节点/2-5k POI）一个数量级；命名走"词库组合（零 LLM）"而非提案的 LLM 批量起名；沙盒 Phase 1-6 在 agent_log/updates/ 无任何实现记录。

## 二、测试套件

- `venv/bin/python -m pytest tests -q`：321 收集，318 通过，3 失败（2 个 kvcache 真实 API 配额 403；1 个 test_llm_center_quota 因 .env 的 LLM_CENTER_DEEPSEEK 泄进测试环境，测试隔离缺陷，加 delenv 可修）
- **注意：`.venv/` 缺 rich 依赖会导致 6 个测试文件收集失败，只有 `venv/` 依赖完整**——双虚拟环境二义性需要消除
- TOTEST.md 全勾选 vs TEST.md 11 条未解问题存在张力：单测全绿不代表端到端正确。链路级硬伤三条：procedural 隐式触发从未发生（C5 隐式题型系统性失效）、答案预存不随用户更新（s8 张经理 / s10 导航目的地，C3 ground truth 会错判）、BUG-003 助手假装执行不调工具

## 三、论文状态

- related work 素材过剩：docs/research/ 50 张深度卡片 + survey 7 维对比表 + C1-C7 对齐矩阵；paper/related_work/ 27 篇 PDF + 14 维对比表。两库口径不一致，写作时需以 docs/research/ 为准合并
- **自有实验数据为零**：全仓库无 .tex / draft；paper/scripts/ 空目录；现有全部 scoring_report.json 的 overall_score 均为 null
- 论文待办四项（对比图 / 人类一致性 / 稳定性 / 外部 SOTA 对比）全部未启动，均被"评分链路出数"阻塞

## 四、实验就绪度

- 五个助手（carmenta/fullcontext/rag/mem0/letta）均为真实现非壳子，协议适配完整，CLI 全链路存在，当天仍能成功构建 smoke workload
- **C6（主动服务）无任何 case 生产者**：answer_specs 9 种 spec 覆盖 C1-C5/C7，scoring.py 的 `_CASE_TYPE_TO_CAPABILITY` 无 C6，而 overall 强制 C1-C7 全覆盖（scoring.py:623-629）→ overall_score 历史所有 run 均为 null
- no-memory 基线不存在；rag 助手历史上一次都没跑过；3 月的 mem0/fullcontext 数据基于旧代码（在线 amap、无 VehicleState）已不可比；5/9 最新两个 run total_cases=0
- rerun 稳定性前置不满足：无 seed、温度全非 0、replay 时用户轮次由 LLM 实时再生成（temp 0.8）、world_fixtures build 侧恒写空（workload_builder.py:310）
- backbone 三处配置（LLM_MODEL / AGENT_MODELS / LETTA_MODEL）未统一，llm_center fallback 可能导致主实验 backbone 漂移
- compare 子命令读旧 reviews.json 指标，与 scoring_report 的 C1-C7 体系双轨矛盾，跨助手对比应弃用 compare

## 五、仓库卫生（高危项在此）

- **高危：.env 被 git 跟踪且含 14 个真实 API key（GPT5/CLAUDE/GEMINI/KIMI/GROK/AMAP 等），已存在于 origin/master（codeup）历史**；.gitignore 的 .env 条目对已跟踪文件无效；工作区又新增 4 个 LLM_CENTER key 未提交。处置：轮换全部 key + `git rm --cached .env`，历史清洗需用户与远端管理员拍板
- 半暂存陷阱：40 个 docs→agent_log 重命名已 staged，但全部引用同步修改（AGENTS.md / docs/README.md / AGENT_WORKFLOW.md / 3 个 skills）unstaged——两半必须同 commit，否则死链
- 分支实况（与口头印象不符）：master 领先 origin/master **39** 个 commit；codex/vehicle-state 领先 master 6 个 commit 且可 fast-forward；feat/worldbox 与 master 完全相同（挂在 cursor worktree，删除前先 `git worktree remove`）；refactor/separate-pipeline-assistant 已完全并入 master 可删；github-snapshot 为孤儿快照分支（carmenta GitHub 发布渠道，不含 .env），不参与合并
- 隐私：套磁信.txt 与 agent_log/discovery/ 两份导师调研笔记（2026-05-31-2340/2344）若 git add -A 会进公司远端

## 六、推进路线图（结论）

阶段判断：基建约 90% 完成、调研超额完成、实验数据为零。关键路径：**评分出数 → C6 补齐 → 冻结 → 主实验 → 可信性实验 → 写作**，前三步串行前置。

1. 本周：.env 止血 + docs 迁移完整 commit + 分支整理；修通评分链路（诊断 total_cases=0、给 C6 补最小生产者——日程提醒题型本就标 C1/C6，加 spec 类型 + 映射即可），产出第一份 overall 非 null 的 scoring_report；拍板冻结范围
2. 2-4 周：Phase 4 确定性路况 + episode_seed（建议补做，Phase 5 建议砍）；no-memory 基线 + 4 个外部助手 smoke 回归 + backbone 统一；test 级 workload 构建（覆盖审计改硬门槛）；主实验第一轮 10 profile × 6 助手 + 第一张自有对比图；穿插修 3 个效度 bug
3. 论文前：rerun 稳定性（接受用户模拟方差、分层报告）；人类一致性缩水版（抽样 100-200 case 自标 kappa，不建平台）；related work 双库合并 + "四元组合独占"主张逐篇复核；论文骨架（方法/设计/related work 不依赖数据）现在就可并行开写；统计学报告（bootstrap CI）
4. 砍单（防范围蔓延）：多乘客、两视角、长途旅行、工具触发记忆、并发记忆、feedback 回测（与 stage 冻结原则自相矛盾）、机器人场景、Phase 5 anchor 接编剧；降级：消歧（future work）、错误归因（可选 ablation）、QA vs Service（用 C6 vs C1 分差论证，不做双位点开发）、离线 QA 对照、跨 benchmark 复跑（引用已发表数字）

需用户拍板：① Phase 4/5 去留；② .env 历史清洗深度；③ 世界规模是否够（先跑再扩 vs 先扩）；④ rerun 方差口径（端到端方差分层报告 vs 冻结用户轮次——后者与 on-policy 卖点冲突）；⑤ 主实验规模（test 级 10 天起步 vs 60 天 production）。

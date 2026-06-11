# Benchmark 深度卡片体系建立 + 动静态三维口径定死 + P0 7 篇精读

## 承接关系
- 前序：`agent_log/discovery/2026-05-31-2100-on-policy-off-policy-reclassification.md`（U 列 on/off-policy 首轮重判）
- 本次：把动静态口径彻底定死（3A/3B/3C），新建 per-benchmark 深度卡片体系，完成 P0 8 篇（含 VehicleMemBench）全文精读卡片。

## 接收到的任务
用户否决"概括式对比表"，要求"不读原文也能掌握全貌"的逐篇深度卡片（14 维全填、术语全展开、每记忆类型带论文例子、合成方法讲清）。并要求把动静态定义定死写进 skill，避免后续不一致。

## 任务目的
为 MileTalk 论文 related work 建立可直接引用、自解释的竞品知识库；统一动静态判据，杜绝旧 `online/offlineQA/scripted/reactive` 口径造成的误判。

## 最终给到的结果
- 动静态三维定义定死并重写进 `.cursor/skills/survey-memory-benchmark/SKILL.md` ★3（整节重写，无补丁感）。
- 新建 `docs/research/benchmark_cards/`，含 README 索引 + 8 张深度卡片。
- P0 8 篇：VehicleMemBench、CAR-bench、MemHome、RoboMME、LongMemEval、HaluMem、MemoryArena、LifeDialBench。

## 关键信息与依据
### 动静态三维定死口径（skill ★3）
- **3A** frozen（数据反复回放）/ live（每次重采样重生成）。
- **3B 介入度 = 被考察的对话/记忆历史是否 agent 参与生成**：
  - 离线 = 历史预生成固定，agent 不参与构建（**哪怕 query 阶段 agent 跟模拟器多步交互，只要历史预生成就是离线**）。
  - 在线 = agent 行为参与生成被考察轨迹。
- **3C on/off-policy = 在 3B 之上专看 user 发话是否随 agent 变化**：
  - on-policy = user 语言会因 agent 回复/操作改变。
  - off-policy = user 语言固定脚本。
  - **环境/模拟器状态会变 ≠ on-policy**；on-policy 专指 user 语言。

### 8 篇 3B/3C 重判结论（颠覆旧表）
| Benchmark | 3A | 3B | 3C | 关键证据 |
|---|---|---|---|---|
| VehicleMemBench | frozen | 离线 | off-policy | 历史预生成；query 阶段多步 loop 但无 user simulator；环境变≠on-policy |
| CAR-bench | live | 在线 | **on-policy** | LLM user 据 agent 提问决定何时给信息，control words 随 agent 触发 |
| MemHome | frozen | 离线 | off-policy | 真实日志切分预生成；只比最后一轮输出 |
| RoboMME | live | 在线 | off-policy | agent rollout 生成轨迹；task_goal 固定无 reactive user |
| LongMemEval | frozen | 离线 | off-policy | haystack 预编译；LLM-sim+human-edit；单次 QA |
| HaluMem | frozen | 离线 | off-policy | 评 memory system，读预跑 jsonl；after-each-session |
| MemoryArena | frozen任务+live执行 | 在线(混合) | off-policy | agent earlier-session 行为被复用；但 Group Travel base traveler 是 offline seed |
| LifeDialBench | frozen | 离线 | off-policy | streaming 是防泄漏协议非在线生成；QA-only |

- **核心发现**：on-policy 极稀缺——8 篇仅 CAR-bench 一篇。VehicleMemBench 的"on-policy"是误判（它只有环境反馈，无 reactive user）。**MileTalk 的在线+on-policy（LLM user 据 assistant 输出适应）是真差异化点**。

### 各篇方法学要点（可借）
- **HaluMem**：operation-level 三段诊断（Extraction Integrity/Accuracy、Update/QA 的 Correct/Hallucination/Omission 分类）——MileTalk 最值得直接借的诊断框架。
- **LifeDialBench**：Online Evaluation Protocol（streaming ingestion + state freezing + in-stream assessment + causal progression）+ offline 两大漏洞（Future Context Contamination / Irreversible Memory Modification）+ AUROC 量化泄漏——MileTalk 防泄漏可借。
- **CAR-bench**：Pass^k 一致性指标（k 次全对才算过）——回应"LLM-judge 偶然性"质疑。
- **MemoryArena**：subtask interdependency depth SR@k 衰减曲线——难度分层。
- **VehicleMemBench**：状态对齐 ESM/Field-F1/Value-F1 客观评分 + Gold Memory 隔离记忆能力。
- **MemHome**：Memory-to-Control gap framing + add/delete/use/no-memory 行为分类。

## 结论
- 卡片体系成型，格式经用户验证（VehicleMemBench 样板）。
- 动静态口径已唯一化，后续卡片与大表回填都以此为准。
- MileTalk 差异化坐标更清晰：在线+on-policy + 跨端 + 主动服务 C6 + 程序性 C5 + memory-to-action，且可吸收 HaluMem 诊断 + LifeDialBench 防泄漏 + CAR-bench 一致性。

## 可借鉴点
见上"各篇方法学要点"。

## 风险或不确定项
- 标"推断"的 3B/3C（RoboMME/MemoryArena 部分）依赖代码证据，正式投稿前需再核。
- 部分 release 与论文统计不一致（LifeDialBench EgoMem QA 939 vs 论文 1774），记录不臆测。
- 大表 3B/3C 列尚未用卡片结论回填（旧 online 口径残留）。
- P1 约 35 篇待分批精读。

## 本次未做代码执行类验证
纯文档/调研任务，未跑 pytest/smoke。已 grep 确认 skill 与表无 scripted/reactive 残留。

## 相关文件
- `.cursor/skills/survey-memory-benchmark/SKILL.md`（★3 重写）
- `docs/research/benchmark_cards/`（README + 8 卡片）
- `docs/research/MEMORY_BENCHMARK_SURVEY.md`（大表，待回填 3B/3C）

## 下一位接手人建议顺序
1. 先读本记录 + `docs/research/benchmark_cards/README.md` 的 3B/3C 重判要点。
2. 继续 P1 分批精读（批次A机器人+通用、批次B GUI+家居+可穿戴、批次C个性化+对话基线+知识更新），每批用 librarian 全文读，套用 VehicleMemBench 卡片格式与 skill ★3 口径。
3. 全部卡片完成后，用卡片 3B/3C 结论回填 `MEMORY_BENCHMARK_SURVEY.md`，并删掉表顶"3B 口径迁移中"提示。
4. 不要轻信旧表的 online/offlineQA 列——多数需改判离线。

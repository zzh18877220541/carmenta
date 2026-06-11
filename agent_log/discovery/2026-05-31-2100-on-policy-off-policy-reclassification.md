# U 维 on-policy/off-policy 重判与对比表修正

## 承接关系
- 前序调研：
  - `agent_log/discovery/2026-05-31-1920-on-device-unified-memory-and-vehiclemembench-deepdive.md`
  - `agent_log/discovery/2026-05-31-1945-on-device-memory-four-domain-deep-survey.md`
- 本次新增：把 `docs/research/MEMORY_BENCHMARK_SURVEY.md` 对比表 U 列从旧的「scripted/reactive」口径全面重判为「on-policy/off-policy」，并修正配套说明与 skill 模板。

## 接收到的任务
继续上轮未完成的 U 列重判收尾：旧表误用 `scripted/reactive` 标注，需按 on-policy/off-policy 正确口径逐行修正，并把重判结果沉淀成记录。

## 任务目的
让 benchmark 对比表的「动静态第三子维度」口径正确、可用于论文 related work，避免把「有无 script 主线」和「on/off-policy」混为一谈。

## 最终给到的结果
- `docs/research/MEMORY_BENCHMARK_SURVEY.md`：全表 40+ 行 U 列已无 `scripted/reactive`，统一为 on-policy/off-policy（未全文复核的标「推断」）。
- 顶部 U 维说明、§1.7 MileTalk 协议口径、§2 横向洞察均按重判口径重写。
- `.cursor/skills/survey-memory-benchmark/SKILL.md` 卡片模板第 3 维同步为 on-policy/off-policy。

## 调研范围
- 范围限定：U 维（3C user/环境策略性）定义与各 benchmark 行的重判。
- 不重新精读全部论文；已全文核实项沿用前序调研结论，仅按公开协议描述可推断但未逐篇复核的标「推断/待核实」。

## 关键信息与依据
### U 维定义（修正后）
- **on-policy**：user 是 LLM 或交互式环境，会根据被测 agent 的不同反馈给出不同后续回应/状态。
- **off-policy**：固定脚本 / 预录对话 / 静态轨迹回放，agent 反应不影响 user 后续话语或环境后续状态。
- 判据一句话：「换一个 agent、给出不同回应，user/环境后续会不会不一样？」会=on-policy，不会=off-policy。
- 「有无 script 主线」与「on/off-policy」正交：有 script 主线 + LLM user 适应 agent 反应仍是 on-policy（如 MileTalk）。
- 理论背书：AMemGym（arxiv 2603.01966）论证静态 off-policy 评测有偏差，应做交互式 on-policy 评测。

### MileTalk 代码证据（on-policy）
- `session.turns` 含 assistant 输出并喂回 user。
- director 用 `assistant_turn` 判阶段推进。
- `confirmed_memories` 反馈回 user。
- 入口文件：`miletalk/evaluation/agents/user.py`、`director.py`、`miletalk/evaluation/pipeline/session_runner.py`。

### 各域重判结论
- 可执行环境域（车载/机器人/家居/GUI）多为 on-policy：VehicleMemBench、CAR-bench、RoboMME、MemGUI-Bench、KnowU-Bench、RoboMemArena、PersonalHomeBench 等。
- 纯对话/QA/轨迹回放域多为 off-policy：LongMemEval(V1/V2)、AMA-Bench、LoCoMo、PersonaMem(各版本)、PrefEval、HaluMem、MemBench、MemoryAgentBench、Conversation Chronicles、EngramaBench、PersistBench 等。
- 特例：
  - DialSim：虽在线，但问题随机抽样不依赖 agent 回答 = off-policy。
  - FindingDory：混合（历史收集 off + 执行 on）。
  - MemHome：混合偏 off（日志回放 off + memory state on）。
- 推断未全文复核：Chameleon、MIKASA 等标「on-policy(推断)」。

## 结论
- 对比表 U 列口径已统一且可用于论文。
- MileTalk 在 U 维明确落点 on-policy，且有 AMemGym 背书，可作为「交互式评测优于静态回放」的差异化论据。

## 可借鉴点
- on-policy 不是稀缺格子；真正稀缺的是「可执行 + 跨端侧 + on-policy + 双轨评分」的组合，这才是 MileTalk 差异化方向。
- 写 related work 时可用「执行域=on-policy / 纯对话域=off-policy」这条规律快速归类竞品。

## 风险或不确定项
- 标「推断」的行（Chameleon、MIKASA 等）尚未逐篇全文复核，正式投稿前需坐实。
- 部分混合行（FindingDory/MemHome）的 on/off 边界依赖论文对「历史阶段是否回放」的具体描述，需在精读时确认。

## 本次未做代码执行类验证
本次为纯文档/调研收尾，仅做术语清理与 grep 校验（确认无 scripted/reactive 残留），未跑 pytest 或运行时 smoke。

# 记忆 Benchmark 调研对比表

> **定位**：本文件是「记忆 / agent memory / 端侧记忆」benchmark 的**长期累积知识资产**，作为 MileTalk 论文 related work 的素材库。
>
> 与 `agent_log/discovery/` 的区别：`agent_log/discovery/` 是单次调研的临时过程记录（会过期）；本表是跨任务持续回填的结构化对比（不过期）。
>
> **调研方法**：每读一篇按 `./.cursor/skills/survey-memory-benchmark/SKILL.md` 的 14 维框架抽取，核心 7 维追加进下方对比表，深读维度写进卡片区。

---

## 1. 核心对比表（7 维 + vs MileTalk）

动静态列用三子维度缩写：**W**=workload(frozen/live)，**E**=介入(offlineQA/online)，**U**=**on-policy/off-policy**（user/环境会不会根据被评测 agent 的不同反馈给出不同后续；会=on-policy，纯回放不变=off-policy。注意与"有无 script 主线"正交：有 script 但 LLM user 适应 agent 反应仍是 on-policy）。

> U 列已从旧的“脚本式/反应式”口径重判为 on-policy/off-policy。已全文核实的行直接填写；仅按公开协议描述可推断但未逐篇全文复核的行标注“推断/待核实”。
>
> ⚠️ **3B 口径迁移中**：本表早期把 3B 记作 `offlineQA / online`，含义是“考察时 agent 是否执行动作”。**新口径（见 skill ★3）已改为“被考察的对话/记忆历史是否 agent 参与生成”——离线(预生成)/在线(agent参与生成)**。两者不等价：很多标 `online` 的行（历史预生成、考察时才执行）按新口径应为**离线**（如 VehicleMemBench）。逐篇卡片（`docs/research/benchmark_cards/`）精读完成后，用卡片结论回填本表 3B/3C 列。当前表中 3B 多为旧口径残留，以卡片为准。

| Benchmark | 年份/venue | 1 领域 | 2 工具/动作 | 3 动静态(W/E/U) | 4 记忆类型(简) | 5 评分 | 6 数据/规模 | 7 开源/单位 | vs MileTalk |
|---|---|---|---|---|---|---|---|---|---|
| **MileTalk(本项目)** | 2026/在做 | 车载(拟扩端侧) | ✅工具+导航+车控(online execution) | frozen / **online** / **on-policy**(LLM user 沿 script 主线但据 agent 反馈适应应答) | C1-C7 七类 | **LLM-judge为主+action_correctness可由tool_usage客观回退** | 半合成+AnswerStore预存真值(CompiledAnswerSpec冻结回退) / 30场景37话题 | 待开源 | — |
| VehicleMemBench | 2026/arXiv | 车载 | ✅111车载API | frozen / online / **on-policy** | 5类偏好动态(冲突/指代/条件约束/状态迁移/纠错) | **状态对齐ESM(无judge)** | 半合成(Persona-Hub)+人工质检 / 500q·50场景·80+事件 | github isyuhaochen·中科大+讯飞 | 它强多用户+客观评分；MileTalk 强地图导航+主动服务+C5/C7 |
| CAR-bench | 2026/ACL Main | 车载 | ✅58工具 | frozen / online / **on-policy** | 不确定性/能力边界(不瞎编)/消歧 | rule+LLM-judge·Pass^k | 全合成+48城13万POI离线数据 | github CAR-bench·Augsburg+宝马 | 它强不确定性+一致性；不做长期记忆=MileTalk 区分点 |
| LongMemEval | 2024/arXiv | 对话assistant | ❌QA-only | frozen / offlineQA / **off-policy** | 抽取/多session/时间/知识更新/拒答 | 准确率(oracle对照) | LLM模拟+人工编辑 | 站点xiaowu0162·经典 | 通用对话QA基线，无动作无设备 |
| MemHome | 2026/arXiv | 智能家居IoT | ✅设备控制 | frozen / online / **mixed偏off-policy** | **Memory-to-Control gap**;add/update/delete/use | 状态对齐(可验证控制命令) | 真实日志切分 | 将开源 | 最贴 memory-to-action；单家居域，无跨端 |
| LifeDialBench | 2026/ACL Findings | 可穿戴lifelog | ❌(QA为主) | **live(streaming)** / offlineQA / **off-policy** | 持续lifelog记忆+更新冲突 | MCQ exact+LLM-judge | EgoLife真实+LifeMem合成/年尺度 | github qys77714 | **在线防泄漏协议**值得迁移；无动作闭环 |
| RoboMME | 2026/ICML | 机器人操作 | ✅manipulation | frozen / online / **on-policy** | temporal/spatial/object/procedural | success rate | 仿真+4真实任务 | github RoboMME | 具身taxonomy四类可对齐C1-C7；单机器人域 |
| Chameleon | 2026/arXiv | 机器人(真实UR5e) | ✅manipulation | frozen / online / **on-policy(推断)** | episodic/spatial/sequential | **SR=DSR×MSR(记忆决策vs执行拆分)** | 真实机器人Camo数据集 | 待核实 | 评分拆分思想值得借鉴(回应judge质疑) |
| MemGUI-Bench | 2026/arXiv | 手机GUI | ✅GUI操作 | frozen(snapshot) / online / **on-policy** | 任务内状态/跨app/跨尝试学习 | **pass@k**+LLM-judge分级 | Android·128任务26app | github lgy0404 | GUI单端；token预算触及未做硬约束 |
| KnowU-Bench | 2026/arXiv | 手机GUI | ✅GUI执行 | frozen / online / **on-policy** | 偏好推断+主动性 | rule+LLM-judge | Android在线用户模拟器 | github ZJU-REAL | 个性化+主动性强；单端 |
| AMA-Bench | 2026/ICML | 通用(6 agent域) | ❌轨迹QA | frozen / offlineQA / **off-policy** | Recall/Causal/State-Update/State-Abstraction | LLM-as-judge | 真实+合成轨迹 | github AMA-Bench | 应用域拼盘非设备统一；统一接口可借鉴 |
| MIKASA | 2026/ICLR | 机器人(+base) | ✅RL操作 | frozen / online / **on-policy(推断)** | object/spatial/sequential/capacity | success | 仿真为主 | github CognitiveAISystems | **最接近"统一suite"尝试**，但限RL域=必须区分 |
| RoboMemArena | 2026/arXiv | 机器人操作 | ✅manipulation | frozen / online / **on-policy** | transferring/occlusion/counting/sequential(68.9%子任务记忆依赖) | 全任务成功+stage-level progress | 自动生成+5真实记忆任务·26仿真任务·>1000步 | robomemarena.github.io | 规模化生成+多模态记忆标注；限manipulation |
| FindingDory | 2025/arXiv | 机器人导航(Habitat) | ✅导航(分层) | frozen / online / **mixed**(历史off+执行on) | 长程时空(例:回忆"哪个房间见过红杯子") | HL/LL-SR·SPL·DTG-SR诊断指标 | 仿真·两阶段(收集经历/执行)·60任务 | findingdory-benchmark·Georgia Tech | 两阶段隔离探索值得借鉴；纯导航无操作 |
| 3DMem-Bench | 2025/NeurIPS | 具身3D(Habitat) | ✅(低层预定义) | frozen / online / **on-policy(推断)** | 空间时间长期记忆(多房间) | 成功率+EQA+captioning | 仿真·embodied/EQA/captioning三头 | 3dllm-mem.github.io | 多头输出(行动/问答/描述)统一思路；动作闭环弱 |
| LMEE-Bench | 2026/CVPR | 具身导航 | ✅探索导航 | frozen / online / **on-policy(推断)** | episodic/spatial(例:多目标导航记住已访问点) | nav成功/效率+memory-QA准确 | 仿真·multi-goal nav+QA | github wangsen99/LMEE | 探索-记忆-问答范式；偏导航非操作 |
| LIBERO-Mem | 2026/AAAI | 机器人操作 | ✅manipulation | frozen / online / **on-policy(推断)** | object-centric:OM/OS/OR/OO(例:遮挡后记住物体位置) | **subgoal-aware+object IDs/masks(状态对齐雏形)** | 仿真·非马尔可夫POMDP stress test | github libero-mem | 对齐式客观评分(manipulation域);object-centric需跨域抽象 |
| RMBench | 2026/arXiv | 双臂操作(RoboTwin) | ✅manipulation | frozen / online / **on-policy(推断)** | Task Memory Complexity:M(1) vs M(n)难度分层 | success rate·9任务 | 仿真为主+real-world | github RoboTwin-Platform/RMBench | 记忆复杂度分层值得借鉴;非内容类型taxonomy |
| MemoryBench | 2025/ICML | 桌面操作(SAM2Act+) | ✅manipulation | frozen / online / **on-policy(推断)** | 空间记忆+动作回忆(例:rearrange依赖过去动作) | success rate·3任务 | 仿真+部分real robot | github sam2act·HF hqfang/memorybench | 早期小规模micro-benchmark;taxonomy窄 |
| EMemBench | 2026/arXiv | 游戏具身(文本Jericho+视觉Crafter) | 交互(评分为QA) | frozen / online / **on-policy(推断)** | single/multi-hop recall/induction/temporal/spatial/logical/adversarial | **程序化可验证GT·query-horizon control防长度偏置** | 交互式游戏环境生成 | 待核实 | 轨迹→可验证问题→客观评分范式极强;非机器人 |
| AndroTMem | 2026/arXiv | 手机GUI | ✅GUI操作 | frozen / online / **on-policy(推断)** | 任务内长链路因果记忆(Anchored State Memory) | TCR(任务完成率)+AMS(动作匹配) | Android长链路跨app | github CVC2233/AndroTMem | 记忆结构化表示(锚点+因果);跨会话偏好弱 |
| MementoGUI | 2026/arXiv | GUI(移动+web) | ✅GUI操作 | frozen / **offlineQA(代理指标)** / **off-policy** | working+episodic记忆控制(写入/压缩/检索) | **VAM/TPS/MCS(VLM代理指标)** | 离线·computer-use视频轨迹 | zzzmyyzeng.github.io/MementoGUI | 离线可规模化范式;代理指标vs真实成功有偏差 |
| STAMP/Memory-World | 2026/arXiv | 手机GUI | ✅GUI操作 | frozen / online / **on-policy(推断)** | 显式记忆变量(该记什么/何时记/何时取) | 隔离量化memory performance | 可控虚拟环境合成 | 待核实 | **token/上下文预算冲突当核心**;偏合成 |
| PSPA-Bench | 2026/arXiv·ARR | 手机GUI | ✅GUI操作 | frozen / online / **on-policy(推断)** | 个性化(persona敏感步骤)+长期适应 | structure-aware过程级评分 | 真实手机·22 apps | anonymous(待转正) | 个性化过程图评分;artifact匿名待核实 |
| MobileMem | 2026/OpenReview workshop | 手机(行为日志) | ❌memory-to-answer | frozen / offlineQA / **off-policy** | 跨app跨时间长期QA(从非对话行为学偏好) | QA准确(待核实) | 真实移动轨迹 | OpenReview w5I11HrMgJ | 补"非对话痕迹"视角;无GUI执行 |
| PersonalHomeBench | 2026/arXiv | 智能家居IoT | ✅家电控制 | frozen / online / **on-policy(推断)** | 持久家庭状态+个性化(IG/CF/MC/FR/PG任务) | 任务成功率 | 1100生成家庭+100真实视频grounding | 待确认·多模态 | 个性化家居;记忆非核心(无增删改一致性) |
| SimuHome | 2026/ICLR Oral | 智能家居IoT | ✅Matter协议API | frozen / online / **on-policy(推断)** | 时间+环境变量+workflow scheduling(记忆非主线) | 按任务类型(state inquiry/intent/control/scheduling) | 仿真器·时间加速·episodes | github holi-lab/SimuHome | 可复现家居环境层基建;非记忆benchmark |
| HomeBench | 2025/ACL | 智能家居IoT | ✅device.method调用 | frozen / online / **on-policy(推断)** | 指令有效性/单多设备(记忆非核心) | 任务成功/invalid识别 | 合成·虚拟设备Python类 | github BITHLP/HomeBench | 动作schema可借鉴;不测长期记忆 |
| EgoLife/EgoLifeQA | 2025/CVPR | 可穿戴(Aria眼镜) | ❌生活助理QA | frozen / offlineQA / **off-policy** | EntityLog/EventRecall/HabitInsight/RelationMap | QA准确率 | 真实·6人7天266小时多模态 | 项目页·真实egocentric | 真实可穿戴日志基底(LifeDialBench EgoMem依托);无动作 |
| ATM-Bench | 2026/arXiv | 多模态个人记忆(lifelog) | ❌referential QA | frozen / offlineQA / **off-policy** | 长期referential记忆+多证据+冲突证据 | benchmark自带+leaderboard | 多源(email/图/视频)·4年个人数据 | github JingbiaoMei/ATM-Bench | 多模态多源个人记忆强竞品;无动作;ScrapMem端侧用它 |
| LongMemEval-V2 | 2026/arXiv | web agent经验记忆 | ❌(Insert/Query接口) | frozen / offlineQA / **off-policy** | static-recall/dynamic-state-tracking/workflow/gotchas/premise | 准确率+**query latency(端侧倾向)** | LLM模拟超深haystack | github xiaowu0162/LongMemEval-V2 | 统一memory模块接口雏形+延迟指标;无设备无动作 |
| LoCoMo | 2024/ACL | 长对话 | ❌QA+图摘要+多模态生成 | frozen / offlineQA / **off-policy** | single/multi-hop/temporal/commonsense/adversarial | QA(社区对judge有审计争议) | 超长多session对话 | snap-research.github.io/locomo | 经典超长对话基线;judge质量需谨慎引用 |
| MemoryAgentBench | 2025/ICLR poster | 通用记忆系统 | ❌chunk-ingestion QA | frozen / offlineQA / **off-policy** | accurate-retrieval/test-time-learning/long-range/selective-forgetting | 准确率·增量multi-turn ingestion | 数据切chunk模拟 | arxiv 2507.05257 | "统一框架"叙事代表;评记忆系统;无设备 |
| EverMemBench | 2026/arXiv | 通用(多群组协作) | ❌QA(流式ingestion) | **live(按天按群)** / offlineQA / **off-policy** | fine-grained-recall/memory-awareness/profile-understanding | MCQ exact+LLM-judge(oracle多跳仅26%) | 高拟真workplace模拟·年尺度 | github EverMind-AI | 协作型记忆+较统一pipeline;非设备 |
| Memora | 2026/ACL Findings | 长期个性化对话 | ❌生成响应 | frozen / offlineQA / **off-policy** | remembering/reasoning/recommending(跨weeks/months) | **FAMA(遗忘感知,惩罚过期记忆)** | 模拟记忆轨迹+人工评测 | arxiv 2604.20006 | **forgetting-aware评分**值得借鉴;无动作无设备 |
| MemConflict | 2026/arXiv | 多session对话 | ❌QA | frozen / offlineQA / **off-policy** | dynamic/static/conditional三类冲突消解 | 答案级+检索/排序级双层评测 | 结构化profile模拟+注入冲突 | arxiv 2605.20926 | **冲突消解评测**值得借鉴;无动作 |
| Mem2ActBench | 2026/arXiv | 持久assistant工具 | ✅tool-call参数 | frozen / offlineQA / **off-policy** | 推理驱动记忆利用+记忆演化链 | Tool Accuracy+参数级F1·**discriminator防泄漏** | 自动管线(ToolACE/BFCL/Oasst1)+反向生成 | arxiv 2601.19935 | **memory-to-action评分方法论**直接相关;无设备统一 |
| MemoryArena | 2026/arXiv | 通用agent(4环境) | ✅agent任务 | frozen任务+live执行 / 在线(混合) / **off-policy**(2026-06-01实锤:无对话user-sim,user固定;env-loop交互≠3C user-language on-policy) | 多session+subtask互依赖(用前session经验) | success rate+progress score | 人工精心设计任务 | memoryarena.github.io | memory-to-action闭环对标;非设备统一 |
| MemoryCD | 2026/ICLR workshop | 跨域个性化(电商) | ❌memory-to-decision | frozen / offlineQA / **off-policy** | 跨域偏好迁移(12域·冷启动) | MAE/RMSE·NDCG@K·ROUGE | 真实Amazon Review行为 | github AgentMemoryWorld/MemoryCD | 跨域个性化已出现;非设备非跨端 |
| PerMemBench | 2026/arXiv | 通用个性化 | ❌存储gating | frozen / offlineQA / **off-policy** | 个性化记忆策略(该不该写入) | F1/FNR/FPR(storage gating) | 多年多域合成管线 | github yeonjun-in/PerMemBench | 评"该不该记";非跨设备 |
| PersonaMem | 2025/arXiv | 通用个性化 | ❌QA | frozen / offlineQA / **off-policy** | 7种in-situ query(含偏好更新追踪) | 准确率 | 动态user profiling | github bowen-upenn/PersonaMem | 动态画像;无动作无设备 |
| EngramaBench | 2026/arXiv | 多persona对话 | ❌QA | frozen / offlineQA / **off-policy** | single/cross-space/temporal/abstention/emergent-insight | 复合评分(实体/日期/集合/abstain) | 合成persona对话 | github julianacunadc/engramabench | cross-space整合定义可对齐;无设备 |
| PersistBench | 2026/arXiv | 对话(记忆安全) | ❌对话响应 | frozen / offlineQA / **off-policy** | cross-domain-leakage+memory-sycophancy(记忆风险) | failure rates | human-validated | arxiv 2602.01146 | 记忆安全/隐私视角(统一端侧可关联);非动作 |
| LoCoMo | 2024/ACL | 长对话(含多模态) | ❌QA+事件图摘要+多模态生成 | frozen / offlineQA / **off-policy** | 事实/事件链/时间因果(例:跨月事件图时序) | QA准确率(分类型)+FactScore | persona+时间事件图·LLM生成+人工校验·~300turns多月 | github snap-research/locomo | 经典长对话基线·persona+事件图数据范式可借鉴;judge质量有争议 |
| Conversation Chronicles | 2023/EMNLP | 长对话 | ❌QA/生成 | frozen / offlineQA / **off-policy** | 关系记忆(同事/邻居)+时间间隔+跨session一致 | 人工评估(coherence/consistency/time/relation) | LLM生成1M多会话·时间间隔小时~年 | conversation-chronicles.github.io | 显式注入"时间间隔+关系"为核心变量;无动作 |
| DialSim | 2024/arXiv | 长周期多方对话(剧本) | 交互(在线更新记忆) | frozen / **online** / **off-policy**(在线但问题随机抽样,不依赖agent回答) | 多方人物关系/剧情/跨年时间线+拒答 | QA准确率+**时间约束(1/3/5s)** | 真实剧本·平均350k tokens·匿名化防先验 | github jiho283/DialSim | **随机打断+时间约束**接近真实压力;无外部工具 |
| MemoryBank | 2023/AAAI24 | 长期陪伴对话 | ❌检索+更新 | frozen / offlineQA / **off-policy** | 用户画像/跨天事件+**遗忘曲线更新** | probing问题+人评(检索acc/正确/连贯) | ChatGPT角色扮演·10天·15用户·194问题 | github zhongwanjun/MemoryBank | 早期把遗忘/更新做卖点;评测小规模probing·中英双语 |
| PersonaMem | 2025/COLM | 个性化(15场景) | ❌QA | frozen / offlineQA / **off-policy** | 静态属性/动态偏好变化/跨session偏好更新 | MCQ/结构化QA·~6k queries | 20persona·180+历史·最多60session·32k/128k/1M三档 | github bowen-upenn/PersonaMem | 把个性化细化成多类in-situ query;无动作无设备 |
| PersonaMem-v2 | 2025/arXiv·OpenReview26 | 个性化+agentic memory | ✅维护2k记忆 | frozen / online(chunk更新) / **off-policy** | 隐式/敏感/反刻板偏好+动态更新 | MCQ+open-ended | 1000persona·300+场景·2万+偏好·128k | 待核实 | 个性化推进到隐式偏好推断+记忆写作;无设备 |
| PrefEval | 2025/ICLR | 偏好跟随 | ❌生成+分类 | frozen / offlineQA / **off-policy** | 显式/隐式偏好+多约束冲突(例:插入无关turn后仍遵循偏好) | LLM-judge+自动指标·**上下文长度→性能曲线** | 3000人工curated·20topic·真实对话干扰·100k | prefeval.github.io | 对抗式偏好设计(非个性化答案与偏好冲突);zero-shot 10turn就崩 |
| LongLaMP | 2024/arXiv | 个性化长文本生成 | ✅RAG个性化 | frozen / offlineQA / **off-policy** | 写作风格/偏好(profile存储) | ROUGE等生成指标 | 4类任务·cold-start vs temporal split | github LongLaMP-benchmark | 个性化扩到长文本生成;时间切分追最新内容 |
| LongMemEval-V2 | 2026/arXiv | web agent经验记忆(多模态) | ✅轨迹动作 | frozen / offlineQA / **off-policy** | static-recall/dynamic-state/workflow/gotchas/premise | 准确率+**query latency·LAFS前沿** | LLM模拟·451问题·haystack最大115M tokens·web+enterprise | github xiaowu0162/LongMemEval-V2 | 统一memory服务接口+延迟指标+多模态轨迹;无设备统一 |
| MemoryAgentBench | 2026/ICLR | 记忆agent统一框架 | 部分(带工具/记忆模块) | frozen / **online(chunk增量)** / **off-policy**(增量ingestion回放) | 准确检索/test-time-learning/long-range/选择性遗忘冲突 | 子集不同指标(EM/substring/LLM-judge) | 重构既有数据集+EventQA/FactConsolidation·103k-1.44M | github HUST-AI-HYZ/MemoryAgentBench | 多能力覆盖+把被测系统类型(LCA/RAG/AM)当对比维度;无设备 |
| HaluMem | 2025/arXiv·OpenReview26 | 记忆系统幻觉专项 | ❌(评记忆系统) | frozen / **每session后评** / **off-policy** | persona/event/relationship·**operation-level错误归因** | **抽取/更新/QA三段+hallucination/omission** | 15k记忆点·~3.5k问题·Long版1M tokens·插入ELI5/数学干扰 | github MemTensor/HaluMem | **把记忆幻觉拆到操作级归因**(extraction/update/QA);评Mem0/MemOS/Zep等 |
| MemBench | 2025/ACL Findings | agent记忆全面评测 | ❌(评记忆机制) | frozen / **按时间步(t输入,t-1靠记忆)** / **off-policy** | factual+reflective记忆·participation vs observation视角 | **effectiveness/efficiency/capacity三类指标** | 长对话+噪声session·10k与100k子集 | github import-myself/Membench | **把capacity+temporal efficiency纳入评测**;评FullMem/Retrieval/MemGPT等 |
| LongBench | 2023/ACL24 | 长上下文理解(多任务) | ❌ | frozen / offlineQA / **off-policy** | 检索/聚合/多跳(非个性化记忆) | EM/F1/ROUGE/EditSim·长度分桶(LongBench-E) | 21数据集标准化·中英双语 | github THUDM/LongBench | 长上下文底座参照(非memory-system);多任务避免needle单一 |

### 知识更新 / 编辑 / 时效性（易漏的一大类，与记忆更新/遗忘/冲突机制强相关）

| Benchmark | 年份/venue | 领域 | 动静态 | 评测什么 | 评分/真值 | insight | 开源/单位 |
|---|---|---|---|---|---|---|---|
| AToKe (Temporal Knowledge Editing) | 2024/AAAI | 模型内部知识更新 | frozen / offline | 时间条件化事实(historical vs current)新旧并存 | HRS/HES/CRS/CES | 知识更新非"替换旧事实"而是"新旧并存+时间条件回答";核心发现 catastrophic forgetting | arxiv 2312.05497 |
| DyKnow | 2024/EMNLP Findings | 时效性事实(对齐Wikidata) | **live(取最新值)** / offlineQA | time-sensitive事实+prompt变体一致性 | 与Wikidata当前+历史值区间比对 | 解决静态benchmark快速过时;live带可复现难题(需固定时间戳) | aclanthology 2024.findings-emnlp.471 |
| DynaQuest | 2025/ACL | 动态时效QA(Wikipedia infobox) | **动态更新(半月)** / 可RAG | 现实变更事实更新(Updated/New分类) | EM/F1 | infobox结构化差异让动态更新可规模化;CARL平衡检索vs参数知识 | aclanthology 2025.findings-acl.1380 |
| UnSeenTimeQA | 2025/ACL | 反污染时序QA | frozen / offline | 顺序/并行事件时间推理 | 合成事实正确答案 | **contamination-free**(不靠真实新闻/百科),解决TSQA需不停更新的困境 | aclanthology 2025.acl-long.94 |

> 说明：上表覆盖 2023-2026 跨类型记忆 benchmark（端侧域 + 通用对话 + 个性化 + 记忆系统专项 + 知识更新）。后续每篇按 skill 14 维回填。星标数/精确规模待逐篇核实 artifact。

---

## 1.5 记忆领域综述 + 方法论文献（写 related work 总纲 / judge 辩护用）

不是单个 benchmark，是领域 survey 与评测方法论，支撑论文的 taxonomy 论证和评分可靠性章节。

### 记忆能力 taxonomy 综述（无单一公认版本，三套主流坐标系正在趋同）
| Survey | 年份 | taxonomy 维度 | 用途 |
|---|---|---|---|
| Rethinking Memory Mechanisms of Foundation Agents | 2026 | substrate(internal/external) × cognitive(episodic/semantic/sensory/working/procedural) × subject(user/agent) | related work 主干总纲；arxiv 2602.06052 |
| Memory for Autonomous LLM Agents | 2026 | write-manage-read loop × temporal-scope/substrate/control-policy | 工程+评测一体；arxiv 2603.07670 |
| Anatomy of Agentic Memory | 2026 | 结构型:轻量语义/实体个性化/情节反思/结构层级 | 批判 benchmark saturation/judge敏感/成本；arxiv 2602.19320 |
| Memory in the Age of AI Agents | 2025 | forms(token/parametric/latent) × functions(factual/experiential/working) × dynamics | function 视角覆盖经验/技能；2512.13564 |
| A Survey on Memory Mechanism of LLM Agents | 2024 | sources × forms × operations | 经典综述+ACM TOIS；arxiv 2404.13501 |
| From Storage to Experience | 2026 | Storage→Reflection→Experience 演化 | 高阶"经验记忆"理论背书；arxiv 2605.06716 |

**结论**：能力 taxonomy 用功能型(working/episodic/semantic/procedural)，系统 taxonomy 用结构型，工程实现用表征×操作。MileTalk 的 C1-C7 应明确放进这三套坐标系做 justification。

### LLM-as-judge 可靠性（回应"为何用 judge"的核武器）
| 论文 | 年份 | 贡献 |
|---|---|---|
| Judge Reliability Harness | 2026 | 系统化扰动测试族(格式/释义/verbosity bias/稳定性/标尺校准)；arxiv 2603.05399 |
| Conformal Prediction Sets + Transitivity | 2026 | 传递性违规诊断 + per-instance 置信集合宽度；arxiv 2604.15302 |
| Judge via Item Response Theory | 2026 | 把 judge 当测量仪器，IRT 分离题目难度/区分度；arxiv 2602.00521 |
| JudgeSense (prompt sensitivity) | 2026 | Judge Sensitivity Score：同义改写下判决一致性；arxiv 2604.23478 |
| BIASSCOPE/JudgeBench-Pro | 2026/ICLR | 自动挖 judge bias；arxiv 2602.09383 |

**对 MileTalk 的启示**：不要只给单点分数，要给 per-instance 不确定性(conformal set 宽度) + 扰动一致性 + 多 prompt 一致性审计。judge prompt 要版本化当协议的一部分。**双语本地化会让 judge 漂移**(JudgeSense)——MileTalk 中英双语需特别注意。

### 数据构造三范式
1. **Persona + Event Chain/Graph**(强可控可解释)：LoCoMo / VehicleMemBench / MileTalk
2. **可扩展 needle-in-haystack 多会话拼装**(测检索/时间/更新)：LongMemEval
3. **仿真世界/生活日志流 + reflection**：Generative Agents / LifeDialBench

### 被 benchmark 评测的记忆系统(常见被测对象)
MemGPT/Letta(虚拟内存分页) · Mem0(生产记忆层) · MemoryOS(STM/MTM/LPM三层) · A-Mem(Zettelkasten链接网络) · Generative Agents(recency+relevance+importance检索)

---

## 1.6 别人怎么做"benchmark 对比表"（设计自己对比表的参照）

从各论文对比表抽取的真实维度套路：
- **LongMemEval Table 1**：Domain / #Sess / #Q / Context Depth / Core Abilities(IE/MR/KU/TR/ABS)
- **MemoryAgentBench Table 1**：#Q / Context Depth / Competencies / **Evaluation Coverage(被测系统类型 LCA/RAG/AM 当列)**
- **HaluMem Table 2**：**Evaluation Granularity(operation/end-to-end) / Timing(每session后/全部后) / Tasks(抽取-更新-QA) / Memory Type / Update / Time Span / Max Context**
- **LoCoMo Table 1**：turns/sessions/tokens / time span / multimodal / 数据来源(crowd vs LLM)
- **MemoryCD Table 1**：**Synthetic vs Real User / Cross-domain / User-level / Real feedback**（真实用户+跨域当杀手锏维度）

**给 MileTalk 对比表加 3 个高价值列**（兼容端侧成本约束）：
1. Evaluation granularity：end-to-end vs stage-wise（HaluMem 式）
2. Evaluation timing：after each session vs after all（HaluMem 式，端侧持续运行系统关键，决定能否做失败归因/regression）
3. Cost axes：latency / tokens-per-query / memory-size（LongMemEval-V2/MemBench 式）

---

## 1.7 MileTalk 自身口径 + C1-C7 ↔ 各域 taxonomy 对齐矩阵

（来自代码/文档实查，带行号可追溯）

### C1-C7 精确定义（`docs/guides/Evaluation.md` L46-L52）
| 能力 | 定义 | 例子（case 类型） | 评分 case_type 映射 |
|---|---|---|---|
| C1 精准检索 | 把对的事实找回来 | 偏好recall、事件recall | schedule_recall / preference_recall |
| C2 时间状态推理 | 处理时间/顺序/状态约束 | 模糊时间导航、时间冲突 | navigation_recall |
| C3 更新版本管理 | 新信息出现后抑制旧值 | 偏好/地址/日程更新后使用 | preference_update / procedural_update |
| C4 归纳抽象 | 多条零散线索归纳规律 | 偏好推理 | reasoning |
| C5 程序性学习 | 学会并复用流程 | 显式/隐式程序性recall | procedural_recall_explicit/implicit |
| C6 主动服务 | 该主动时主动行动 | 主动提醒/主动建议 | scenario metadata / proactive_expected |
| C7 校准抗幻觉 | 没证据时克制不编造 | 回避、拒绝编造、保守澄清 | avoidance |

### MileTalk 协议口径（可填对比表）
- **workload = frozen**（`ARCHITECTURE.md` L3-L8/L139-L144：build 生成冻结 bundle，eval/replay 消费不重生成）
- **eval = online execution**（含工具调用正确性 action_correctness，`EVALUATION_SYSTEM.md` L123-L133/L254-L268）
- **user = on-policy**（LLM user 沿 stage script 主线，但据 assistant 实际输出适应应答：`session.turns` 含 assistant 输出喂回 user；director 用 assistant_turn 判阶段；confirmed_memories 反馈回 user。`user.py` L29-L32 + `session_runner.py` 主循环。注意：「有 script 主线」与「on/off-policy」正交，有主线不等于 off-policy）
- **评分 = LLM-judge 为主 + 客观回退**：Reviewer 产出结构化判断→映射 0/0.5/1→per-case/per-capability/overall(需 C1-C7 全覆盖)；**action_correctness 可由 tool_usage(correct/error/missed call)客观回退**（`scoring.py` L139-L193）
- **ground truth = AnswerStore 运行时预存 + CompiledAnswerSpec 冻结回退**（`EVALUATION_SYSTEM.md` L51-L82；`answer_store.py` L4-L9/L310-L340）

### C1-C7 ↔ 外部 taxonomy 对齐矩阵
| MileTalk | 认知功能型 | LongMemEval | RoboMME | VehicleMemBench(5偏好动态) |
|---|---|---|---|---|
| C1 精准检索 | episodic/semantic | Information Extraction | object | coreference resolution |
| C2 时间状态推理 | working/episodic | Temporal Reasoning | temporal | conditional constraint |
| C3 更新版本管理 | semantic(consolidation) | Knowledge Updates | — | state shift |
| C4 归纳抽象 | semantic | Multi-Session Reasoning | — | (preference conflict 部分) |
| C5 程序性学习 | **procedural** | — | **procedural** | — |
| C6 主动服务 | （行为层，多数 taxonomy 缺） | — | — | — |
| C7 校准抗幻觉 | （元认知，多数缺） | Abstention | — | error correction(部分) |

**关键观察**：C5(程序性)只有 RoboMME 等具身域 taxonomy 才有；**C6(主动服务)几乎所有 taxonomy 都缺**——这是 MileTalk 最独特的能力维度，也是对比表里别人"没法勾"的列。C7 对应 LongMemEval 的 Abstention，有对标但 MileTalk 在车载动作语境下更具体。

---

## 2. 关键维度横向洞察

### 评分机制客观性排序（第 5 维）
状态对齐(VehicleMemBench ESM / MemHome / Chameleon DSR×MSR) > 规则匹配 > LLM-judge(MileTalk/LongMemEval/AMA-Bench) ≈ 人工。
**对 MileTalk 的启示**：action_correctness 已能由 tool_usage 客观回退（部分状态对齐性质），车控类可进一步全状态对齐，LLM-judge 只留开放文本，以回应"为何用 judge"的审稿质疑。

### 动静态三子维度（第 3 维）现状
- 绝大多数 frozen workload；live 极少（仅 LifeDialBench streaming / EverMemBench 按天群 / DyKnow-DynaQuest 时效更新）
- offline QA(通用/对话/个性化域) vs online execution(车载/机器人/家居/GUI)分野明显
- **U=on/off-policy 重判结论**：可执行环境域（车载/机器人/家居/GUI）多为 on-policy（user/环境随 agent 动作改变后续）；纯对话/QA/轨迹回放域多为 off-policy（agent 反应不改变 user 后续话语）。特例：DialSim 虽在线但问题随机抽样不依赖 agent 回答=off-policy；FindingDory/MemHome 为混合（历史收集 off + 执行 on）。
- **MileTalk 落点**：有 script 主线 + LLM user 据 assistant 输出适应 = on-policy，理论背书见 AMemGym（arXiv 2603.01966, ICLR 2026 HKUST+美团）。AMemGym §4.2 **实证** off-policy（复用 gpt-4.1 轨迹做 memory update + 省略交互）引入 reuse bias，导致 memory 系统**排名实质翻转**（AWE ▼3、RAG ▲2），结论 “underscore the necessity of on-policy evaluation … We use on-policy results throughout”。详见 `benchmark_cards/AMemGym.md`。注意 AMemGym 自身是「首句固定锚点 + 后续 on-policy」混合（非完全 on-policy），且单设备无跨设备维度。
- **on-policy 对话口径名单（2026-06-01 实锤）共 4 篇**：CAR-bench、KnowU-Bench、AMemGym、MemGym(τ²-bench track)。均无跨设备，MemGym 还不跨 session。**MileTalk「跨session+跨设备+对话on-policy+action」四元组合独占**；最大威胁 MemoryArena（env-loop on-policy，非对话 user-sim，无跨设备）。两套 on-policy 口径（对话 user-language vs env-loop）须分清，本表 3C 只认对话 user-language 口径。

### 记忆 taxonomy 不统一（第 4 维）
RoboMME(4类) / MIKASA(4类) / LongMemEval(5类) / VehicleMemBench(5类偏好动态)各不相同。
**MileTalk 的 C1-C7 可定位为跨域统一抽象**，并做"C1-C7 ↔ 各域 taxonomy"映射矩阵（待 C1-C7 精确定义后补）。

### "统一"空白（第 1 维）
现有"统一"=统一接口 或 统一多domain，**无人做跨端侧设备形态统一**。MIKASA 最接近但限 RL 域。

---

## 3. 待补充

- ✅ C1-C7 精确定义 + 对齐矩阵已落地（见 §1.7）
- 逐篇核实开源 artifact 状态、star 数、精确规模（当前多为论文描述）
- 第 14 维"对比表反向分析"对最相关的 5-6 篇精读
- RULER / ∞Bench(InfiniteBench) 长上下文检索基准：上轮检索限流未拿到权威链接，待补
- 对比表可加 3 列对齐主流：Evaluation granularity / timing / cost axes（见 §1.6）

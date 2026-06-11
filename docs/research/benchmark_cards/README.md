# Benchmark 深度卡片索引

> 每篇一张「不读原文也能掌握全貌」的 14 维深度卡片，作为 `MEMORY_BENCHMARK_SURVEY.md` 速查表的详情层。
>
> 调研方法见 `./.cursor/skills/survey-memory-benchmark/SKILL.md`。动静态三维口径以 skill ★3 为准：
> - **3A** frozen/live｜**3B** 离线(历史预生成)/在线(agent参与生成)｜**3C** user发话 on-policy/off-policy

## 已完成卡片

| Benchmark | 领域 | 3A/3B/3C | 状态 |
|---|---|---|---|
| [VehicleMemBench](./VehicleMemBench.md) | 车载 | frozen / 离线 / off-policy | ✅ 全文+代码精读 |
| [CAR-bench](./CAR-bench.md) | 车载 | live / 在线 / on-policy | ✅ 全文+代码精读 |
| [MemHome](./MemHome.md) | 家居IoT | frozen / 离线 / off-policy | ✅ 全文精读 |
| [RoboMME](./RoboMME.md) | 机器人 | live / 在线 / off-policy | ✅ 全文+代码精读 |
| [LongMemEval](./LongMemEval.md) | 对话assistant | frozen / 离线 / off-policy | ✅ 全文+代码精读 |
| [HaluMem](./HaluMem.md) | 记忆系统幻觉 | frozen / 离线 / off-policy | ✅ 全文+代码精读 |
| [MemoryArena](./MemoryArena.md) | 通用agent | frozen任务+live执行 / 在线(混合) / off-policy | ✅ 全文精读 |
| [LifeDialBench](./LifeDialBench.md) | 可穿戴lifelog | frozen / 离线 / off-policy | ✅ 全文+代码精读 |
| [RoboMemArena](./RoboMemArena.md) | 机器人操作 | live / 在线 / off-policy | ✅ 全文+代码精读 |
| [FindingDory](./FindingDory.md) | 具身导航(Habitat) | frozen+live / **MIXED**(收集离线/执行在线) / off-policy | ✅ 全文+代码精读 |
| [MIKASA](./MIKASA.md) | 记忆型RL(机器人) | live / 在线 / off-policy | ✅ 全文+代码精读 |
| [AMA-Bench](./AMA-Bench.md) | 通用(6 agent域) | frozen / 离线 / off-policy | ✅ 全文+代码精读 |
| [MemoryAgentBench](./MemoryAgentBench.md) | 通用记忆系统 | frozen / 离线(增量喂入) / off-policy | ✅ 全文+代码精读 |
| [Mem2ActBench](./Mem2ActBench.md) | 持久assistant工具 | frozen / 离线 / off-policy | ✅ 全文精读 |
| [MemBench](./MemBench.md) | 通用记忆机制 | frozen / 离线 / off-policy | ✅ 全文+代码精读 |
| [LongMemEval-V2](./LongMemEval-V2.md) | web agent经验记忆 | frozen / 离线 / off-policy | ✅ 全文+代码精读 |
| [MemGUI-Bench](./MemGUI-Bench.md) | 手机GUI | frozen / 在线 / off-policy | ✅ 全文+代码精读 |
| [KnowU-Bench](./KnowU-Bench.md) | 手机GUI | frozen / 在线 / **on-policy** | ✅ 全文+代码精读 |
| [AndroTMem](./AndroTMem.md) | 手机GUI | frozen / 离线 / off-policy | ✅ 全文+代码精读 |
| [MementoGUI](./MementoGUI.md) | GUI(移动+web) | frozen / 离线 / off-policy | ✅ 全文+代码精读 |
| [STAMP](./STAMP.md) | 手机GUI(虚拟环境) | live / 在线 / off-policy | ✅ 全文精读 |
| [PSPA-Bench](./PSPA-Bench.md) | 手机GUI(真机) | live / 在线 / off-policy | ✅ 全文精读 |
| [MobileMem](./MobileMem.md) | 手机(行为日志) | frozen / 离线 / off-policy | ✅ 全文精读 |
| [PersonalHomeBench](./PersonalHomeBench.md) | 家居IoT | frozen / 离线 / off-policy | ✅ 全文精读 |
| [SimuHome](./SimuHome.md) | 家居IoT(非记忆) | live / 在线 / off-policy | ✅ 全文+代码精读 |
| [HomeBench](./HomeBench.md) | 家居IoT(非记忆核心) | frozen / 离线 / off-policy | ✅ 全文+代码精读 |
| [EgoLife](./EgoLife.md) | 可穿戴(Aria真机) | frozen / 离线 / off-policy | ✅ 全文精读 |
| [ATM-Bench](./ATM-Bench.md) | 多模态个人记忆 | frozen / 离线 / off-policy | ✅ 全文+代码精读 |
| [Chameleon](./Chameleon.md) | 机器人(真实UR5e) | live / 在线 / off-policy | ✅ 全文精读 |
| [3DMem-Bench](./3DMem-Bench.md) | 具身3D(Habitat) | frozen / 离线 / off-policy | ✅ 全文+代码精读 |
| [LMEE-Bench](./LMEE-Bench.md) | 具身导航 | live / 在线 / off-policy | ✅ 全文+代码精读 |
| [LIBERO-Mem](./LIBERO-Mem.md) | 机器人操作 | live / 在线 / off-policy | ✅ 全文+代码精读 |
| [RMBench](./RMBench.md) | 双臂操作(RoboTwin) | live / 在线 / off-policy | ✅ 全文+代码精读 |
| [MemoryBench-SAM2Act](./MemoryBench-SAM2Act.md) | 桌面操作(SAM2Act) | live / 训练离线评测在线 / off-policy | ✅ 全文+代码精读 |
| [EMemBench](./EMemBench.md) | 游戏具身(Jericho+Crafter) | Play live/QA frozen / 在线 / off-policy(QA) | ✅ 全文+代码精读 |
| [MemoryCD](./MemoryCD.md) | 个性化(Amazon真实跨域) | frozen / 离线 / off-policy | ✅ 全文+代码精读 |
| [PrefEval](./PrefEval.md) | 个性化(偏好遵循) | frozen / 离线 / off-policy | ✅ 全文+代码精读 |
| [PersonaMem](./PersonaMem.md) | 个性化(动态画像,v1+v2) | frozen / 离线 / off-policy | ✅ 全文+代码精读 |
| [MemConflict](./MemConflict.md) | 个性化(记忆冲突消解) | frozen / 离线 / off-policy | ✅ 全文+代码精读 |
| [Memora](./Memora.md) | 个性化(forgetting-aware) | frozen / 离线 / off-policy | ✅ 全文+代码精读 |
| [PerMemBench](./PerMemBench.md) | 个性化(storage gating) | frozen / 离线 / off-policy | ✅ 全文+代码精读 |
| [PersistBench](./PersistBench.md) | 个性化(记忆安全/隐私) | frozen / 离线 / off-policy | ✅ 全文+代码精读 |
| [EngramaBench](./EngramaBench.md) | 个性化(cross-space图检索) | frozen / 离线 / off-policy | ✅ 全文+代码精读 |
| [LongLaMP](./LongLaMP.md) | 个性化(长文本生成) | frozen / 离线 / off-policy | ✅ 全文+代码精读 |
| [AMemGym](./AMemGym.md) | 记忆gym(交互式评测) | 混合(env冻结/对话live) / 在线 / **on-policy**(首句锚点) | ✅ 全文+代码精读 |
| [PERMA](./PERMA.md) | 个性化(事件驱动偏好) | live / 在线 / **on-policy**(iterative feedback) | ✅ 全文+代码精读 |
| [Pi-Bench](./Pi-Bench.md) | proactive PA(长程workflow) | 交互式 / 在线 / **on-policy**(hidden intent披露,协议化) | ✅ 全文+代码精读 |
| [STATE-Bench](./STATE-Bench.md) | 企业workflow(MS) | 协议锁定 / 在线 / **on-policy** | ✅ 全文+代码精读(记忆度弱,旁证) |
| [PAL-Bench](./PAL-Bench.md) | 中文个性化助手 | 倾向live / 在线 / **on-policy** | ⚠️ on-policy坐实,余维待全文核实 |
| [LifeSim](./LifeSim.md) | 中文长程个性化 | 倾向live / 在线 / **on-policy** | ⚠️ on-policy代码实锤(论文anchor待补) |

> **3B/3C 重判要点**（颠覆旧表）：
> - 离线（历史预生成）：VehicleMemBench、MemHome、LongMemEval、HaluMem、LifeDialBench、AMA-Bench、MemoryAgentBench、Mem2ActBench、MemBench、LongMemEval-V2、AndroTMem、MementoGUI、MobileMem、**MemoryCD、PrefEval、PersonaMem(v1+v2)、MemConflict、Memora、PerMemBench、PersistBench、EngramaBench、LongLaMP（个性化批次C-2 全部离线）**。
> - 在线（agent 参与生成被考察轨迹）：CAR-bench、RoboMME、RoboMemArena、MIKASA、MemoryArena（混合）、FindingDory（MIXED）、MemGUI-Bench、KnowU-Bench、STAMP、PSPA-Bench。
> - **on-policy（对话 user-sim 口径，本项目 3C）现知 9 个（2026-06-01 广覆盖扫描 + 全文/代码精读核实定终值；此前误判为「仅 4 个」）**：
>   - **记忆/个性化专项 + 已落盘卡片（8 个）**：CAR-bench、KnowU-Bench、AMemGym、MemGym(τ²-bench track)、**PERMA**(arXiv:2603.23231，事件驱动偏好，`interact()` iterative feedback 直到 TERMINATE，代码+论文 quoted)、**π-Bench**(arXiv:2605.14678，proactive PA + 20-session episode，hidden intent 据 agent 是否 targeted 提问披露，代码+论文 quoted，**协议化披露非自然生成**)、**PAL-Bench/Mem-PAL**(arXiv:2511.13410 AAAI2026，**中文** multi-session，User-LLM prompt 含上轮 assistant 输出，代码实锤)、**LifeSim-Eval**(arXiv:2603.12152，**中文**长程，`user_agent.respond(assistant_response)` 代码实锤，论文 anchor 待补)。
>   - **on-policy 旁证（1 个，记忆度弱，单列）**：**STATE-Bench**(microsoft，企业 workflow + BYO procedural memory，`simulator.respond(conversation)` 代码级实锤 on-policy，但主体是 state-tracking 非长期个性化记忆)。
>   - **旁证（非记忆专项，user-sim 方法学参照，未入卡片库）**：tau2-bench 本体、RealUserSim、SalesSim。
> - **⚠️ 修正记录（重要）**：此前「on-policy 仅 4 个」严重偏低——根因是横扫任务 `bg_67acfc65` 落 fallback 模型空返回、重做任务只实锤已知候选未广扫。2026-06-01 五路广覆盖扫描（对话/个性化/agent+user-sim/proactive/中文车载端侧）+ 4 路全文代码精读核实，才补出 PERMA/π-Bench/STATE-Bench/PAL-Bench/LifeSim 共 5 个新 on-policy（全部代码或论文 quoted 坐实）。**传统对话记忆 benchmark（LoCoMo/MemoryBank/MSC/ConvChronicles/MemoryAgentBench/LongMemEval-V2）经代码级核实全部 off-policy**；on-policy 高发区是 **proactive + 个性化 + 中文圈 + tool-use 工作流**。
> - **两套 on-policy 口径必须分清**：①**对话 user-sim on-policy**（user 语言随 agent 变，本项目 3C 列专用）= 上述 9 个；②**agent-environment loop on-policy**（环境反馈/状态随 agent 动作变，更宽泛）= MemoryArena/MemGym(非τ²轨)/EMemBench/MemGround 等。**我们 3C 只认 ①**。
> - **MileTalk 独占性论述（2026-06-01 定稿）**：**「on-policy 稀缺」已彻底不成立**（确认 9 个对话 on-policy，多个跨 session）。**唯一硬核壁垒是「跨设备」**——五路广扫 + 全部精读，**9 个 on-policy 无一覆盖「跨设备一致性」**（同一用户手机↔车机↔音箱记忆迁移），智能家居的「多设备」是同环境多设备控制非跨设备记忆迁移。**MileTalk 独占「跨设备 + on-policy + action 闭环 + 车载长期记忆」四元组合**。最接近威胁 **π-Bench**（proactive+跨session+on-policy+action，**仅缺跨设备**，是同赛道最高威胁，related work 必收并正面区分）。次级威胁 PERMA（缺 action+跨设备）。**差异化叙事必须以「跨设备」为锚，不能再主打「on-policy 稀缺」。**
> - **PerMemBench 维持 off-policy（实锤确认）**：dual-simulator 仅数据生成阶段 on-policy；评测对被测对象读快照做检索/QA → off-policy。
> - **AMemGym reuse-bias 背书（MileTalk「on-policy 优于 off-policy 回放」弹药）**：4.2 实证 off-policy 复用 gpt-4.1 轨迹致 memory 系统排名翻转（AWE ▼3、RAG ▲2）。详见 [AMemGym 卡片](./AMemGym.md)。
> - 其余在线的（robot/RL/GUI execution）都是环境/screen 状态变但 user 语言固定 = off-policy。
> - **方法学可借**：HaluMem（operation-level 三段诊断）、LifeDialBench（online 防泄漏协议）、Mem2ActBench（blinded discriminator + parameter-level F1/TA）、MemBench（capacity + temporal efficiency 端侧指标）、LongMemEval-V2（Insert/Query 接口 + LAFS latency frontier）、CAR-bench（Pass^k 一致性）、KnowU-Bench（proactive act/ask/silent 拆分对标 C6）、FindingDory（两阶段 collect/execute 隔离 + HL/LL 分层诊断）、RoboMemArena（CSR 分阶段进度）、AndroTMem（ASM 结构化中间状态 + TCR 绑因果）、PSPA-Bench（TDG process-graph + APR/PPR）、MementoGUI（memory-control 四算子，但 proxy 指标有 gap）、STAMP（M-Acc 隔离记忆 + token budget 冲突轴）、MobileMem（non-conversational behavior traces 视角）、**Memora（FAMA = MPA−λ(1−FAA)，presence/absence 双 rubric 显式惩罚陈旧记忆，最适合 C3 update/forgetting）**、**MemConflict（dynamic/static/conditional 冲突 taxonomy + 双层评估 AA/SEH@K/SRS + UOCS/CRS + prefix-at-query-time 防泄漏，最适合 C3 版本管理）**、**PerMemBench（storage gating 二分类 F1/FNR/FPR 拆解漏记 vs 乱记）**、**PrefEval（adversarial preference design + context-length collapse curve + 4类 error taxonomy）**、**PersonaMem（7类 in-situ query taxonomy + agentic memory 2k-token 压缩）**、**EngramaBench（composite=0.5F+0.25abstention+0.25insight，abstention 单独计权防强答虚高）**、**PersistBench（cross-domain leakage + memory-induced sycophancy 安全/隐私轴，端侧记忆尤其敏感）**、**MemoryCD（Real User + Real feedback + cross-domain cold-start 的数据真实性对照）**、**LongLaMP（temporal split：最新一条做 test 的严格防泄漏）**。
> - **"统一"反驳素材**：MIKASA（RL 接口统一）、AMA-Bench（应用域拼盘）、MemoryAgentBench（LCA/RAG/AM 协议对齐）——三者都非 MileTalk 的跨设备统一。
> - **个性化批次C-2 共识**：9 篇个性化 benchmark 全部 **frozen/离线/off-policy + no action/no device**。MileTalk 的 **on-policy + cross-device + action 闭环** 是这一整批的共同空白；反过来这批在 C3（dynamic preference / conflict / forgetting）的诊断粒度（FAMA / UOCS / CRS / error taxonomy）是 MileTalk 可直接借鉴的细化设计。

## 待写（按优先级）

### P1-批次C-3（下一步）
- 对话基线：LoCoMo / Conversation Chronicles / DialSim / MemoryBank
- 长上下文/知识更新：LongBench / AToKe / DyKnow / DynaQuest / UnSeenTimeQA

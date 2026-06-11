# AMemGym 种子调研：on-policy 评测版图 + 引用网络 + user-simulator 方法学

- 时间：2026-06-01 01:30（Asia/Shanghai）
- 类型：外部调研（论文全文 + 开源代码精读）
- 种子文献：AMemGym（arXiv:2603.01966, ICLR 2026, HKUST + 美团, repo `AGI-Eval-Official/amemgym`）
- 上游：延续 benchmark 卡片体系；3A/3B/3C 口径以 `survey-memory-benchmark` SKILL ★3 为准

## 任务
用户主张「AMemGym 是完全的 on-policy」，要求先核实再以它为种子启动调研。核实 + 4 方向并行：① 落盘 AMemGym 卡片 + 补抓 4.2 reuse-bias ② 引用网络版图 ③ 横扫 on-policy 同类挑战独占性 ④ user-simulator 方法学专题。

## 核实结论：AMemGym 不是「完全」on-policy，是「首句 off-policy 锚点 + 后续 on-policy」混合
- **后续回合 on-policy（确凿，代码证据）**：`_generate_user_followup()` 把含「latest assistant response」的对话历史拼进 prompt 生成 user 下一句；主循环每轮先 `agent.act()` 再生成 followup。✅ 满足 3C on-policy。
- **首句 off-policy（caveat）**：`hist is None` 时 `current_user_input = query`，首句 = 离线预生成的固定 state-bearing utterance；论文原话 "we use these fixed initial state-bearing utterances to begin each conversational session"。
- **按 3C 整体判 on-policy**，但须保留两个 caveat：① 首句固定锚点；② user sim 被 schema-hiding prompt 约束（"DO NOT reveal schema values"），on-policy 偏「响应澄清/延展」而非真实用户复杂适应博弈。
- **3A/3B/3C 终判**：混合(env 冻结/对话 live) / 在线 / on-policy(首句锚点)。

## 4.2 reuse-bias 实证（MileTalk「on-policy 优于 off-policy 回放」最强弹药）
- off-policy 定义（quoted TeX L48-49）：复用 **gpt-4.1 的 on-policy 轨迹**做 memory update + 省略交互过程。
- 结论句（quoted L47）："Off-policy evaluation introduces reuse bias, undermining memory optimization and configuration selection, particularly for agents."
- 偏差机制（quoted L50-52）：agent 的 memory operations 与其独特 interaction patterns 强耦合，复用别人轨迹是 "sub-optimal proxy"。
- **关键数值（Table on-vs-off，含 ΔRank 排名翻转）**：Memory Agents 下 AWE-(2,4,30) on .291/off .253 (Δ.038) ▼3、AWE-(4,4,30) ▼3、RAG-(2,4,30) ▲2、AWI ▲1——**off-policy 下 memory 系统排名实质翻转**；LLMs 偏差较弱但有例外 gemini-2.5-flash-lite Δ.065 ▼2。
- 立场句（quoted L52）："These findings underscore the necessity of on-policy evaluation … We use on-policy results throughout the remainder of this paper."
- caveat：4.2 未报告 Spearman/Kendall 等排名一致性相关系数（仅 ΔRank + 定性），引用时用「排名实质翻转」而非「相关系数」。
- 背书强度：从「中-强」升级为 **强**。

## 引用网络版图（bg_a5c21414）
### 上游（AMemGym 引用谁）
- **on-policy/user-sim 方法学先例**：MINT(2309.10691, tool-use multi-turn + language feedback)、ToolSandbox(NAACL 2025 Findings, stateful/interactive tool-use)、CollabLLM(2502.00640, user simulation 训练长期协作)。
- **被归为 static/off-policy 的记忆 benchmark（AMemGym Table 1 点名）**：MSC、RealTalk(2502.13270)、DialSim、LoCoMo、PerLTQA、LongMemEval(2410.10813)、PersonaMem(2504.14225)、MemoryAgentBench(2507.05257)。Mem0(2504.19413) 作 baseline 实现来源。
- 核心批评口径：它们评测时把对话/轨迹当固定上下文，没把「被测 agent 输出会改变后续用户行为」纳入数据生成闭环 → reuse bias。

### 下游/同期 on-policy 交互式记忆评测（候选威胁，多为 inferred 待实锤）
| 工作 | 链接 | 3C 初判 | 跨session | 跨设备 | action |
|---|---|---|---|---|---|
| MemGym | arXiv:2605.20833 | on-policy(部分,tau2 track) inferred | 长轨迹/未必离散session | 未找到 | 是(agentic) |
| MemoryArena | arXiv:2602.16313 | on-policy(env-loop) | 是(multi-session interdependent) | 未找到 | 是 |
| PerMem-Bench | arXiv:2605.25535 | 偏 off-policy(dual-sim 生成阶段) inferred | 是(多月timeline) | 未找到 | 否 |
| RealUserSim | arXiv:2605.20204 | user-sim 方法学(非benchmark) | 不适用 | 不适用 | 不适用 |
| EMemBench | arXiv:2601.16690 | on-policy(轨迹依赖,VLM游戏) | 部分 | 未找到 | 是 |
| MemGround | arXiv:2604.14158 | on-policy(env-loop,游戏) | 不明确 | 未找到 | 是 |
| MemoryCD | arXiv:2603.25973 | off-policy | 是(多年跨域) | 未找到(跨域≠跨设备) | 否 |
| MemoryBench(THUIR) | arXiv:2510.17281v6 | 学习流程 on-policy ≠ 3C 对话 on-policy | 未找到 | 未找到 | - |

> ⚠️ 注：引用网络调研由 fallback 模型部分完成，上述 3C 多为 inferred；MemGym/MemoryArena/PerMem-Bench/RealUserSim 已派 `bg_a8280148` 重新实锤。同时它提示需核对我们已有的 MemoryArena(标 off-policy)/PerMemBench(标 off-policy) 卡片 3C 是否需修正——待实锤结果定。

### 初步结论（待实锤确认）
- **on-policy「优于 off-policy 回放」已不再 AMemGym 独家背书**：2026 出现 MemoryArena/MemGym 等 agentic-loop 交互式评测。但需区分两类 on-policy：对话 user-sim on-policy（CAR/KnowU/AMemGym）vs agent-environment loop on-policy（MemGym/MemoryArena/EMemBench/MemGround）。
- **跨设备维度：本轮所有工作均未找到把「跨设备一致性」作为核心评测维度**——MileTalk 潜在独占空间。
- **MileTalk 四元组合（跨session+跨设备+on-policy+action）在 2026 同期仍很强**；最大威胁 MemoryArena（跨session+action+causal dependence 最接近，但无对话 user-sim 个性化 + 无跨设备）。

## user-simulator 方法学专题（bg_0d1190cb）
### 三大范式
- **Agenda-based（状态机）**：ConvLab-3 / UserSimCRS——强可控强复现可验证，但语言多样性差、难覆盖开放域长程漂移。
- **LLM-based prompt sim**：τ²-bench / ArkSim / SimulatorArena——自然多样便宜，但漂移/泄漏/不可复现/难对齐 GT。
- **记忆评测专用 schema-grounded + roleplay（AMemGym 范式）**：离线生成结构化 GT，on-policy 时 user LLM 只负责「自然暴露」并用 schema-hiding 防直接报答案。

### 五类关键机制（带 permalink 证据）
1. **防泄漏/schema-hiding**：AMemGym followup prompt 显式给 Full Schema + "DO NOT reveal values"（`sample_interactions.py#L24-L63`）；另列「可透露信息」白名单。缺口：公开实现里「自动泄漏检测→重采样」未找到通用代码，需自研。
2. **state exposure 一致性**：AMemGym 首句固定锚点（`sample_init_queries` coverage assert + 首轮 query 起手）；followup 只取 `conversation_history[-2:]` 降漂移（代价：真实感下降）。
3. **可复现性**：AMemGym interactions 落盘 + `--off_policy_dir` 回放；τ²-bench orchestrator `set_seed` + temperature=0；ArkSim prompt template + 变量版本化记录。
4. **GT 对齐**：AMemGym 离线 `check_query_state_exposure()`（从 utterance 反推 state 值，失败 `refine_query()`）；注意 on-policy 运行时未再强校验 followup 是否仍对齐，仍可能对话级 GT 漂移。
5. **on/off 可比**：AMemGym 同一 pipeline 两分支（on-policy 生成 / off-policy 读 interactions 回放），剥离 user 生成噪声做 apples-to-apples。

### 给 MileTalk 的可借鉴清单（按痛点）
- ①不可复现 → **双轨运行（on-policy 生成 + off-policy 回放）必须做**：把 user sim 每轮输出写 `interactions/` 并支持 replay（AMemGym 已验证）。
- ②GT漂移/泄漏 → schema-hiding 升级为「结构化禁区 + 自动审计（硬规则+judge 二段式）→ 泄漏则重采样/回退固定模板」（AMemGym prompt 侧已验证，自动审计需自研）。
- ③不真实 → persona/goal/knowledge 注入（ArkSim）+ length control（SimulatorArena），但不得牺牲 GT 对齐/可比。
- ④on/off 不可比 → 同一 pipeline 两分支 + 同一蓝图 + 存档 interactions（AMemGym 已验证）。
- 历史窗口：MileTalk 现在 `UserAgent._create_chain` 把 `session.turns` 整段塞进 prompt，会放大 on-policy 漂移；建议改「只喂最近 K 轮」或「可回放摘要」。
- 终止条件：AMemGym「不得早停」适合记忆评测（需足够轮次形成读写利用证据链），但保留 τ²-bench 式 stop token 作异常逃生通道。

### 参考索引
- AMemGym: https://arxiv.org/abs/2603.01966 ｜ https://github.com/AGI-Eval-Official/amemgym
- τ²-bench: https://arxiv.org/pdf/2506.07982 ｜ https://github.com/sierra-research/tau2-bench
- ArkSim: https://github.com/arklexai/arksim ｜ SimulatorArena: https://github.com/microsoft/SimulatorArena
- UserSimCRS: https://github.com/iai-group/UserSimCRS ｜ ConvLab-3: https://github.com/ConvLab/ConvLab-3

## 落盘产物
- 新增卡片 `docs/research/benchmark_cards/AMemGym.md`（含 4.2 reuse-bias 实证）
- 更新 `benchmark_cards/README.md`：AMemGym 入表（第 45 张）；on-policy 清单 2→3 篇；新增 reuse-bias 背书要点

## 待办/缺口
- `bg_a8280148` 实锤 MemGym/MemoryArena/PerMem-Bench/RealUserSim 的 3C，确认是否新增「真对话 on-policy」、是否需修正 MemoryArena/PerMemBench 卡片 3C 标注。→ **已完成，见下「实锤结果」**。
- 横扫任务原 `bg_67acfc65` 因 fallback 模型(gpt-5.4-nano)返回空，已由 `bg_a8280148`(librarian/sonnet) 替代。
- user-sim 方法学结论可后续沉淀为 MileTalk on-policy user 设计文档（用户未要求改代码，仅调研）。

## 实锤结果（bg_a8280148，2026-06-01 02:00，代码+论文实锤）
| 候选 | 对话 user-sim on-policy? | env-loop on-policy? | 跨session | 跨设备 | action | 卡片处置 |
|---|---|---|---|---|---|---|
| MemGym τ²-bench track (2605.20833) | **是(真,代码实锤)** | 是 | **否(单episode)** | 否 | 是 | 加入 on-policy 名单(对话口径) |
| MemoryArena (2602.16313) | 否(无user-sim) | 是(multi-session env-loop) | 是 | 否 | 是 | **维持 off-policy**,卡片补口径澄清注 |
| PerMem-Bench (2605.25535) | 仅数据生成阶段;评测对被测对象**否** | 否/弱 | 是 | 否 | 否 | **维持 off-policy**(实锤正确) |
| RealUserSim (2605.20204) | user-sim 方法学(非benchmark) | - | - | - | - | 不入卡片;方法学参考 |

### 关键厘定
- **两套 on-policy 口径必须分清**：①对话 user-sim on-policy（user 语言随 agent 变，本项目 3C 专用）；②agent-environment loop on-policy（环境反馈随 agent 动作变，更宽泛）。**我们 3C 只认 ①**。MemoryArena 是 ② 不是 ①，故 3C 维持 off-policy。
- **on-policy 对话口径名单 3→4 篇**：加 MemGym τ²-bench track（代码实锤：tau2 `UserSimulator._generate_next_message` + `flip_roles` 生成 user 回复）。但 MemGym **单 episode 不跨 session**。
- **MileTalk 四元组合（跨session+跨设备+对话on-policy+action）实锤确认仍独占**：4 篇对话 on-policy 全无跨设备，MemGym 还不跨 session；跨session+action 最接近的 MemoryArena 是 env-loop 非对话 user-sim 且无跨设备。**所有 2026 同期工作均无「跨设备一致性」核心维度**——MileTalk 最硬壁垒。最大威胁 MemoryArena。
- 代码实锤证据：MemGym `src/memgym/gym/tau2_bench/env.py`(@f7ae080) + tau2 `user_simulator.py#L206-L266`(@fcc9ed6)；PerMemBench `4_dialogue_gen.py#L315-L386` + `run_utils.py` + `7_memory_retention_eval.py`(@0992351)。MemoryArena/RealUserSim 官方 runner 未开源（无 SHA，以论文为准）。

### 卡片处置（已执行）
- MemoryArena 卡片：3C 维持 off-policy，新增「口径澄清」注（区分 env-loop vs user-language on-policy）。
- PerMemBench 卡片：off-policy 标注经实锤确认正确，无需改。
- 索引 README：on-policy 对话口径名单 3→4（加 MemGym），新增「两套口径分清」+「四元组合独占实锤确认」段。

## 下一步
- 收 `bg_a8280148` 实锤结果，定 on-policy 名单终值 + 修正卡片标注（如需）。
- 回填 `MEMORY_BENCHMARK_SURVEY.md` 大表（AMemGym 行 + on-policy 计数更新）。

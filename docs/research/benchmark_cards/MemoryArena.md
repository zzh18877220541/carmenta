# MemoryArena

> **一句话**：通用 agent 记忆 benchmark，用 multi-session、subtask 互相依赖的 **Memory-Agent-Environment loop** 测"memory 是否真能驱动后续 action 决策"。结果显示很多在 LoCoMo 等 recall 基准近饱和的系统，在这种 memory-to-action 闭环里 SR/PS 仍很低。memory-to-action 闭环对标，但非设备统一。
>
> 论文：arXiv:2602.16313｜站点：memoryarena.github.io｜正式评测代码 repo 未找到（站点 Code 按钮指向 github.com 首页）｜单位：Stanford/UCSD/UIUC/Princeton/Pittsburgh/2077AI

---

## 1 领域
通用 agent，跨 4 environments，每 task 由多个 interdependent subtasks（以 session 顺序执行）组成：
1. Bundled Web Shopping（网购导航）
2. Group Travel Planning（带偏好约束的规划）
3. Progressive Web Search（渐进式信息检索）
4. Sequential Formal Reasoning: Math & Physics（形式推理）

## 2 工具/动作
每 subtask 内有 agentic actions + environment feedback，action 后果通过 memory 影响后续 subtask：
- Web Shopping：`[search]/[click]/[buy]`，subtask 2 需复用 subtask 1 买到的相机机身做 lens 兼容。
- Group Travel：tools `FlightSearch/RestaurantSearch`。
- Progressive Search：多轮 search+reasoning，每步加一个 constraint，最终答案须满足全部。
- Formal Reasoning：`[reasoning]/[calculation]`，后续 subtask 复用前序推导。

## 3 动静态（Dynamics）
- **3A = frozen 任务 + live 执行**：任务 human-crafted（instruction/candidates/constraints 固定），但 agent 每 session 内做 action 接 feedback 形成 loop。
- **3B = 大多在线（混合）**：subtasks 顺序执行，memory 用该 session 的 `(observations, actions)` 更新（`M←UPDATE(M, (o,a))`）——**被复用的 prior-session experience 主要来自 agent 自己 earlier session 的行为**，是在线。**特例**：Group Travel 的 base traveler 计划是给定固定（offline seed），后续 traveler 由 agent 生成。
- **3C = off-policy**：subtask 指令是数据集固定，不随 agent 表现动态改写 user utterances。环境 state change ≠ on-policy。
  - **口径澄清（2026-06-01 实锤复核）**：MemoryArena 无对话 user-simulator，user utterances 固定 → 按本项目 3C（专看 user 语言是否随 agent 变）**判 off-policy，维持不改**。注意它存在「agent-environment loop on-policy」（环境反馈/可观测状态随 agent 动作变）——这是**另一套更宽泛口径**，不等于我们 3C 的 user-language on-policy，不要混判。官方评测 runner 未开源（无代码 SHA 实锤），以论文定义为准。

## 4 记忆类型
- 被测 memory 机制：long-context buffer / external memory（MemGPT/Mem0/ReasoningBank）/ RAG（BM25/embedding/MemoRAG/GraphRAG）。
- 任务级 memory：episodic（记之前买的相机机身）、constraint（累积检索约束）、plan/state（记之前 traveler 行程槽位）、derivation（复用前序推导）。

## 5 评分 + ground truth
- **SR (Task Success Rate)**：task 是否完全成功（shopping/travel 看是否满足全约束；search/reasoning 看 final subtask correctness）。
- **PS (Progress Score)**：`PSS_i = |通过 subtasks| / |全部 subtasks|`，再对 N task 平均。
- **sPS (soft PS)**：Group Travel 因 hard SR/PS 近 0，按满足 constraint 比例给部分分。
- GT：Web Shopping 有 GT + distractors，人工验证 compatibility chains，保证唯一兼容 item。

## 6 数据构造
- 规模：766 tasks（Table 1）；各环境（Table 2）Shopping 150 / Travel 270 / Search 256 / Math 40 / Phys 20。
- pipeline（强人工参与）：Shopping 从 WebShop 扩展（兼容树+accept-reject map+人工验证链+保唯一解）；Search 从 BrowseComp-Plus 分解成因果有序 subqueries+人工二次验证；Travel 从 TravelPlanner 单 traveler GT 加到 5-8 人 JOIN/RELATION 约束保唯一解。

## 7 开源
站点 + GitHub Pages 源码 repo（star 0）。**正式评测代码 repo 未找到**。HF 数据页访问失败。

## 8 时间尺度 + 防泄漏
多 session/subtask 顺序执行，平均 action steps 57（Table 1 #S 57）。专门防泄漏机制未找到。

## 9 被测对象 + baseline
long-context（GPT-5.1-mini/GPT-4.1-mini/Claude-Sonnet-4.5/Gemini-3-flash）+ external memory（MemGPT/Mem0/Mem0-g/ReasoningBank）+ RAG（BM25/embedding/MemoRAG/GraphRAG）。整体 SR/PS 低，Group Travel SR/PS 近 0。

## 10 失败归因
external memory/RAG 不一定赢 long-context，归因两点：① representation mismatch（external memory 返回压缩/重排信息，与 agent 推理习惯不对齐）；② training mismatch（memory 系统未与 task agent 联合优化）。

## 11 语言 / 多模态
英文 text-only，tool-call style 动作，无图像/音频（多模态未找到）。

## 12 难度分层 / 抗饱和
按 **subtask interdependency depth k** 看 SR@k 衰减（依赖跨更多 session→性能持续衰减）。Progressive Search 单 session >122k tokens 致 long-context 更快退化。

## 13 insight
现有评测把 memorization 与 action 分离，而现实两者紧耦合，需在完整 Memory-Agent-Environment loop 中评测。

## 14 对比表反向分析
- **Table 1 列**：是否评 memory mechanism / agentic actions / env feedback / multi-session / interdependent subtasks + 规模。
- **没列（= MileTalk 入口）**：device-form unification（通用环境非设备统一）；proactive（默认 session-level memory 每 subtask 开头 retrieve 一次，非主动回忆）；abstention/uncertainty（指标只 SR/PS/sPS）；procedural skill 独立指标（未找到）。

## vs MileTalk
- **共同**：都测 memory-to-action（非静态 recall），memory 影响后续决策。
- **差异**：① 通用环境 vs 车载设备；② 3B MemoryArena 大多在线但 Group Travel 有 offline seed，3C off-policy；MileTalk 在线 + on-policy（乘客/调度随 agent 行为改指令才是 on-policy）；③ proactive/abstention/procedural 非主轴。
- **可借**：subtask interdependency depth 的 SR@k 衰减曲线，可借鉴做 MileTalk 难度分层与抗饱和分析。

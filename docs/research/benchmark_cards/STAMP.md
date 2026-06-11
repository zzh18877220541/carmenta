# STAMP (Memory-World)

> **一句话**：用"可控虚拟手机环境 + 可验证的显式 memory variables（what / when-write / when-retrieve）"训练 mobile GUI agent，把"context window 与 token-heavy screenshots 冲突导致视觉历史丢失"当核心瓶颈，并提出 Memory-World benchmark 用 **M-Acc/T-Acc** 专门量化记忆正确性。token/context budget 冲突当核心轴，对 MileTalk 端侧约束有参照。
>
> 论文：arXiv:2605.29324《STAMP: Training Explicit Memory for Mobile GUI Agents in Controllable and Scalable Virtual Environments》｜代码：未找到｜单位：通义实验室（阿里）+ 北京交大｜venue：arXiv

---

## 1 领域
mobile GUI agent，long-horizon + memory。环境是 controllable and scalable virtual environments（synthetic-leaning，程序化生成，非真实 App 录制）。

## 2 工具/动作
agent 每步输出 `y_t = (c_t reasoning, a_t action, m_t memory)`，a_t 可执行（虚拟环境），每步 s_t→s_{t+1}。原子 GUI ops（tap/swipe/text）枚举未明确（inferred）。

## 3 动静态（Dynamics）
- **3A = live**：任务含 executable environment e，轨迹 (s_t, y_t, s_{t+1})，含 online RL rollout。
- **3B = 在线**：online RL rollout trajectory τ，agent 输出 action 使环境推进，被测轨迹由 agent 生成。（训练含离线 SFT，但评测是在线 exec + pass@1/pass@3。）
- **3C = off-policy**：评测用固定 L1/L2/L3 难度协议（预写任务文本），无用户语言随 agent 在线适配。

## 4 记忆类型（显式 memory variables）
- 记忆表示：每步输出显式 m_t（无需记忆则 m_t=∅）。
- **what to remember**：例 verification code、item price（旧截图丢弃后若未写入文本就永久丢失）。
- **when to write**：合成任务显式控制信息出现时刻；agent 须在源截图丢弃前 externalize 进 m_t；训练用 b_t∈{0,1} 标记该步是否需记忆 + 目标记忆 ~m_t。
- **when to retrieve**：transient info 在某步出现，须在后续某步检索；STAMP 显式控制检索时机。

## 5 评分 + ground truth
- **T-Acc（Task Success Accuracy）** + **M-Acc（Memory Accuracy，直接对齐 ground-truth transient knowledge 量化记忆保真度）**。
- 可控虚拟环境 → 自动验证 task outcomes + memory correctness。M-Acc 单样本 g_i∈{1,0.5,0}（automated evaluator 语义匹配）。

## 6 数据构造
虚拟环境由 seed config 控制 latent factors（style/layout density/semantic content）+ inject memory dependencies（what/when/retrieve）。static verification 后执行收集成功轨迹，对齐环境规格恢复 step-level memory supervision (b_t, ~m_t)。step-level action/memory critic 过滤噪声标签。human QC 未找到。

## 7 开源
**代码未找到**（"STAMP"重名多）。通义实验室+北京交大。arXiv。

## 8 时间尺度 + 防泄漏
long-horizon mobile GUI（跨多步保存 transient info）。train/test split/seed 去重/anti-contamination 未找到。

## 9 被测对象 + baseline
Stamp-GUI（从 GUI-Owl-1.5-8B-Think 训练）+ general multimodal models + GUI-specialized models。Memory-World 报 T-Acc + M-Acc；AndroidWorld-M / MemGUI-Bench 报 pass@1/pass@3 按 L1/L2/L3 分级。

## 10 失败归因
核心机制：context window 有限 + screenshots token-heavy → 丢旧截图 → 未在丢弃前写入文本 → 信息永久丢失 → downstream hallucination/失败。

## 11 语言 / 多模态
多模态：每步 s_t 含截图（讨论截图丢弃与视觉历史）+ 文本侧 reasoning/memory + 可执行 action。指令英文。

## 12 难度分层 / 抗饱和
AndroidWorld-M / MemGUI-Bench 用 L1/L2/L3 分离 memory 难度与 general action 难度 + pass@3。Memory-World 是否分层未找到。

## 13 insight
"fundamental conflict between limited context windows and token-heavy images"——常见做法 progressively discard older screenshots，致 transient visual details 永久丢失。这是 token/context budget vs screenshot history 的结构性冲突。

## 14 对比表反向分析
- **wins**：token/context budget 冲突当根因轴；可控虚拟环境 + 可验证 GT（自动恢复 b_t/~m_t）；显式 memory variables（what/when-write/when-retrieve）；记忆性能隔离评估（M-Acc 单独量化记忆正确性）。
- **没列（= MileTalk 入口）**：synthetic-leaning（虚拟 sandbox，真实 App 外部效度不明）；cross-session/long-term personalization（更多 in-episode 长轨迹内记忆保真）；跨设备；运行时 KV-cache/压缩等系统优化。

## vs MileTalk
- **3 动静态**：live / 在线 / off-policy。
- **共同**：都把 context budget 当 agent memory 硬约束（STAMP 明确把 token-heavy screenshots 加入冲突）。
- **可借**：① token/context budget vs 多模态历史的设计空间；② 显式 memory variables 三元组（what/when-write/when-retrieve）可做竞品对齐维度；③ M-Acc 把记忆正确性单独量化（memory-isolated 评估）。
- **差异**：STAMP synthetic-leaning + controllable virtual env；MileTalk 偏真实交互/真实记忆世界，须在"可控性 vs 真实性"做区分。

# RMBench

> **一句话**：dual-arm（双臂）manipulation 记忆 benchmark，核心贡献是用 **Task Memory Complexity (TMC)** 把"任务需要记多少关键过去观测"做成**难度轴**（**M(1) vs M(n)**），而非按内容类型 taxonomy。基于 RoboTwin 2.0 + SAPIEN，9 任务 + 真实世界实验。记忆复杂度分层对 MileTalk 难度分层有直接借鉴。
>
> 论文：arXiv:2603.01229《RMBench: Memory-Dependent Robotic Manipulation Benchmark》（ICML under review）｜代码：github.com/RoboTwin-Platform/RMBench（MIT, ~132 star）｜站点：rmbench.github.io

---

## 1 领域
双臂机器人操作（bimanual），基于 RoboTwin 2.0 + SAPIEN。仿真为主 + 真实世界（X-One dual-arm platform）。

## 2 工具/动作
diffusion transformer (DiT) 预测连续动作序列，执行前缀长度 Δ。obs：RGB + third_view + qpos + endpose。

## 3 动静态（Dynamics）
- **3A = live**：按 rollout episodes 在仿真执行策略产轨迹算 success rate。
- **3B = 在线**：evaluated over 100 rollout episodes，策略 rollout 生成轨迹（训练用 50 demonstrations 离线）。
- **3C = off-policy**：固定 global instruction g，`language_num: 1`，无 user language 实时变化。

## 4 记忆类型（TMC 复杂度分层，非内容 taxonomy）
- **TMC = Task Memory Complexity**：衡量最少需保留多少 task-relevant past observations 才能最优决策。
- **M(1)**：需保留 1 个关键过去观测消歧。例：Observe and Pick Up / Rearrange Blocks / Put Back Block / Swap Blocks / Swap T。
- **M(n)**：需保留 n 个关键过去观测（non-local multi-step temporal dependencies）。例：Blocks Ranking Try / Press Button / Cover Blocks / Battery Try（repeated exploration/trial-and-error）。
- **是难度分层轴，不是内容类型 taxonomy**（"explicitly stratifies memory requirements across difficulty"）。

## 5 评分 + ground truth
success rate，9 任务（5 M(1) + 4 M(n)）。每任务训练 50 demos，评测 100 rollout episodes。real-world：每任务 100 demos，40 rollout trials。

## 6 数据构造
仿真 50 demos/task（repo `episode_num: 50`）+ real-world 100 demos/task。fine-grained language annotations 对齐 action-observation pair。总数据集规模汇总数字未找到。

## 7 开源
github ~132 star MIT。RoboTwin-Platform。ICML under review。

## 8 时间尺度 + 防泄漏
M(n) 需 long-term retention over extended horizons。Planning Module 以 subtask termination 触发（planning calls O(T)→O(N)）。防泄漏未找到。

## 9 被测对象 + baseline
DP/ACT（non-pretrained）/Pi0.5/X-VLA（pretrained）+ Mem-0（作者）。关键（Table 1）：Mem-0 M(1) avg 52.8%/M(n) avg 28.5%/总 42.0%。real-world（Table 3）：Mem-0 22.50%/Pi0.5 5.83%/ACT 0.00%。

## 10 失败归因
baseline "predicts next action solely from current observation"，non-Markovian 不可靠。Mem-0 real-world 多数失败来自 imprecise block manipulation（非高层 planning）。

## 11 语言 / 多模态
视觉 RGB + 文本指令（task goal/subtask）+ action-observation 对齐的密集语言注释。

## 12 难度分层 / 抗饱和
**M(1)/M(n) 就是分层**（5 M(1) + 4 M(n)）。抗饱和：用"需记忆的关键过去观测数量"做难度轴比"任务内容类别"更难刷分；M(n) 强制 repeated trial 拉开 memory module 差异。

## 13 insight
把"记忆需求"抽象成可标注可扩展的复杂度指标 TMC，用 M(1)/M(n) 分层；强调是 task-centric criterion 而非针对某记忆架构。Mem-0 拆 Planning Module（key memory window）+ Execution Module（anchor + sliding window）+ Subtask End Classifier。

## 14 对比表反向分析
- **wins**：**memory-complexity tiering（TMC）**（按记忆复杂度而非内容类型分层）；dual-arm（9 任务）；sim + real。
- **没列（= MileTalk 入口）**：cross-session（episode 内 POMDP history，无跨会话/跨天）；on-policy（固定指令）。

## vs MileTalk
- **3 动静态**：live / 在线 / off-policy。
- **最值得借（难度分层）**：把 MileTalk 记忆任务从"按内容类型 taxonomy（profile/facts/preferences）"转向 **TMC 难度轴**——M(1)=需记 1 条关键过去信息（一次性口令/一次偏好）；M(n)=需记并累计 n 条分散关键信息（含反复试错累计）。
- **3C 提醒**：RMBench off-policy；MileTalk 若做 on-policy（user 语言随 agent 变）则是 RMBench 空白，应在表里标 omitted。

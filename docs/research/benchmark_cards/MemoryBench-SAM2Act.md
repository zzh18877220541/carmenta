# MemoryBench (SAM2Act robot)

> **一句话**：SAM2Act+ 随附的"刻意破坏 Markov property"的 tabletop manipulation micro-benchmark，3 个任务专测 spatial memory 与 action recall/backward reasoning，指标主要是每任务 success rate（BC policy 在仿真 rollout）。早期小规模、窄 taxonomy。
>
> 论文：arXiv:2501.18564《SAM2Act》（ICML 2025）｜代码：github.com/sam2act/SAM2Act｜数据：HF hqfang/memorybench｜单位：University of Washington 等
>
> **消歧**：这是 SAM2Act 机器人 MemoryBench（reopen_drawer/put_block_back/rearrange_block，RLBench/CoppeliaSim），**不同于**已收录的 agent-memory MemBench（import-myself）。

---

## 1 领域
tabletop manipulation（仿真为主，CoppeliaSim/RLBench 扩展）+ 部分真实机器人验证（Franka Panda，但 MemoryBench 本身是仿真）。

## 2 工具/动作
RLBench（Franka Panda）。language-conditioned BC 预测 action heatmaps，RLBench 执行 rollout。原子技能：drawer 开合/按钮按压/block pick-and-place。

## 3 动静态（Dynamics）
- **3A = live**：policy 放进 RLBench/CoppeliaSim step-by-step 执行，环境状态随动作变。
- **3B**：训练离线 BC（100 demos/task + hold-out 25），评测在线 rollout（25 episodes，仿真执行）。
- **3C = off-policy**：训练数据是固定 demonstrations（非当前策略在线采样）。

## 4 记忆类型（窄 taxonomy，3 任务 3 点）
刻意破坏 Markov（"same ot, different action histories → different next actions"）：
1. **3D spatial memory (z-axis)**：reopen_drawer（记哪个 drawer 曾打开）。
2. **2D spatial memory (x-y)**：put_block_back（记 block 初始 patch）。
3. **action recall / backward reasoning**：rearrange_block（逆向推理哪块第一/该移走）。

## 5 评分 + ground truth
每任务 success rate（均值±std，Table 3）。任务有 scripted success condition（drawer/patch/block state）。success predicate 代码级定义未找到。

## 6 数据构造
每任务训练 100 demonstrations + hold-out 25（仿真 scripted demos）。数据放 `data_memory/`，HF hqfang/memorybench。

## 7 开源
github sam2act/SAM2Act + HF hqfang/memorybench。stars/likes 静态证据未找到。ICML 2025。

## 8 时间尺度 + 防泄漏
多步序列（close→press button→reopen 等），step 数未给。**防泄漏：standardized language instructions 防空间信息泄露** + repo waypoint 更新减少 execution 信息泄漏（无 memory 时应接近 random）。

## 9 被测对象 + baseline
SAM2Act（无显式 memory）vs SAM2Act+（Memory Bank/Encoder/Attention）vs RVT-2。关键：SAM2Act+ MemoryBench 显著高于无 memory baseline（arXiv 主文 avg ~91.3%，项目页 94.3，版本差异）。

## 10 失败归因
single-task setting 隔离非记忆原因（"opening wrong drawer rather than unrelated mid-task failures"）。更细 failure taxonomy 未找到。

## 11 语言 / 多模态
language-conditioned + 多视角图像/点云重建/虚拟相机渲染（multi-view transformer）。

## 12 难度分层 / 抗饱和
每任务 2-4 variations + 插 button press 破坏 Markov。抗饱和弱（仅 3 任务，易被专项结构 overfit，micro-benchmark 属性）。

## 13 insight
通过显式 memory 模块（Memory Bank/Encoder/Attention）把过去动作/观测编码进 belief state，显著提升非 Markov manipulation；并防 instruction 泄漏。

## 14 对比表反向分析
- **wins**：任务机制干净地"强制 memory"（形式化 same ot/different required action）；语言泄漏显式控制。
- **没列（= MileTalk 入口）**：early small-scale（仅 3 任务，窄 taxonomy）；cross-session/长期记忆（单 episode 内非 Markov recall）；on-policy（BC demos off-policy）。

## vs MileTalk
- **3 动静态**：live / 训练离线评测在线 / off-policy。
- **定位**：robot manipulation memory micro-benchmark；MileTalk C1-C7 taxonomy 更广。
- **差异**：early small-scale + 窄 taxonomy + in-episode spatial/action recall（非跨会话），训练 offline BC 非 on-policy——MileTalk 覆盖面与跨 session 更强。

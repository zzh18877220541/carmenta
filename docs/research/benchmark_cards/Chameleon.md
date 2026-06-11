# Chameleon

> **一句话**：真实 UR5e 上的机器人操控记忆 benchmark+建模，核心是把 Success Rate 分解成 **SR = DSR × MSR**——把"记忆驱动的决策是否正确"(Decision Success Rate, chance-adjusted κ) 与"执行操控是否成功"(Manipulation Success Rate) 解耦。这套 SR 分解是回应"LLM-judge 客观性/可诊断性"质疑的核武器。
>
> 论文：arXiv:2603.24576《Chameleon: Episodic Memory for Long-Horizon Robotic Manipulation》（2026）｜代码：github.com/gxyes/MARS_Chameleon（~11 star，"Code coming soon"）｜单位：NTU MARS Lab + A*STAR I²R + NUS

---

## 1 领域
真实机器人 UR5e（Camo-Dataset）。单臂。real 为主，配套仿真未找到。

## 2 工具/动作
obs = 两路 RGB（front + hand-mounted）+ proprioception + optional phase indicator。动作 = 生成未来 EE pose trajectory（horizon H）再用 IK 执行。manipulation（抓/移/放/倒调料/杯子交换）改场景状态。

## 3 动静态（Dynamics）
- **3A = live（偏）**：deployed on physical UR5e，独立 real-world trials，非离线回放。
- **3B = 在线**：policy 在真实 UR5e 实时生成并执行 EE 轨迹，被测轨迹由 rollout 产生。
- **3C = off-policy**：无对话 user；输入是传感器+phase indicator，无 user language 回合。

## 4 记忆类型（3 类，每类带例）
1. **Episodic memory**（情景/瞬时变量）：例 Clean a specified plate（需回忆之前发生什么）。
2. **Spatial memory**（遮挡下位置追踪）：例 Play shell game（杯子交换后外观相同）。
3. **Sequential memory**（子目标时间顺序）：例 Add various seasonings（避免重复/遗漏）。

## 5 评分 + ground truth
- **SR = DSR × MSR**：SR 端到端；**DSR (Decision Success Rate)** 衡量记忆相关决策选对（多候选选对目标/分支）；**MSR (Manipulation Success Rate)** 衡量给定决策后执行成功。
- **DSR(κ)**：DSR 受猜中概率影响，用 Cohen's kappa 做 chance-adjustment。
- GT：训练用 ground-truth future pose trajectories；决策 GT 来自任务定义（具体标注流程未找到）。

## 6 数据构造
Camo-Dataset（真实 UR5e）。teleoperated demonstrations + human-in-the-loop control 保质量。精确规模（demos/trials 数）未稳定定位。

## 7 开源
github ~11 star，"Code coming soon"（未实际开源）。NTU/A*STAR/NUS。arXiv。

## 8 时间尺度 + 防泄漏
long-horizon manipulation（序列任务多阶段长序列干扰）。防泄漏未找到。

## 9 被测对象 + baseline
Chameleon（记忆架构）vs Diffusion Policy / Flow Matching / ACT / Memory Bank / Vanilla Mamba / w/o Memory。关键（Table 2）：Episodic DSR(κ) 100/MSR 86.1/SR 86.1；Spatial 73.5(60.3)/94.4/69.4；Sequential 72.2(71.2)/50.0/36.1。

## 10 失败归因
**SR=DSR×MSR 拆分本身是诊断**：区分"记错/取错导致决策错"(DSR↓) vs "决策对但执行失败"(MSR↓)。对 judge 客观性的价值：把争议聚焦到"决策正确性(可客观定义/chance-adjusted κ)"与"物理执行鲁棒性"两个更可控子问题。

## 11 语言 / 多模态
多模态：双视角 RGB + proprioception + phase indicator。自然语言指令未找到（更像纯感知-控制）。

## 12 难度分层 / 抗饱和
episodic/spatial/sequential 三类。抗饱和靠 **perceptual aliasing**（shell game 决策时杯子外观相同，使无记忆/相似度检索接近 chance）。

## 13 insight
"occlusion and state changes can make decision-time observations perceptually aliased … same observation may arise from different interaction histories"；"memory must be written as disambiguated, indexable events … retrieved based on decision utility rather than similarity"。

## 14 对比表反向分析
- **wins**：**SR=DSR×MSR 可诊断分解**（chance-adjusted κ）；真实 UR5e；episodic/spatial/sequential taxonomy 明确。
- **没列（= MileTalk 入口）**：cross-session/跨天（偏单 episode 历史依赖）；on-policy user；proactive；abstention。

## vs MileTalk
- **3 动静态**：live / 在线 / off-policy。
- **最值得借（强相关 judge 客观性）**：直接借**总分分解**思路——把 MileTalk 最终得分拆成 ① Memory-Decision score（该不该提起/引用是否正确，可客观核验 + chance-adjusted）② Execution/Outcome score（行动后果是否满足任务）。"SR=DSR×MSR" + κ 模板很适合对冲"裁判不稳定/主观"的攻击面。
- **风险**：repo 未开源（"Code coming soon"），数据下载未找到，短期只能按论文描述对齐。

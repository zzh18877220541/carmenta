# RoboMemArena

> **一句话**：长时程（avg >1000 steps）+ 强记忆依赖（68.9% subtasks）的机器人操作记忆基准。任务由 VLM 自动拆解、用 AnyGrasp + 原子函数自动生成演示，评测用 BDDL（Behavior Domain Definition Language）目标 + stage-level predicates，同时给 TSR/CSR，暴露 reactive policy 的"记忆鸿沟"。
>
> 论文：arXiv:2605.10921（2026）｜代码：github.com/OpenHelix-Team/RoboMemArena（~84 star）｜数据：HF RoboMemArenaBenchmark/RoboMemArena｜单位：HKUST(GZ)/ZJU/Westlake/Tsinghua｜站点：robomemarena.github.io

---

## 1 领域
仿真（26 任务）+ 真实机器人（5 任务）。桌面/家居 manipulation（抽屉/柜子/微波炉/篮子/倒液），每任务多 subtasks。真实任务在 AgileX Cobot Mobile Aloha Platform。仿真单机器人型号未找到。

## 2 工具/动作
- adapter 输出 `[horizon, action_dim]` numpy 数组，action_dim=7（end-effector actions），送入 `OffScreenRenderEnv` 执行，policy rollout 触发状态变化。
- BDDL goal predicates 例：Task1 要求 cookies+tomato_sauce 都 In basket；Task18 把 chocolate_pudding+butter 从 cabinet1 搬到 cabinet2。
- 低层执行 = AnyGrasp-based autonomous generation + predefined primitives。

## 3 动静态（Dynamics）
- **3A = live**：评测每 episode 用 `current_seed=seed+ep` resample 环境初始状态（数据集本身 frozen，但评测 resample）。
- **3B = 在线**：被测 policy 动作送入环境执行，产生的 rollout trajectory 就是被评分对象，非回放预录轨迹。
- **3C = off-policy**：task prompt 由 `task_id→prompt` 映射在 episode 开始前固定传入，无 reactive user utterances。环境 state 变≠on-policy。

## 4 记忆类型（4 类 reactive failure modes，每类带任务例子）
1. **Transferring**（多物体搬运映射）：*Transfer Sauce Milk Juice*——"把 tomato sauce/milk/orange juice 从 cabinet1 搬到 cabinet2"。
2. **Occlusion**（遮挡/关门后不可见状态）：*Put Butter in Empty Drawer*——"按顺序打开所有抽屉，把 butter 放进空的那个"。
3. **Counting**（重复动作次数）：*Pour Wine into Mug Twice*——"往杯子倒酒两次"。
4. **Sequential**（顺序依赖+跨步指代）：*Put Cookies Sauce into Basket in Order*——"先把 cookies 放进篮子，再把 tomato sauce 放进同一个篮子"。

## 5 评分 + ground truth
- **TSR (Task Success Rate)**：多个 stage-level predicates **全满足**才算成功。
- **CSR (Cumulative Success Rate)**：每任务完成的 verification stages 占比（进度分）。
- GT 来源：最终 goal 来自 BDDL goal expression（解析后检查最终环境状态）；stage-level GT 来自每任务的 stage check functions。

## 6 数据构造
- 三阶段自动 pipeline：① VLM-Driven Task Decomposition；② AnyGrasp-Based Autonomous Generation；③ Multi-Conditioned Keyframe Extraction。
- 规模：26 任务×100 成功演示 = 2600 trajectories → 15,100 keyframe-aligned short segments；平均 1076 steps/task。真实 5 任务。
- HDF5 含 actions/agentview_rgb/eye_in_hand_rgb/ee_states/gripper_states/joint_states。
- 人工：manually refine 不合适的 decompositions（比例/一致性统计未找到）。

## 7 开源
github ~84 star。HF 数据集。leaderboard 站点。

## 8 时间尺度 + 防泄漏
- long-horizon：avg >1000 steps/episode（1076）。评测 50 rollouts/task。
- 防泄漏：未找到明确机制（仅 seed=100 起每 episode+1 的复现约定）。

## 9 被测对象 + baseline
VLA + 带 memory 的 VLA/VLM-planner（reactive policy = 只看当前帧）。baseline：π0.5 / HiF-VLA / MemoryVLA / MemER + 作者的 PrediMem。仿真总平均：π0.5 21.5%TSR/38.7%CSR、MemER 27.3%/49.1%、PrediMem 38.5%/55.2%。真实：PrediMem 52 / MemER* 40 / π0.5 20。

## 10 失败归因
"Binary success alone insufficiently informative"——CSR 用 verification stages fraction 量化进度，区分 partial completion vs total failure。代码层 stage（过程完成）与 goal（最终完成）分开，"They can disagree"。

## 11 语言 / 多模态
语言 instruction/prompt 输入；视觉双路 RGB（agentview top-down + eye_in_hand wrist）+ 低维 state。

## 12 难度分层 / 抗饱和
结构性难度 = 四类 reactive failure modes（next action depends on info no longer visible）。抗饱和：GT oracle 远高于现有策略，baseline TSR 低（"clear memory gap"）。显式 easy/hard 分层未找到。

## 13 insight
现有机器人记忆 benchmark 缺 memory formation 的多模态标注、任务覆盖与结构复杂度有限、限于仿真无真实评测。RoboMemArena 从零构建大规模具身记忆 benchmark。

## 14 对比表反向分析
- **Table 1 列**（8 项，RoboMemArena 全勾）：Long Horizon / Auto Instr. Gen. / Atomic Subgoals / Scalable Gen. / Autonomous Grasp / State Oracle / Native Keyframes / Real-World Eval.
- **没列（= MileTalk 入口，inferred）**：reactive user / on-policy dialog（明确 off-policy）；cross-session 跨会话/跨身份长期记忆（focus 单 episode 长时程 manipulation）；abstention（只 TSR/CSR）。

## vs MileTalk
- **共同**：都把 memory 当瓶颈（它 68.9% history-dependent subtasks），都用长时程放大差异。
- **差异**：① manipulation 域 vs 车载；② 记忆类型 transferring/occlusion/counting/sequential vs 车载的跨时段地点/人/事件/偏好/路线；③ 3B 在线 rollout vs MileTalk 在线对话；④ **3C off-policy（固定 prompt）vs MileTalk on-policy（用户追问/改口/纠错）**——这是 MileTalk 可打的点；⑤ 无 abstention、无 cross-session 长期记忆。
- **可借**：CSR 分阶段进度诊断 + stage/goal 分离思想，可回应"只给二元成功太粗"的 judge 质疑。

# LIBERO-Mem

> **一句话**：机器人操作的 **object-level POMDP** 记忆压力测试套件，用 Object Motion/Sequence/Relation/Occlusion 四类 object-centric 记忆任务 + **subgoal-aware** 评分 + **object instance IDs + masks + per-object subgoal flags**（state-alignment 雏形），暴露 VLA 在 non-Markovian/partial observability 下失效。客观对齐评分在 manipulation 域的范例。
>
> 论文：arXiv:2511.11478《Rethinking Progression of Memory State in Robotic Manipulation: An Object-Centric Perspective》（AAAI 2026）｜代码：github.com/libero-mem/libero-mem（MIT/数据 CC BY 4.0, ~18 star）｜单位：Arkansas/CMU/DFKI/Liverpool 等

---

## 1 领域
机器人 manipulation（仿真，LIBERO/Habitat 系）。单臂桌面 pick-and-place/swap。定位为 POMDP（current obs 不充分，最优决策依赖历史）。

## 2 工具/动作
pick up/lift/place back/swap/move basket 等。改物体位姿 + 容器包含关系（on/in/contain_region），是 subgoal 检查依据。

## 3 动静态（Dynamics）
- **3A = live**：交互式 sim rollout（按 seeds 重复运行算成功率/子目标）。
- **3B = 在线**：评测 agent rollout 生成轨迹（"repeated for N seeds"）。数据集提供 offline demos 但被测策略评估是在线 rollout。
- **3C = off-policy**：固定 task/instruction（Table 2），无 user language 自适应。

## 4 记忆类型（object-centric 4 类）
- **OM = Object Motion**：记住 last action（pick up/place down）。例 T1/T2。
- **OS = Object Sequence**：记住物体被操作几次（视觉线索不足）。例 T3-T6（3x/5x/7x 重复）。
- **OR = Object Relation(s)**：跟踪物体关系的时间顺序（left to right）。例 T7-T8（swap/rotate）。
- **OO = Object Occlusion**：遮挡下靠过去放置记忆选目标（object permanence）。例 T9-T10。

## 5 评分 + ground truth
- **subgoal-aware**：任务用 Sequence(→) 和 Or(∨) 算子分解成 symbolic subgoals 做细粒度评测（Table 2 给 subtask goals）。
- **state-alignment 雏形**：每 timestep 含 **object instance IDs + masks + per-object subgoal completion flags**。repo 每帧每 object 编码 `<name>:<seg_id>,<bbox>,<interaction_count>`。
- 让"记忆是否对齐到正确对象"可客观验证（非主观/LLM-judge）。

## 6 数据构造
非 Markov/POMDP 保证（存在两轨迹某时刻 obs 相同但 state/required action 不同）。每任务 200-700 frames，120 trajectories（100 train + 20 val），共 10 tasks / 1200 demos。pipeline：init state 生成 → 收集 demos → refine 加 object-centric labels → merge HDF5。

## 7 开源
github ~18 star（code MIT, data CC BY 4.0）。多校。AAAI 2026。

## 8 时间尺度 + 防泄漏
单 episode 200-700 frames，short & long-horizon。防泄漏明确条款未找到。

## 9 被测对象 + baseline
VLA baselines（OpenVLA/π0/SlotVLA）+ Embodied-SlotSSM。关键：LIBERO-Mem 上 π0+SlotVLA avg 5.0%，Embodied-SlotSSM avg 14.8% subgoal completion。

## 10 失败归因
现有 VLA 在 non-Markovian/POMDP 差，因"absence of structured memory and temporal reasoning"。难点：observation aliasing（同视觉 obs 不同 state）+ object identity ambiguity（同外观 bowl/plate 仅 asset ID 不同）。

## 11 语言 / 多模态
RGB(-D) + 自然语言 instruction + object-centric metadata 文本字符串（vision + object-text + action 接口形态）。

## 12 难度分层 / 抗饱和
repo 标 Tiered=✅。任务从单次 pick-place（T1/T2）到 7 次重复（T6）到 multi-object swap（T7/T8）。抗饱和：temporal scaling stress-testing over extended episodes。

## 13 insight
"Humans effortlessly recall past interactions with specific objects … Such object-level challenges are inherently POMDP … optimal decisions depend on the history"。

## 14 对比表反向分析
- **wins**：object-centric + POMDP aliasing 强约束；**subgoal-aware objective scoring**（Sequence/Or 分解）；**state-alignment 雏形**（object IDs/masks/subgoal flags 可客观验证记忆对齐）；temporal scaling 压测。
- **没列（= MileTalk 入口）**：object-centric 概念跨域抽象（依赖物体实例/掩码强结构化信号）；on-policy（off-policy）；cross-session（episode 内历史 200-700 frames）。

## vs MileTalk
- **3 动静态**：live / 在线 / off-policy。
- **最值得借（强相关 judge 客观性）**：**object-centric state alignment + subgoal-aware objective scoring**——不靠 LLM-judge，把"记忆是否正确"落到可计算指标。MileTalk 可借结构：把记忆拆成若干可检查 subgoals/progress signals，每步提供可对齐 entities/IDs（非机器人域可用 tool-call IDs/file symbols/web entities/dialogue referents），减少只靠最终答案的饱和与偶然性。

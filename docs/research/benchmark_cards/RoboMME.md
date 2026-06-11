# RoboMME

> **一句话**：面向 memory-augmented robot manipulation 的标准化基准，用 4 类认知记忆（temporal/spatial/object/procedural）把 16 个长时序、非马尔可夫任务系统化拆开测，配套 MME-VLA（基于 π0.5 的多种 memory 表示与集成方式）做受控对比。其 4 类 taxonomy 可对齐 MileTalk C1-C7。
>
> 论文：arXiv:2603.04639（ICML 2026 Oral）｜代码：github.com/RoboMME/robomme_benchmark + robomme_policy_learning｜数据：HF Yinpei/robomme_data_h5｜单位：UMich + Stanford + Figure AI｜站点：robomme.github.io

---

## 1 领域
robot manipulation（机械臂操作）+ memory-augmented policy evaluation。Gym-like env（step/reset），仿真为主 + 4 个真实机器人迁移任务。具体机器人型号/仿真引擎在 repo 文档未明确（未找到）。

## 2 工具/动作
- **4 种 action space**：`joint_angle`（7关节+夹爪）、`ee_pose`（xyz+rpy+夹爪）、`waypoint`（同 ee_pose 但离散关键帧）、`multi_choice`（Video-QA 用）。夹爪 closed=-1/open=1，absolute actions。
- obs：双视角 RGB（front/wrist）+ eef_state + joint_state + gripper_state。
- 评测是 `env.step(action)` 循环直到 terminated/truncated，典型 online control，状态随动作改变。

## 3 动静态（Dynamics）
- **3A = live**：交互式环境在 test time 接收 action，实时推进状态与终止。
- **3B = 在线**：episode index/seed 固定，但**被测 rollout trajectory 由 agent action 通过 env.step 生成**，不是 replay 固定轨迹。（注：部分任务有 conditioning video input 作为初始 obs，但不改变"轨迹由 agent 生成"判定。）
- **3C = off-policy**：无对话式 user；`task_goal` 从 `info["task_goal"][0]` 读固定 instruction。环境状态变≠on-policy（无 reactive user language）。

## 4 记忆类型（4 类，每类带任务例子）
1. **Temporal memory**（Counting suite / *PickXtimes*）：例 "重复 pick-and-place 三次后按按钮停止"——需累计 episode 内重复次数。
2. **Spatial memory**（Permanence / *VideoUnmask*）：例 "看视频后拿起藏着绿方块的容器"——目标当前被遮挡，靠过去视频推断位置。
3. **Object memory**（Reference / *VideoRepick*）：例 "看视频认出被拿起的方块，再把同一个拿起放下两次"——跨时间 identity binding。
4. **Procedural memory**（Imitation / *PatternLock*）：例 "看视频后用机械臂上的 stick 复现同样的 pattern"——复现 demonstrated trajectory（"how"）。

## 5 评分 + ground truth
success rate（`info["status"]=="success"`）。每个 task 的具体 success criteria（颜色/顺序/碰撞约束）在 Appendix E，本次未完整抓取（未找到）。

## 6 数据构造
- 仿真：16 长时序任务 / 1,600 demonstrations / 770k timesteps。split：train 100 / val 50 / test 50 episodes，**seeds 全固定**。HDF5 格式（含 is_video_demo / is_subgoal_boundary / is_completed）。
- 真实：4 real-world tasks 镜像 4 suites。
- demo 采集方式/人工 QC：未找到。

## 7 开源
benchmark repo ~108 star + policy_learning ~50 star。HF 数据 Yinpei/robomme_data_h5 + 模型 Yinpei/mme_vla_suite。ICML 2026 Oral。

## 8 时间尺度 + 防泄漏
- within-episode long-horizon，**非马尔可夫**（"identical observations can arise from different histories yet require different actions"）。
- 固定 seeds + 固定 test split 防评测随机性；训练/测试视频是否去重未找到。

## 9 被测对象 + baseline
被测 = 能输出该 action space 的 policy（含 memory-augmented VLA），16 任务 / 800 test episodes。baseline = MME-VLA suite（π0.5 backbone × memory 表示 Symbolic/Perceptual/Recurrent × 集成 Memory-as-Context/Modulator/Expert，共 14 variants）。关键数字（站点）：FrameSamp+Modul 44.51% overall；GroundSG+Oracle 84%；人类 90.5%。

## 10 失败归因
`info["status"]` 区分 success/fail/timeout/ongoing/error。更细 failure taxonomy（wrong object/collision/missed timing）未找到。

## 11 语言 / 多模态
多模态：vision（front/wrist RGB±depth）+ proprioception（eef/joint/gripper state）+ language（task_goal）+ conditioning video。

## 12 难度分层 / 抗饱和
HDF5 setup 有 `difficulty` 字段（固定），但具体分层枚举/是否用于 leaderboard 分档未找到。

## 13 insight
"Open-world robotic manipulation often requires reasoning over history... relying solely on immediate perception for action prediction is insufficient." 缺少覆盖多种 memory 类型的标准基准。

## 14 对比表反向分析
- **强调列**：16 任务/4 suites success rate、memory type taxonomy（T/S/O/P）、video-conditioned + non-Markov + partial observability。
- **没列/弱（= MileTalk 入口，inferred）**：跨 session/跨 episode long-term memory（现有主要 within-episode）；对话式 user adaptation（off-policy）；abstention/uncertainty；主动记忆写入策略（更像 policy 内部 memory 表示，非 agent 主动构建外部 memory store）。

## vs MileTalk
- **taxonomy 对齐（inferred）**：temporal≈C2、spatial/object≈C1、procedural≈C5。但 RoboMME 的 procedural 是**低层运动模式复现**（retrace pattern），MileTalk C5 更可能是**高层流程/计划/长期驾驶行为程序**。
- **域差异**：单机器人操作域 vs 车载长期记忆。
- **动静态**：RoboMME = live/在线/off-policy；MileTalk = frozen/在线/on-policy（差在 on-policy user）。
- **差异化**：MileTalk 可突出 RoboMME 没覆盖的：跨 session procedural（多天/多路线/多任务链）、带 reactive user language 的程序修正、主动记忆写入。

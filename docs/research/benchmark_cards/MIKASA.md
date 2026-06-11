# MIKASA

> **一句话**：MIKASA（Memory-Intensive Skills Assessment Suite for Agents）是记忆型 RL 基准套件，含记忆任务分类法 + 统一 Gym 接口的 MIKASA-Base + 机器人桌面操作 MIKASA-Robo（32 tasks），是"最接近 unified memory suite"的尝试。但它的"unified"本质是 **RL 环境/接口统一**，**不是跨设备/跨会话的统一**——MileTalk 立"统一"framing 时必须与它区分。
>
> 论文：arXiv:2502.10550《Memory, Benchmark & Robots》（ICLR 2026）｜代码：MIKASA-Robo（~107 star）+ MIKASA-Base（~8 star）@ CognitiveAISystems｜单位：AIRI / MIPT / HSE

---

## 1 领域
memory-intensive RL 基准：通用记忆 RL 环境集（MIKASA-Base）+ 机器人桌面操作（MIKASA-Robo 32 tasks，repo 已扩到 VLA 90 tasks）。"unified"= 把开源 memory-intensive envs "consolidates under a common Gym-like API"。

## 2 工具/动作
- MIKASA-Robo：ManiSkill/Gymnasium 环境，`control_mode="pd_ee_delta_pose"`，触碰/推/抓/旋转/放置/按按钮。
- MIKASA-Base：Gymnasium API，`gym.make(env_id)` + step loop。

## 3 动静态（Dynamics）
- **3A = live**：可交互模拟，`env.step(action)` 逐步推进，任务按 `elapsed_steps` 改变可见性/阶段。
- **3B = 在线**：benchmark "runs one seeded episode stream per task"，agent rollout 生成被测 trajectory。（注：另发布 22,500 trajectories/6M+ transitions 但那是训练数据，非评测固定回放。）
- **3C = off-policy**：RL setting 无对话 user；VLA 版 instruction 也是 manifest/环境预置固定（`language_instruction` 列）。

## 4 记忆类型（4 类，每类带例）
1. **Object Memory**：RememberColor——briefly 显示 target cube 颜色，hidden，reappear，须记 color identity。
2. **Spatial Memory**：TakeItBack（记 cube 初始 pose 再返回）/ Intercept（记 rolling ball 位置序列估速拦截）。
3. **Sequential Memory**：ChainOfColors——顺序看颜色序列，按相同顺序选择。
4. **Memory Capacity**：BunchOfColors（同时记一组颜色集合）/ SeqOfColors（依次出现可任意顺序选）。注：capacity = working memory span（同 episode 内同时记多 items），**不是**跨会话长时记忆。难度按 3/5/7 items 分档。

## 5 评分 + ground truth
Success Rate（100 evaluation episodes，mean±sem）。GT：环境内部存 oracle info（如 `self.oracle_info = self.true_color_indices`）。

## 6 数据构造
- MIKASA-Robo-VLA：22,500 PPO/motion-planning oracle trajectories（6M+ transitions），格式 NPZ/RLDS/TFDS/LeRobotDataset v3。
- MIKASA-Base：多环境（MemoryCards/MemoryMaze/VelocityOnlyCartPole...），README 给 obs/action 类型 + memory task 类型。
- MIKASA-Base 总 transition/trajectory 数未找到。

## 7 开源
MIKASA-Robo ~107 star + MIKASA-Base ~8 star @ CognitiveAISystems。AIRI/MIPT/HSE。ICLR 2026。

## 8 时间尺度 + 防泄漏
within-episode 短/中/长 horizon（VLA manifest 有 Max Length + Horizon Split Short/Medium/Long）。明确遮挡机制（RememberColor "hidden...delay...reappear"）。固定 START_SEED 组织评测；严格防泄漏协议未找到。

## 9 被测对象 + baseline
- Online RL：PPO（MLP vs LSTM）/ SAC / TD-MPC2。关键：PPO-LSTM 在 3 colors 优于 MLP，但 5/9 colors SR 近零；sparse reward 下两者连 3-color 都解不了。
- Offline RL：Decision Transformer / RATE / BC / CQL / Diffusion Policy（多数解不了，尤其 Capacity/Sequential 高难）。
- VLA：Octo / OpenVLA（Octo-small 在 RememberColor5/9 SR 降到 0.17/0.11）。

## 10 失败归因
靠任务类型分类 + 难度分档观察退化（3/5/9 colors 造成 SR 阶跃式下降）。环境有 oracle_info + 阶段控制，理论可归因"没记住 cue / 没跟踪序列 / 容量溢出 / 控制失败"。统一 failure taxonomy 脚本未找到。

## 11 语言 / 多模态
RL 版视觉（RGB）+ proprioception。VLA 版每任务有 natural-language instruction，多相机（base + wrist views）。

## 12 难度分层 / 抗饱和
显式难度分档：RememberColor/Shape 候选数 3/5/9；Capacity/Sequential 3/5/7 items。抗饱和靠分类型+分难度+多任务集合。adversarial/OOD protocol 未找到。

## 13 insight
RL 记忆评测碎片化、环境分散、聚焦单一记忆类型，故提出 MIKASA-Base 把环境统一到 common Gym-like API，目标 reproducibility/fair comparison/systematic evaluation。

## 14 对比表反向分析
- **wins**：RL memory taxonomy（Object/Spatial/Sequential/Capacity）+ 任务集；统一 Gym 接口；32 原子化 tabletop tasks；同时支持 online RL/offline RL/VLA 三视角。
- **没列（= MileTalk 入口，尖锐版）**：
  - **RL-limited**：核心是 RL/VLA agent 在仿真环境，不覆盖对话式 assistant 真实工作流记忆。
  - **无对话 on-policy user**（指令固定写 CSV/环境常量）。
  - **缺跨会话 long-term memory**（memory 基本 within-episode，horizon split 仍 episode 内）。
  - **无 proactive/abstention/tool-use safety/procedural-as-skill-reuse 的基准化**（score 主要 SR）。
- **核心论点**：MIKASA 的 unified = "Gym-like API + 任务集合"，**不是跨 device-form 统一**。

## vs MileTalk
- **3 动静态**：live/在线/off-policy。
- **关键区分**：MIKASA = "unified memory RL benchmark suite"；MileTalk 若 claim "unified memory suite"，须强调统一对象是 **assistant 跨场景记忆能力（对话+工具+长期）/ memory representation/retrieval/policy across modalities & devices & sessions**，而非"把一堆任务放进同一个 API"。
- **MileTalk 应把这些写成 MIKASA 未覆盖维度**：on-policy user language、跨会话持久记忆、主动策略（proactive/abstention），并明确 MileTalk 不是"RL-only unified"。

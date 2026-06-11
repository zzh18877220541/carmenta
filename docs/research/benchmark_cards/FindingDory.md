# FindingDory

> **一句话**：在 Habitat 里用"两阶段（collect experiences → execute）"把"记忆检索"从"探索"里剥离出来，专门测 VLM/embodied agent 在长时序、多地点、动态场景下能否从历史交互视频里找对关键帧/路标，再用低层导航执行。两阶段隔离设计是 MileTalk 最值得借的结构件。
>
> 论文：arXiv:2506.15635（2025；ICLR 2026 submission）｜代码：findingdory-habitat（~8 star）+ findingdory-train（~10 star）｜单位：Georgia Tech + Oxford｜站点：findingdory-benchmark.github.io

---

## 1 领域
Habitat 仿真室内的 embodied navigation + memory。单智能体（Stretch embodiment）。

## 2 工具/动作
- **两层动作**：High-level = 从 interaction history video 选 frame index（导航回去即可完成任务的目标帧）；Low-level = 离散导航执行到该帧位置。
- 离散动作：MOVE_FORWARD / TURN_LEFT / TURN_RIGHT / STOP（collect 阶段 oracle 还有 PICK/PLACE）。
- 环境动态：collect 阶段 oracle 做 pick-and-place/rearrangement 改变场景状态。

## 3 动静态（Dynamics）
- **3A = frozen benchmark + live execution（混合）**：任务模板/episodes/splits 固定标准化，但 execute 阶段 agent 在 simulator 真实执行导航。
- **3B = MIXED（历史收集离线 / 执行在线）**：
  - collect 阶段由 **scripted oracle agent** 生成经验（代码 `_data_collection_phase` 调 `oracle_agent.act()`），对被测 agent 是预录/固定历史 = 离线。
  - execute 阶段被测 agent 执行 low-level 导航走出轨迹 = 在线。
- **3C = off-policy**：60 templated instructions，固定指令，无随 agent 行为改写语言的对话闭环。

## 4 记忆类型
长时序 spatio-temporal memory：从过去交互视频（400-3500 frames）回忆对象被如何/何时/在哪交互再导航。例（quoted）："Navigate to any object that you did not interact with yesterday"（记交互过 vs 未交互集合）；"Navigate to the object you interacted with immediately after {object_category}"（交互序列顺序记忆）。

## 5 评分 + ground truth
- **LL-SR**（Low-Level Success Rate）；**LL-SPL**（成功×最短路/实际路程）；**HL-SR**（高层选的 goal frame 是否对）；**HL-SPL**（高层选帧效率）；**DTG-SR**（Distance-to-Goal-only，放宽到距离够近）；**SC-SR**（Semantic Coverage，只看语义找对类别）。
- GT：PDDL（Procedural Generation and Verification）自动生成验证；high-level 验证把 agent teleport 到 VLM 选的 goal state 后调 `is_goal_satisfied()`。

## 6 数据构造
- 60 templates；场景 HSSD（Habitat Synthetic Scenes Dataset）；107 train + 30 val scenes；1478 train + 100 val episodes；79,213 train + 5,876 val task instances。
- 动态注入：collect 阶段 rearrange objects（2-11 pick-and-place）。属性任务用 GPT-4o 从 multi-view 提取 shape/color/material（限 val + 人工质检）。

## 7 开源
findingdory-habitat ~8 star + findingdory-train ~10 star。官网给 HF dataset/model。版本化 release 未核验。

## 8 时间尺度 + 防泄漏
- 记忆跨度：collect episodes 400-3500 frames，2-11 pick-and-place。
- **防泄漏核心 = 两阶段隔离 memory vs exploration**（"This decomposition isolates memory from exploration"）。high-level baseline action space 限于 collect 阶段观察过的帧，部分任务因此不可解（作者用 solvability 上界分析）。

## 9 被测对象 + baseline
VLM high-level policy（选 goal frame）+ low-level nav policy。baseline：Gemini-2.0-Flash / GPT-4o / Qwen2.5-VL / Gemma-3 / GLM-4.1V-Thinking + Textual Memory Agent + Qwen-SFT。官网：Qwen-SFT 在 high-level 仍只 ≈50%。逐类精确数值表未抓取。

## 10 失败归因
DTG-SR vs SC-SR 区分"语义找对但位置不对/太远" vs "位置近但目标未可见"。代码跑三次 PDDL verification（full / DTG-only / semantic-only），分别写 `_high_level_goal_success/_dtg_success/_sem_cov_success`。

## 11 语言 / 多模态
输入：egocentric RGB-D + GPS+Compass。语言：templated instruction。

## 12 难度分层 / 抗饱和
任务类别 Spatial/Temporal/Multi-goal（Table 2）。抗饱和 = procedural extensibility（调 collect 阶段复杂度/交互次数拉长依赖链）。

## 13 insight
长时序记忆是 embodied 部署瓶颈（VLM 难并发处理几百张以上图像）；记忆需同时考"回忆+执行"而非只 QA；两阶段把 exploration 从 memory 评测拆出去。

## 14 对比表反向分析
- **wins**：memory isolation（探索剥离）；spatio-temporal+semantic 多轴模板；HL/LL 分离 + DTG/SC relaxed 诊断；procedural extensible。
- **没列（= MileTalk 入口）**：跨 session 自主积累记忆（历史来自 oracle 预收集，非 agent 自主跨 session 积累）；on-policy 对话用户（off-policy）；开放世界工具/操作多样性（动作主要导航）。

## vs MileTalk
- **3 动静态**：3A 混合；**3B MIXED（collect 离线/execute 在线）= 最值得借的隔离设计**；3C off-policy。
- **可直接抄的结构件**：① 两阶段隔离（collect=固定驾驶日志/传感器轨迹+事件操作，execute=测 vehicle agent 从日志找线索做路线/决策）；② 分层指标 HL/LL + DTG/SC relaxed 诊断（记忆检索找对片段 vs 控制执行到位分开）；③ extensibility 拉长依赖链抗饱和。
- **差异**：MileTalk 若强调跨 session 在线积累 + 主动记忆写入 + on-policy 对话，都是 FindingDory 没覆盖的维度。

# MementoGUI

> **一句话**：把长程 GUI 控制从"塞满 history"改写为可学习的 **multimodal memory control**（Working + Episodic Memory 的 write/compress/retrieve/select 四算子，插到 frozen GUI backbone），并提出 MementoGUI-Bench（离线 computer-use videos 派生）+ **VAM/TPS/MCS**（VLM proxy 指标）。离线 proxy 指标 vs 真实成功的 gap = MileTalk 在线执行优势对照。
>
> 论文：arXiv:2605.18652（2026）｜代码：github.com/zzzmyyzeng/MementoGUI（~0 star）｜单位：Rochester / MIT-IBM Watson / UW-Madison｜站点：zzzmyyzeng.github.io/MementoGUI

---

## 1 领域
GUI mobile（cross-app GUI-Odyssey）+ web（MM-Mind2Web）。单用户（给 task goal 预测 actions）。

## 2 工具/动作
被测对象 = frozen GUI backbone 输出的动作序列。MementoGUI-Bench 是离线 benchmark（PSAI computer-use videos 派生），评测对离线轨迹的 step/action 做匹配/打分（reference-based + VLM-judged proxy），非真实设备在线执行判成败。

## 3 动静态（Dynamics）
- **3A = frozen**：明确 "frozen GUI backbone π_B"，不 finetune action model。
- **3B = 离线**：MementoGUI-Bench "offline benchmark derived from PSAI computer-use videos"。
- **3C = off-policy**：固定 benchmark + 固定 task goal + 离线轨迹，无用户语言自适应。

## 4 记忆类型
- **memory-control framing**：把长程 GUI 控制建模为 online memory-control problem——决定 when to update / what to preserve / how to compress / when to retrieve。
- **Working Memory**：Step Processor 输出 write-salience o_t/event summary s_t/ROI box b_t/retrieval flag γ_t，o_t>τ 才写入；超容量 WM Compressor 把旧 entries consolidate 成 compact summary + 保留 ROI visual identifiers。例：记 selected widget state / temporary menu option / earlier instruction。
- **Episodic Memory**：episode 结束 Episodic Writer 写可复用 entry（summary/outcome/ROI crops/embeddings）；γ_t=1 才 refresh，two-stage retrieval（coarse vector + Episodic Selector re-rank）。

## 5 评分 + ground truth
- reference-based：AMS（action-matching score）/ Step SR / Traj. SR。
- **VLM proxy 三指标**：**VAM**（VLM-based Action Match，predicted vs reference 在当前 screenshot 语义等价）/ **TPS**（Task Progress Score，是否推进任务、避免 loop/regression/stall）/ **MCS**（Memory Consistency Score，memory state 是否与 task progress 一致）。
- **proxy vs 真实成功 gap**：作者承认 reference-based "standardized but incomplete"，故加 VLM metrics；但 VAM/TPS/MCS 都是 judge-based proxy，与真实在线执行成功/用户满意可能有偏差。

## 6 数据构造
训练数据来自 PSAI computer-use trajectories，转成 4 算子的监督数据（SFT + 部分 DPO）。200 人验证轨迹 197 全对。Bench：200 trajectories / 6,953 steps（avg 34.8）；80 test + 120 用于 episodic memory accumulation。synthetic/real 定性未找到（PSAI computer-use 录制，偏真实/半真实）。

## 7 开源
站点 + github（~0 star，新建）。Rochester/MIT-IBM/UW-Madison。arXiv。

## 8 时间尺度 + 防泄漏
long-horizon（avg 34.8 steps/trajectory）。划分：80 test + 120 episodic accumulation。更细防泄漏（app overlap/去重）未找到。

## 9 被测对象 + baseline
4 open-source frozen GUI backbones + 2 proprietary generalist MLLM。方法：No History / replay / text summary / Working Memory / Working+Episodic。关键（UI-Venus-1.5-8B）：No History AMS 54.58→Working 67.69→Working+Episodic 68.32；MCS 0.00→7.00→7.14。

## 10 失败归因
长程证据稀疏分布不均，易忘约束/丢进度/重复无效动作；关键证据 transient/local。系统性 failure taxonomy 未找到。

## 11 语言 / 多模态
多模态：GUI screenshot 流 + Working Memory 存 text summary + ROI crops（视觉证据）。数据源是 computer-use videos，推理以 frame/screenshot 为 step 输入。

## 12 难度分层 / 抗饱和
Bench 200 trajectories 按 difficulty（Easy/Medium/Hard）+ category（Browser/Computer）分层。抗饱和：长程依赖（delayed constraints/completed subgoals/prior experience），更长 trajectory 增益更明显。

## 13 insight
"primary bottleneck is no longer single-step visual understanding, but active management of long-term multimodal state." 把长程 GUI 控制看作 memory-control problem。

## 14 对比表反向分析
- **wins**：offline scalable（从 videos 自动转监督 + 离线 bench，低成本）；memory-control axis（write/compress/retrieve/select 模块化，plug-in frozen backbone）；ROI-level visual evidence（不止 text summary）。
- **没列（= MileTalk 入口）**：**VLM proxy 指标 vs 真实成功 gap**；在线执行缺失（离线，对真实交互 tool execution 外推不确定）；on-policy user adaptation。

## vs MileTalk
- **3 动静态**：frozen / 离线 / off-policy。
- **核心对照**：MementoGUI 优势是 offline scalable + memory-control 可训可插拔；但 **VAM/TPS/MCS proxy + 离线 reference-based 与真实在线执行成功有偏差**——**MileTalk 的 online execution 真实闭环天然更占优**（代价是数据/评测成本高）。
- **可借**：memory-control 四算子拆分（when update/what preserve/how compress/when retrieve）可作为 MileTalk 记忆机制设计参照。

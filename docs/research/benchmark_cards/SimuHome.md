# SimuHome

> **一句话**：基于 Matter protocol 的可复现 **time-accelerated smart home simulator + benchmark（600 episodes）**，重点评测 smart-home agent 的 **environment dynamics + workflow scheduling（time/event/coordination）**。**不是 memory benchmark**——更像可复现家居环境基建，MileTalk 可借其 env infra 思路。
>
> 论文：arXiv:2509.24282《SimuHome》（ICLR 2026 Oral）｜代码：github.com/holi-lab/SimuHome（~23 star）｜单位：首尔大学

---

## 1 领域
smart home / IoT，agent 通过 API 操作设备并观察环境变量随时间变化。单用户（每 episode 一个 user query）。

## 2 工具/动作
- 设备操作：`execute_command`/`write_attribute`（映射 Matter cluster/command/attribute，如 OnOff/LevelControl/Thermostat）。
- 查询：`get_room_devices` / `get_room_states`（temperature/humidity/illuminance/pm10）。
- 调度：`schedule_workflow(start_time, steps)`——"success does not guarantee steps execute"（延迟反馈，不预验证）。
- 虚拟时间：`get_current_time`。
- 例：implicit intent "It feels too sticky"→开 dehumidifier；QT4-2 "When dishwasher finishes, turn off kitchen lights"。

## 3 动静态（Dynamics）
- **3A = live**：interactive simulator（tick 0.1s + time acceleration），"agents must interact with a live environment"。
- **3B = 在线**：episode 给 initial state + goal + required actions + query，成功取决于 agent 在 simulator 在线选工具序列改状态/注册 workflow；被测轨迹 agent 跑出来。（数据集 600 episodes 预生成，但评测轨迹在线。）
- **3C = off-policy**：每 episode user query 固定，无用户随 agent 适配。

## 4 记忆类型
**memory 非主线**——是 temporal + environment-aware state tracking（查询跟踪 room states 温湿度/光照/PM10 + 虚拟时间 + workflow scheduling）。可类比的 memory 成分：episode 内维护虚拟时间 + 已注册 workflow（短期工作记忆）。repo 有 `get_cluster_doc`（FAISS 向量库检索 Matter 文档，但是工具支持非被测目标）。

## 5 评分 + ground truth
- **Simulator-based**：QT2/QT3/QT4 feasible 比 simulator state vs structured goal；QT4 先 fast-forward 到目标时刻再检查。
- **LLM-as-Judge**：infeasible + QT1 feasible，每 episode 询问 3 次 majority vote（与人工 κ=0.826）。
- GT：feasible = structured goal + 状态对比；infeasible = goal 记录 impossibility condition 给 judge。

## 6 数据构造
600 episodes = 12 categories（6 query types × feasible/infeasible）× 50。episode = initial state/structured goal/prerequisite actions/query。环境变量 temperature/illuminance/humidity/air quality（pm10）。

## 7 开源
github ~23 star。首尔大学。ICLR 2026 Oral。（repo benchmark snapshot 与论文 snapshot 不完全一致。）

## 8 时间尺度 + 防泄漏
tick 0.1s，deterministic transitions。time acceleration/fast-forward 用于 schedule 立即验证。randomization seed 保可复现。

## 9 被测对象 + baseline
18 agents（统一 ReAct）。关键（Table 1，QT4 最难）：GPT-4.1 QT4-1/2/3 feasible 50/46/34；GPT-5.1 60/72/56。

## 10 失败归因
taxonomy：feasible（Environment Perception/Intent Inference/Device Control/Action Planning/Temporal Reasoning）+ infeasible（Contradiction Mishandling/Blindness/Judge Misclassification）。关键机制：`schedule_workflow` 只 registered confirmation 不验证执行，失败不返回（deferred feedback）。

## 11 语言 / 多模态
英文 + 结构化 JSON tool calls。无多模态（未找到）。

## 12 难度分层 / 抗饱和
6 query types（QT1-4，QT4 细分 3）× feasible/infeasible = 12 类。抗饱和：QT4-3 coordinated scheduling 需跨设备剩余时间计算，reasoning models 也不满分。显式 curriculum 未找到。

## 13 insight
"imitation learning on static datasets is insufficient … agents must interact with a live environment … actions produce observable state changes … verified against intended goal"。

## 14 对比表反向分析
- **wins**：可复现 Matter-protocol home env infra（tool schema 对齐 Matter clusters + cluster 文档）；time acceleration（tick + fast-forward 使 schedule outcome 可立即评测）；environment dynamics（温湿度/光照/air quality 连续影响）。
- **没列（= MileTalk 入口）**：**不是 memory benchmark**（无长期记忆一致性/跨 episode 个性化/跨会话更新主轴，query types 是 state inquiry/intent/control/scheduling）；on-policy user adaptation；跨设备/跨房间复杂联动（论文列为 future）。

## vs MileTalk
- **3 动静态**：live / 在线 / off-policy。
- **可借（基建）**：① tick-based deterministic simulator + tool API + **required-actions 机制**（要求 tool-call history 含前置查询，减少蒙对）+ fast-forward；② workflow scheduling + deferred feedback 作 planning/temporal reasoning 压力源。
- **必须标注**：**NOT a memory benchmark**——不以 long-term memory consistency 为主线，是可复现家居环境基建 + temporal/environment reasoning + scheduling benchmark。MileTalk 可借 env infra 思路，但定位区分清楚。

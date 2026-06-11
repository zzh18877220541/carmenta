# MileTalk claim 与 benchmark cards 快速复核

接收到的调研任务：用户询问 benchmark cards 已有大量论文卡片的前提下，MileTalk 当前 claim 是否成立。

任务目的：从已落盘的 benchmark 对比表与最接近竞品卡片出发，判断「车载场景 + 长时记忆 + 对话式 on-policy + 工具/问答结合 + 服务动作闭环」这一 claim 的可信度、风险点与更稳妥表述。

最终给到的结果：当前 claim 的方向成立，但独占性不足；不能再主打「on-policy 稀缺」。更稳的主 claim 应锚定「长期记忆在车载/端侧服务中的 memory-to-action 闭环」，若项目确实扩展跨设备，则把「跨设备/跨端侧一致性 + on-policy + action 闭环」作为强 novelty。

## 调研范围

- `docs/research/MEMORY_BENCHMARK_SURVEY.md`
- `docs/research/benchmark_cards/README.md`
- 重点卡片：`VehicleMemBench.md`、`CAR-bench.md`、`MemoryArena.md`、`Mem2ActBench.md`、`AMemGym.md`、`Pi-Bench.md`、`PERMA.md`、`KnowU-Bench.md`
- 项目自身概览：`OVERVIEW.md`、`docs/guides/MileTalk.md`

## 关键信息与依据

- `benchmark_cards/README.md` 已明确修正：on-policy 现知不稀缺，已确认多个对话 user-sim on-policy benchmark，包括 CAR-bench、KnowU-Bench、AMemGym、PERMA、Pi-Bench 等。
- VehicleMemBench 是最直接的车载长期记忆竞品，但按卡片复核为 frozen / 离线 / off-policy；优势是多用户偏好与状态对齐客观评分，弱项是缺主动服务、程序性记忆与拒答指标。
- CAR-bench 是车载、工具、on-policy、拒答/消歧强竞品，但不是长期记忆 benchmark，任务短、无跨 session 记忆。
- Mem2ActBench 强覆盖 memory-to-action 参数 grounding，但 frozen / 离线 / off-policy，且无设备/车载服务闭环。
- MemoryArena 强覆盖 multi-session memory-to-action 环境 loop，但无对话 user-sim，按本项目 3C 为 off-policy，且非设备统一。
- Pi-Bench 是最高威胁：proactive personal assistant、20-session episode、hidden intent on-policy、ask/inspect/act 闭环；它缺跨设备，且用户披露偏协议化。
- PERMA、KnowU-Bench 说明 proactive / personalization / on-policy 已有强对标；MileTalk 需要用车载服务闭环、长期记忆可验证性、跨设备或更强 world/tool state 归因来区分。
- 项目自身 `OVERVIEW.md` 与 `docs/guides/MileTalk.md` 当前主要描述车载长期记忆、C1-C7、工具/主动/幻觉抵抗；跨设备仍更像后续扩展方向，而非已实现核心。

## 结论

1. 「MileTalk 有论文价值」成立，但要收窄到更具体的评测缺口。
2. 「on-policy 是主要空白」不成立；它只能作为必要设计与方法学背书，不能作为 novelty 主轴。
3. 「车载 + 长期记忆 + 工具/问答 + 主动服务/拒答 + 可复现 workload」是可辩护 claim，但需要正面对标 VehicleMemBench、CAR-bench、Mem2ActBench、MemoryArena、Pi-Bench。
4. 若要形成强 claim，需要把主语从「车载 on-policy benchmark」改为「长期记忆如何在车载服务 Agent 中转化为可靠动作与主动服务，并在不确定时克制」。
5. 若后续实现跨设备/跨端侧记忆迁移，则「跨设备 + on-policy + action 闭环 + 长期记忆」会成为最硬的独占组合。

## 可借鉴点

- 从 VehicleMemBench 借状态对齐和 Gold Memory 诊断，减少 LLM judge 争议。
- 从 CAR-bench 借 Pass^k、一致性与拒答/消歧任务设计。
- 从 Mem2ActBench 借 parameter-level F1、Tool Accuracy 与 blinded discriminator 防泄漏。
- 从 AMemGym 借 on-policy/off-policy 对照实验，证明回放会导致 reuse bias。
- 从 Pi-Bench 和 KnowU-Bench 借 proactive 的 ask/act/silent 或 hidden intent 披露机制。

## 风险或不确定项

- 若 MileTalk 不做跨设备，邮件里「车载场景 + on-policy + 工具/问答结合」的组合独占性偏弱，容易被审稿人用 Pi-Bench、CAR-bench、VehicleMemBench 分别拆解。
- 当前 scoring 若仍以 LLM judge 为主，必须补充多 judge、多 prompt、rerun、人工一致性、客观 action 回退等稳定性实验。
- 若强调服务动作闭环，车机/导航工具状态最好尽快做成可审计的状态对齐，否则会弱于 VehicleMemBench 的 ESM。

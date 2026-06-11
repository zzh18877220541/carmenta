# 端侧记忆四领域深度调研（机器人/GUI/家居可穿戴/通用跨域）

---
接收到的任务：以种子文献为起点，按机器人/GUI/家居可穿戴/通用跨域四领域各开 subagent 展开更大调研
任务目的：为 MileTalk 是否扩展到"端侧统一记忆评测"提供完整竞品版图 + 各域记忆 taxonomy + 坐实"统一"空白
最终的成果：多方独立证实"跨端侧统一长期记忆评测"是真空白；各域单独都已拥挤；提炼出可借鉴的评分范式与统一框架的差异化论证
---

## 核心结论（多 agent 独立交叉验证）
**"跨端侧设备统一长期记忆评测"在 2024-2026 公开工作中是真空白。** 通用调研与家居调研两个独立 agent 给出相同结论。现状格局：
- 跨域/通用 memory benchmark 已大量出现（跨任务域/对话主题/电商品类/协作群组）
- 端侧约束（on-device 存储/能耗/隐私）多以**系统论文**出现（如 ScrapMem），不是 benchmark
- 单设备形态有 benchmark（如 MemGUI-Bench 移动端），但非跨端统一
- **没有任何工作把多类端侧设备的数据源/能力约束纳入同一评测协议**

## 一、机器人/具身（最拥挤，10+ 工作）
- **RoboMME (ICML26)**：taxonomy = temporal/spatial/object/procedural（最接近通用四类），success rate，仿真+4真实任务
- **RoboMemArena (2026)**：transferring/occlusion/counting/sequential，68.9% 子任务记忆依赖，全任务成功+stage-level progress
- **LIBERO-Mem (AAAI26)**：object-centric (OM/OS/OR/OO)，**subgoal-aware 评分 + object IDs/masks**（manipulation 域的状态对齐雏形）
- **Chameleon/Camo (2026)**：真实 UR5e，**SR = DSR×MSR**（记忆决策 vs 执行拆分，Cohen's kappa 校正）——评分思想很值得借鉴
- **FindingDory (2025)**：Habitat 导航，两阶段（收集经历/执行），HL/LL-SR/SPL 诊断指标
- **3DMem-Bench (NeurIPS25)**：3D 空间时间记忆，action/EQA/captioning 多头输出
- **MIKASA (ICLR26)**：明确做"统一 suite"(MIKASA-Base+Robo)，object/spatial/sequential/capacity——最接近统一尝试，但限 RL/操作域
- 其他：LMEE(CVPR26)、RMBench、MemoryBench(ICML25)、LongBench、EMemBench(游戏，程序化客观评分)

## 二、手机/GUI/OS（2026 爆发，8+ 工作）
- **MemGUI-Bench (2026)**：Android snapshot 复现，**pass@k 跨尝试学习**，IRR/FRR/Cost-per-Step，LLM-judge 分级审查。最直接 GUI 对标
- **AndroTMem (2026)**：任务内长链路因果记忆，Anchored State Memory，TCR/AMS
- **KnowU-Bench (2026)**：隐藏 profile 暴露日志→推断偏好，**个性化+主动性**，在线用户模拟器，rule-based+LLM-judge 混合
- **MementoGUI (2026)**：离线轨迹评测，working+episodic memory，VAM/TPS/MCS 代理指标
- **STAMP/Memory-World**：把 token/上下文预算冲突当核心
- 其他：PSPA-Bench(个性化)、MobileMem、MobileWorld(ACL26)
- **关键缺口**：跨设备缺位；token/端侧预算很少作为硬约束曲线；judge 可靠性各做各的

## 三、家居/IoT + 可穿戴
- **MemHome (2026)**：明确提出 **Memory-to-Control Gap**（回忆对但控制命令错）——和 memory-to-action 高度贴合；评测记忆 add/update/delete/use；状态对齐式可验证控制
- **PersonalHomeBench (2026)**：个性化家居，1100 生成家庭+100 真实视频 grounding
- **SimuHome (ICLR26 Oral)**：Matter 协议仿真器，时间加速+workflow scheduling，可复现环境层基建
- **HomeBench (ACL25)**：虚拟设备 Python 类，valid/invalid 指令
- **LifeDialBench (ACL26)**：可穿戴 lifelog，**在线评测防 temporal leakage 协议**（streaming ingestion→state freezing→in-stream assessment→causal progression + leakage filtering 重写问题）——强烈建议迁移
- 其他：EgoLife(CVPR25)、ATM-Bench(多模态个人记忆)、LifeBench、CloneMem、HearthNet(跨端系统原型非benchmark)

## 四、通用/跨域（坐实空白）
- **AMA-Bench (ICML26)**：6 agent 域轨迹 QA，Recall/Causal/State Updating/State Abstraction，统一 two-stage 接口
- **Memora (ACL26)**：**FAMA(Forgetting-Aware Memory Accuracy)** 惩罚过期记忆
- **MemConflict (2026)**：dynamic/static/conditional 三类冲突消解
- **Mem2ActBench (2026)**：memory-to-action 工具参数落地，discriminator 防泄漏
- **MemoryArena (2026)**：多 session agent 闭环，subtask 互依赖
- **LongMemEval/V2**：information extraction/multi-session/temporal/knowledge updates/abstention；V2 加 dynamic state tracking + Insert/Query 接口 + latency
- 其他：MemoryAgentBench(retrieval/test-time learning/long-range/selective forgetting)、EverMemBench、EngramaBench、PerMemBench、PersonaMem、MemoryCD(跨域个性化)、LoCoMo(+Plus)

## 五、各域记忆 taxonomy 横向对比（用于和 C1-C7 对齐）
不同群体 taxonomy 轴不一致，这本身是 MileTalk 的切入点（提出统一抽象）：
- RoboMME：temporal/spatial/object/procedural
- MIKASA：object/spatial/sequential/capacity
- LIBERO-Mem：OM/OS/OR/OO（object-centric）
- LongMemEval：extraction/multi-session/temporal/knowledge-update/abstention
- MemoryAgentBench：retrieval/test-time-learning/long-range/selective-forgetting
- GUI 域(G1-G7)：任务内状态/长链路因果/跨app迁移/跨尝试学习/偏好推断/主动性/预算约束

## 六、可借鉴的评分范式（MileTalk 应吸收）
1. **状态对齐拆分**：Chameleon 的 SR=DSR×MSR（记忆决策 vs 执行）、LIBERO-Mem 的 subgoal-aware——回应"为何不用 LLM-judge"
2. **memory-to-control gap 显式解耦**：MemHome 把"回忆对"和"动作对"分开打分，统计 recall-correct-but-act-wrong 比例
3. **在线防泄漏协议**：LifeDialBench 的 streaming+freeze+causal progression+leakage filtering
4. **forgetting-aware**：Memora FAMA 惩罚过期记忆
5. **pass@k 跨尝试学习**：MemGUI-Bench
6. **预算约束曲线**：token/latency/storage 作为一等公民（目前普遍缺）

## 七、MileTalk 统一框架的差异化论证（可直接写 novelty）
现有"统一"只有两种含义，都不是跨设备：
- 统一 memory 模块接口/评测管线（AMA-Bench、LongMemEval-V2、EverMemBench）
- 统一覆盖多 domain/persona/群组（AMA-Bench、MemoryCD、EverMemBench）

**MileTalk 可主张的真空白**：
1. 跨端任务链（车→家 IoT→手机→可穿戴），同一记忆跨端一致性/冲突/断连重试
2. 端侧约束作一等公民（存储/算力/带宽/隐私分区/端云拆分）
3. 在线时序因果评测扩到多设备
4. 统一记忆 taxonomy(C1-C7)→统一可验证动作，且融合状态对齐(动作轨)+LLM-judge(语言轨)双轨评分

现有工作在"真实闭环+可复现规模化 / 细粒度对齐评分 / 跨形态统一 taxonomy"三者中通常只取其二，这是 MileTalk 的空间。

## 风险与不确定项
- 多数 2026 论文标"将开源"，artifact 状态需逐篇核验
- 抬到"端侧统一"必须证明非拼盘——靠跨设备一致性链 + 端侧约束 + 双轨评分
- MileTalk 现有车载积累（车机沙盒+离线世界沙盒）应定位为"统一框架的第一个实例化"
- 待办：把 C1-C7 精确定义贴出后，做一张"C1-C7 ↔ 各域 taxonomy ↔ 任务/指标"对齐矩阵

## 来源（核心）
机器人：RoboMME arxiv 2603.04639 / RoboMemArena 2605.10921 / LIBERO-Mem libero-mem.github.io / Chameleon 2603.24576 / FindingDory 2506.15635 / MIKASA 2502.10550
GUI：MemGUI-Bench 2602.06075 / AndroTMem 2603.18429 / KnowU 2604.08455 / MementoGUI 2605.18652
家居可穿戴：MemHome 2604.10110 / PersonalHomeBench 2604.16813 / SimuHome openreview LCS1WsGvha / LifeDialBench 2604.11182
通用：AMA-Bench 2602.22769 / Memora 2604.20006 / MemConflict 2605.20926 / Mem2ActBench 2601.19935 / MemoryArena 2602.16313 / LongMemEval-V2 2605.12493 / ScrapMem 2605.03804

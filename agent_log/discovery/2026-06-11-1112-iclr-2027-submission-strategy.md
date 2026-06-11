# MileTalk 冲 ICLR 2027 投稿战略（venue 决断 / story 定稿 / 实验包 / 倒排时间表）

---
接收到的任务：用户询问"如果我想把这个工作冲 ICLR 的 benchmark 论文，我该怎么做"，要求结合论文卡片思考并自行搜索
任务目的：在 2026-06-10 项目现状盘点（实验数据为零、基建 90%）的基础上，确定投稿 venue、论文 story、实验包和时间表
最终的成果：确定主投 ICLR 2027（预计 full DDL ≈ 2026-09-24，剩约 15 周），备投 COLM 2027 → NeurIPS 2027 E&D；story 定为「记忆→服务」（C5/C6/C7 三联 + 状态裁决）为主轴、两阶段协议为方法学骨架；跨设备 claim 整条作废（代码零痕迹）；must-have 实验包约 13.5 人·周 vs 15 周跑道，零冗余；G1=7/14、G2=8/18 两个 go/no-go 决断点
---

## 调查方式

4 路并行：① 50 张 benchmark 卡片 + survey 证据提炼；② ICLR 2027 时间线与 benchmark 论文接收标准实查（OpenReview 被拒案例 5 篇 + 接收参照）；③ 近三年 ICLR 接收的 8 篇 agent/memory benchmark 精读（评分 + metareview）；④ 三条候选 story 的 Reviewer-2 式压力测试；最后综合成作战计划。

## 一、Venue 决断

| Venue | 关键日期 | 状态（2026-06-10） |
|---|---|---|
| **ICLR 2027（主投）** | 预计 abstract ~9/19、full ~9/24（官方 CFP 未出，按 2026 节奏推算） | 剩约 15 周 |
| NeurIPS 2026 E&D | full 5/6 | 已截稿 |
| EMNLP 2026 (ARR May) | 5/25 | 已截稿 |
| COLM 2027（备投 1） | 预计 2027-03 底 | ICLR 1 月放榜被拒后无缝衔接 |
| NeurIPS 2027 E&D（备投 2） | 预计 2027-05 初 | 专门 track，纯 artifact 定位最匹配 |

- ICLR 无独立 D&B track，但有 "datasets and benchmarks" primary area，主 track 标准评审（2026 接收率 27.4%），**更看重 scientific insight 而非 artifact**
- 期间不占用 ARR 通道（不允许双投）；ARR Aug（8/3）太赶、ARR Oct（10/12）与 ICLR 在审冲突
- 题材匹配：ICLR 对交互式/仿真记忆评测明确友好（AMemGym、SimuHome Oral、PrefEval Oral、MemoryAgentBench 全是 ICLR）；"车载×长期记忆"顶会空位仍在（车载赛道顶会只进了 CAR-bench ACL'26 Main，且它不是记忆 benchmark；VehicleMemBench 仍 arXiv-only），但 π-Bench/PERMA 未占坑位，晚一个周期被 scoop 风险上升

Go/No-Go：**G1=2026-07-14**（管线对 ≥3 助手出有效评分 + 效度 bug 修毕，否则转 COLM 并用多出的 6 个月做跨设备）；**G2=2026-08-18**（主实验数据齐 + ≥1 个 headline 发现 + judge kappa ≥0.8）；**G3=abstract DDL**。

## 二、Story 定稿

三条候选压力测试结果：S1「跨设备组合拳」存活 2/10（**grep 实锤：miletalk/ 与 data/ 中 cross-device/multi-device/跨设备 零命中**，净新增 7-11 人·周超出跑道）；S2「记忆→服务」7/10；S3「可复现封闭世界」作主 story 3/10、作方法学支柱 8/10。

**定稿：S2 主轴 + S3 骨架 + S1 整条降级 future work。**

一句话 claim：MileTalk 是首个在 on-policy 用户交互下，评测车载助手长期记忆能否转化为「可靠动作 + 主动服务 + 无据克制」的 benchmark；frozen-build / on-policy-replay 两阶段协议兼得可复现性与交互真实性，动作正确性由确定性世界状态对齐裁决而非 LLM judge。

暂定标题：*MileTalk: From Recall to Service — Benchmarking Long-Term Memory through Reliable Actions, Proactivity, and Restraint in an In-Vehicle Sandbox*（标题不出现 "first"——GAIA 因标题 claim 过大吃 3 分的先例）。

Claim 候选证据强度（卡片底牌）：C-3「记忆→C5/C6/C7 三联」强（C6 几乎所有 taxonomy 都缺，survey §1.7 对齐矩阵实锤）为主 claim；C-2「车载×长期记忆×on-policy 三元交集」强（VehicleMemBench off-policy 代码实锤；CAR-bench 非长期记忆）+ C-4「frozen+on-policy 两阶段」中强（AMemGym §4.2 reuse-bias 排名翻转背书，引用只说 ΔRank 不说相关系数）为支柱。

必须放弃/降级的旧 claim：①跨设备任何形式（作废）；②「首个确定性沙盒」（query_traffic 仍 LLM 现编、replay temp 0.8——"确定性"与"on-policy"同时 claim 是内在矛盾，改为分层方差报告）；③「user-sim 比 π-Bench 更自然」（纯推断，须先做审计实验）；④「C1-C7 taxonomy 更完备」（降级为 justification）；⑤不与 CAR-bench 硬刚世界规模（对方 48 城/13 万 POI vs 自家 144 节点/548 POI）。

## 三、ICLR 过线要件与拒稿先例（OpenReview 实锤）

拒稿理由 Top：①LLM 模拟器/judge 无人类验证（MemoryBench ICLR'26 Reject，rebuttal 补救无效——**必须正文自带**）；②合成环境太干净/真实性存疑（FindingDory、AgentClinic 初始分 6/8/8/8/6 仍被拒）；③评测混杂无法归因（AgentClinic）；④任务量太少无统计效力（CRAB 120 任务被点名，建议 ≥500）；⑤与现有 benchmark 差异不足；⑥只报数字不给 insight；⑦baseline 配置不公平（MemoryBench 混用 embedding 被三个 reviewer 抓）。

成功模式（8 篇接收精读）：①模型覆盖 2026 年标配 ~20 配置且须含商业系统（MemoryAgentBench 测了 Mem0/Zep/Cognee/MemGPT）；②judge 一致性标准配方=每类抽 100 条双人标注、一致率 ≥0.86（PrefEval）、报人时（LongMemEval 400 人时）；客观判分（数据库终态）可豁免（τ-bench/SWE-bench 先例）——**VehicleState 终态对比是天然优势**；③必须有可独立引用的反直觉数字（SWE-bench "1.96%"、PrefEval "10 轮跌破 10%"、τ-bench "pass^1 61% vs pass^8 25%"）；④分析章节占正文 40-50%，失败模式归类（PrefEval error 四分类）最受赞；⑤τ-bench 的 pass^k 是近三年单个设计获赞最高——**benchmark-replay 架构天然支持**。

## 四、实验包（must-have ≈ 13.5 人·周）

P0：C6 生产者 + 首份 overall 非 null 评分（0.5 周，最高杠杆）；P1：修三个效度 bug（1.5 周）；E1：seed/温度治理 + 确定性路况 + 分层方差口径（1.5 周）；E2：workload 扩产 ≥500 case（1.5 周）；E3：主实验 10 profile × 8-10 系统配置（底座×记忆系统笛卡尔积扩充 + no-memory 基线）× ≥3 replay 报 pass^k + CI（3 周）；E4：judge kappa 三件套（1.5 周，**需第二标注员，现在就找**）；E5：user-sim 轨迹真实性审计 200 条（ToolEmu 式，1 周）；E6：失败归类 + headline 验证（2 周）；W：写作（2.5 周滚动）。
Nice-to-have 砍单顺序：N4 hidden split → N3 世界扩容 → N2 真实性校准 → N1 on/off-policy 对照（尽量保 N1）。

## 五、Headline 挖掘计划（洞察是产品，benchmark 是包装）

H1 召回-行动鸿沟（C1 高分系统在 C5/C6 塌方，先验高）；H2 主动-幻觉权衡（C6 与 C7 负相关曲线，中高）；H3 full_context 悖论（QA 碾压但动作/主动反而差，中）；H4 pass^k 一致性崩塌（中高）；H5 通用 vs 领域定制（复现 VehicleMemBench 发现跨 benchmark 互证，中）。至少坐实 1 个、力争 2 个。

## 六、倒排时间表（→ 9/24）

W1 P0 出首份有效评分；W2 P1 效度 bug；W3 E1 确定性治理；W4 E2 扩产 + pilot；W5 G1 决断（7/14）；W6-8 E3 主实验（**7/15 当天必须开跑**，跑批是日历时间）；W9 E4+E5 标注；W10 E6 洞察 + G2 决断（8/18）；W11 N1 缓冲池；W12-13 写作 + artifact 自审；W14 红队；W15 abstract（~9/19）+ full（~9/24）。缓冲仅 ~1.5 周。

## 七、预答辩三连

R1「π-Bench 开进车里」→ 弹药：π-Bench 协议化回填 hidden_intent（user_agent.py L404-419 代码实锤）、CAR-bench 主动性被明文抑制（"You are reactive"）、三单项竞品互不相交且均不在长期记忆语境；R2「无人类验证」→ E4+E5 正文自带 + VehicleState 客观判分豁免先例 + 报人时；R3「确定性与 on-policy 矛盾」→ 主动放弃"确定性"措辞，改卖"唯一量化报告交互随机性的 on-policy benchmark"+ frozen workload 保证同题面 + pass^k 分离模拟器噪声。

## 风险与不确定项

- ICLR 2027 官方 CFP 未出，9/19-9/24 为推算日期，CFP 发布后需立即校准（G1 检查项之一）
- 13.5 人·周 vs 15 周跑道零冗余：任何砍单清单项目（跨设备、消歧、多乘客等）的时间投入都直接扣存活概率
- user-sim 真实性审计（E5）若结果差（<70% 像真实用户），S2 的 on-policy 卖点会反噬，需预留 prompt 调优余量
- 搜索中 waset.org / conferenceindex.org 的 "ICLR 2027" 是山寨会议，勿参考其日期

## 来源（关键）

- OpenReview 被拒：MemoryBench(wU4Tjlzg3h) / FindingDory(cnn6KDy7YT) / CRAB(qqKJjwibsp) / AgentClinic(ak7r4He1qH) / KEIC(sRrHy0wetR)
- OpenReview 接收：LongMemEval(pZiyCaVuti) / PrefEval(QWunLKbBGF, Oral) / τ-bench(roNSXZpUDN) / MemoryAgentBench(DT7JyQC3MR) / SWE-bench(VTF8yNQM66) / WebArena(oKn9c6ytLx) / GAIA(fibxvahvs3) / ToolEmu(GEcwtMk1uA)
- ICLR 2026 retrospective（27.4% 接收）、NeurIPS 2026 E&D CFP、COLM 2026 CFP、ARR dates
- 内部：docs/research/MEMORY_BENCHMARK_SURVEY.md、benchmark_cards/、agent_log/discovery/2026-06-05-1523 与 2026-06-01-0300、2026-06-10-2146 现状盘点

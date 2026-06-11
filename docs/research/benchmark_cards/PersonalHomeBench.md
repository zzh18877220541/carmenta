# PersonalHomeBench

> **一句话**：smart home IoT agent benchmark，强调"个性化（persistent household context）+ 工具调用 + 多模态 video grounding"，用分阶段生成的家庭持久状态生成 5 类任务（IG/CF/MC/FR/PG）+ PersonalHomeTools。记忆偏核心但更像"持久状态检索"，非 CRUD 一致性评测。
>
> 论文：arXiv:2604.16813《PersonalHomeBench: Evaluating Agents in Personalized Smart Homes》（ICML）｜数据：HF PHBM-lab/PHBM-dataset（本次访问失败）｜代码 repo 未找到

---

## 1 领域
smart home IoT。1,100 generated households + 100 real-video grounded，2,000+ member profiles，每户 ≥5 必备设备（多数 9-10）。多住户（personas/household members）。

## 2 工具/动作
PersonalHomeTools：household info retrieval（deterministic 结构化输出）+ appliance control（改设备 state）+ contextual understanding。覆盖 40+ appliances（LG/Samsung 公开文档）。例：power control（deterministic）、personalized recipe recommender for refrigerator。具体 API schema 在 Appendix L 未抓取。

## 3 动静态（Dynamics）
- **3A = frozen**：固定 9,168 task instances + 1,100 households。
- **3B = 离线**：任务从构建好的 household environments 派生，"Task generation assumes full observability"，Sole-Reasoning setting 直接给 full context，agent 不在线生成可验证轨迹。
- **3C = off-policy**：reactive tasks 是 closed-form QA，proactive 从环境派生，无用户语言随 agent 适配。

## 4 记忆类型
- persistent household context（progressively builds rich household states，accumulating contextual signals over time）+ PersonalHomeTools persistent memory/event access。
- 5 任务类型：**IG**（Information Grounding，事实抽取）/ **MC**（Multiple Choice，受限选项 grounding）/ **CF**（Counterfactual，成对 variant：改时间→改答案，改无关属性→不改）/ **FR**（Feature Recommendation，appliance features 排序）/ **PG**（Plan Generation，跨设备多步计划，例 safety-critical first-aid + notify caregivers + shut hazardous appliances）。
- 记忆偏核心但更像"外部持久状态检索"，**无显式 CRUD 一致性评测**（Transcriber 有 update memories 概念但是否成一致性评测不清）。

## 5 评分 + ground truth
- Reactive（IG/CF/MC）：Accuracy（IG/CF 先 exact match 失败用 Gemini 2.5 Pro semantic judge）。
- FR：MAP@1。
- PG：**Role Playing Judge (RPJ)**（individual members + household collective 视角，abs/rel 模式）+ **Validity**（sub-program steps 可执行比例）。
- GT 从构建环境派生。

## 6 数据构造
SIM+REAL。1,100 generated + 100 real-video grounded households。9,168 instances（6,000 text-only + 3,168 multimodal）。pipeline：minimal scaffold + personas → enrich devices/historical memories/states → situation-relevant memory cache。multimodal：exocentric videos → structured transcripts（entity/object/time-stamped events/audio captions），区分 video-grounded vs inferred。全部 manual review。

## 7 开源
HF PHBM-lab/PHBM-dataset（本次访问失败）。代码 repo 未找到。ICML。多模态。

## 8 时间尺度 + 防泄漏
household context accumulating over time + historical memories。防泄漏未找到。

## 9 被测对象 + baseline
11 foundation models（GPT-4/4o/Gemini 2.5 Pro/Qwen3-30B/Nemotron/Qwen3-4B）。Sole-Reasoning vs Agentic（with tools）。关键数值表未抓取。

## 10 失败归因
"systematic performance reduction as task complexity increases"；"pronounced failures in counterfactual reasoning and under partial observability"；"strong performance under full observability does not translate to reliable tool usage or proactive behavior"。细 tool failure taxonomy（Appendix F.1）未抓取。

## 11 语言 / 多模态
多模态：3,168 multimodal + 100 real-home videos（structured transcripts，video-grounded vs inferred）。

## 12 难度分层 / 抗饱和
Reactive（IG/CF/MC）三档 easy/medium/hard。抗饱和：complexity↑性能急降 + tool-use/partial observability 显著下降。

## 13 insight
smart home 需"reasoning over heterogeneous devices, maintaining persistent and temporally grounded context, and adapting to evolving user preferences"。联合评 personalization/long-term context/perception/smart-device interaction。

## 14 对比表反向分析
- **wins**：personalized household context（逐步构建）；真实 smart home toolbox（40+ appliances + control validity）；proactive tasks（FR/PG）；multimodal grounding（100 real videos）；CF paired design（changed/unchanged 测鲁棒）。
- **没列（= MileTalk 入口）**：on-policy 交互（离线 closed-form QA）；记忆 CRUD 一致性（有 update 概念但无显式评测）；跨家庭跨域迁移（锁定 smart home）。

## vs MileTalk
- **3 动静态**：frozen / 离线 / off-policy。
- **它强**：家庭跨设备异构工具调用 + state 变更（40+ appliances + validity）；多模态真实视频 grounding；proactive（FR/PG + RPJ 个性化满意度）。
- **差异（MileTalk 入口）**：记忆非 CRUD 一致性级别（偏持久状态检索+推理+计划）；off-policy + 离线；单 home 域。MileTalk 的 on-policy + 跨 session 记忆更新一致性 + 跨设备是其空白。

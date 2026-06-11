# MobileMem

> **一句话**：面向 mobile usage 的 long-horizon personalized memory benchmark，核心观点是**用户偏好不应只从对话学，还要从 non-conversational behavior traces（跨 App 被动观察日志）学**，在**不执行 GUI action**前提下做 memory-to-answer QA。补"非对话痕迹"视角，对 MileTalk 可借。
>
> 论文：OpenReview w5I11HrMgJ《MobileMem: Evaluating Long-Horizon Memory for Language Agents in Real-World Mobile Environments》｜单位：浙大 + NUS + 同济｜venue：Lifelong Agent Workshop @ ICLR 2026｜MIT License（无 repo 链接）

---

## 1 领域
phone behavior logs / mobile usage。单用户 persona + 长期轨迹（trajectory + QA）。用户数/persona 数未找到。

## 2 工具/动作
**memory-to-answer，无 GUI execution**：end-to-end QA，逐条处理 message 更新 memory，基于最终 memory state 答题。两通道：participation-based（显式 human-assistant dialogue）+ observation-based（user-app interactions 被动观察）。protocol-based app-mediated perception（结构化消息，非 screenshot 轨迹）。

## 3 动静态（Dynamics）
- **3A = frozen**：已构造的 trajectory + QA benchmark，读完整条 trajectory 答题，非真实手机 live 采集。
- **3B = 离线**：系统处理已给定整段 trajectory（message-by-message）末尾答 long-horizon QA；数据先采集后合成。
- **3C = off-policy**：轨迹固定，memory system 不能影响后续用户输入（术语未直接出现，inferred）。

## 4 记忆类型
- 跨 App、跨时间、异构多源 multi-source memory。
- **non-conversational traces（核心卖点）**："many latent preferences are embedded solely in non-conversational interactions"。例：用户"运动后喜欢 nuts"只出现在 note 未在对话；只看对话推荐 Roast Beef，但结合 note"42km ride"补全"exhaustion"应推荐 Acai Bowl。
- 记忆操作：`Mt = Update(Mt−1, mt, T(mt))`，最终用 M_|τ| 答题。

## 5 评分 + ground truth
QA accuracy。GT：每问有 golden answers 集 Aj，LLM-as-Judge 对照 reference set 判正确。

## 6 数据构造
448 days / 1,269 dialogue turns / 1,336 questions。9 sources（7 apps user-app + user-assistant）。真实/合成混合：先采集 1 个月轨迹但只记 app usage statistics/metadata（绕过 raw content），再 LLM 合成语义内容（few-shot；screen memo 用 Wikipedia API）。多阶段 QC（manual spot-check + author inspection + LLM 验证 rewrite + final inspection）。用户数/实例数未找到。

## 7 开源
OpenReview 公开 + PDF。MIT License。**repo URL 未找到**。

## 8 时间尺度 + 防泄漏
long-horizon（448 days，days/weeks/months）。train/test split/去重/leakage 未找到。隐私：consent + de-identification + IRB review。

## 9 被测对象 + baseline
memory frameworks：naive RAG / Mem0 / LangMem / A-Mem。backbone：GPT-4o-mini + Qwen3-235B（embedding all-MiniLM-L6-v2，retrieved units=30）。关键：**最佳 RAG 仅 49.03% avg accuracy，未过 50%**。Qwen 下 NaiveRAG 49.03/LangMem 35.40/A-MEM 47.31/Mem0 41.17。比 LongMemEval 显著更难。

## 10 失败归因
三段归因：memory construction / retrieval / response generation。**construction 是 Mem0/LangMem 主瓶颈（71.02%/68.96%）**；删除机制致永久信息丢失；RAG construction error 0% 但 retrieval 成主错源；response stage <6.1%。

## 11 语言 / 多模态
主要文本（app 结构化文本 + 语音 memo 转写）。**不含 rich multimodal**（无 images/audio/sensor，当前版本限制）。语言英文（多语未声明）。

## 12 难度分层 / 抗饱和
问题类型：Single-Hop/Multi-Hop/Temporal Reasoning/Relationship/Query-Focused Summarization/Adversarial/Others。抗饱和：SOTA memory 难超简单 RAG，最好 <50%（不易 saturate）。

## 13 insight
现有 benchmark 过度 dialogue-centric。"personalized memory system should not be limited to explicit dialogues. Instead, it must learn from continuous observations of diverse user behaviors." "many latent preferences are embedded solely in non-conversational interactions."

## 14 对比表反向分析
- **wins**：non-conversational behavior traces 作记忆来源（被动观察 user-app interactions）；跨 App 异构多源（9 sources）；跨时间 long-horizon（448 days）；protocol-based app-mediated perception（更安全感知接口）；construction/retrieval/response 三段归因。
- **没列（= MileTalk 入口）**：无 GUI execution/action trajectory；在线 on-policy 交互学习；跨设备；明确数据划分/防泄漏；多模态行为信号（图像/音频/传感器）。

## vs MileTalk
- **3 动静态**：frozen / 离线 / off-policy。
- **一致点**：与 MileTalk 一样 memory-to-answer（不让 agent 在手机执行操作）。
- **最值得借**：把 personalization 信号源从对话扩展到 **non-conversational traces / passive observation**，以及 app-mediated/protocol-based 感知接口设想——MileTalk 车载场景同样有大量非对话行为信号（导航历史/车控操作/传感器）可借此视角。
- **差异**：单设备 phone、无 action、无跨设备。

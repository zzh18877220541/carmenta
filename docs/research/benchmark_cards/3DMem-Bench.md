# 3DMem-Bench

> **一句话**：Habitat 多房间 3D 场景里测**长期空间-时间记忆**，用 **embodied task 执行 + EQA（Embodied Question Answering）+ long-term captioning** 三头统一评测；随论文提出 3DLLM-Mem（working + episodic 双记忆）。multi-head 输出统一思路值得借，但行动闭环偏弱（高层预定义策略 + 离线预收集）。
>
> 论文：arXiv:2505.22657（NeurIPS 2025）｜代码：github.com/3DLLM-Mem/3DLLM-Mem（~26 star，仅 initial commit）｜单位：UCLA + Google Research｜站点：3dllm-mem.github.io

---

## 1 领域
Embodied 3D，单 agent，Habitat 多房间。HM3D 过滤得 182 3D spaces / 2,602 rooms。

## 2 工具/动作
**高层预定义动作/策略**（不含 low-level navigation/control）。明确动作：pick-up/put-down（轨迹验证检查）+ 导航（follows task trajectory）。交互改环境，记忆即时更新。完整 action space 未找到。

## 3 动静态（Dynamics）
- **3A**：frozen/live 未找到明确表述，推断 frozen inference。
- **3B = 离线**：交互结果/观测/重建点云 "precomputed and stored locally during both training and inference"——预生成加载。
- **3C = off-policy**：任务/轨迹由 Gemini prompting 生成，EQA 也是 prompt Gemini 生成，非用户语言自适应。

## 4 记忆类型
long-term spatial-temporal memory，3DLLM-Mem 用 working memory（当前 obs tokens）+ episodic memory（历史 3D features + sinusoidal 时间编码）+ memory fusion（working 作 query 对 episodic attention 融合）。典型挑战：comparative reasoning 跨房间跨时间步整合。

## 5 评分 + ground truth（三头）
1. **Embodied tasks**：Success Rate (SR) + Sub-success Rate (Sub-SR)，GT 由 simulator 验证 pipeline（位置/对象/pick-put 正确）。
2. **EQA（Embodied Question Answering）**：5 子类（spatial reasoning/long-term object navigation/comparative reasoning/multi-room layout/semantic counting），GT 由 Gemini 生成 QA。
3. **Captioning**：BLEU1/BLEU4/METEOR，跨房间执行前后采集数据。

## 6 数据构造
26,000+ trajectories / 182+ scenes / avg 18 rooms。Table 1：test 1,860 embodied tasks + EQA 865 + captioning 167，train 26,276。HM3D + Objaverse 交互物体。AABB box-demonstration prompting + Gemini 生成 + simulator 验证（验证率~24%）。点云预计算本地存储。

## 7 开源
github ~26 star（仅 initial commit）。UCLA+Google。NeurIPS 2025。数据下载方式/license 未找到。

## 8 时间尺度 + 防泄漏
跨多房间多时间步。in-domain（移除训练任务+过滤 never-shown-in-working-memory）vs in-the-wild（unseen objects + unseen memory context）。

## 9 被测对象 + baseline
3D-LLM/memory 机制，3DLLM-Mem 基座 LLaVA-3D。关键：avg in-the-wild SR 32.1%，hard in-the-wild SR 27.8%（其他方法 hard ~5%）。baseline：3D-LLM Finetuned/Everything in Context/Most Recent Memory/Retrieval-Augmented Memory。

## 10 失败归因
in-the-wild/hard 下基线 drops sharply，RAG 只 slight improvement。结构性限制：不含 low-level navigation/control（高层预定义策略）。

## 11 语言 / 多模态
RGB-D + pose → dense 3D tokens。三头输出（行动/EQA 文本/captioning 文本）。

## 12 难度分层 / 抗饱和
simple/medium/hard = 3/5/10 multi-room scenes。抗饱和：hard in-the-wild ~5%（对现有方法不饱和）。

## 13 insight
人类多房间长期任务有 3D cognitive map + working memory + episodic memories + action planning，embodied AI 难做到。核心矛盾：全历史超 context limit，选择性检索漏关键信息。

## 14 对比表反向分析
- **wins**：**multi-head 统一评测（Act+EQA+Caption）**——同一长期记忆能力多读出；难度分层 + in-the-wild 泛化；spatial-temporal（非短程）。
- **没列（= MileTalk 入口）**：action 闭环偏弱（3B 离线，高层预定义策略，非真实 online rollout）；on-policy user（off-policy）；cross-session 跨 episode 记忆复用（未找到）。

## vs MileTalk
- **3 动静态**：frozen(推断) / 离线 / off-policy。
- **可借**：**multi-head output 统一思路**（行动/问答/描述同一记忆能力多指标交叉验证，定位"会说不会做/会做说不清"）+ 难度分层 + memory context shift 抗饱和轴。
- **差异**：MileTalk 若强调在线 rollout/真实闭环 + on-policy 对话，是 3DMem-Bench 空白。

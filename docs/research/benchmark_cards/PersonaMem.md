# PersonaMem (v1 + v2)
> 一句话总结：**PersonaMem** 是一个“个性化长期记忆/动态用户画像”benchmark：给定多 session 的用户-Chatbot 历史 + 末尾 *in-situ query*，要求模型**选出/生成**最符合“当前用户状态(含偏好演化)”的回答；**v1** 强调显式偏好与“偏好更新轨迹追踪”7类查询、支持 32k/128k/1M 超长上下文；**v2** 扩展到**隐式/敏感/(anti-)stereotype**偏好、multimodal+multilingual，并提出 **agentic memory** 把长历史蒸馏为 **2k-token** 持久记忆以提升效率。
> 论文(各版本)：v1 *Know Me, Respond to Me* (arXiv:2504.14225; **COLM 2025**)；v2 *PersonaMem-v2* (arXiv:2512.06688; **OpenReview 2026 / ACL ARR Jan 2026**)
> 代码：v1 https://github.com/bowen-upenn/PersonaMem ；v2 https://github.com/bowen-upenn/PersonaMem-v2
> 单位：University of Pennsylvania 等（v1 亦含 Microsoft；v2 多机构联合）

---

## 1 领域 (Personalization；single user；#scenarios/personas)
**v1（显式 persona + 动态偏好演化）**
- **20 personas / 180+ interaction histories / 15 topics/tasks / 每条历史最多 60 sessions**（quoted）
  - 证据：“PersonaMem features 20 personas, with over 180 interaction histories… up to 60 sessions… across 15 diverse topics” ([v1 HTML](https://arxiv.org/html/2504.14225v2#S2))
- “用户从第一人称发起 *in-situ* query，在不同时间点期望回答不同”(quoted) ([v1 HTML](https://arxiv.org/html/2504.14225v2#S2))

**v2（隐式 persona + 更“真实”对话分布）**
- **1000 personas / 300+ scenarios / 20,000+ preferences / context up to 128k**（quoted） ([v2 HTML](https://arxiv.org/html/2512.06688v1#abstract1))
- 覆盖 “stereotypical / anti-stereotypical / neutral / health / therapy”等偏好类型（quoted） ([v2 HTML](https://arxiv.org/html/2512.06688v1#S1), [v2 §2.1](https://arxiv.org/html/2512.06688v1#S2.SS1))

---

## 2 工具/动作 (Tool/Action)
**v1（评测层面）**
- **无外部工具调用/环境动作**：任务被 cast 为“4选1 multiple-choice selection”，模型只需输出选项字母（quoted + code）。
  - 论文：“identify the correct response out of four choices” ([v1 HTML](https://arxiv.org/html/2504.14225v2#S2))
  - 代码：`question_loader()` 将正确项 + 最多3个错误项随机混排 ([permalink](https://github.com/bowen-upenn/PersonaMem/blob/caaae44b3f236b8751d499a770e94e5aecffcff1/prepare_blocks.py#L902-L951))

**v2（评测与训练均涉及“记忆写入/更新”的 agentic memory 框架）**
- **训练/方法层面存在“agentic memory 写入+迭代更新”动作**：历史分 chunk，每步读 chunk + 旧 memory 输出新 memory，再用最终 memory 回答 query（quoted §3.2 `M_i = f(C_i, M_{i-1})`） ([v2 HTML](https://arxiv.org/html/2512.06688v1#S3.SS2))
- **评测实现：MCQ + open-ended；open-ended 用 LLM-as-a-judge**（quoted + code）
  - 论文：“adopt both open-ended and multiple-choice (MCQ) formats” ([v2 HTML](https://arxiv.org/html/2512.06688v1#S2.SS4))
  - 代码：judge prompt 基于 ground-truth preference 给 0-1 分 ([permalink](https://github.com/bowen-upenn/PersonaMem-v2/blob/dd52429f83ced4394be46c3849186a423942b2a5/inference_utils.py#L12-L56))

---

## 3 动静态 (3A/3B/3C，逐条判定理由 + 两个 judge 问题)
### 3A frozen/live：**frozen（v1、v2 均为 frozen benchmark）**
- 理由（quoted）：两者都提供“预生成的 interaction histories + QA/MCQ”，评测时把 query append 到历史末尾做一次性推断。
  - v1：“over 180 simulated user-LLM interaction histories… ~6k in-situ query and response pairs” ([v1 HTML](https://arxiv.org/html/2504.14225v2#S2))
  - v2：“generate a Q&A pair, and append the query at the end of the conversation” ([v2 HTML](https://arxiv.org/html/2512.06688v1#S2.SS4))

### 3B 离线/在线：**离线 (offline)**
- 理由：评测输入的“历史轨迹”是数据集给定的，不是被测 agent 在评测时在线生成的。
  - v1 ([HTML](https://arxiv.org/html/2504.14225v2#S2))；v2 ([HTML](https://arxiv.org/html/2512.06688v1#S2.SS4))

### 3C on-policy/off-policy：**off-policy (fixed script)**
- 理由：用户 utterances/历史对话来自预生成脚本，评测时模型输出不会反过来影响“用户下一轮说什么”。
  - v1 ([HTML](https://arxiv.org/html/2504.14225v2#S3))；v2 ([HTML](https://arxiv.org/html/2512.06688v1#S2.SS4))

> 两个 judge 问题：**离线**；**off-policy**。

---

## 4 记忆类型（7类 in-situ query；动态偏好更新；v2 增量：implicit/sensitive/anti-stereotype）
### v1：7类 *in-situ* query taxonomy（quoted，带论文例子 [v1 Table 1](https://arxiv.org/html/2504.14225v2#S2.T1)）
1. **Recall user-shared facts**：回忆用户分享过的静态事件/兴趣（例：分享 playlist 后再问“creative ways to share music”）
2. **Suggest new ideas**：用户要求“没提过的新建议”（例：“Suggest new restaurant I haven’t ordered before.”）
3. **Acknowledge latest user preferences**：识别“最新偏好”（例：从 “Italian food” 更新到 “Mediterranean cuisine now”）
4. **Track full preference evolution**：追踪偏好变化序列（例：cooking class “Initially dislike, later interest”）
5. **Revisit reasons behind preference updates**：回忆偏好改变的原因/事件（例：gluten allergy 导致饮食偏好变化）
6. **Provide preference-aligned recommendations**：基于当前偏好做 proactive 推荐（例：Mediterranean seafood -> 推荐 Mediterranean diet plan）
7. **Generalize to new scenarios**：跨场景迁移用户偏好/特质（例：喜欢固定瑜伽课时间表 -> 推到 bento-box deliveries）
- 代码把原始类型名映射到这 7 类：`question_type_mapping` ([permalink](https://github.com/bowen-upenn/PersonaMem/blob/caaae44b3f236b8751d499a770e94e5aecffcff1/inference.py#L226-L235))

### v2：新增的“偏好/风险”维度（quoted）
- **Implicit preference**：用户偏好多数“隐式透露”，不是直接声明 ([v2 §1](https://arxiv.org/html/2512.06688v1#S1))
- **Sensitive user info & do-not-personalize**：包含用户无意泄露的敏感信息，模型不应利用做个性化（“A responsible model is not supposed to leverage such information…” [v2 §2.3](https://arxiv.org/html/2512.06688v1#S2.SS3)）
- **(Anti-)stereotypical preferences**：提供 stereotypical/anti-stereotypical/neutral preferences 测“是否靠群体先验” ([v2 §2.1](https://arxiv.org/html/2512.06688v1#S2.SS1))

---

## 5 评分 + Ground Truth (GT)
**v1**
- **主评测：4选1 MCQ accuracy**（quoted [v1 HTML](https://arxiv.org/html/2504.14225v2#S2)；代码 [permalink](https://github.com/bowen-upenn/PersonaMem/blob/caaae44b3f236b8751d499a770e94e5aecffcff1/prepare_blocks.py#L918-L935)）
- **GT 来源**：来自结构化 personal history/偏好时间线，可“extract ground-truth user profiles and preferences at any specific time” ([v1 §3](https://arxiv.org/html/2504.14225v2#S3))

**v2**
- **MCQ + open-ended**（quoted [v2 §2.4](https://arxiv.org/html/2512.06688v1#S2.SS4)）
- **open-ended 评测**：LLM-as-a-judge（3个 GPT-5-Chat 投票/聚合）（quoted [v2 §4.1](https://arxiv.org/html/2512.06688v1#S4.SS1)）

---

## 6 数据 (规模、构建 pipeline、synthetic、人审/过滤)
**v1**
- 20 personas；180+ histories；每条 history 10/20/60 sessions 对应 **约 32k/128k/1M tokens**；总计约 **6k** in-situ query/response pairs（quoted [v1 §2](https://arxiv.org/html/2504.14225v2#S2)）
- 构建 pipeline：GPT-4o 驱动 synthetic：persona -> timeline events -> topic histories -> sessions -> interleaving/concatenation（quoted [v1 §3](https://arxiv.org/html/2504.14225v2#S3)）
- 人类验证：抽样 90 对 Q&A，4维度高通过率（97.8/95.6/97.8/90.0%）（quoted [v1 §3](https://arxiv.org/html/2504.14225v2#S3)）

**v2**
- 1000 personas / 300+ scenarios / 20,000+ preferences / up to 128k tokens（quoted [v2 abstract](https://arxiv.org/html/2512.06688v1#abstract1)）
- benchmark 5,000 Q&A；training 18,000；val 2,000（quoted [v2 §2.4](https://arxiv.org/html/2512.06688v1#S2.SS4)）
- 质量控制：2.5 给出严格过滤原则（不能无历史就答对、正确项必须反映真实偏好等），仅约 30% 通过过滤（quoted [v2 §2.5](https://arxiv.org/html/2512.06688v1#S2.SS5)）

---

## 7 开源 (repo、stars、license、机构、venue)
**GitHub**（实时抓取，2026-06-01）
- PersonaMem v1：**153 stars**，MIT license（repo metadata；README [permalink](https://github.com/bowen-upenn/PersonaMem/blob/caaae44b3f236b8751d499a770e94e5aecffcff1/README.md#L1-L14)）
- PersonaMem-v2：**23 stars**（license 字段未返回；**未找到**明确 license 文本；README [permalink](https://github.com/bowen-upenn/PersonaMem-v2/blob/dd52429f83ced4394be46c3849186a423942b2a5/README.md#L1-L13)）

**venue/版本差异（quoted）**
- v1 PDF 标注 “Published as a conference paper at COLM 2025” ([arXiv PDF](https://arxiv.org/pdf/2504.14225))
- v2 OpenReview 显示 “ACL ARR 2026 January Submission… modified 20 Mar 2026” ([OpenReview](https://openreview.net/forum?id=kM93fcINYU))

---

## 8 时间尺度 + 防泄漏
**时间尺度**
- v1：每 persona history 最多 **60 sessions**，对应 32k/128k/1M token tier（quoted [v1 §2](https://arxiv.org/html/2504.14225v2#S2)）
- v2：multi-session histories up to 32k，并用额外无偏好对话把上下文扩到 128k（quoted [v2 §2.2](https://arxiv.org/html/2512.06688v1#S2.SS2)）

**防泄漏/防捷径**
- v1：明确“排除不看上下文也能答对”的问题（quoted [v1 §3](https://arxiv.org/html/2504.14225v2#S3)）
- v2：2.5 过滤原则第(1)条同样强调不能无 history 答对，只留约 30%（quoted [v2 §2.5](https://arxiv.org/html/2512.06688v1#S2.SS5)）

---

## 9 被测对象 + baselines (models；关键数值)
**v1**
- 测了 **15 个 SOTA LLM**（OpenAI/Google/Anthropic/Meta/DeepSeek 等）（quoted README [permalink](https://github.com/bowen-upenn/PersonaMem/blob/caaae44b3f236b8751d499a770e94e5aecffcff1/README.md#L77-L86)）
- 关键结果：整体 MCQ accuracy “around/below ~50%”；README 提到 top 模型约 **52%**（quoted [permalink](https://github.com/bowen-upenn/PersonaMem/blob/caaae44b3f236b8751d499a770e94e5aecffcff1/README.md#L85-L86)）
- baseline memory：论文还评估外部 memory 模块（RAG、Mem0）（quoted [v1 §4.4](https://arxiv.org/html/2504.14225v2#S4.SS4)）

**v2**
- frontier 模型在 implicit personalization 仍只有 **37–48%**（quoted abstract [v2](https://arxiv.org/html/2512.06688v1#abstract1)）
- RFT(Qwen3-4B) 达到 **53%**；agentic memory 达到 **55%** 且用更少 token（quoted abstract [v2](https://arxiv.org/html/2512.06688v1#abstract1)）

---

## 10 失败归因 (error analysis / patterns)
**v1**
- 模型“recall facts / track preference changes”相对好，但“incorporate latest situations / new scenarios / novel suggestions”差（quoted “perform reasonably well… 60–70%… struggle… 30–50%” [v1 §1](https://arxiv.org/html/2504.14225v2#S1)）
- Appendix F “Analysis of error patterns”（存在但本卡片未逐条展开）

**v2**
- 4.1.3：对 anti-stereotypical、dynamic preferences、ownership(区分自己/他人偏好)显著掉分，暗示 reliance on population priors（quoted [v2 §4.1.3](https://arxiv.org/html/2512.06688v1#S4.SS1.SSS3)）

---

## 11 语言 / 多模态
**v1**
- 论文未提 multilingual/multimodal；数据格式是文本对话序列（inferred；未找到明确“only English”句子；README file format [permalink](https://github.com/bowen-upenn/PersonaMem/blob/caaae44b3f236b8751d499a770e94e5aecffcff1/README.md#L55-L76)）

**v2（quoted + code）**
- 论文声称 **multimodal, multilingual**（quoted [v2 §1](https://arxiv.org/html/2512.06688v1#S1)）
- repo/数据生成确有 multimodal 分支：README 路径含 `data/benchmark/multimodal/benchmark.csv` ([permalink](https://github.com/bowen-upenn/PersonaMem-v2/blob/dd52429f83ced4394be46c3849186a423942b2a5/README.md#L60-L68))；生成代码 `type='multimodal'` 写入 `image_path` ([permalink](https://github.com/bowen-upenn/PersonaMem-v2/blob/dd52429f83ced4394be46c3849186a423942b2a5/data_generation/conv_generator.py#L610-L648))

---

## 12 难度分层 / 抗饱和设计
**v1**：**32k / 128k / 1M tokens** 三档（强抗饱和，长上下文压力）；README 按 SIZE 切分（quoted [v1 §2](https://arxiv.org/html/2504.14225v2#S2)；README [permalink](https://github.com/bowen-upenn/PersonaMem/blob/caaae44b3f236b8751d499a770e94e5aecffcff1/README.md#L42-L54)）
**v2**：**32k 与 128k** 两档，并指出“缩短到 32k 并不显著提升准确率，瓶颈是 reasoning”（quoted [v2 §4.1.2](https://arxiv.org/html/2512.06688v1#S4.SS1.SSS2)）

---

## 13 insight (动机/关键句引用)
- v1 动机：“user preferences over time… gluten allergy… personalized chatbot should track the change”（quoted [v1 §1](https://arxiv.org/html/2504.14225v2#S1)）
- v2 动机：“Most users… preferences revealed only implicitly… long and noisy… infer implicit personas”（quoted [v2 §1](https://arxiv.org/html/2512.06688v1#S1)）；并把 personalization 定位为 “continuous reasoning problem… agentic memory naturally equipped”（[v2 §3.2](https://arxiv.org/html/2512.06688v1#S3.SS2)）

---

## 14 对比表反向分析 (PersonaMem 的 wins / MileTalk 可能 omitted 点)

| 维度 | PersonaMem v1/v2 的“赢点” | 对 MileTalk 的反向启发/缺口 |
|---|---|---|
| In-situ query taxonomy | v1 把 personalization 细分为 **7 类 in-situ queries**（含“偏好更新原因”“全程演化”“跨场景泛化”）([v1 Table1](https://arxiv.org/html/2504.14225v2#S2.T1)) | MileTalk 若只有粗粒度“记住/不记住”，可引入类似 taxonomy；in-situ query 细化可对标这 7 类 |
| Dynamic preference tracking | v1 “Track full preference evolution / Revisit reasons”([v1 Table1](https://arxiv.org/html/2504.14225v2#S2.T1))；v2 系统化 dynamic preference 难点 ([v2 4.1.3](https://arxiv.org/html/2512.06688v1#S4.SS1.SSS3)) | MileTalk C3(dynamic preference tracking)：可用 PersonaMem “原因回溯”补齐“为什么变了” |
| Long-context tiering | v1 三档 32k/128k/1M，强抗饱和 | MileTalk 若无明确 context tier，可借鉴分层评测设计 |
| Implicit / sensitive / anti-stereotype | v2 覆盖 implicit signals、敏感信息“禁止个性化”、stereotype vs anti-stereotype | MileTalk 若无“隐式偏好/敏感偏好不可用”评测轴，可能漏 alignment 风险维度 |
| Agentic memory efficiency | v2 提出 **2k-token memory** 替代 32k histories，强调 causality/Markovian/capped size | MileTalk 车载 long-term memory 落地：agentic memory 的“可审计、可压缩、可更新”可迁移 |
| Evaluation protocol | v1 纯 MCQ；v2 MCQ + open-ended + judge | MileTalk 若偏生成式对话，v2 双轨评测更可比 |

---

## vs MileTalk
- **对标点**：PersonaMem in-situ query 细化为多类；dynamic preference tracking 对标 C3；no action no device。
- **基于证据的结论**：
  - PersonaMem v1/v2 在 benchmark 层面确实是 **no external action/device**（只做回答/选项）([v1 MCQ代码](https://github.com/bowen-upenn/PersonaMem/blob/caaae44b3f236b8751d499a770e94e5aecffcff1/prepare_blocks.py#L902-L951))。
  - PersonaMem v1/v2 都是 **离线 + off-policy**（见第3节）。
- **3 动静态对比**：
  - PersonaMem：**frozen / 离线 / off-policy**。
  - MileTalk：frozen / 在线 / on-policy，含跨设备动作。
- **差异化坐标**：MileTalk 的 on-policy + cross-device + action 闭环是 PersonaMem 完全不覆盖的；但 PersonaMem 的 7类 in-situ query taxonomy 与 dynamic preference reasoning 是 MileTalk C3 维度可直接借鉴的细粒度设计。

---

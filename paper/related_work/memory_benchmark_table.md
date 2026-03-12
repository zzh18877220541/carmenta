# 记忆 Benchmark 扩充表

说明：
- 这个文件把你已有的 9 篇文献和我后来整理的相关 benchmark 一起收拢到一个地方。
- 我保留了你原表的字段体系，但为了避免超宽横表难以维护，改成了“每篇论文一个两列表”的写法。
- `GitHub Stars` 以 2026-03-06 检到的公开仓库为准；若未检到公开代码，则写 `未见公开代码` 或 `仅数据集/主页`。
- `推荐基座模型` 这一列是“结合原文实验和当前可复现实用性”的建议，不完全等同于论文作者的唯一设定。

## 已有 9 篇

### LongMemEval
| 字段 | 内容 |
| --- | --- |
| 论文标题 / Venue | `LongMemEval` / `ICLR 2025` |
| 发布年份 / 日期 | `2024.10` |
| GitHub Stars | `380` |
| 考察操作 (Operations) | `1. 信息提取`<br>`2. 多会话推理`<br>`3. 时序推理`<br>`4. 知识更新`<br>`5. 弃权` |
| 记忆规模 (Memory Scale) | `约 1.5M tokens` |
| 任务领域 (Domain) | `长对话 / 长期 AI 助手历史` |
| 动态 vs. 静态 (Dynamic vs. Static) | `Dynamic（多会话历史逐步积累），但最终仍是离线 QA 评测` |
| 报告的当前问题（Current Limitations） | `1. 没有真正关注用户与 AI 的持续互动`<br>`2. 忽略任务导向对话`<br>`3. 历史长度仍偏短且不可灵活配置`<br>`4. 任务覆盖不足` |
| 核心评估指标 (Evaluation Metrics) | `LLM-judge`<br>`Recall@k`<br>`NDCG@k` |
| 推荐基座模型 (Base Models) | `Llama-3.1-70B`<br>`GPT-4o`<br>`Llama-3.1-8B` |
| 对比基线 (Baselines) | `1. 长上下文智能体`<br>`2. RAG（控制变量）`<br>`3. 商业系统`<br>`4. 检索器：Stella V5 1.5B` |
| 实验（Experiment） | `1. 商业系统与 long-context LLM 的现实可用性验证`<br>`2. RAG 统一框架下的 key/value/query/reader 消融`<br>`3. GPT-4o judge 可靠性验证` |
| 亮点 / 创新点 (Highlights) | `1. 把“RAG 系统的精细化手术”做得很完整：Round 存储、Fact 增强索引、时间约束检索、CoN 阅读`<br>`2. 同时证明了商业系统不够好、长上下文暴力扩窗也不够好`<br>`3. 首次系统覆盖跨会话推理、时间推理、AI 助手信息召回等维度` |
| 不足（Limitation） | `1. 人工干预偏多`<br>`2. 初始模型种类偏少`<br>`3. 数据集个数偏少`<br>`4. 可配置性不足`<br>`5. 最终仍是“读完历史再回答”的 QA 范式`<br>`6. 偏事实型记忆，深层语义理解不足` |
| 教训（Lessons） | `1. 可用“轮”作为记忆存储单位`<br>`2. 检索必须显式建模时间约束`<br>`3. 回答前让模型先做笔记（CoN）很有价值`<br>`4. 会话模拟中可以用重复检测作为停止条件` |

### Vending-Bench
| 字段 | 内容 |
| --- | --- |
| 论文标题 / Venue | `Vending-Bench` / `arXiv` |
| 发布年份 / 日期 | `2025.02` |
| GitHub Stars | `未见公开代码` |
| 考察操作 (Operations) | `1. 记忆过往操作`<br>`2. 结合历史操作和当前状态做经营决策`<br>`3. 长程工具使用与策略维持` |
| 记忆规模 (Memory Scale) | `20M tokens 级长时交互` |
| 任务领域 (Domain) | `自动售货机商业模拟` |
| 动态 vs. 静态 (Dynamic vs. Static) | `Totally Dynamic` |
| 报告的当前问题（Current Limitations） | `原文更像在暴露模型长期自治退化问题，而不是先列出现有 benchmark 的系统性缺陷` |
| 核心评估指标 (Evaluation Metrics) | `Days Until Sales Stop`<br>`Profit / Net Worth`<br>`Coherence / 行为退化分析` |
| 推荐基座模型 (Base Models) | `Claude 3.5 Sonnet`<br>`o3-mini` |
| 对比基线 (Baselines) | `主要是不同闭源模型间直接对比；没有复杂记忆系统横评` |
| 实验（Experiment） | `1. 自动售货机模拟器 + 邮件/采购工具链`<br>`2. 观察超长交互下的生存时间、盈利和退化轨迹`<br>`3. 做了初始资金、费用、记忆窗口等变量消融` |
| 亮点 / 创新点 (Highlights) | `1. 本质上是一个可以无限扩展的动态 benchmark`<br>`2. 真正是“持续经营”而非离线 QA`<br>`3. 能看到模型在超长自治中的精神崩坏和工具遗忘` |
| 不足（Limitation） | `1. 领域单一`<br>`2. 只测模型，不测显式记忆系统` |
| 教训（Lessons） | `1. 一个稳定的状态机环境足以支撑高质量动态评测`<br>`2. 长期动态 benchmark 可以先从单一但可控的商业环境切入` |

### StoryBench
| 字段 | 内容 |
| --- | --- |
| 论文标题 / Venue | `StoryBench` / `arXiv` |
| 发布年份 / 日期 | `2025.06` |
| GitHub Stars | `未见公开代码` |
| 考察操作 (Operations) | `1. 跨序列推理`<br>`2. 从错误中恢复`<br>`3. 长剧情分支记忆` |
| 记忆规模 (Memory Scale) | `6 个章节，311 个场景节点，86 个选择节点` |
| 任务领域 (Domain) | `互动小说游戏《隐形守护者》` |
| 动态 vs. 静态 (Dynamic vs. Static) | `Totally Dynamic` |
| 报告的当前问题（Current Limitations） | `现有 benchmark 大多测知识保持、序列推理或灵活性，但模型的动作通常不会反过来改变未来任务和状态` |
| 核心评估指标 (Evaluation Metrics) | `选择正确率`<br>`首次分叉命中率`<br>`总重试次数`<br>`困难节点准确率`<br>`有限尝试通关数` |
| 推荐基座模型 (Base Models) | `Doubao`<br>`GPT`<br>`Claude` |
| 对比基线 (Baselines) | `主要是不同通用模型在游戏模拟器中的直接比较` |
| 实验（Experiment） | `1. Interactive Fiction 游戏模拟器`<br>`2. Immediate Feedback 与 Self-Recovery 两种模式`<br>`3. 对比不同模型在剧情推进和纠错上的表现` |
| 亮点 / 创新点 (Highlights) | `1. 首次支持基于互动小说的动态评估框架`<br>`2. 引入即时反馈和自我恢复两种测试模式` |
| 不足（Limitation） | `1. 多样性不足`<br>`2. 游戏场景和现实开放场景差距大`<br>`3. 不测记忆系统，只测模型`<br>`4. 评估成本高` |
| 教训（Lessons） | `1. 稳定环境 + 状态机，非常适合动态评测`<br>`2. Self-Recovery 明显比 Feedback 模式更难，也更有价值` |

### MemBench
| 字段 | 内容 |
| --- | --- |
| 论文标题 / Venue | `MemBench` / `Findings of ACL 2025` |
| 发布年份 / 日期 | `2025.06` |
| GitHub Stars | `44` |
| 考察操作 (Operations) | `1. 信息提取`<br>`2. 跨会话推理`<br>`3. 知识更新`<br>`4. 时间推理`<br>`5. 反思总结` |
| 记忆规模 (Memory Scale) | `每个测试约 100K` |
| 任务领域 (Domain) | `1. 人与人对话`<br>`2. 人与助手对话` |
| 动态 vs. 静态 (Dynamic vs. Static) | `Dynamic` |
| 报告的当前问题（Current Limitations） | `1. 既有评估过度集中在事实记忆`<br>`2. 忽略“观察场景”`<br>`3. 只看有效性，不看效率和容量` |
| 核心评估指标 (Evaluation Metrics) | `选择题准确率`<br>`Recall`<br>`记忆容量阈值`<br>`记忆效率（速度/成本）` |
| 推荐基座模型 (Base Models) | `Qwen2.5-7B`<br>`GPT-4o-mini`<br>`Llama-3.1-8B`<br>`GLM-4-9B` |
| 对比基线 (Baselines) | `FullMemory`<br>`RetrievalMemory`<br>`RecentMemory`<br>`Generative Agent`<br>`MemoryBank`<br>`MemGPT`<br>`SCMMemory`<br>`multilingual-e5-small 检索` |
| 实验（Experiment） | `1. 两种规模数据集上的主实验`<br>`2. 事实记忆与反思记忆分开评估`<br>`3. 同时报告性能、效率、容量与灾难性遗忘` |
| 亮点 / 创新点 (Highlights) | `1. 首次明确提出“反思性记忆”评测维度`<br>`2. 同时考察效率与容量`<br>`3. 场景划分更贴近现实`<br>`4. 实验结果有不少反直觉现象` |
| 不足（Limitation） | `1. 选择题形式与真实场景差距较大`<br>`2. 上下文长度仍偏短`<br>`3. 整体仍偏静态` |
| 教训（Lessons） | `1. 反思性/隐式推理记忆值得单独建模`<br>`2. “参与”与“观察”场景都重要`<br>`3. 记忆系统必须同时记录时间和 token 成本` |

### MemoryAgentBench
| 字段 | 内容 |
| --- | --- |
| 论文标题 / Venue | `MemoryAgentBench` / `arXiv` |
| 发布年份 / 日期 | `2025.07` |
| GitHub Stars | `208` |
| 考察操作 (Operations) | `1. 准确检索（AR）`<br>`2. 测试时学习（TTL）`<br>`3. 长程理解（LRU）`<br>`4. 冲突消解 / 选择性遗忘（CR）` |
| 记忆规模 (Memory Scale) | `103K ~ 1.44M tokens` |
| 任务领域 (Domain) | `交互式多轮对话；跨多类公开长上下文任务` |
| 动态 vs. 静态 (Dynamic vs. Static) | `Dynamic（模拟逐步摄入信息）` |
| 报告的当前问题（Current Limitations） | `现有数据集要么依赖有限上下文，要么服务于静态长文情景，无法反映记忆智能体逐步积累信息的交互式特性；LongMemEval 也仍受限于主题多样性与交互真实性` |
| 核心评估指标 (Evaluation Metrics) | `AR: SubEM / Recall / ROUGE-F1 / LLM / Precision`<br>`TTL: Precision / Recall@5`<br>`LRU: Fluency(LLM) * F1`<br>`CR: SubEM` |
| 推荐基座模型 (Base Models) | `GPT-4o-mini` |
| 对比基线 (Baselines) | `1. 长上下文智能体`<br>`2. RAG 智能体（BM25 / embedding / GraphRAG 等）`<br>`3. 记忆增强智能体` |
| 实验（Experiment） | `1. 总体性能对比`<br>`2. Chunk size 消融`<br>`3. Top-k 消融`<br>`4. 数据集验证和计算延迟分析` |
| 亮点 / 创新点 (Highlights) | `1. 引入了 EventQA、FactConsolidation 等新数据`<br>`2. 把评估重构成“增量信息摄入”过程`<br>`3. 提供统一评估框架` |
| 不足（Limitation） | `1. 选择性遗忘定义还不够清晰`<br>`2. TTL 更像归纳分类，学习类型偏单一`<br>`3. 成本分析仍不够系统` |
| 教训（Lessons） | `1. 需要证明模型是真的从上下文学到，而不是依赖预训练知识`<br>`2. 需要证明 LLM-judge 可靠`<br>`3. 真正的 TTL 还应覆盖程序性学习、从错误中学习和风格践行`<br>`4. 选择性遗忘需要更强的可验证任务定义` |

### BEAM_Beyond_a_Million_Tokens
| 字段 | 内容 |
| --- | --- |
| 论文标题 / Venue | `BEAM_Beyond_a_Million_Tokens` / `arXiv` |
| 发布年份 / 日期 | `2025.10` |
| GitHub Stars | `12` |
| 考察操作 (Operations) | `1. 回避`<br>`2. 矛盾化解`<br>`3. 事件排序`<br>`4. 信息提取`<br>`5. 指令遵循`<br>`6. 信息更新`<br>`7. 多跳推理`<br>`8. 偏好遵循`<br>`9. 摘要生成`<br>`10. 时间推理` |
| 记忆规模 (Memory Scale) | `10M token`<br>`100 对话`<br>`2000 问题` |
| 任务领域 (Domain) | `长对话` |
| 动态 vs. 静态 (Dynamic vs. Static) | `Static` |
| 报告的当前问题（Current Limitations） | `现有长上下文基准缺乏叙事连贯性、领域狭窄，而且往往只测简单召回` |
| 核心评估指标 (Evaluation Metrics) | `Accuracy`<br>`Context Utilization` |
| 推荐基座模型 (Base Models) | `GPT-4.1`<br>`Llama-3-70B` |
| 对比基线 (Baselines) | `Gemini-RAG`<br>`ReadAgent`<br>`BAAI/bge-small-en-v1.5 检索（并补做 large 实验）` |
| 实验（Experiment） | `1. 主实验：不同对话长度 × 不同记忆能力`<br>`2. LIGHT 组件消融`<br>`3. 检索深度 K 消融`<br>`4. 稠密/稀疏检索比较` |
| 亮点 / 创新点 (Highlights) | `1. 用 Plan + SubPlan 的数据生成方式保证超长对话一致性`<br>`2. 规模非常长，做到 10M token` |
| 不足（Limitation） | `1. 初稿里对数据生成必要性的论述不够`<br>`2. 对话数量仍较少，可能高方差`<br>`3. 错误分析不足`<br>`4. 人工验证协议披露不足`<br>`5. 未系统报告延迟/显存/GPU 预算` |
| 教训（Lessons） | `1. 做“平台级”长时 benchmark 必须论证平台必要性`<br>`2. 方法设计要与平台结构强绑定`<br>`3. 有人工验证时必须给出标注协议和可靠性`<br>`4. 必须报告性能成本` |

### Evo-Memory
| 字段 | 内容 |
| --- | --- |
| 论文标题 / Venue | `Evo-Memory` / `arXiv` |
| 发布年份 / 日期 | `2025.10` |
| GitHub Stars | `无` |
| 考察操作 (Operations) | `程序性记忆 / 经验复用` |
| 记忆规模 (Memory Scale) | `未知；跨多任务序列逐步积累经验` |
| 任务领域 (Domain) | `1. 多领域难题`<br>`2. 科学问题`<br>`3. 数学奥赛`<br>`4. API/工具使用`<br>`5. 家庭指令遵循`<br>`6. 具身导航与组合推理`<br>`7. 文本游戏探索`<br>`8. 符号规划` |
| 动态 vs. 静态 (Dynamic vs. Static) | `Dynamic` |
| 报告的当前问题（Current Limitations） | `当前评估大多停留在静态对话中被动检索事实，忽略了任务流中积累和重用经验的动态能力` |
| 核心评估指标 (Evaluation Metrics) | `答案准确率`<br>`成功率`<br>`步骤效率`<br>`序列鲁棒性` |
| 推荐基座模型 (Base Models) | `Gemini-2.5`<br>`Claude` |
| 对比基线 (Baselines) | `1. 无持久记忆：ReAct / A-Mem(短期缓存)`<br>`2. 自适应记忆：SelfRAG / Mem0 / MemOS`<br>`3. 程序性记忆：Dynamic Cheatsheet / AWM`<br>`4. 自演化框架：ExpRAG / ReMem` |
| 实验（Experiment） | `1. 单轮推理数据集上的跨数据集主实验`<br>`2. 具身环境中的多步交互实验`<br>`3. 任务顺序、失败经验、跨模型扩展实验` |
| 亮点 / 创新点 (Highlights) | `1. 开辟了 TTL / 程序性记忆的新视角`<br>`2. 任务覆盖范围很广`<br>`3. 对记忆保留率和剪枝行为做了深入分析` |
| 不足（Limitation） | `1. 数据源很多来自独立单轮题库`<br>`2. 异质任务中的复用率天然偏低` |
| 教训（Lessons） | `1. 程序性记忆是许多真实场景的刚需`<br>`2. 经验记忆在高度异质任务里需要更强的任务抽象层` |

### MemoryBench
| 字段 | 内容 |
| --- | --- |
| 论文标题 / Venue | `MemoryBench` / `arXiv` |
| 发布年份 / 日期 | `2025.10` |
| GitHub Stars | `48` |
| 考察操作 (Operations) | `1. 陈述性记忆（语义 / 情景）`<br>`2. 程序性记忆（从反馈中学习）` |
| 记忆规模 (Memory Scale) | `300K`<br>`<2K tokens 的 feedback learning 单元` |
| 任务领域 (Domain) | `学术`<br>`法律`<br>`创意与设计`<br>`开放领域` |
| 动态 vs. 静态 (Dynamic vs. Static) | `Totally Dynamic（含 on-policy）` |
| 报告的当前问题（Current Limitations） | `现有评估大多聚焦长文本阅读理解，而不是测试系统能否从服务过程中的用户反馈中学习` |
| 核心评估指标 (Evaluation Metrics) | `LLM-as-a-judge` |
| 推荐基座模型 (Base Models) | `Qwen` |
| 对比基线 (Baselines) | `Vanilla`<br>`RAG（BM25 / embedding；整段 vs 单轮）`<br>`A-Mem`<br>`Mem0`<br>`MemoryOS` |
| 实验（Experiment） | `1. Off-policy：先生成 feedback，再看系统能否据此改进`<br>`2. On-policy：随机采样任务并在线利用反馈更新` |
| 亮点 / 创新点 (Highlights) | `1. 真正做到了 LLM-as-user`<br>`2. 明确提出程序性记忆维度`<br>`3. 构建了较可信的 user simulator`<br>`4. 设计了利用 feedback 更新记忆的系统流程` |
| 不足（Limitation） | `1. 没有统一协议，难以大规模接入评测`<br>`2. 上下文偏短，环境过于干净`<br>`3. off-policy 任务不足以完整证明持续学习能力` |
| 教训（Lessons） | `1. 最好想办法保留 off-policy 通道，否则很多慢记忆系统无法被公平评测`<br>`2. 反馈驱动学习 benchmark 需要同时设计环境噪声与成本约束` |

### RealMem
| 字段 | 内容 |
| --- | --- |
| 论文标题 / Venue | `RealMem` / `arXiv` |
| 发布年份 / 日期 | `2026.01` |
| GitHub Stars | `26` |
| 考察操作 (Operations) | `1. 时间推理`<br>`2. 静态检索`<br>`3. 动态更新`<br>`4. 主动对齐` |
| 记忆规模 (Memory Scale) | `平均约 269K tokens` |
| 任务领域 (Domain) | `长期项目导向场景` |
| 动态 vs. 静态 (Dynamic vs. Static) | `Dynamic（但最终评价仍是 QA）` |
| 报告的当前问题（Current Limitations） | `现有 benchmark 主要聚焦闲聊或任务导向对话，未能捕捉需要持续追踪动态目标的“长期项目导向”交互` |
| 核心评估指标 (Evaluation Metrics) | `QA Score (LLM judge)`<br>`Recall@k`<br>`NDCG@k`<br>`Mem Recall`<br>`Mem Helpful`<br>`Memory Addition Latency`<br>`Memory Retrieval Latency`<br>`Token Consumption` |
| 推荐基座模型 (Base Models) | `GPT-4o` |
| 对比基线 (Baselines) | `Graph-memory`<br>`Mem0`<br>`MemoryOS` |
| 实验（Experiment） | `用复杂数据 pipeline 生成长期项目数据，并流式喂给被评测系统；同时评估生成、检索和成本` |
| 亮点 / 创新点 (Highlights) | `1. 提出“长期项目导向”交互图景`<br>`2. 把“项目状态”和“日程”引入为核心记忆客体`<br>`3. 多项目交织、问题自然内生` |
| 不足（Limitation） | `1. 主动对齐不做未必应算错`<br>`2. 本质仍偏静态 QA`<br>`3. 没有真实反馈闭环`<br>`4. 正确历史与错误记忆冲突问题突出`<br>`5. 缺少 ask_user 环节`<br>`6. 环境过于理想化` |
| 教训（Lessons） | `1. 时间约束和日程冲突是很好的真实压力源`<br>`2. 需要引入更真实、更有瑕疵的生产环境数据`<br>`3. 车载/机器人等场景可作为长期项目记忆的自然延伸` |

## 新增 18 篇

### EvolMem
| 字段 | 内容 |
| --- | --- |
| 论文标题 / Venue | `EvolMem` / `arXiv` |
| 发布年份 / 日期 | `2026.01` |
| GitHub Stars | `未见公开代码` |
| 考察操作 (Operations) | `1. 检索`<br>`2. 摘要`<br>`3. 隔离`<br>`4. 推理`<br>`5. 复现`<br>`6. 学习`<br>`7. 习惯化` |
| 记忆规模 (Memory Scale) | `多会话长期对话；七维能力评测` |
| 任务领域 (Domain) | `通用长期对话 / 用户偏好与习惯` |
| 动态 vs. 静态 (Dynamic vs. Static) | `Dynamic（多会话历史），但评测形式偏离线 QA` |
| 报告的当前问题（Current Limitations） | `现有 benchmark 过度聚焦陈述性回忆，缺少对习惯化、学习和非陈述性记忆的细粒度拆分` |
| 核心评估指标 (Evaluation Metrics) | `各记忆维度百分比得分`<br>`综合平均分`<br>`效率（推理时延）` |
| 推荐基座模型 (Base Models) | `DeepSeek-V3.2`<br>`Gemini-2.5-Pro` |
| 对比基线 (Baselines) | `裸 LLM`<br>`A-MEM`<br>`Mem0`<br>`MemoryOS`<br>`其他外挂记忆代理` |
| 实验（Experiment） | `1. 七维能力主实验`<br>`2. 多生成器数据对排名稳定性分析`<br>`3. 外挂记忆代理接入消融`<br>`4. 多会话数量扩展实验` |
| 亮点 / 创新点 (Highlights) | `1. 把长期记忆细分成更细颗粒度的 7 个能力`<br>`2. 明确揭示“外挂记忆代理不一定提升基座模型”这一反直觉结论` |
| 不足（Limitation） | `1. 多数任务仍是对话后问答`<br>`2. 动态交互闭环不强`<br>`3. 部分能力定义仍带主观性` |
| 教训（Lessons） | `1. 不能只测“记住了没有”，还要测“是否内化成习惯”`<br>`2. 记忆代理需要同时报告性能和时延` |

### AMA-Bench
| 字段 | 内容 |
| --- | --- |
| 论文标题 / Venue | `AMA-Bench: Evaluating Long-Horizon Memory for Agentic Applications` / `arXiv` |
| 发布年份 / 日期 | `2026.02` |
| GitHub Stars | `未见公开代码` |
| 考察操作 (Operations) | `1. 轨迹检索`<br>`2. 记忆演化`<br>`3. 记忆压缩`<br>`4. 因果关联推理` |
| 记忆规模 (Memory Scale) | `真实 agent 轨迹 + 可扩展 synthetic horizon` |
| 任务领域 (Domain) | `Web`<br>`具身环境`<br>`Text2SQL`<br>`游戏`<br>`软件工程`<br>`QA agent` |
| 动态 vs. 静态 (Dynamic vs. Static) | `Static（离线轨迹 QA），但对象是 agent trajectory 而非对话` |
| 报告的当前问题（Current Limitations） | `现有 benchmark 基本面向对话或长文本，无法覆盖机器生成轨迹、因果依赖和目标状态信息` |
| 核心评估指标 (Evaluation Metrics) | `Accuracy / F1`<br>`LLM-as-judge` |
| 推荐基座模型 (Base Models) | `Qwen3-32B`<br>`Qwen3-8B` |
| 对比基线 (Baselines) | `长上下文基线`<br>`RAG`<br>`Agent Memory 方法`<br>`AMA-Agent` |
| 实验（Experiment） | `1. 真实子集与合成子集主实验`<br>`2. Qwen-32B 控制基座下方法比较`<br>`3. AMA-Agent 消融`<br>`4. Judge vs human 一致性验证` |
| 亮点 / 创新点 (Highlights) | `1. 首个真正以 agentic trajectories 为中心的记忆 benchmark`<br>`2. 把因果图和工具增强检索引入 agent memory` |
| 不足（Limitation） | `1. 仍不是在线环境闭环`<br>`2. 更偏“读轨迹并回答”`<br>`3. 记忆写入策略在真实在线环境中的代价还没充分展开` |
| 教训（Lessons） | `1. Agent memory benchmark 不能只看对话，必须看轨迹表示`<br>`2. 单纯相似度检索不够，需要因果和目标信息` |

### ATM-Bench
| 字段 | 内容 |
| --- | --- |
| 论文标题 / Venue | `According to Me / ATM-Bench` / `arXiv` |
| 发布年份 / 日期 | `2026.03` |
| GitHub Stars | `4` |
| 考察操作 (Operations) | `1. 个性化指代解析`<br>`2. 多源证据聚合`<br>`3. 冲突证据处理`<br>`4. 时空-视觉定位` |
| 记忆规模 (Memory Scale) | `约 4 年个人多模态数据` |
| 任务领域 (Domain) | `个人记忆助手；邮件 / 图片 / 视频` |
| 动态 vs. 静态 (Dynamic vs. Static) | `Static（lifelog QA）` |
| 报告的当前问题（Current Limitations） | `现有 benchmark 大多是对话式或文本式，难以处理真实生活中的多源多模态个性化引用` |
| 核心评估指标 (Evaluation Metrics) | `ATM-Bench Score`<br>`Hard 子集得分`<br>`检索 / 重排对比` |
| 推荐基座模型 (Base Models) | `GPT-5-mini`<br>`GPT-4o 级回答模型` |
| 对比基线 (Baselines) | `RAG`<br>`Descriptive Memory`<br>`Schema-Guided Memory (SGM)`<br>`不同 retriever / reranker 组合` |
| 实验（Experiment） | `1. 13 种系统的主实验`<br>`2. Oracle retriever 下不同回答模型比较`<br>`3. retrieval + rerank 消融` |
| 亮点 / 创新点 (Highlights) | `1. 真正引入真实个人多模态长期记忆数据`<br>`2. 用结构化 schema 表示多源记忆，比纯描述式方案更稳` |
| 不足（Limitation） | `1. 受隐私数据限制，不易大规模开放`<br>`2. 仍然不是动态 agent 闭环`<br>`3. Hard 集上系统表现普遍很差` |
| 教训（Lessons） | `1. 多模态记忆不等于把图文都向量化；结构化表示非常关键`<br>`2. 多模态 embedding 不一定优于更传统的文本化检索链路` |

### CloneMem
| 字段 | 内容 |
| --- | --- |
| 论文标题 / Venue | `CloneMem: Benchmarking Long-Term Memory for AI Clones` / `arXiv` |
| 发布年份 / 日期 | `2026.01` |
| GitHub Stars | `22` |
| 考察操作 (Operations) | `1. 长期人物状态追踪`<br>`2. 因果 / 反事实 / 轨迹推理`<br>`3. 个人观点和经历回忆` |
| 记忆规模 (Memory Scale) | `1~3 年数字痕迹` |
| 任务领域 (Domain) | `AI Clone / 数字分身`<br>`社交 / 邮件 / 待办 / 私信` |
| 动态 vs. 静态 (Dynamic vs. Static) | `Static（数字痕迹 QA）` |
| 报告的当前问题（Current Limitations） | `对话历史并不能代表真实人生轨迹，现有记忆 benchmark 很难支撑 AI Clone 这种 life-grounded setting` |
| 核心评估指标 (Evaluation Metrics) | `Retrieval@k`<br>`Consistency / Choice Accuracy`<br>`Memory Utility` |
| 推荐基座模型 (Base Models) | `GPT-4o` |
| 对比基线 (Baselines) | `Flat Retriever`<br>`Graph / structured memory 架构`<br>`不同 embedding 模型` |
| 实验（Experiment） | `1. 检索实验`<br>`2. 端到端 QA 实验`<br>`3. embedding 与原始/提取记忆联合索引消融` |
| 亮点 / 创新点 (Highlights) | `1. 非对话式数字痕迹进入长期记忆 benchmark`<br>`2. 关注“人生轨迹一致性”而不是短时对话记忆` |
| 不足（Limitation） | `1. 仍以离线 QA 为主`<br>`2. AI clone 的行为生成和交互侧尚未真正进入评测` |
| 教训（Lessons） | `1. 个人记忆 benchmark 不能只靠对话日志`<br>`2. 原始痕迹与抽取记忆通常是互补的，不应二选一` |

### EMemBench
| 字段 | 内容 |
| --- | --- |
| 论文标题 / Venue | `EMemBench: Interactive Benchmarking of Episodic Memory for VLM Agents` / `arXiv` |
| 发布年份 / 日期 | `2026.01` |
| GitHub Stars | `8` |
| 考察操作 (Operations) | `1. 单跳 / 多跳回忆`<br>`2. 归纳`<br>`3. 时间推理`<br>`4. 空间推理`<br>`5. 逻辑推理`<br>`6. 对抗性记忆` |
| 记忆规模 (Memory Scale) | `15 个文本游戏 + Crafter 视觉环境；随交互轨迹动态增长` |
| 任务领域 (Domain) | `文本游戏`<br>`视觉游戏` |
| 动态 vs. 静态 (Dynamic vs. Static) | `Dynamic` |
| 报告的当前问题（Current Limitations） | `固定 QA 无法反映 agent 自身交互轨迹中形成的 episodic memory` |
| 核心评估指标 (Evaluation Metrics) | `ACC`<br>`F1`<br>`人类基线`<br>`标注者一致性` |
| 推荐基座模型 (Base Models) | `GPT-5.1`<br>`Qwen2.5-VL` |
| 对比基线 (Baselines) | `无持久记忆`<br>`Mem0`<br>`LangMem`<br>`A-MEM`<br>`其他持久记忆方案` |
| 实验（Experiment） | `1. 文本/视觉双环境主实验`<br>`2. 人类 open-book / closed-book 对比`<br>`3. 与 LoCoMo 的跨 benchmark 增益比较`<br>`4. Query horizon 控制实验` |
| 亮点 / 创新点 (Highlights) | `1. 真正根据 agent 自己的轨迹生成问题`<br>`2. 把 episodic memory 拉回到交互式环境` |
| 不足（Limitation） | `1. 游戏环境与真实任务仍有距离`<br>`2. 视觉场景收益不稳定，说明 benchmark 仍偏难且偏研究化` |
| 教训（Lessons） | `1. 记忆题应该由轨迹“长出来”，而不是提前写死`<br>`2. 文本和视觉 episodic memory 不能混为一谈` |

### EverMemBench
| 字段 | 内容 |
| --- | --- |
| 论文标题 / Venue | `EverMemBench: Benchmarking Long-Term Interactive Memory in LLMs` / `arXiv` |
| 发布年份 / 日期 | `2026.02` |
| GitHub Stars | `仅数据集 / 主页，未见公开代码` |
| 考察操作 (Operations) | `1. 细粒度召回`<br>`2. 记忆感知`<br>`3. 用户画像理解`<br>`4. 多团队 / 跨渠道信息整合` |
| 记忆规模 (Memory Scale) | `多团队、多话题、跨数月，>1M token 级企业协作对话` |
| 任务领域 (Domain) | `企业协作 / 团队沟通` |
| 动态 vs. 静态 (Dynamic vs. Static) | `Dynamic（信息随时间演化），但评测形式仍是 QA` |
| 报告的当前问题（Current Limitations） | `已有 benchmark 多是双人、单话题、单用户记忆，不足以覆盖真实协作中的多方多线索场景` |
| 核心评估指标 (Evaluation Metrics) | `9 个子指标 + 总均分`<br>`Oracle performance` |
| 推荐基座模型 (Base Models) | `Gemini 2.5`<br>`GPT-4o` |
| 对比基线 (Baselines) | `Vanilla`<br>`Summary memory`<br>`RAG`<br>`其他记忆系统` |
| 实验（Experiment） | `1. 主实验`<br>`2. Oracle 实验`<br>`3. 按主题拆分的细粒度分析` |
| 亮点 / 创新点 (Highlights) | `1. 真正引入多团队、多渠道、跨主题交织`<br>`2. Oracle 实验清楚暴露了检索与推理各自瓶颈` |
| 不足（Limitation） | `1. 仍偏企业协作单场景`<br>`2. 评测形式还是 QA`<br>`3. 多跳和时间推理仍然过难，容易把问题堆到 retrieval 上` |
| 教训（Lessons） | `1. 多人多线程 memory benchmark 才更接近真实协作产品`<br>`2. Oracle 必不可少，否则很难定位检索和推理谁是瓶颈` |

### MMA-Bench
| 字段 | 内容 |
| --- | --- |
| 论文标题 / Venue | `MMA-Bench / MMA: Multimodal Memory Agent` / `arXiv` |
| 发布年份 / 日期 | `2026.02` |
| GitHub Stars | `16` |
| 考察操作 (Operations) | `1. 多模态证据整合`<br>`2. 可靠性建模`<br>`3. 冲突消解`<br>`4. 选择性弃权` |
| 记忆规模 (Memory Scale) | `长程多模态会话；程序化构造四类冲突场景` |
| 任务领域 (Domain) | `多模态对话 / 文本-视觉冲突证据` |
| 动态 vs. 静态 (Dynamic vs. Static) | `Static（控制变量式对抗 benchmark）` |
| 报告的当前问题（Current Limitations） | `现有 long-horizon 证据 benchmark 很少显式建模来源可靠性、时间衰减和文本-视觉冲突` |
| 核心评估指标 (Evaluation Metrics) | `Accuracy`<br>`CoRe`<br>`Selective Prediction` |
| 推荐基座模型 (Base Models) | `GPT-4.1-mini`<br>`Qwen-3-VL-Plus` |
| 对比基线 (Baselines) | `MIRIX`<br>`RAG variants`<br>`MMA` |
| 实验（Experiment） | `1. MMA-Bench 主实验`<br>`2. FEVER 外部验证`<br>`3. LoCoMo 外部验证`<br>`4. 认知动态与 Type-B/C/D 分析` |
| 亮点 / 创新点 (Highlights) | `1. 把来源可靠性和冲突感知正式引入记忆 benchmark`<br>`2. 发现“Visual Placebo Effect”` |
| 不足（Limitation） | `1. 还是较强控制变量的研究环境`<br>`2. 与真实多模态产品场景还有距离` |
| 教训（Lessons） | `1. 多模态记忆系统必须显式建模“证据是否可信”`<br>`2. 会弃权比乱答更重要` |

### LoCoMo
| 字段 | 内容 |
| --- | --- |
| 论文标题 / Venue | `Evaluating Very Long-Term Conversational Memory of LLM Agents (LoCoMo)` / `TMLR 2024` |
| 发布年份 / 日期 | `2024.02` |
| GitHub Stars | `590` |
| 考察操作 (Operations) | `1. 长对话问答`<br>`2. 事件摘要`<br>`3. 多模态对话生成` |
| 记忆规模 (Memory Scale) | `平均 300 turns / 9K tokens / 最多 35 sessions` |
| 任务领域 (Domain) | `长期多会话对话 + 图像共享` |
| 动态 vs. 静态 (Dynamic vs. Static) | `Static（基于已生成长对话）` |
| 报告的当前问题（Current Limitations） | `现有工作通常只看到不超过 5 个 session，无法测超长期对话记忆` |
| 核心评估指标 (Evaluation Metrics) | `F1`<br>`ROUGE`<br>`FactScore`<br>`多模态生成指标` |
| 推荐基座模型 (Base Models) | `GPT-4o`<br>`Claude 3.5` |
| 对比基线 (Baselines) | `Base 模型`<br>`Long-context 模型`<br>`RAG（dialog / summary / observation）` |
| 实验（Experiment） | `1. QA 主实验`<br>`2. 事件摘要实验`<br>`3. 多模态对话生成实验`<br>`4. 人类基线对比` |
| 亮点 / 创新点 (Highlights) | `1. 长期对话 benchmark 的经典代表作`<br>`2. 用 persona + event graph + 人工编辑保证对话一致性` |
| 不足（Limitation） | `1. 仍不是在线闭环环境`<br>`2. 更多是“超长期对话理解”，对 agent action 的覆盖有限` |
| 教训（Lessons） | `1. 事件图是构造长时一致对话的关键工具`<br>`2. 只拉长上下文，模型也不一定能理解长期因果关系` |

### Mem-Gallery
| 字段 | 内容 |
| --- | --- |
| 论文标题 / Venue | `Mem-Gallery: Benchmarking Multimodal Long-Term Conversational Memory for MLLM Agents` / `arXiv` |
| 发布年份 / 日期 | `2026.01` |
| GitHub Stars | `36` |
| 考察操作 (Operations) | `1. 记忆提取`<br>`2. 测试时学习`<br>`3. 视觉中心推理`<br>`4. 知识解析 / 更新`<br>`5. 多模态长期会话回忆` |
| 记忆规模 (Memory Scale) | `240 段对话 / 3962 轮 / 1003 张图片 / 1711 QA` |
| 任务领域 (Domain) | `多模态长期对话` |
| 动态 vs. 静态 (Dynamic vs. Static) | `Static（多会话对话 QA）` |
| 报告的当前问题（Current Limitations） | `已有对话记忆 benchmark 普遍缺少高密度视觉信息和多模态长期依赖` |
| 核心评估指标 (Evaluation Metrics) | `F1`<br>`BLEU-1`<br>`EM`<br>`LLM-as-a-Judge`<br>`Retrieval Recall / Precision` |
| 推荐基座模型 (Base Models) | `Qwen-2.5-VL-7B` |
| 对比基线 (Baselines) | `13 种记忆系统 / 检索方案 / 多个 backbone` |
| 实验（Experiment） | `1. 主实验`<br>`2. 检索 K 消融`<br>`3. 跨 backbone 验证`<br>`4. 多个 case study` |
| 亮点 / 创新点 (Highlights) | `1. 首个面向多模态长期会话记忆的综合 benchmark`<br>`2. 把视觉推理、知识更新、测试时学习放到同一框架里` |
| 不足（Limitation） | `1. 仍主要是离线问答和检索`<br>`2. 动态交互成分有限` |
| 教训（Lessons） | `1. 多模态长期记忆需要显式组织，而不是把图文简单拼接`<br>`2. 视觉记忆 benchmark 需要把 retrieval 与 reasoning 分开看` |

### MemoryArena
| 字段 | 内容 |
| --- | --- |
| 论文标题 / Venue | `MemoryArena: Benchmarking Agent Memory in Interdependent Multi-Session Agentic Tasks` / `arXiv` |
| 发布年份 / 日期 | `2026.02` |
| GitHub Stars | `未见公开代码（主页 code 链接为空）` |
| 考察操作 (Operations) | `1. 多会话依赖记忆`<br>`2. 环境交互`<br>`3. 计划约束跟踪`<br>`4. 渐进式搜索`<br>`5. 顺序形式推理` |
| 记忆规模 (Memory Scale) | `跨多 session 的互依子任务；支持 arbitrary dependency depth` |
| 任务领域 (Domain) | `Bundled Shopping`<br>`Travel Planning`<br>`Progressive Search`<br>`Formal Reasoning` |
| 动态 vs. 静态 (Dynamic vs. Static) | `Totally Dynamic` |
| 报告的当前问题（Current Limitations） | `以往 benchmark 把“记忆”和“行动”割裂开了，无法评估 agent 如何在交互中形成并使用记忆` |
| 核心评估指标 (Evaluation Metrics) | `Success Rate @ subtask depth k` |
| 推荐基座模型 (Base Models) | `Claude 3.5 Sonnet`<br>`GPT-4o` |
| 对比基线 (Baselines) | `Long-context`<br>`RAG`<br>`MemGPT / 其他 memory agents` |
| 实验（Experiment） | `1. 四类环境主实验`<br>`2. 案例分析：购物 / 旅行 / 搜索 / 数学推理` |
| 亮点 / 创新点 (Highlights) | `1. 真正把 Memory-Agent-Environment loop 做成 benchmark`<br>`2. 明确考察跨 session 的因果依赖` |
| 不足（Limitation） | `1. 任务仍然偏人工设计`<br>`2. 环境数量有限`<br>`3. 工程复现成本较高` |
| 教训（Lessons） | `1. 评估 agent memory 一定要把动作和反馈带进来`<br>`2. Success@depth 比单点准确率更能测长期记忆` |

### StructMemEval
| 字段 | 内容 |
| --- | --- |
| 论文标题 / Venue | `Evaluating Memory Structure in LLM Agents / StructMemEval` / `arXiv` |
| 发布年份 / 日期 | `2026.02` |
| GitHub Stars | `未见公开代码` |
| 考察操作 (Operations) | `1. 树结构推理`<br>`2. 状态追踪`<br>`3. 计数`<br>`4. 结构化记忆组织` |
| 记忆规模 (Memory Scale) | `随噪声和难度增长的结构化任务集` |
| 任务领域 (Domain) | `树 / 台账 / 待办 / 状态结构` |
| 动态 vs. 静态 (Dynamic vs. Static) | `Static` |
| 报告的当前问题（Current Limitations） | `现有 benchmark 多关注事实回忆，忽略“记忆应如何被组织”这一结构问题` |
| 核心评估指标 (Evaluation Metrics) | `Accuracy（按任务/难度/噪声）` |
| 推荐基座模型 (Base Models) | `Gemini-2.5-Pro`<br>`Gemini-3-Pro` |
| 对比基线 (Baselines) | `Retrieval-augmented LLM`<br>`Mem-agent`<br>`Mem0` |
| 实验（Experiment） | `1. 三类结构任务主实验`<br>`2. 按噪声和难度分解`<br>`3. 失败案例分析` |
| 亮点 / 创新点 (Highlights) | `1. 把“记忆结构”单独提出做 benchmark`<br>`2. 说明大模型并不会自然形成合适的结构化记忆` |
| 不足（Limitation） | `1. 场景仍偏合成`<br>`2. 任务覆盖面较窄` |
| 教训（Lessons） | `1. 结构化记忆不是事实记忆的附属品，而是独立能力`<br>`2. 明确告诉模型如何组织记忆，往往比纯检索更有效` |

### MemoryRewardBench
| 字段 | 内容 |
| --- | --- |
| 论文标题 / Venue | `MemoryRewardBench: Benchmarking Reward Models for Long-Term Memory Management in Large Language Models` / `arXiv` |
| 发布年份 / 日期 | `2026.01` |
| GitHub Stars | `仅 Hugging Face 数据集，未见公开代码` |
| 考察操作 (Operations) | `1. 记忆管理轨迹打分`<br>`2. 长上下文理解中的记忆质量评估`<br>`3. 长文本生成中的过程监督` |
| 记忆规模 (Memory Scale) | `8K ~ 128K context；10 种设置；13 个 reward models` |
| 任务领域 (Domain) | `长上下文理解 + 长文本生成` |
| 动态 vs. 静态 (Dynamic vs. Static) | `Static（评测 reward model 对 memory management 轨迹的判断能力）` |
| 报告的当前问题（Current Limitations） | `现有 reward model 评测更多关注最终输出偏好，缺少对长期记忆管理质量的专门评估` |
| 核心评估指标 (Evaluation Metrics) | `Outcome-based evaluation`<br>`Process-based evaluation`<br>`一致性分析` |
| 推荐基座模型 (Base Models) | `Qwen 级 RM`<br>`GPT-4o 级 judge / 闭源 RM` |
| 对比基线 (Baselines) | `13 个新旧 reward models` |
| 实验（Experiment） | `1. 长上下文理解与长文生成双场景实验`<br>`2. 轨迹长度增长下的一致性与准确率分析` |
| 亮点 / 创新点 (Highlights) | `1. 首次把“记忆管理质量”作为 reward model benchmark 单独提出`<br>`2. 同时比较 outcome-based 与 process-based 判别能力` |
| 不足（Limitation） | `1. 更像评估 judge / reward model，而不是直接评估 memory agent`<br>`2. 与真实在线交互闭环距离较远` |
| 教训（Lessons） | `1. 长期记忆系统不仅要能做，还要能被可靠地评分`<br>`2. 过程监督在长程记忆管理里可能比只看最终答案更关键` |

### LongBench
| 字段 | 内容 |
| --- | --- |
| 论文标题 / Venue | `LongBench: A Bilingual, Multitask Benchmark for Long Context Understanding` / `ACL 2024` |
| 发布年份 / 日期 | `2024` |
| GitHub Stars | `1106` |
| 考察操作 (Operations) | `1. 单文档 QA`<br>`2. 多文档 QA`<br>`3. 摘要`<br>`4. Few-shot learning`<br>`5. Synthetic tasks`<br>`6. 代码补全` |
| 记忆规模 (Memory Scale) | `21 个数据集；英文平均 6711 words，中文平均 13386 chars` |
| 任务领域 (Domain) | `通用长文本理解` |
| 动态 vs. 静态 (Dynamic vs. Static) | `Static` |
| 报告的当前问题（Current Limitations） | `长上下文理解缺少统一、双语、多任务 benchmark` |
| 核心评估指标 (Evaluation Metrics) | `任务特定指标：EM / F1 / ROUGE / Accuracy 等` |
| 推荐基座模型 (Base Models) | `GPT-4o`<br>`Claude 3.5`<br>`Qwen Long` |
| 对比基线 (Baselines) | `8 个长上下文 LLM` |
| 实验（Experiment） | `8 个模型在 21 个数据集上的统一对比` |
| 亮点 / 创新点 (Highlights) | `1. 长上下文 benchmark 的标准化起点之一`<br>`2. 双语、多任务、可自动评测` |
| 不足（Limitation） | `1. 更偏 long-context understanding，不是 memory benchmark`<br>`2. 缺少动态交互和会话演化` |
| 教训（Lessons） | `1. 长上下文 benchmark 适合作为 memory benchmark 的底座，但不能替代它` |

### LooGLE
| 字段 | 内容 |
| --- | --- |
| 论文标题 / Venue | `LooGLE: Can Long-Context Language Models Understand Long Contexts?` / `ACL 2024` |
| 发布年份 / 日期 | `2024` |
| GitHub Stars | `195` |
| 考察操作 (Operations) | `1. 短依赖 QA / Cloze`<br>`2. 长依赖理解与推理`<br>`3. 时间线重排`<br>`4. 多信息检索`<br>`5. 摘要` |
| 记忆规模 (Memory Scale) | `6000 自动题 + 1100 人工题；文档多在 24K+ tokens，部分 >100K` |
| 任务领域 (Domain) | `通用长文档理解` |
| 动态 vs. 静态 (Dynamic vs. Static) | `Static` |
| 报告的当前问题（Current Limitations） | `现有长上下文评估过短，且对真正长依赖和叙事连贯性的覆盖不足` |
| 核心评估指标 (Evaluation Metrics) | `语义相似度`<br>`GPT-4-as-judge`<br>`人工评估` |
| 推荐基座模型 (Base Models) | `GPT-4o`<br>`Claude 3.5` |
| 对比基线 (Baselines) | `代表性 long-context LLM` |
| 实验（Experiment） | `8 个模型在 7 类任务上的系统评测` |
| 亮点 / 创新点 (Highlights) | `1. 强调真正长依赖，不只是简单检索`<br>`2. 兼顾自动和人工评估` |
| 不足（Limitation） | `1. 不是动态记忆 benchmark`<br>`2. 仍然是文档阅读范式` |
| 教训（Lessons） | `1. 需要把“长依赖”与“长长度”区分开`<br>`2. 有叙事和时间结构的长文本更能测出差异` |

### NovelQA
| 字段 | 内容 |
| --- | --- |
| 论文标题 / Venue | `NovelQA: Benchmarking Question Answering on Documents Exceeding 200K Tokens` / `ICLR 2025` |
| 发布年份 / 日期 | `2024.03` |
| GitHub Stars | `24` |
| 考察操作 (Operations) | `1. 小说级细节检索`<br>`2. 多跳推理`<br>`3. 角色 / 事件跟踪` |
| 记忆规模 (Memory Scale) | `>200K tokens 的英文小说` |
| 任务领域 (Domain) | `长篇小说 QA` |
| 动态 vs. 静态 (Dynamic vs. Static) | `Static` |
| 报告的当前问题（Current Limitations） | `已有 benchmark 不能有效评估超长叙事文本中的深层理解与跨章节推理` |
| 核心评估指标 (Evaluation Metrics) | `多选准确率`<br>`生成式 QA 指标` |
| 推荐基座模型 (Base Models) | `Claude 3 Sonnet`<br>`GPT-4` |
| 对比基线 (Baselines) | `多种 long-context LLM` |
| 实验（Experiment） | `1. 多选与生成两种设置`<br>`2. 按 token 区间和相对位置细分分析` |
| 亮点 / 创新点 (Highlights) | `1. 真正把超长叙事理解做成 benchmark`<br>`2. 人工标注质量较高` |
| 不足（Limitation） | `1. 领域单一（小说）`<br>`2. 不测动态记忆系统` |
| 教训（Lessons） | `1. “长上下文”不是均匀的，叙事文本会逼出更深的跨段推理问题` |

### OneThousandAndOnePairs
| 字段 | 内容 |
| --- | --- |
| 论文标题 / Venue | `One Thousand and One Pairs: A “novel” challenge for long-context language models` / `EMNLP 2024` |
| 发布年份 / 日期 | `2024` |
| GitHub Stars | `54` |
| 考察操作 (Operations) | `1. 全书级 claim verification`<br>`2. 真 / 假对偶判别`<br>`3. 全局叙事一致性判断` |
| 记忆规模 (Memory Scale) | `1001 对 claim pairs；67 本书；49K~336K tokens` |
| 任务领域 (Domain) | `小说长文档验证` |
| 动态 vs. 静态 (Dynamic vs. Static) | `Static` |
| 报告的当前问题（Current Limitations） | `现有 long-context 任务很多可以靠局部检索解决，无法测全书级全局理解` |
| 核心评估指标 (Evaluation Metrics) | `Pair Accuracy`<br>`Claim Accuracy` |
| 推荐基座模型 (Base Models) | `GPT-4o`<br>`Claude 3.5` |
| 对比基线 (Baselines) | `10 个 long-context LLM` |
| 实验（Experiment） | `1. 不同书长 / 不同任务类型下的验证实验`<br>`2. BM25 检索覆盖分析` |
| 亮点 / 创新点 (Highlights) | `1. 采用 minimal pairs，避免模型“蒙对一半”`<br>`2. 明确区分句级检索和全局叙事推理` |
| 不足（Limitation） | `1. 仍是小说单领域`<br>`2. 没有动态交互和 agent memory` |
| 教训（Lessons） | `1. 最小对偶构造很适合测“是否真正理解”`<br>`2. 全局推理比局部检索难得多` |

### InftyBench
| 字段 | 内容 |
| --- | --- |
| 论文标题 / Venue | `∞Bench: Extending Long Context Evaluation Beyond 100K Tokens` / `arXiv` |
| 发布年份 / 日期 | `2024.02` |
| GitHub Stars | `378` |
| 考察操作 (Operations) | `1. 检索`<br>`2. 数学`<br>`3. 代码`<br>`4. QA`<br>`5. 摘要` |
| 记忆规模 (Memory Scale) | `平均约 195K tokens；超过 100K 的长上下文` |
| 任务领域 (Domain) | `中英双语长文本与代码` |
| 动态 vs. 静态 (Dynamic vs. Static) | `Static` |
| 报告的当前问题（Current Limitations） | `现有公开 benchmark 大多停留在 10K 量级，无法评测真正的 100K+ 上下文能力` |
| 核心评估指标 (Evaluation Metrics) | `任务特定 Accuracy / Exact Match 等` |
| 推荐基座模型 (Base Models) | `Claude 3.5`<br>`GPT-4o` |
| 对比基线 (Baselines) | `专门面向长上下文的开闭源 LLM` |
| 实验（Experiment） | `对多种 100K+ 模型做统一长上下文评估，并分析长度和答案位置效应` |
| 亮点 / 创新点 (Highlights) | `1. 率先把 benchmark 长度推到 100K+`<br>`2. 兼顾真实与合成任务` |
| 不足（Limitation） | `1. 仍主要是文档理解，不是 memory benchmark`<br>`2. 动态性不足` |
| 教训（Lessons） | `1. 100K+ 是重要拐点，但长上下文能力不等于长期记忆能力` |

### LeaveNoDocumentBehind
| 字段 | 内容 |
| --- | --- |
| 论文标题 / Venue | `Leave No Document Behind / Loong` / `EMNLP 2024 Oral` |
| 发布年份 / 日期 | `2024.06` |
| GitHub Stars | `148` |
| 考察操作 (Operations) | `1. Spotlight locating`<br>`2. Comparison`<br>`3. Clustering`<br>`4. Chain-of-reasoning` |
| 记忆规模 (Memory Scale) | `10K+ QA；多文档；上下文最高约 200K 字符` |
| 任务领域 (Domain) | `多文档长上下文 QA` |
| 动态 vs. 静态 (Dynamic vs. Static) | `Static` |
| 报告的当前问题（Current Limitations） | `许多长上下文 benchmark 通过添加无关噪声文档拉长长度，无法真正评估跨文档理解` |
| 核心评估指标 (Evaluation Metrics) | `任务特定 Accuracy` |
| 推荐基座模型 (Base Models) | `GPT-4o`<br>`Claude 3.5` |
| 对比基线 (Baselines) | `long-context LLM`<br>`RAG` |
| 实验（Experiment） | `1. 四类 extended multi-doc QA 任务`<br>`2. 加入 RAG 模块后的对比` |
| 亮点 / 创新点 (Highlights) | `1. 每篇文档都对答案有贡献，不再靠“噪声填充”`<br>`2. 对多文档链式推理更敏感` |
| 不足（Limitation） | `1. 仍是阅读理解，不是长期记忆`<br>`2. 领域和交互形式受限` |
| 教训（Lessons） | `1. 高质量多文档 benchmark 应尽量避免无关噪声文档`<br>`2. “所有文档都重要”比“文档很多”更能测能力` |


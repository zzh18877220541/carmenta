---
name: survey-memory-benchmark
description: Survey and analyze a memory/agent-memory benchmark paper using a fixed 14-dimension framework. Use when reading, comparing, or recording any long-term memory / agent memory / on-device memory benchmark (e.g. VehicleMemBench, LongMemEval, MemHome, RoboMME), building MileTalk related-work comparisons, or filling the benchmark survey table. Produces a structured per-paper card and appends a row to the canonical survey table.
---

# 记忆 Benchmark 文献调研 Skill

读任何一篇「记忆 / agent memory / 端侧记忆」benchmark 论文时使用本 skill。

目标不是泛读，而是用固定 14 维框架抽取「能进对比表、能写 related work、能判断差异化」的结构化信息。

## 非协商第一步

1. 开工前必读 `agent_log/discovery.md`，确认这篇是否已被调研过，避免重复。
2. **必须读论文全文，禁止只看 abstract。** 关键维度（尤其 3C on/off-policy、5 评分机制、8 防泄漏）只能从正文「评测协议 / user simulator / interaction / data construction」章节的具体描述判定。只读 abstract 得出的判定一律视为不可信。拿不到全文（仅有 abstract）时，必须明确标注「待全文核实」，不得臆断。
3. 调研产出落地两处：
   - 单次调研过程 → `agent_log/discovery/YYYY-MM-DD-HHMM-<标题>.md`（按 AGENTS.md）
   - **结构化结果 → 追加一行到 `docs/research/MEMORY_BENCHMARK_SURVEY.md` 的对比表**（长期知识资产）
4. 区分清楚：`agent_log/discovery/` 是临时过程记录会过期；`docs/research/` 是持续累积的论文素材库不过期。

## 14 维调研框架

每篇论文按下面 14 维抽取。核心 7 维（★）必填进对比表；深读 7 维只对最相关论文填。

### ★1. 领域（Domain）
覆盖哪类设备/场景：车载 / 机器人具身 / 手机GUI / 智能家居IoT / 可穿戴lifelog / 普通对话assistant / 通用跨域。
判断要点：是单域还是多域？多域是「应用域拼盘」还是「设备形态统一」？

### ★2. 是否含工具调用 / 动作执行（Tool Use / Action）
记忆是否要落到工具调用、设备控制、API 执行（memory-to-action），还是只到文本回答（memory-to-answer）。
判断要点：有没有可执行环境？动作有没有改变环境状态？

### ★3. 动静态（Dynamics）—— 拆成三个正交子维度
benchmark 论文最爱在这里含糊，必须拆成三层，每层判据互不替代：

- **3A workload 活性**：frozen（同一份数据反复回放）/ live（每次评测重采样或重生成数据）。

- **3B 介入度 = 被考察的「对话 / 记忆历史」是否由 agent 参与生成**：
  - **离线（offline）**：被考察的对话或记忆历史是**预先生成好、固定的**，agent 不参与这段历史的构建，只是被这段既成历史考察。判定只看历史来源，**与考察形式无关**——哪怕考察阶段 agent 在跟模拟器多步调用工具、哪怕不是问答形式，只要那段历史不是 agent 生成的，就是离线。
  - **在线（online）**：agent 的行为真正参与到被考察的对话 / 交互轨迹的生成中，历史是 agent 一边交互一边长出来的。
  - 判据一句话：「被考察的那段历史，是 agent 自己跑出来的，还是事先写好喂给它的？」自己跑出来 = 在线，事先写好 = 离线。

- **3C on-policy vs off-policy = 在 3B 之上进一步看 user 的发话是否随 agent 变化**：
  - **on-policy**：user（LLM 或交互式角色）**会根据 agent 的回复 / 操作给出不同的后续发话**。
  - **off-policy**：user 发话是固定脚本 / 预录对话，**agent 怎么回都不改变 user 后续说什么**。
  - 判据一句话：「换一个 agent、给出不同回应，user 后续发的话会不会不一样？」会 = on-policy，不会 = off-policy。
  - 注意：模拟器 / 环境状态会因 agent 动作而变，**不等于** on-policy。on-policy 专指 **user 的语言**会变。一个 benchmark 可以「环境会随动作变、但 user 发话固定」，那仍是 off-policy。

判断要点：三层从外到内收紧——先定 frozen/live，再定历史由谁生成（离线/在线），最后定 user 发话是否反应式（on/off-policy）。on/off-policy 必须从「评测协议 / user simulator / interaction」章节的全文证据判定，不能只看 abstract。权威参照：AMemGym（arXiv 2603.01966）论证静态 off-policy 评测有偏差，应做交互式 on-policy 评测。

### ★4. 记忆类型（Memory Types）—— 每类给一个例子
评测哪些记忆能力，每类必须举一个具体例子说明，否则无法和别的 benchmark 对齐。
常见轴：精准检索 / 时间推理 / 状态更新 / 归纳抽象 / 程序性 / 冲突消解 / 遗忘时效 / 主动使用 / 拒答校准 / 跨会话整合。
判断要点：记下论文原生 taxonomy 的术语 + 各自例子，便于做跨论文对齐矩阵。

### ★5. 评分机制 + ground truth 来源（Scoring）—— benchmark 命门
- 评分方式：状态对齐(无 judge) / LLM-as-judge / 规则匹配 / 人工
- ground truth 来源：预存真值 / 执行参考动作得目标状态 / LLM 生成后人工校验
判断要点：这决定审稿人信不信分数。状态对齐 > 规则 > LLM-judge ≈ 人工（客观性排序）。

### ★6. 数据构造 + 真实性（Data）
全合成(LLM生成) / 真实数据 / 半合成(真实persona+合成事件)；有无人工质检；规模(case数/历史长度/session数)。
判断要点：审稿人第一眼看规模数字 + 真实性。

### ★7. 开源 + 出处（Release）
是否开源 / star 数 / 哪个单位 / HuggingFace 数据。判断 artifact 是否真可复现（很多标"将开源"实际没放）。

---

### 8. 时间尺度 + 防 temporal leakage
记忆跨度：单session / 多天 / 多月 / 年尺度。有没有防时间泄漏机制（模型偷看未来信息）。
判断要点：防泄漏本身能当 contribution（参考 LifeDialBench 的在线冻结协议）。

### 9. 被测对象 + baseline
评的是模型(GPT/Gemini直接上) 还是记忆系统(Mem0/MemGPT/Letta 外挂框架)？
判断要点：评谁决定能得出什么结论（如"通用记忆系统不如简单基线"只有评记忆系统才能得出）。

### 10. 失败归因 / 可诊断性
只给总分，还是能拆 fail-to-extract vs fail-to-recall？顶会越来越看重诊断性，纯 accuracy 难中。

### 11. 语言 / 多模态
中文/英文/双语；纯文本/含视觉。

### 12. 难度分层 / 抗饱和
有无难度梯度？会不会很快被刷满分？

### 13. insight：解决了什么不足（最体现作者洞察）
论文原文怎么说「现有 benchmark 的不足」→ 这就是它的 insight 和动机。

### 14. 对比表分析（最体现贡献）—— 关键反向技巧
- 看它在对比表里勾了哪些列（自己一般全勾）
- **更要看它故意没列哪些列**：对比表是"自己全勾"的游戏，作者只挑自己赢的维度当列。反向问"如果加一列 X(他没列)，他还全勾吗？"——这一列往往就是你的切入点。
- 推出时间 / 是否在投 / 是否中稿（venue）。

## 主流对比表常用维度（设计/填表参照）

各家 benchmark 对比表反复出现的列，可借鉴：
- LongMemEval：Domain / #Sess / #Q / Context Depth / Core Abilities
- MemoryAgentBench：**Evaluation Coverage(被测系统类型当列：long-context/RAG/agent-memory)**
- HaluMem：**Evaluation Granularity(operation vs end-to-end) / Timing(每session后 vs 全部后) / Tasks(抽取-更新-QA)**
- MemoryCD：**Synthetic vs Real User / Cross-domain / Real feedback**
- 成本类：latency / tokens-per-query / memory-size（端侧约束关键）

## 评分可靠性注意（第 5 维深化）

用 LLM-as-judge 时，审稿人会质疑可靠性。记录论文是否做了：
- per-instance 不确定性（如 conformal prediction set 宽度）
- 扰动一致性 / 传递性违规检查 / 多 prompt 一致性
- judge prompt 是否版本化
- **多语言/双语本地化是否导致 judge 漂移**（中英双语项目尤其注意）

## 调研流程

1. 读 `agent_log/discovery.md` 查重。
2. 拿到论文（abstract → 数据构造章节 → 评测协议章节 → 对比表 → related work）。
3. 按 14 维抽取，核心 7 维必填，深读 7 维按相关性选填。
4. 输出结构化卡片（下方模板）。
5. 把核心 7 维追加一行到 `docs/research/MEMORY_BENCHMARK_SURVEY.md` 对比表。
6. 调研过程写进 `agent_log/discovery/`，并在 `agent_log/discovery.md` 加索引。

## 单篇卡片输出模板

```markdown
### <Benchmark名> (<年份>, <venue/arXiv>, <单位>)
- **1 领域**：
- **2 工具/动作**：
- **3 动静态**：3A workload=frozen/live | 3B 历史来源=离线(预生成)/在线(agent参与生成) | 3C user发话=on-policy/off-policy
- **4 记忆类型**：<类型1>（例：...）/ <类型2>（例：...）
- **5 评分**：<方式> | ground truth=<来源>
- **6 数据**：<合成/真实/半合成> | 人工质检=<有/无> | 规模=<case/历史/session>
- **7 开源**：<github链接> | star=<> | 单位=<> | venue/状态=<在投/中稿>
- **8 时间尺度+防泄漏**：
- **9 被测对象**：模型/记忆系统 = <列表>
- **10 失败归因**：
- **11 语言/多模态**：
- **12 难度分层**：
- **13 insight（解决什么不足）**：
- **14 对比表分析**：勾了<列> | 没列<列>（=切入点）
- **vs MileTalk**：<优势/劣势/互补点>
```

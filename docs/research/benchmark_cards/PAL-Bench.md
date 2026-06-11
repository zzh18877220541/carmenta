# PAL-Bench / Mem-PAL
> 一句话总结：中文 personal assistant 长期个性化记忆 benchmark，PAL-Set 是首个中文 multi-session 用户日志 + 对话历史数据集；评测含 User-LLM 与被测 assistant 多轮交互，user 下一句据上一轮 assistant 输出生成——真 on-policy（代码级实锤 + 论文 quoted）。
> 论文：arXiv:2511.13410v2 (AAAI 2026) https://arxiv.org/html/2511.13410v2 ｜ AAAI：https://ojs.aaai.org/index.php/AAAI/article/view/40385 ｜ 代码：https://github.com/hzp3517/Mem-PAL (commit `ad290d4a1d39932531e74fbc137be865aceea9ba`)

> **on-policy 坐实结论：真 on-policy（证据强度：代码级实锤 + 论文 quoted，置信度高）**。论文明确「construct a User-LLM … interacts with the assistant」；代码 `interaction_generate()` 主循环 user/assistant 轮流生成，User-LLM 的 prompt 显式包含上一轮 assistant 输出 → user 下一句条件依赖被测 assistant 输出，满足 3C。

---

## 1) 领域
- 中文「服务型/个人设备助手」长期个性化（personal device logs），multi-session 用户日志 + 对话历史。
- 证据（quoted, 论文摘要）：“PAL-Set, the first Chinese dataset comprising multi-session user logs and dialogue histories” https://arxiv.org/html/2511.13410v2

## 2) 工具/动作
- 主要为对话式个性化助手任务（inferred，基于 multi-turn dialogue evaluation）；是否含 device action 闭环 **未找到**明确证据（待全文核实）。

## 3) 动静态（3A/3B/3C）
### 3C on-policy（坐实，代码级实锤）
- 论文（quoted）：“Evaluation Tasks → Multi-turn Dialogue Interaction” 段含 “construct a User-LLM … interacts with the assistant” https://arxiv.org/html/2511.13410v2#Sx2.SSx3
- 代码（quoted）：`interaction_generate()` 对每 sample 依次跑 `for role in ['user','assistant']`，成功后 `update_interaction_context()` 写回上下文 https://github.com/hzp3517/Mem-PAL/blob/ad290d4a1d39932531e74fbc137be865aceea9ba/perassist_framework/code/llm_generation.py#L459-L500
- 代码（quoted）：User-LLM prompt 构造把上一轮 assistant 输出放进 current turn（`if cur_turn_id != 'turn_1': ... append(... assistant ... interaction_context_dict)`），user 下一句显式依赖 assistant 上一轮 https://github.com/hzp3517/Mem-PAL/blob/ad290d4a1d39932531e74fbc137be865aceea9ba/perassist_framework/code/dialogue_evaluation/user_assistant_dialogue.py#L209-L224
### 3A/3B
- 3B 在线（评测时交替生成对话轨迹）；3A 倾向 live（评测时调 LLM 生成，inferred）。
> Judge：在线 / on-policy。

## 4) 记忆类型
- multi-session 用户日志 + 对话历史构成长期个性化记忆（中文）；细分类型待全文核实。

## 5) 评分 + GT
- 多轮对话交互评测 + 记忆相关任务（具体指标待全文核实）。

## 6) 数据
- PAL-Set：首个中文 multi-session 用户日志 + 对话历史数据集（quoted 摘要）。规模/pipeline 待全文核实。

## 7) 开源
- 代码：https://github.com/hzp3517/Mem-PAL ｜ AAAI 2026 正式收录 https://ojs.aaai.org/index.php/AAAI/article/view/40385
- stars/license：未核实。

## 8) 时间尺度 + 跨 session + 防泄漏
- 跨 session：**是**（quoted 摘要 multi-session）。
- 跨设备：**未找到**（语境是 personal device logs，但无明确多终端评测设定）。
- 防泄漏：待全文核实。

## 9) 被测对象 + baseline
- 待全文核实（关键数值未抓）。

## 10) 失败归因
- 待全文核实。

## 11) 语言 / 多模态
- 语言：**中文**（首个中文 multi-session 个性化记忆数据集，是其核心卖点）。
- 多模态：未找到。

## 12) 难度分层
- 待全文核实。

## 13) Insight
- 填补中文长期个性化记忆评测空白；User-LLM 交互式评测贴近真实多轮使用。

## 14) 对比表反向分析（对 MileTalk 的意义）
- **语言对照价值高**：PAL-Bench 是中文 on-policy 个性化记忆 benchmark，与 MileTalk（中文车载）同语言圈，是直接对标/差异化坐标。
- **OMITTED**：跨设备（未找到）；车载场景（PAL 是通用 personal device 非车载）；device action 闭环（未确认）。

## vs MileTalk（含 3A/3B/3C，MileTalk=frozen/在线/on-policy/跨设备/action）
| 维度 | PAL-Bench | MileTalk | 结论 |
|---|---|---|---|
| 3A | 倾向 live | frozen | MileTalk 更可复现 |
| 3B 在线 | 是 | 是 | 对齐 |
| 3C on-policy | **是(坐实)** | on-policy | 对齐;中文圈直接对照 |
| 跨 session | 是 | 是 | 对齐 |
| 跨设备 | 未找到 | **是** | MileTalk 独占 |
| 语言 | 中文 | 中文 | 同圈,差异在车载+跨设备+action |

> 待补：data 规模/pipeline、评分指标、被测 baseline 关键数值、是否含 action——需全文核实后补全（当前证据足以坐实 on-policy 与中文 multi-session，其余维度标待全文核实，未臆断）。

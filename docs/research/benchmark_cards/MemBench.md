# MemBench

> **一句话**：面向 LLM-based agent memory mechanisms 的综合评测，把"时间流（t vs t-1）"记忆过程、**参与(Participation)/观察(Observation)** 两种视角、**factual/reflective** 两种记忆层级统一到一个框架，并显式引入 **capacity** 与 **temporal efficiency（读写耗时）** 这两类以往缺失的指标——对 MileTalk 端侧约束（latency/memory-size）有借鉴价值。
>
> 论文：arXiv:2506.21605（ACL 2025 Findings）｜代码：github.com/import-myself/Membench（~52 star，README 称 MIT）｜单位：人民大学 + 华为诺亚

---

## 1 领域
评测对象是 agent 的 memory module/mechanism，不是完整会用工具做任务的 action agent。

## 2 工具/动作
**尽量隔离 action/reasoning 影响**，核心评 memory write/recall 对 QA 的贡献。Participation 场景**预定义 agent 回复**消除其他模块干扰；"no modifications to agent's action modules"。环境 `MemBenchEnv` 按 message_list 逐步喂入，末尾给 QA，无 tool-use。

## 3 动静态（Dynamics）
- **3A = frozen**：静态 JSON 加载 dataset，按 message_list 顺序 step。
- **3B = 离线**：history/trajectory 预生成（Participation 还预定义 agent 回复），评测按时间步 t 顺序喂入，限制只能通过 memory 回忆 t-1 及更早。
- **3C = off-policy**：用户侧输入来自固定 message_list，不随被测 memory 输出自适应。

## 4 记忆类型
- **factual memory（FM, low-level）**：explicitly provided 的低层信息。例：对话说"next Monday"，问题要精确日期（时间表达抽取转换）。
- **reflective memory（RM, high-level）**：从多次低层事实偏好抽取/总结 high-level preferences（如从"喜欢多道菜"归纳 taste preferences）= preference summarization / 跨证据整合概括。
- **participation**：agent 与 user 对话，要记 user + agent 自己（预定义）回复。
- **observation**：agent 作为旁观者只收 user 消息流，不互动。

## 5 评分 + ground truth
四类指标：
- **Accuracy**：所有问题做 multiple-choice，选项与 GT 选项对比。
- **Recall**（@k）：用构造时的 key evidence dialogues 评检索命中。
- **Capacity**：memory content 增到某点 accuracy "sharp decline"，该阈值为 capacity（retrieval-based 可能不呈现）。
- **Temporal efficiency**：memory 读写耗时（RT/WT，seconds per operation）。
- GT 来自数据生成流程产出的 `ground_truth`/choices。

## 6 数据构造
- 基于 MemSim 扩展（user profile/relation graph）+ 推荐数据集（MovieLens/Food/Goodreads）拟合 high-level preference。
- 规模：Table 2 给 session/question/trajectory/TPT（如 PS-FM TPT≈10,285）。两子集：~10K tokens/session 与 ~100K tokens/session。
- 噪声：News dataset 生成无关噪声记忆，控制比例调难度（`makenoise.py` 每单位+1k tokens）。
- 合成/人工 QC：未找到明确比例。

## 7 开源
github ~52 star，README 称 MIT（根目录无 LICENSE 文件）。人大+华为诺亚。ACL 2025 Findings。

## 8 时间尺度 + 防泄漏
核心机制：t 时刻输入第 t 轮 user statement，t-1 及更早只能通过 memory 回忆（Participation 还要记 agent 自己生成的预定义回复）= 把"长上下文拼接"换成"增量输入+外部记忆回忆"。

## 9 被测对象 + baseline
memory mechanisms：FullMemory/RetrievalMemory/RecentMemory/GenerativeAgent/MemoryBank/MemGPT/SCMemory（基于 MemEngine，默认 Qwen2.5-7B）。关键：RetrievalMemory 在 100k 上相对保持；GenerativeAgent/MemGPT/MemoryBank 在 100k 明显下降。多模型对比 Qwen2.5-7B/gpt-4o-mini/Llama-3.1-8B/glm-4b。

## 10 失败归因
reflective 在长程下降归因：上下文窗限制 / 遗忘机制丢关键记忆。效率瓶颈：MemGPT 读更慢、MemoryBank 写更慢（机制工程成本）。

## 11 语言 / 多模态
英文（未见多语声明）。无多模态。

## 12 难度分层 / 抗饱和
插入 noise 控制比例制造更长序列（~100k tokens）。capacity 指标 = 找"性能随 token 增长 sharp decline 阈值"，避免只看最终 accuracy 掩盖长程退化。

## 13 insight
以往评测"just focusing on effectiveness without considering efficiency and capacity"。MemBench 提出 multi-metric（accuracy/recall/capacity/temporal efficiency）。

## 14 对比表反向分析
- **wins**：capacity（随 token 增长 accuracy 曲线）；temporal efficiency（RT/WT）；participation/observation 双视角；factual/reflective 双层级。
- **没列（= MileTalk 入口）**：无 on-device 约束（报读写时间但不涉及移动端/能耗/内存占用）；无 action/tool-use agent 评测（预定义回复隔离）；off-policy；无 proactive 主动触发。

## vs MileTalk
- **可借（强）**：① **Capacity**——随 token 增长的性能退化阈值/曲线做长期运行压测；② **Temporal efficiency（RT/WT）**——把 memory 读写 wall-clock 成本纳入评分，适配 on-device latency budget（repo 用 `perf_counter()` 记 write_time/read_time）。
- **不照搬**：MemBench 核心是 memory mechanism 评测（预定义回复/固定轨迹隔离变量），与 MileTalk 评"行动+策略+设备约束下的记忆-决策闭环"目标不同。

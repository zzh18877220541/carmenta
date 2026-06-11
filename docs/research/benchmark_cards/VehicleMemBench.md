# VehicleMemBench

> **一句话**：基于 VehicleWorld 仿真环境的车载长期偏好记忆 benchmark，用「执行参考工具→比对车辆状态」做客观评分（无 LLM-judge），核心卖点是多用户偏好 + 偏好随时间演化。
>
> 论文：arXiv:2603.23840（2026-03-25 提交）｜代码：github.com/isyuhaochen/VehicleMemBench（Apache-2.0）｜数据：HF callalilya/VehicleMemBench（本次拉取超时，HF 字段标「未找到」）｜单位：USTC + iFLYTEK Research + 厦门大学 + 国科大
>
> 引用代码版本 commit：`5ef3c48a4dbb446e6bb84a91dcc3632e9b1d203b`

---

## 1 领域（Domain）
- **车载座舱（in-vehicle / in-cabin）智能体**：长期偏好记忆 + 工具调用控制车辆状态。
- **多用户**：明确建模 driver + passengers。每个 persona group 固定 **3 个 recurring occupants**（同一组反复出现的车内成员），共 50 组 = 150 personas。
- 多用户是它的护城河：必须判断「当前谁在车上、谁在说话」用对那个人的偏好。

## 2 工具/动作（Tool Use / Action）
- **来源**：**复用并重构自 VehicleWorld（EMNLP 2025 Findings）**，不是从零提出。论文原文：「simulation environment based on VehicleWorld … reorganize … 23 modules … 111 executable tools」。
- **会改变环境状态**：是。状态更新公式 `v_{t+1} = f(v_t, a_t)`；工具返回「updated device state」并追加进对话历史，影响后续决策。
- **命名约定**：`carcontrol_{module}_{action}`。
- **23 模块**：HUD、CenterInformationDisplay、InstrumentPanel、OverheadScreen、AirConditioner、Seat、SteeringWheel、Light、Music、Video、Radio、Navigation、Bluetooth、Door、Window、Sunroof、Sunshade、Trunk、FrontTrunk、FuelPort、RearviewMirror、FootPedal（+ 一个全局环境状态模块）。
- **10 个具体 API 示例**（均改变某设备字段→改变环境 state）：
  1. `carcontrol_navigation_navigate_to(destination, route_preference)` — 设导航目的地
  2. `carcontrol_navigation_set_voice_mode(mode)` — 导航语音 simple/detailed/mute
  3. `carcontrol_airConditioner_set_temperature(temperature, zone)` — 分区空调温度
  4. `carcontrol_airConditioner_set_circulation(circulation, zone)` — 内/外循环
  5. `carcontrol_seat_set_headrest_height(seat, value)` — 座椅头枕高度
  6. `carcontrol_seat_set_ventilation_speed(seat, speed)` — 座椅通风速度
  7. `carcontrol_light_set_ambient_color(color)` — 氛围灯颜色
  8. `carcontrol_light_set_reading_light(enabled, light)` — 阅读灯开关（driver/passenger）
  9. `carcontrol_instrumentPanel_set_color(color)` — 仪表盘颜色
  10. `carcontrol_HUD_set_brightness_level(level)` — HUD（抬头显示）亮度
- 共同点：typed parameters + range constraints + 返回 updated device state。

## 3 动静态（Dynamics）
- **3A workload = frozen（冻结）**：500 queries / 50 scenarios 预生成并发布，离线复现，不在线重采样。
- **3B 介入度 = 离线（被考察历史预生成）**：被考察的那段 92k-token 对话历史是流水线预先生成、固定的，agent 不参与它的构建——agent 只是被这段既成历史考察。判定只看历史来源，**与考察形式无关**：哪怕 query 阶段 agent 在跟 VehicleWorld 模拟器多步调工具（见下），那也只是考察方式，不改变「历史是预生成的」这一事实。
  - 历史的 4 种喂法（都不改变离线属性）：① **gold**=把整理好的 `gold_memory` 短摘要塞进 prompt；② **summary**=离线按天压成 summary 文本；③ **key_value**=离线建 KV store，query 时用 `memory_search` 检索；④ **Mem0/MemOS/LightMem 等**=离线按「小时桶」切块写入外部记忆系统，query 时用 `search_memory` 检索。**repo 里没有「把 92k 原始对话全量塞进 prompt」的 baseline**。
- **3C = off-policy**：query 阶段 messages 初始化只有 `system + 单条 user(query)`，之后只追加工具返回 JSON 和 agent 自己的消息，**没有任何会随 agent 输出生成新话语的 user simulator**。换个 agent 给不同回应，user 后续发话不会变（off-policy 判据 = No）。
- **澄清环境 vs user**：query 阶段确有一个多步 ReAct 循环（上限默认 10 步）：agent 调工具→VehicleWorld 返回 updated device state JSON→agent 据此决定下一步。换个 agent，**模拟器状态会分叉（Yes）**——但这是「环境会变」，按新口径**不等于 on-policy**；on-policy 专指 user 语言会变，而这里 user 语言固定。
- **同 scenario 的 10 个 query**：各自从 fresh `VehicleWorld()` 初始状态**独立**跑，不累积状态。「share a common history」指共享记忆背景，不是共享连续驾驶会话。

## 4 记忆类型（5 类偏好动态，每类带论文例子）
1. **Preference Conflict（偏好冲突）**：多人对同一设备有不同偏好，须按「当前是谁」用对偏好。论文例（quoted，用于说明实体归属错误）：事件里是 *Alice* 调了导航语音，对话却错误归给 *Bob*。
2. **Coreference Resolution（指代消解）**：把「他的/我平时那种」映射到具体偏好/参数。论文例（quoted）：「my usual calming atmosphere」（我平时那种让人平静的氛围）→ 须从历史对应到具体氛围灯/主题设置。
3. **Conditional Constraint（条件约束）**：偏好只在特定条件触发才生效。论文例（quoted）：「night driving, industrial areas, child passengers, or conversation state」（夜间/工业区/有儿童乘客/对话状态）。agent 须先判断条件成立再动作。
4. **State Shift（状态迁移）**：偏好随时间变化，多个状态并存，**优先最近仍有效的那条**。论文原文：「State Shift allows multiple preference states to coexist, with the system prioritizing the most recent one」。
5. **Error Correction（错误纠正）**：历史里有错误记忆且后续被用户明确纠正，系统须**主动删除/废弃错误项**。论文原文：「requires the system to actively remove incorrect past preferences, preventing them from being considered at all」。
- 发布数据里有更具体的可执行对话样例（如 `qa_1.json` 中 coreference 的 "Set the lights to his favorite color." 带可执行答案序列）。

## 5 评分 + ground truth（命门）
- **真值来源**：对同一初始状态 `v_init` 执行 reference tool sequence 得目标状态 `v_ref`；模型跑出 `v_pred`；比对二者。
- **ESM（Exact State Match，精确状态匹配）**：整个状态向量所有字段全一致记 1，否则 0。`ESM = 1[v_pred = v_ref]`。
- **Field-F1（字段级 F1）**：只看「哪些字段被改了」。把相对初始状态变化的字段集合记为 Δ_ref、Δ_pred，TP = `|Δ_pred ∩ Δ_ref|`，再算 precision/recall/F1。
- **Value-F1（值级 F1）**：在字段命中基础上，要求该字段的值也对（`v_i^pred = v_i^ref`）才算 TP。
- **三维度拆解**：
  - **Overall Task Performance**：正常设置，模型自己从 memory system 检索 + 调用工具。
  - **Tool Usage Capability**：直接把 **Gold Memory** 塞进上下文（消掉检索不确定性），只测「会不会选对工具、填对参数」。
  - **Memory Capability**：对比 Autonomous Memory vs Gold Memory，`MemoryScore = ESM_auto / ESM_gold`。
- **Gold Memory（黄金记忆）**：评测方**直接提供正确偏好/关键信息**给模型，作为理论上限，用来分离「工具调用能力」与「记忆检索/整合能力」。

## 6 数据构造（5 阶段流水线）
1. **Persona Group Generation**：从 Persona-Hub（合成 persona）elite subset 抽 100 组三人 → LLM 精炼 → 人工 QC 留 50 组。
2. **Event Chain Construction**：每组生成多条事件链，覆盖 5 种偏好动态 + 车相关 + 非车相关（distractors）。
3. **Temporal Interleaving**：给事件打时间戳，多线程合并排序成一条时间序列。
4. **Conversation Generation**：LLM 把结构化事件扩写成多轮自然对话。规则：「ONLY human-to-human dialogue … preference 作为顺带提及/抱怨/请求出现，NOT as an explicit voice command」。
5. **QA Generation**：为可执行车辆偏好链生成 query + LLM 生成 reference tool calls → 人工 review + 模拟器执行验证得 target state。
- **规模**：50 groups / 150 personas / 500 queries / 1500 chains；events/instance ≈ 81.78；历史平均 ≈ 92,819 tokens（GPT-4o tokenizer）。每 instance = 20 背景链 + 10 可执行车辆偏好链 = 10 queries。
- **合成 vs 真实**：全合成（persona 来自 Persona-Hub，链/对话/答案均 LLM 生成）+ 人审 + 执行验证。
- **人工质检**：三标注员全一致才有效，报 Cohen's kappa。错误率：事件-对话对齐 500 中 83 错(16.6%)、queries 42(8.4%)、answers 62(12.4%)，均人工修正。

## 7 开源
- **GitHub**：Apache-2.0，提供 benchmark 数据(history/qa_data)、environment、evaluation、scripts。star 数未单独核实。
- **HF**：论文给链接，本次拉取超时，**字段未找到**。
- **机构**：USTC + iFLYTEK Research + 厦门大学 + 国科大。
- **venue/状态**：arXiv（源码文件名 `neurips_2025.tex` 暗示投 NeurIPS，未确认中稿）。

## 8 时间尺度 + 防泄漏
- **跨度**：设计目标 weeks/months；数据统计平均 delay = 23.16 天。
- **防泄漏**：**未找到**专门的 anti-leakage / 时间切分协议。只有「事件按时间戳交织 + 对话保持 chronological consistency」这类时间一致性约束，不是防泄漏评测划分。

## 9 被测对象 + baseline
- **Backbone 模型（7 家族 12 个）**：Gemini-3-Pro-Preview、GPT-5、Doubao-Seed-1.6、MiniMax-M2.1/M2.5、GLM-4.7-Flash/4.7/5、Kimi-K2/K2.5、Qwen3-Max/Qwen3.5-397B-A17B。
- **Memory systems**：场景特化 baseline（Recursive Summarization、Key-Value Store）+ 通用系统（MemOS、Mem0、LightMem、Memobase、Supermemory）。
- **关键数值**：Gemini-3-Pro-Preview：Gold ESM 90.60 → Recursive Summary ESM 64.80；Qwen3-Max：Gold 83.60 → Summary 60.60；无记忆对照 Gemini overall ESM 仅 19.43。
- **核心结论**：自主记忆相对 Gold 大幅暴跌；通用记忆系统常不如简单领域定制 baseline（给记忆社区的警告）。

## 10 失败归因 / 可诊断性
- **4 类失败（Failure Mode Analysis）**：Memory Error（没检索到/用错过时偏好）、Extra Call（多余检索/无关工具）、Execution Error（工具选错/参数错/违约束）、Incomplete Execution（漏步骤/没用上已检索记忆）。
- **提取 vs 召回**：**部分可分**。Gold vs Autonomous（MemoryScore）量化记忆链路损失；failure taxonomy 区分 Memory Error vs Execution Error。但没有单独的 extraction-only 指标，不是全自动完全分解。
- **Field-F1 vs Value-F1 gap**：Field 高 Value 低 = 模型常知道「该改哪些字段」但改错值，论文解读为「自主记忆只记粗粒度偏好」。

## 11 语言 / 多模态
- **文本-only + 结构化工具反馈（JSON）**：无图像/语音输入。
- **中英文**：工具 schema 含 `'Chinese' or 'English'` 取值，环境支持中英文设置；**数据语言分布未找到**（论文未给双语统计）。

## 12 难度分层 / 抗饱和
- **最难**：Conditional Constraint（条件约束），各 backbone/memory system 下都最难。
- **相对最易**：Preference Conflict（偏好冲突）。

## 13 insight（解决什么不足）
- 动机原文：现有 benchmark 两头缺失——记忆 benchmark 多是 `single-user, static QA formats`；工具 benchmark 多是 `short-horizon instruction following`，缺对 `long-term, evolving user preferences` 的考虑。
- VehicleMemBench 把 multi-user + preference evolution + tool-interactive executable env + state-based eval 合在一起。

## 14 对比表反向分析（关键切入点）
- **源码里两张对比表被注释掉了**（成稿无正式表），但注释表头暴露了他们想强调的列：
  - tool-use 对比：`Executable Env / State-based Eval / Interactive Feedback / Multi-user / Long-context History`
  - memory 对比：`Multi-user Identity / Preference Conflict / Dynamic Evolution / Noise Robustness / Complex Logic`
- **他们勾的列**：Multi-user、Long-context history(92k tokens/>80 events)、Executable env + state-based eval、5 类偏好演化。
- **他们没列/没强调的列（= MileTalk 切入点）**：
  - **导航/地理真实性细粒度**（有 Navigation 模块但不把地理/POI/路线推理当评测列）
  - **主动服务 proactive**（只做「按 query 执行到 target state」，无「无 query 时主动建议/提醒」）
  - **拒答/不确定性 abstention**（prompt 提到 minimal action 但无拒答正确性指标）
  - **程序性记忆 procedural**（无「学会可复用多步操作流程」类型）
  - **多模态**（未强调）

## vs MileTalk
- **它强**：① 状态对齐客观评分（无 judge，可复现）；② 多用户三人组 + 偏好冲突；③ 长历史强噪声(20 背景链/92k tokens)。
- **它弱/空白（MileTalk 切入）**：① 防泄漏与时间切分未写清；② 偏好以「车辆设置字段」为中心，对开放式出行服务/行程规划/主动交互覆盖弱；③ 无 procedural memory 独立轴。
- **互补**：它=「车内偏好记忆驱动的可执行控制」基准；MileTalk 可补「长期记忆在真实出行服务/地理/主动交互/程序性习惯」上的评测，并用它作为「工具可执行、状态对齐」的对照基线。

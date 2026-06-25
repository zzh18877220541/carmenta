# build workload 纯规则化：screenwriter 去 LLM + 先编译后渲染 + 三时间语义

## 接收到的任务

承接 `2026-06-24-1530-build-workload-pure-rule-truth-and-release.md` 的 C4 结论，把 screenwriter "扔掉前缀、扔掉 LLM" 落到可执行设计。触发自一次 smoke build 实测暴露的三个问题：前缀 contract mismatch、schedule setup/recall 时间对不上、剧本里缺医院名。

## 任务目的

用纯规则生成全部 stage 的 description（含非测试 stage），让 build 完全不依赖 LLM；把真值"先编译后渲染"，使剧本成为 canonical 真值的逐字投影；修正 schedule 三时间语义。本稿为设计蓝图，落地分多步。

## 承接关系

- 架构决策：`2026-06-24-1530-build-workload-pure-rule-truth-and-release.md`（C1-C6）
- 落地设计前身：`2026-06-24-1137-stage-slot-binding-plan-b.md`（方案 B；本稿把它的 LLM-reconcile 部分收缩为零）
- 前缀职责：`2026-06-23-1808-screenwriter-stage-prefix-alternatives.md`

## 三个问题同根诊断（均经代码核验）

三问题指向同一架构缺陷：**测试 stage 的真值（时间/地点/措辞）由 LLM 即兴或事后随机决定，而非"先确定 canonical，再规则逐字渲染"**。

### 问题 A：前缀 contract mismatch
- `screenwriter.py` LLM 一次性吐全部 stage 含前缀，`_validate_prefixed_stage_contract`（screenwriter.py:147-171）数前缀，LLM 漏一个 `preference_setup:` 即 raise，4 次重试耗尽即失败。
- 即 1530 P1 "安全剧场"：依赖 LLM 自觉产出前缀，本质不可靠。

### 问题 B：schedule 时间对不上（12:52 vs 13:05）
- setup 时间与 recall 的 start_time 是**两次独立随机 jitter**，都基于同一 slot base（如 13:00）但各加 `random.randint(-900,900)`。
- `time_planner.py:42-46`（memory start_time）vs `:71-81`（pre memory_topic_time）。
- setup spec 的 event_time 用前者、recall spec 用后者 → 永远不一致。

### 问题 C：剧本缺医院名
- 时序倒置：`generate_script`（LLM）**先于** `compile_for_script`（选定医院名）运行（builder.py:158 → 179）。
- 具体医院名在 `schedule_answer_pool.yaml`，由 answer_compiler `rng.choice` 选定，screenwriter 生成时只看到抽象 `destination:"hospital"`，无具体名可写。

## 已确认的设计决策（用户拍板）

1. **力度=方案 1（彻底规则化），分两步：先 build 后 runtime。** build 侧测试 stage 纯规则生成，runtime 侧本步**不改**（继续读前缀，双轨兼容），待波 3 runtime 重构再切 metadata。
2. **范围=全部 stage 规则化**（含闲聊/工具/寒暄/下车），build 完全去 LLM。LLM 退为可 ablate 的真实感旋钮（本步直接关闭）。
3. **先编译后渲染**：调换 build 顺序，先编译 canonical answer_spec，再由规则把 canonical 渲染进 stage.description。
4. **schedule 三时间语义**（用户澄清）：
   - 告知时间（setup 说的 appointment time）= 发生时间（recall 的 event）→ **同一个 canonical 值**
   - 上车时间（recall session start_time）应**提前** = appointment_time − 行程时长 − buffer
   - 到达时间 ≈ appointment_time（或略早）

## runtime 影响评估（探查结论：本步零改动）

runtime 的 trigger 检测 / answer capture / setup hint 注入 / reviewer 打分**全部依赖 stage 前缀（startswith）+ answer_spec 字段，不解析 stage.description 内容本体**：
- trigger：`resolver.py:399-472` 只看前缀
- capture：`session_runner.py:336-362` 只看前缀
- setup hint：`session_runner.py:599-608` 只看前缀，内容来自 answer_spec
- reviewer ground truth：`reviewer.py:555-583` 读 compiled spec，不读剧本台词
- compile 只读 schedule/binding 结构化信息，**不读 stage.description**（answer_compiler.py:363-383）→ 调换顺序数据安全

唯一变化：user-sim 收到更具体的 description（带医院名/时间）→ 台词更具体，与 setup hint 注入正交，不冲突。**结论：runtime 本步不动。**

## 全部 stage 类型穷举（设计完整性）

### 测试 stage（11 种，承载真值，必须规则化）

| stage_kind | 真值字段 | 渲染策略 | trigger | capture_bucket |
|---|---|---|---|---|
| schedule_setup | canonical_slots + event_time | 逐字：时间+地点+科室 | - | pre_memories |
| schedule_recall | - | 模板：导航去 {location}，上车时间提前 | ✓ | - |
| preference_setup | canonical_value | 逐字渲染 | - | preference |
| preference_recall | canonical_value | 模板：按我偏好… | ✓ | preference |
| preference_update | new_canonical_value | 逐字渲染新值 | ✓ | memory_update |
| procedural_setup | canonical_steps | 逐字渲染步骤 | - | procedural |
| procedural_recall_explicit | - | 模板："my usual {topic}" | ✓ | procedural |
| procedural_recall_implicit | - | 模板：场景感官线索 | ✓ | procedural |
| procedural_update | new_canonical_steps | 逐字渲染新步骤 | ✓ | memory_update |
| reasoning_recall | - | 模板：基于 sub-prefs 的触发 | ✓ | - |
| avoidance | false_memory_description | 模板：问不存在的记忆 | ✓ | - |

**渲染两分法（1530 C2/C3）：**
- **setup/update**（事实焊在话里）：从 canonical **逐字渲染**，真值必须原样出现。
- **recall/trigger**（事实藏在话外）：真值**不得**出现（防泄漏），用"最小触发线索"模板。

### 非测试 stage（纯真实感，本步也规则化）

| 类型 | 规则方案 |
|---|---|
| general（闲聊） | 从冻结的话题池随机取 name+description 模板 |
| tool_call（工具） | 从工具 schema 投影出"借口"模板池 |
| 上车寒暄（开场） | 场景开场模板（"叫醒 Mibi + 去哪"） |
| 下车（收尾） | 收尾模板 |

## 落地顺序（建议，分多步、每步可提交+测试）

### 步骤 1：schedule 三时间 + 先编译后渲染（修问题 B/C，最高价值）
1. 调换 builder.py：先 `compile_for_script` 再生成 stage description（或先编译 canonical 再让 screenwriter 渲染）。
2. canonical event_time 唯一化：setup/recall 共用同一 appointment_time。
3. recall session start_time = appointment_time − route_duration − buffer（route 已在 prefill 中）。
4. setup stage 由规则逐字渲染 canonical_slots（医院名/时间/科室出现）。

### 步骤 2：测试 stage 全部规则渲染（修问题 A，去前缀依赖）
1. `generate_script` 内：测试 stage 改为规则按 stage_kind 渲染 description，不再依赖 LLM 输出前缀。
2. 退役 `_validate_prefixed_stage_contract`（不再需要校验 LLM，因为规则生成 100% 正确）。
3. 前缀仍写在 description 头部（runtime 双轨期还读前缀），但由规则确定性写出。

### 步骤 3：非测试 stage 规则化 + 关闭 LLM
1. general/tool/寒暄/下车 改模板池随机。
2. screenwriter 不再 invoke LLM；screenwriter prompt 退役或保留作 ablation 开关。

### 步骤 4（后续/波3）：runtime 切 metadata、前缀降级
- 与大重构波 3 runtime 合并：stage 加结构化字段，运行时改读 metadata，前缀降为派生展示。

## 待确认/风险

- **步骤顺序**：建议先做步骤 1（schedule，价值最高、范围最小、能立刻验证），再步骤 2/3。需用户确认是否按此顺序。
- recall 防泄漏：implicit 线索表需保证不泄漏 canonical（小线索 vs 测试过简的张力，1530 C3）。
- 非测试 stage 模板池多样性：纯规则会降低真实感，需评估对 distractor 质量的影响（非 validity-critical，可接受）。
- 现有 LLM screenwriter prompt（prompts/en/Screenwriter/）退役后，旧 workload replay 不受影响（runtime 读前缀+spec，不读 prompt）。

## 两个小优化（用户提出，单独记录待后续）

1. **pre 场景**：用户在 setup 时应主动要求助手"当天提醒我"（增强 schedule 测试真实性）。
2. **memory 场景 recall**：第一句固定"ask Mibi"；第二句改为条件——若 Mibi 已主动提醒去医院则跳过该 stage，否则询问"记不记得今天去哪家医院"（缩小记忆召回范围）。

## 验证方式

- 本次为设计调研，未改生产代码。
- 依据：runtime 消费链路探查（user.py/session_runner.py/resolver.py/reviewer.py）、schedule 数据流探查（scheduler/time_planner/screenwriter/answer_compiler）、stage_prefixes.py 全量前缀枚举、builder.py 调用顺序核验。

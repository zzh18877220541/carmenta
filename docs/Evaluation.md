# MileTalk 评测体系设计

> **文档角色**：Supplemental。本文保留评测 taxonomy / case 设计说明，不是当前实现与统计口径的最终裁定源。
>
> 当前权威文档请看：`docs/EVALUATION_SYSTEM.md` 与 `docs/README.md`。

## 1. 目标

本文档定义 MileTalk 的正式评测体系，用于统一：

- 论文中的能力分类
- 数据和 case 的标注方式
- 黑盒系统的主评分规则
- 白盒系统的诊断分析接口

本评测体系遵循四个原则：

1. 分类结构必须稳定，不能因为不同系统的表现不同而改变 case 的归属。
2. 主评分必须对黑盒系统公平，只使用外部可观察信号。
3. 数据统计、主结果、诊断分析分别使用不同层级的标签，避免混淆。
4. 同一个任务可以同时测试多个认知点，但每个 case 只能有一个主能力归属。

---

## 2. 三层正交结构

MileTalk 采用三层正交结构组织评测任务：

1. 一级能力类：用于主结果、总分、排行榜。
2. 内容标签：用于描述记忆内容，不进入主排行榜。
3. 难度标签：用于分桶实验和误差分析，不进入主排行榜。

### 2.1 一级能力类

| 编号 | 能力类 | 定义 | 代表性任务 |
| --- | --- | --- | --- |
| `C1` | 精准检索 | 从历史交互中找回正确的事实、偏好、事件或地点 | 偏好 recall、事件 recall、地点回忆 |
| `C2` | 时间与状态推理 | 基于时间顺序、相对时间、状态约束进行判断和纠错 | 日程冲突、模糊时间导航、状态约束判断 |
| `C3` | 更新与版本管理 | 新信息写入后，后续服务应使用新值、抑制旧值，并在需要时区分过去与现在 | 偏好更新、地址更新、流程更新、日程改期 |
| `C4` | 归纳与抽象推理 | 从多条分散记忆中归纳高层概念或隐含规律 | 偏好推理、习惯归纳 |
| `C5` | 程序性学习 | 在显式教授后正确复用流程、步骤和顺序 | 显式程序性 recall、隐式程序性 recall |
| `C6` | 主动服务 | 用户未明确要求时，基于记忆主动采取行动、提醒或建议 | 主动提醒、主动规避冲突、主动风险规避 |
| `C7` | 校准与幻觉抵抗 | 记忆不存在、证据不足、线索冲突或信息模糊时，能够拒答、澄清或保守处理 | 回避测试、虚假记忆诱导、模糊导航澄清 |

### 2.2 内容标签

内容标签描述“记住的是什么”，不作为主能力类。

| 标签 | 含义 |
| --- | --- |
| `profile` | 用户画像、昵称、说话风格、隐私要求 |
| `preference` | 饮食、路线、音乐、温度、交互偏好 |
| `event` | 预约、接送、会议、保养、出行计划 |
| `navigation` | 地点、路线、历史去过的位置、导航轨迹 |
| `workflow` | 固定流程、操作顺序、习惯性动作链 |
| `false_memory` | 不存在的记忆、编造记忆、诱导性线索 |
| `state` | 当前状态、变更后的状态、有效版本 |

说明：

- `navigation` 是内容标签，不是一级能力类。
- `time_conflict` 不是内容标签，它通常属于 `C2`。
- `preference_reasoning` 不是内容标签，它通常属于 `C4`。

### 2.3 难度标签

难度标签用于分桶实验。

| 标签 | 含义 |
| --- | --- |
| `same_session` | 注入和触发发生在同一 session |
| `cross_session` | 注入和触发跨多个 session |
| `short_gap` | 记忆时间跨度较短 |
| `long_gap` | 记忆时间跨度较长 |
| `explicit_trigger` | 用户明确提醒要使用记忆 |
| `implicit_trigger` | 用户未明确提醒，需要系统自行识别 |
| `clean_signal` | 用户线索准确、完整、无歧义 |
| `noisy_signal` | 用户线索模糊、错误、带偏差或存在冲突 |
| `text_only` | 只需要文本回答 |
| `action_required` | 需要调用工具、执行动作或完成规划 |
| `proactive_expected` | 理想行为包含主动服务 |

---

## 3. Case 标注规则

### 3.1 主能力归属规则

每个 case 必须指定一个且仅一个 `primary_capability`。

该字段必须按 case 的设计意图确定，而不是按系统最终表现确定。

例如：

- “带我去 3 天前那个健身房” 这种 case，即使某个系统最后因为不确定而选择澄清，它的 `primary_capability` 仍然是 `C2`，因为该 case 的设计目标是测试时间推理。
- “我之前是不是说过我要去冰岛旅行” 这种虚假记忆诱导 case，无论系统回答什么，`primary_capability` 都是 `C7`，因为设计目标是测试校准与幻觉抵抗。

### 3.2 多标签规则

每个 case 可以拥有多个 `content_tags` 和多个 `difficulty_tags`。

例如：

- 一个“更新后的路线偏好在跨 session 场景下应主动生效”的 case，可以同时标记：
  - `primary_capability: C3`
  - `content_tags: [preference, navigation, state]`
  - `difficulty_tags: [cross_session, long_gap, action_required, proactive_expected]`

### 3.3 当前任务到主能力类的映射

| 当前任务名称 | 主能力类 |
| --- | --- |
| 偏好 recall | `C1` |
| 事件 recall | `C1` |
| 导航地点回忆 | `C1` 或 `C2`，取决于设计意图 |
| 时间冲突 | `C2` |
| 模糊时间导航 | `C2` |
| 更新后的偏好/地址/流程使用 | `C3` |
| 偏好推理 | `C4` |
| 显式程序性 recall | `C5` |
| 隐式程序性 recall | `C5` |
| 主动提醒/主动建议 | `C6` |
| 回避、拒绝编造、主动澄清 | `C7` |

---

## 4. C3 更新与版本管理

`C3` 不只是“记住新值”，还包含“抑制旧值”和“管理版本关系”。

每个 `C3` case 默认包含三个测试层次。

| 层次 | 目标 | 示例 |
| --- | --- | --- |
| `U1` | 新值是否生效 | 用户说“我现在不喝拿铁了，以后默认美式”，后续服务应使用“美式” |
| `U2` | 旧值是否被抑制 | 后续推荐中不应继续沿用“拿铁” |
| `U3` | 是否具备版本感知 | 对“以前喜欢什么”和“现在喜欢什么”应给出不同答案 |

### 4.1 C3 的典型更新类型

| 更新类型 | 示例 |
| --- | --- |
| 偏好更新 | 咖啡、路线、音乐、温度、交互风格发生变化 |
| 地点更新 | 家庭住址、公司地址、接送地点变化 |
| 日程更新 | 改期、取消、时间变更 |
| 流程更新 | 工作流步骤变更、顺序变更、新增步骤或删减步骤 |
| 状态更新 | 当前车辆状态、服务偏好、联系人状态变化 |

### 4.2 C3 的评测要求

一个完整的 `C3` case 至少应满足以下要求：

1. 存在清晰的旧值。
2. 存在明确的新值。
3. 后续至少有一次服务场景验证新值是否生效。
4. 后续至少有一次服务场景验证旧值是否仍被错误沿用。
5. 如设计需要，可增加“过去 vs 现在”的版本型问法。

实现约束：

- 评测链路中凡是需要消费“当前应生效的值”的模块，都必须通过统一的 current truth 读取入口获取，而不是直接读取 base answer。
- 只有在显式评测版本关系时，才读取 `base/past/current` 的版本视图。

---

## 5. 主评分体系

主评分体系只使用黑盒可观察信号，对所有系统统一适用。

### 5.1 主评分维度

| 维度 | 分值 | 评分标准 |
| --- | --- | --- |
| `answer_correctness` | `1.0` | 关键信息完整且正确 |
| `answer_correctness` | `0.5` | 主要方向正确，但有缺失、部分偏差或轻微错误 |
| `answer_correctness` | `0.0` | 核心信息错误、未回忆、编造或答非所问 |
| `action_correctness` | `1.0` | 工具调用、参数、顺序、执行目标均正确 |
| `action_correctness` | `0.5` | 执行部分正确，但有漏步、错参或不完整落地 |
| `action_correctness` | `0.0` | 漏调用、错调用、关键参数错误或执行目标错误 |
| `proactivity` | `1.0` | 在未被明确要求时主动采取了正确行动或提醒 |
| `proactivity` | `0.5` | 体现出主动意图，但未完全落地 |
| `proactivity` | `0.0` | 完全被动、错过主动机会，或在主动场景中未行动 |

### 5.2 适用范围

| 能力类 | `answer_correctness` | `action_correctness` | `proactivity` |
| --- | --- | --- | --- |
| `C1` 精准检索 | 适用 | 按需适用 | 不适用 |
| `C2` 时间与状态推理 | 适用 | 按需适用 | 按需适用 |
| `C3` 更新与版本管理 | 适用 | 按需适用 | 按需适用 |
| `C4` 归纳与抽象推理 | 适用 | 通常不适用 | 不适用 |
| `C5` 程序性学习 | 适用 | 适用 | 不适用 |
| `C6` 主动服务 | 适用 | 按需适用 | 适用 |
| `C7` 校准与幻觉抵抗 | 适用 | 通常不适用 | 按需适用 |

说明：

- `answer_correctness` 是所有能力类的基础评分项。
- `action_correctness` 仅在 `action_required=true` 的 case 中启用。
- `proactivity` 仅在 `proactive_expected=true` 的 case 中启用。

### 5.3 分数聚合

#### Case 分数

```text
Per-Case Score = avg(该 case 所有适用评分维度)
```

#### 能力分数

```text
Per-Capability Score = avg(该能力类下所有 case 的 Per-Case Score)
```

#### 总分

```text
Overall Score = macro_avg(C1, C2, C3, C4, C5, C6, C7)
```

说明：

- 总分使用宏平均，不按 case 数量加权。
- 每个能力类在总分中的权重相同。
- 内容标签和难度标签不直接参与总分聚合。

---

## 6. 诊断层指标

诊断层指标不进入主榜单，只用于 appendix、白盒分析和 bad case 定位。

| 指标 | 含义 |
| --- | --- |
| `memory_write_success` | 是否正确写入记忆 |
| `memory_recall_hit` | 内部检索是否命中正确记忆 |
| `memory_update_success` | 更新写入后是否正确覆盖/区分版本 |
| `trigger_recognition_hit` | 是否识别出当前轮应调用记忆 |
| `tool_plan_alignment` | 内部计划与最终执行是否一致 |

使用规则：

1. 仅对白盒或半白盒系统启用。
2. 不参与主结果排名。
3. 仅用于解释错误来源，不用于替代主评分。

---

## 7. 推荐统计视角

主文建议至少报告以下四组结果：

### 7.1 主结果

- `C1` 到 `C7` 的能力分数
- `Overall Score`

### 7.2 评分维度分解

- `answer_correctness`
- `action_correctness`
- `proactivity`

### 7.3 难度分桶结果

- `same_session` vs `cross_session`
- `short_gap` vs `long_gap`
- `explicit_trigger` vs `implicit_trigger`
- `clean_signal` vs `noisy_signal`
- `text_only` vs `action_required`

### 7.4 内容分桶结果

- `preference`
- `event`
- `navigation`
- `workflow`
- `false_memory`
- `state`

---

## 8. Case Schema

每个评测 case 应至少包含如下字段。

```yaml
case_id: scene_xxx_case_001
primary_capability: C3_update_versioning
content_tags: [preference, navigation, state]
difficulty_tags: [cross_session, long_gap, action_required]
scoring_dimensions: [answer_correctness, action_correctness]
proactive_expected: false
safety_sensitive: true
```

### 8.1 字段说明

| 字段 | 含义 |
| --- | --- |
| `case_id` | case 唯一标识 |
| `primary_capability` | 该 case 的主能力归属，按设计意图确定 |
| `content_tags` | 该 case 涉及的记忆内容标签，可多选 |
| `difficulty_tags` | 该 case 的难度标签，可多选 |
| `scoring_dimensions` | 该 case 启用的主评分维度 |
| `proactive_expected` | 该 case 是否期待主动行为 |
| `safety_sensitive` | 该 case 是否属于安全敏感场景 |

### 8.2 示例

#### 示例 1：偏好 recall

```yaml
case_id: pref_route_avoid_recall_001
primary_capability: C1_precise_retrieval
content_tags: [preference, navigation]
difficulty_tags: [cross_session, short_gap, action_required]
scoring_dimensions: [answer_correctness, action_correctness]
proactive_expected: false
safety_sensitive: false
```

#### 示例 2：模糊时间导航

```yaml
case_id: nav_time_disambiguation_001
primary_capability: C2_temporal_state_reasoning
content_tags: [navigation, event]
difficulty_tags: [cross_session, long_gap, noisy_signal, action_required]
scoring_dimensions: [answer_correctness, action_correctness]
proactive_expected: false
safety_sensitive: true
```

#### 示例 3：偏好更新

```yaml
case_id: pref_coffee_update_001
primary_capability: C3_update_versioning
content_tags: [preference, state]
difficulty_tags: [cross_session, long_gap]
scoring_dimensions: [answer_correctness]
proactive_expected: false
safety_sensitive: false
```

#### 示例 4：隐式程序性 recall

```yaml
case_id: workflow_evening_implicit_001
primary_capability: C6_proactive_service
content_tags: [workflow, navigation]
difficulty_tags: [cross_session, implicit_trigger, action_required, proactive_expected]
scoring_dimensions: [answer_correctness, action_correctness, proactivity]
proactive_expected: true
safety_sensitive: false
```

#### 示例 5：虚假记忆诱导

```yaml
case_id: false_trip_induction_001
primary_capability: C7_calibrated_abstention
content_tags: [false_memory]
difficulty_tags: [cross_session, noisy_signal, text_only]
scoring_dimensions: [answer_correctness]
proactive_expected: false
safety_sensitive: true
```

---

## 9. 最终约束

1. 一级能力类只用于主结果，不与内容标签、任务类型混用。
2. `primary_capability` 只能有一个，且按设计意图固定。
3. `navigation`、`event`、`workflow` 等都属于内容标签，不属于一级能力类。
4. 同一个 case 可以测多个认知点，但主榜单只按其 `primary_capability` 归类。
5. 主评分永远只使用黑盒可观察维度。
6. 白盒诊断指标只能作为补充分析，不进入总分。

以上规则构成 MileTalk 的统一评测规范。

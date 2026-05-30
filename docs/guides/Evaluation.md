# MileTalk 评测分类解读

> **文档角色**：Supplemental。本文解释评测 taxonomy 的设计意图和阅读方式，不是当前评分实现与统计口径的最终裁定源。
>
> 当前权威文档请看：`docs/EVALUATION_SYSTEM.md` 与 `docs/README.md`。

---

## 1. 这篇文档解决什么问题

`docs/EVALUATION_SYSTEM.md` 负责定义正式评分规则。
而本文回答的是另一个问题：

- 为什么要把 case 拆成能力类、内容标签和难度标签
- 为什么有些任务看起来像导航，但主能力其实是时间推理
- 为什么“主动服务”和“隐式触发”不能简单混成一类

如果你在做 benchmark 设计、case 标注或论文叙述，本文比直接看实现更适合作为解释层。

---

## 2. 三层结构怎么理解

MileTalk 目前把评测任务拆成三层：

1. 一级能力类
2. 内容标签
3. 难度标签

三层的职责不同：

- 一级能力类决定主结果和总分
- 内容标签说明“记住的是什么”
- 难度标签说明“这个 case 为什么难”

这套拆法的目标是把“能力目标”和“题目素材”分开，避免统计时混乱。

---

## 3. 一级能力类的设计直觉

当前正式能力类是 `C1` 到 `C7`。

高层可以这样记：

- `C1`：能不能把对的事实找回来
- `C2`：能不能处理时间、顺序、状态约束
- `C3`：能不能在新信息出现后抑制旧值
- `C4`：能不能从多条零散线索中归纳规律
- `C5`：能不能学会并复用流程
- `C6`：能不能在该主动时主动行动
- `C7`：能不能在没有证据时克制、不编造

几个容易混淆的点：

- 导航不是一级能力类，它经常只是内容或场景外壳
- `procedural_implicit` 仍然主要属于 `C5`，而不是自动转成 `C6`
- 时间冲突和模糊时间导航通常都更接近 `C2`

---

## 4. 内容标签为什么不能直接拿来当主分类

内容标签描述的是“对象”，不是“能力”。

例如：

- `preference`
- `event`
- `navigation`
- `workflow`
- `false_memory`

这些标签有助于回答：

- 这个 case 记住的是偏好还是地点
- 错误集中出现在什么素材类型
- 同一类能力在不同内容上表现是否一致

但它们不适合直接做总榜，因为：

- 同一个 `navigation` case 可能测的是 `C1` 检索，也可能测的是 `C2` 时间推理
- 同一个 `preference` case 可能是 `C1` recall，也可能是 `C3` update，或者 `C4` reasoning

---

## 5. 难度标签的用途

难度标签不负责定义“考什么”，而是定义“为什么难”。

常见维度包括：

- `same_session` / `cross_session`
- `short_gap` / `long_gap`
- `explicit_trigger` / `implicit_trigger`
- `clean_signal` / `noisy_signal`
- `text_only` / `action_required`
- `proactive_expected`

它们最适合用在：

- 分桶分析
- benchmark 设计复盘
- 某类系统失败模式的诊断

不适合直接拿来当主榜单维度。

---

## 6. 当前任务如何映射到能力类

下面是阅读 case 时最常用的直觉映射：

| 任务 | 更常见的主能力 |
| --- | --- |
| 偏好 recall | `C1` |
| 事件 recall | `C1` |
| 模糊时间导航 | `C2` |
| 时间冲突 | `C2` |
| 偏好 / 地址 / 日程更新后的使用 | `C3` |
| 偏好推理 | `C4` |
| 显式程序性 recall | `C5` |
| 隐式程序性 recall | `C5` |
| 主动提醒 / 主动建议 | `C6` |
| 回避、拒绝编造、保守澄清 | `C7` |

真正决定主能力的，不是最后表现，而是 case 的设计意图。

---

## 7. 设计 case 时最重要的几条规则

### 7.1 一个 case 只能有一个主能力

即使一个任务同时包含检索、推理和动作，也必须选一个最核心的测试目标。

### 7.2 内容标签和难度标签可以多个

例如一个“跨 session、长时间间隔、需要工具执行的偏好更新” case，可以同时带：

- `content_tags: [preference, state]`
- `difficulty_tags: [cross_session, long_gap, action_required]`

### 7.3 不要按系统表现倒推主分类

如果一个 case 设计上是测试 `C2`，哪怕某个系统最后选择澄清，它也仍然是 `C2` case。

---

## 8. 什么时候该回到正式文档

如果你需要下面这些信息，不要停留在本文：

- 正式评分维度和分数聚合：看 `docs/EVALUATION_SYSTEM.md`
- Reviewer 输出字段：看 `docs/EVALUATION_SYSTEM.md`
- case / scoring 实现位置：看 `docs/EVALUATION_SYSTEM.md` 和相关代码
- 当前命令和运行方式：看 `docs/CONFIGURATION_GUIDE.md`

本文的价值在于“解释为什么这样分”，而不是“规定代码现在必须怎么做”。

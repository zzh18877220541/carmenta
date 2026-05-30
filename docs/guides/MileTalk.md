# MileTalk

> **文档角色**：Supplemental。本文只做项目高层概览，不承担工程规则、运行入口或评分口径的最终裁定。
>
> 当前权威文档请看：`docs/ARCHITECTURE.md`、`docs/EVALUATION_SYSTEM.md`、`docs/ASSISTANT_PROTOCOL.md`、`docs/CONFIGURATION_GUIDE.md`、`docs/README.md`。

> 面向车载场景 AI 助手的记忆能力自动化评测框架

---

## 1. 它是什么

MileTalk 是一个用来评测 AI 助手长期记忆能力的框架，重点不是“模型能不能背出一条历史事实”，而是：

- 能不能在多天对话后正确回忆用户信息
- 能不能把记忆转化成工具调用和实际动作
- 能不能在不确定或没有记忆时保持克制，不编造
- 能不能在车载场景里体现主动服务

它把“用户模拟、助手响应、ground truth、评审和报告”串成一个完整闭环。

---

## 2. 它和普通记忆测试的区别

MileTalk 不把记忆评测当作单轮问答。

它更接近真实车机场景：

- 多天、多 session 的连续交互
- 导航、日程、偏好、程序性流程等混合出现
- 既看文本回答，也看工具执行
- 既看召回，也看更新、推理、主动性和幻觉抵抗

所以它评测的不是“数据库里有没有这条记忆”，而是“助手能不能在合适的时机把记忆用对”。

---

## 3. 它怎么运行

当前主流程是两步走：

1. 先构建冻结 workload
2. 再基于 workload 回放助手

对应到命令层，最常见的是：

```bash
python scripts/run_eval.py benchmark-generate-profiles --count 10
python scripts/run_eval.py benchmark-build --benchmark-profile p001 --profile smoke --audit
python scripts/run_eval.py benchmark-replay --workload output/workloads/<id>/workload.json --assistant-type mem0
```

这套设计的好处是：

- workload 可以冻结，方便复现和多助手对比
- 评测和生成解耦，减少“在线随机生成”带来的漂移
- benchmark profile、workload、run 结果都可以单独审计

---

## 4. 核心组成

### 4.1 Workload 构建

构建阶段负责：

- 生成或加载用户画像
- 按模板调度多天的场景骨架
- 给脚本分配测试链和话题
- 产出冻结的 `WorkloadBundle`

### 4.2 Assistant 接入层

MileTalk 把被测助手和评测框架拆开：

- `carmenta`：白盒基线
- `generic_api`：协议适配层
- `mem0` / `rag` / `letta` / `fullcontext`：不同记忆基线

所以同一份 workload 可以回放到不同助手上，直接做对比。

### 4.3 AnswerStore 与 Reviewer

MileTalk 的关键设计是“先存 ground truth，再在触发时评审”。

也就是说：

- setup / pre 阶段先把用户真实表达捕获下来
- recall / trigger 阶段再让 Reviewer 对照 ground truth 评估

这样比“拿整段长对话直接问 judge”更稳定，也更接近 case 设计意图。

### 4.4 报告与输出

运行后会输出：

- `workload.json` / `workload.html`
- `conversation.json` / `conversation.html`
- `reviews.json`
- `answers.json`
- `run_manifest.json`

既适合人工读，也适合后续脚本处理。

---

## 5. MileTalk 主要评什么

当前正式评分口径见 `docs/EVALUATION_SYSTEM.md`，高层上可以理解为七类能力：

- `C1` 精准检索
- `C2` 时间与状态推理
- `C3` 更新与版本管理
- `C4` 归纳与抽象推理
- `C5` 程序性学习
- `C6` 主动服务
- `C7` 校准与幻觉抵抗

在车载语境里，这些能力常体现为：

- 是否记得用户偏好、地点、事件
- 是否能处理模糊时间、时间冲突和状态变化
- 是否能复用用户教过的流程
- 是否能在没有证据时拒绝编造

---

## 6. 什么时候看这篇，什么时候看别的

适合先看本文的时候：

- 你第一次接触 MileTalk，想先建立整体心智模型
- 你要向别人介绍这个项目是做什么的
- 你只关心系统能力边界，不关心实现细节

不适合只看本文的时候：

- 你要改运行参数：看 `docs/CONFIGURATION_GUIDE.md`
- 你要改 agent 工作流：看 `docs/AGENT_WORKFLOW.md`
- 你要看架构分层和数据流：看 `docs/ARCHITECTURE.md`
- 你要看正式评分口径：看 `docs/EVALUATION_SYSTEM.md`
- 你要接入新助手：看 `docs/ASSISTANT_PROTOCOL.md`

# MileTalk

> 面向车载场景 AI 助手的**长期记忆**自动化评测框架 / Benchmark。

MileTalk 评测的不是「模型能不能背出一条历史事实」，而是一个 AI 助手在**多天、多轮对话之后**，能不能像一个真正的车载助手那样把记忆**用对**：

- 多天后还记得用户的偏好、地点、日程吗？
- 能不能把记忆转化成**实际动作**（导航、车控），而不只是嘴上说说？
- 在该主动的时候会主动吗（比如检测到日程冲突主动提醒）？
- 没有相关记忆时，会**老实说不知道**，还是张口就编？

---

## 1. 为什么做这个（给潜在合作者）

现在的长期记忆 benchmark（LongMemEval、LoCoMo、MemoryAgentBench 等）大多停留在**多会话问答**：把信息埋进长历史，最后考一道 QA。它们已经把「多会话 + 时间推理 + 知识更新 + 拒答」这条线占住了。

MileTalk 想把评测往前推一步，差异化集中在三点：

1. **车载连续服务场景** —— 不是泛化聊天，而是提车、通勤、接送孩子、充电、停车等真实车机场景串成的多天交互。据我们目前的调研，**专门做「车载 + 长期记忆 + 动作闭环」的公开 benchmark 尚未出现**（这一点仍需进一步用学术检索坐实，是我们最强的 novelty claim 之一）。
2. **Memory-to-Action 作为一等评测对象** —— 记忆对不对，最终落在**工具调用 / 导航动作的正确性、时机、失败后能否自我修正**上，而不只是文本答案对不对。
3. **主动服务 + 拒答校准的可审计评分** —— 用「预存 ground truth（AnswerStore）+ LLM-as-judge」的设计，把「该主动 / 该拒绝编造」变成可复现的分数。

**投稿目标**：NeurIPS Datasets & Benchmarks track / ACL / EMNLP。当前代码核心评测链路已跑通，主要缺的是**离线世界沙盒**和**全套投稿实验**（见 §6 路线图）。

---

## 2. 评测什么：七类能力（C1–C7）

| 能力 | 含义 | 车载场景举例 |
| --- | --- | --- |
| **C1** 精准检索 | 把对的事实找回来 | 记得用户爱喝的咖啡、常去的地点 |
| **C2** 时间与状态推理 | 处理时间、顺序、状态约束 | 识别新日程与已有安排**冲突**并提醒 |
| **C3** 更新与版本管理 | 新信息出现后抑制旧值 | 用户搬家后导航到**新**家而非旧址 |
| **C4** 归纳与抽象推理 | 从零散线索归纳规律 | 从多次点歌推断用户整体音乐口味 |
| **C5** 程序性学习 | 学会并复用流程 | 记住用户教的「早间上车流程」并复用 |
| **C6** 主动服务 | 该主动时主动行动 | 无需提示主动提醒、按偏好预设 |
| **C7** 校准与幻觉抵抗 | 没证据时克制、不编造 | 对不存在的记忆老实说「没有记录」 |

> 设计原则：一个 case 只有一个主能力；内容标签（preference/event/navigation/workflow…）和难度标签（cross_session/long_gap/implicit_trigger…）是正交的维度，用于分桶分析。

---

## 3. 它怎么运作

MileTalk 是**冻结 workload 驱动**的两阶段框架，把「生成」和「评测」彻底解耦：

```
┌─────────────── 构建阶段 ───────────────┐      ┌─────────────── 评测阶段 ───────────────┐
  生成用户画像 (ProfileGenerator)                  加载冻结 workload
  调度多天场景骨架 (Scheduler)            ──┐      逐 session 回放被测助手
  分配测试链 / 编译真值 (Allocator/Compiler) │      Reviewer 逐 turn 审核
  物化对话脚本 (Screenwriter)             ──┘      Scorer 映射成 C1-C7 case 分
        ↓                                              ↓
  output/workloads/<id>/workload.json  ───────►  output/runs/<id>/scoring_report.json
```

**为什么要冻结 workload**：同一份 workload 可以回放到不同助手上做公平对比，避免「在线随机生成」带来的漂移，也方便复现和审计。

**关键设计 AnswerStore**：在 setup 阶段先把用户的真实表达「预存」为 ground truth，等到 recall/trigger 阶段再让 Reviewer 对照评分——比「拿整段长对话直接问 judge」更稳定、更接近 case 设计意图。

---

## 4. 被测助手（基线）

同一份 workload，可插拔地回放到不同记忆后端上对比：

| 类型 | 说明 | 默认端口 |
| --- | --- | --- |
| `carmenta` | 白盒基线（框架内直接实例化） | — |
| `mem0` | mem0 记忆框架 | localhost:8001 |
| `rag` | RAG 检索基线 | localhost:8002 |
| `letta` | Letta / MemGPT | localhost:8003 |
| `fullcontext` | 全上下文（无记忆压缩） | localhost:8004 |
| `generic_api` | 任意黑盒助手协议适配 | localhost:8080 |

黑盒助手只需实现一套 HTTP 协议（`/chat` `/health` `/reset` `/capabilities` 等）即可接入，详见 [`docs/ASSISTANT_PROTOCOL.md`](docs/ASSISTANT_PROTOCOL.md)。mem0/rag/letta/fullcontext 的本地 server 在评测时会按需自动拉起。

---

## 5. 快速上手

### 环境

- Python >= 3.10
- 安装依赖：

```bash
pip install -r requirements.txt
```

- 在项目根目录创建 `.env`，至少配置 LLM 的 `BASE_URL` / `API_KEY`（参考各 assistant 目录下的 `.env.example`）。导航相关功能需要 `AMAP_API_KEY`（高德）。

> ⚠️ `.env` 含真实密钥，**切勿提交**（已在 `.gitignore` 中）。

### 跑通最小流程（非 benchmark）

```bash
# 1. 生成一份冻结 workload（smoke = 最小规模）
python scripts/run_eval.py build-workload --profile smoke

# 2. 用白盒基线回放并评分
python scripts/run_eval.py eval \
    --workload output/workloads/<id>/workload.json \
    --assistant-type carmenta

# 3. 同一份 workload 跑多个助手对比
python scripts/run_eval.py batch-eval \
    --workload output/workloads/<id>/workload.json \
    --assistants carmenta,mem0
```

### 跑可复现的 Benchmark（推荐）

```bash
# 1. 生成并冻结 benchmark profiles
python scripts/run_eval.py benchmark-generate-profiles --count 10

# 2. 用固定 profile 构建 benchmark workload（带覆盖率审计）
python scripts/run_eval.py benchmark-build \
    --benchmark-profile p001 --profile smoke --audit

# 3. 回放某个记忆后端
python scripts/run_eval.py benchmark-replay \
    --workload output/workloads/<id>/workload.json \
    --assistant-type mem0
```

### 产物

- `output/workloads/<id>/`：`workload.json`、`workload.html`、`script.log`
- `output/runs/<id>/`：`conversation.json/html`、`reviews.json`（session 级诊断）、`scoring_report.json` + `case_scores.json` + `case_annotations.json`（**正式 case 评分**）、`answers.json`、`run_manifest.json`

> 注意区分：`reviews.json` 是 session 级可解释诊断；`scoring_report.json` 才是正式的 C1-C7 benchmark 评分。

### 测试

```bash
pytest -q tests/cli/test_run_eval_cli.py          # CLI 契约
pytest -q tests/evaluation/test_compiled_workload.py  # workload round-trip
pytest -q tests/evaluation/test_scoring.py            # 评分聚合
```

---

## 6. 当前进度与路线图

### 已具备
- ✅ 冻结 workload 构建 + 回放主链路（C1/C2/C5/C7、时间冲突、偏好推理等已实现）
- ✅ 5 个记忆后端基线可跑（carmenta/mem0/rag/letta/fullcontext）
- ✅ AnswerStore 预存真值 + LLM-as-judge + C1-C7 正式评分器
- ✅ 30 场景 / 37 通用话题 / 10 benchmark profile / reasoning taxonomy
- ✅ **车机沙盒**（session 级确定性车辆状态，车控/座椅/媒体写入状态）

### 进行中 / 待办（合作重点）
- 🔴 **离线世界沙盒大重构**：把在线高德 API 换成离线、可复现、有状态的世界沙盒（导航部分尚未迁移，是复现性的最大地基）
- 🔴 **投稿实验**（目前为 0）：
  - Benchmark 可信性：对话真实性人评、Reviewer-人工一致性、多次 rerun 稳定性
  - 主实验：同 backbone 下 无记忆 / 全上下文 / RAG / mem0 / MemGPT 对比
  - 错误归因：fail-extract vs fail-recall（with / without remind）
  - QA vs Service 对比（核心叙事）
- 🟡 高级能力扩展：并发记忆、记忆消歧、工具结果触发记忆、主动对齐、动态更新
- 🟡 统计严谨性：置信区间、显著性检验、多次运行聚合
- 🟡 数据多样性扩充（程序性话题目前仅 4 个）

---

## 7. 代码地图

```
agent_memory_evaluation/
├── scripts/run_eval.py       # 统一 CLI 入口
├── miletalk/
│   ├── core/                 # 数据模型、工具、AnswerStore、车辆状态
│   ├── evaluation/           # workload 构建、scheduler、pipeline、reviewer、scoring
│   ├── assistants/           # 被测助手接口、工厂、协议适配层 + 各后端 server
│   ├── presentation/         # CLI / HTML / 报告输出
│   └── configs/              # 配置、路径、语言路由
├── prompts/{zh,en}/          # 各 agent 的双语提示词
├── data/                     # 场景、话题、benchmark profile、真值
├── tests/                    # 回归测试
└── docs/                     # 架构 / 评测系统 / 协议 / 配置 等权威文档
```

**想深入了解，按这个顺序读文档：**

| 想了解 | 看这里 |
| --- | --- |
| 整体概览 | [`docs/guides/MileTalk.md`](docs/guides/MileTalk.md) |
| 系统架构、数据流 | [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) |
| 评测 taxonomy 设计意图 | [`docs/guides/Evaluation.md`](docs/guides/Evaluation.md) |
| 正式评分口径 | [`docs/EVALUATION_SYSTEM.md`](docs/EVALUATION_SYSTEM.md) |
| 接入新助手 | [`docs/ASSISTANT_PROTOCOL.md`](docs/ASSISTANT_PROTOCOL.md) |
| 运行配置 | [`docs/CONFIGURATION_GUIDE.md`](docs/CONFIGURATION_GUIDE.md) |
| 测试命令 | [`docs/TESTING_GUIDE.md`](docs/TESTING_GUIDE.md) |

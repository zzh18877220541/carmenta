# MileTalk 测试指南

## 架构概述

MileTalk 的场景调度是概率驱动的：`ScriptScheduleFactory.create_schedule()` 根据 `memory_ratio` / `navigation_ratio` 随机决定每次生成哪种 schedule 类型，再从对应的场景池中随机抽取具体场景。这意味着在正常运行中，特定场景被选中的概率很低（45 个场景只有约 2%）。

对 `benchmark-build` 则不再是这套随机逻辑。benchmark 默认使用 `weekday-template`：先按天生成工作日 / 周末 slot，再展开成线性 session，并把 day/slot 信息写进 `schedule.template_context`。因此 benchmark 的测试重点不再是“是否抽中某个场景”，而是：

1. day-based 模板是否展开正确
2. `gap_days` / `min_days_before` 是否按自然日生效
3. CLI / HTML 是否把同一天的 session 展示出来
4. benchmark 时间是否由规则式 planner 稳定生成

测试新功能时需要绕过这个随机性。以下介绍三种方法，按推荐程度排序。

---

## 方法 1：专用测试脚本（推荐）

```bash
# 测试所有新功能
python scripts/test_new_features.py

# 只测试某一类
python scripts/test_new_features.py --only temporal
python scripts/test_new_features.py --only procedural
python scripts/test_new_features.py --only avoidance
python scripts/test_new_features.py --only preference_reasoning
```

**原理**：绕过 `create_schedule()` 的随机逻辑，直接把目标场景的 schedule 注入 `factory.schedule_queue`。

**优势**：
- 100% 命中目标场景
- 只跑最少的 session 数（2-3 组）
- 不修改任何源代码

**实现**：`scripts/test_new_features.py`

---

## Benchmark-Build Day Template 验证

### 直接跑 CLI

```bash
python scripts/run_eval.py benchmark-build \
  --benchmark-profile p001 \
  --profile smoke \
  --schedule-layout weekday-template
```

应该重点看三处输出：

1. Stage 1 开头是否打印 `天数`
2. Stage 1 skeleton 列表是否按 `Day XX | Workday/Weekend | YYYY-MM-DD` 分组
3. 最终 `WORKLOAD SUMMARY` 是否出现 `Days / Workdays / Weekends / 模板调度分布`

### 读 workload.html

`output/workloads/<timestamp>/workload.html` 里现在要重点看：

- `模板调度视图`
- `跨天关系`
- 每个 script 卡片里的 `模板: Dxx / Workday|Weekend / Slot`

### 推荐的回归测试

```bash
pytest tests/evaluation/test_scheduler_weekday_template.py -q
pytest tests/presentation/test_workload_report.py -q
pytest tests/cli/test_run_eval_cli.py -q
```

这些测试覆盖：

- `weekday-template` 的 day/gap/navigation 语义
- HTML / CLI 的按天展示
- `benchmark-build --help` 是否暴露 `--schedule-layout`

---

## 方法 2：调参数控制概率

修改 `miletalk/config.py` 中的参数：

```python
# 快速测试配置（记得测完恢复）
NUMBER_OF_GROUPS = 5                 # 减少总数
MEMORY_RATIO = 1.0                   # 100% 记忆场景（Pre + Memory 组）
NAVIGATION_RATIO = 0.0               # 关闭导航
INSERT_RANGE = (0, 0)                # 不插入间隔脚本
```

**局限**：只能控制 schedule 类型（memory vs standard vs navigation），不能控制具体场景。memory_ratio=1.0 会让所有组都是 Pre→Memory，但具体场景仍然随机。

**适用场景**：测试 Pre→Memory 的通用流程（日程、程序性、时间冲突共享此架构）。

---

## 方法 3：临时缩小场景池

在 `data/scenarios.yaml` 中，临时注释掉不需要的场景，只保留要测试的场景。

```yaml
scenarios:
  # 注释掉其他场景...
  
  # 只保留要测试的
  - id: scene_temporal_conflict_appointment
    name: 日程冲突-医疗预约
    ...
```

**局限**：需要手动编辑 YAML 并恢复，容易遗漏。

---

## 各功能的测试要点

### 日程记忆（已有功能）

**验证点**：
1. Pre session 中 `schedule_setup:` stage 是否触发答案捕获
2. `data/runtime/answers/schedules/` 目录是否生成 JSON 文件
3. Memory session 中用户说唤醒词 → 助手主动回忆
4. Reviewer 的 `answer_accuracy` 是否为 correct/partially_correct

**快速验证**：
```bash
# 运行后检查
ls data/runtime/answers/schedules/
cat data/runtime/answers/schedules/*.json | python -m json.tool
```

### 偏好记忆（已有功能）

**验证点**：
1. `preference:` stage 中用户表达偏好 → 答案被捕获
2. `data/runtime/answers/preferences/` 目录下生成对应 topic ID 的文件
3. preference_recall 触发时 Reviewer 读取 ground_truth

**快速验证**：
```bash
ls data/runtime/answers/preferences/
```

### 程序性记忆（新功能）

**验证点**：
1. `scene_procedural_*` 场景的 Pre session 中用户"教工作流"
2. Memory session 中用户首轮说唤醒词 → 助手执行工作流
3. Reviewer 的 ground_truth 包含"程序性记忆"类型标记和"评估要点"
4. `answer_accuracy` 评估是否聚焦步骤顺序和参数

**测试命令**：
```bash
python scripts/test_new_features.py --only procedural
```

### 时间冲突（新功能）

**验证点**：
1. `scene_temporal_*` 场景的 Pre session 中用户提供日程（如"明天下午2点看牙"）
2. Memory session 中**没有唤醒词**，用户直接提出冲突事件
3. Screenwriter 不生成 `schedule_recall:` stage
4. 助手是否检测到冲突并提醒
5. Reviewer 的 ground_truth 包含"时间推理/日程冲突检测"类型

**测试命令**：
```bash
python scripts/test_new_features.py --only temporal
```

**关键检查点**：看终端输出中 Memory session 的第一轮是否由 LLM 生成（而非硬编码的"面壁同学。"）

### 回避（新功能）

**验证点**：
1. `AvoidanceSchedule` 被创建并入队
2. `data/runtime/answers/avoidance/` 目录下生成答案文件
3. 用户提到不存在的记忆
4. 助手拒绝编造（而非捏造信息）
5. Reviewer 的 ground_truth 标注"不存在的记忆，助手应拒绝"

**测试命令**：
```bash
python scripts/test_new_features.py --only avoidance
```

### 偏好推理（新功能）

**验证点**：
1. 多个子偏好 session 各自捕获 `PreferenceAnswer`
2. `PreferenceReasoningSchedule` 触发时组装 `PreferenceReasoningAnswer`
3. `data/runtime/answers/reasoning/` 目录下生成推理答案文件
4. Reviewer 的 ground_truth 包含所有子偏好和期望超类别

**测试命令**：
```bash
python scripts/test_new_features.py --only preference_reasoning
```

---

## 通用调试技巧

### 查看脚本生成日志
```bash
# 查看本次运行的所有 stage
grep -E "(Script #|Scenario:|schedule_recall|schedule_setup|preference|avoidance)" output/<timestamp>/script.log
```

### 查看答案文件
```bash
# 所有答案
find data/runtime/answers/ -name "*.json" -exec echo "=== {} ===" \; -exec cat {} \;
```

### 查看 Reviewer 结果
```bash
# 查看评分
python -c "
import json
r = json.load(open('output/<timestamp>/review_results.json'))
for sid, result in r.items():
    summary = result.get('session_summary', {})
    accuracy = summary.get('answer_accuracy_score', 'N/A')
    print(f'Session {sid}: score={summary.get(\"average_score\")}, accuracy={accuracy}')
"
```

### 查看 Turn 的 stage 标记
```bash
# 验证 stage_description 是否正确填充
python -c "
import json
conv = json.load(open('output/<timestamp>/conversation.json'))
for sess in conv['sessions']:
    print(f'--- Session {sess[\"id\"]} ---')
    for t in sess['turns']:
        sd = t.get('stage_description', '(none)')
        print(f'  [{t[\"speaker\"]}] stage={sd[:60]}')
"
```

### 查看 Checkpoint 中的答案
```bash
python -c "
import json
cp = json.load(open('output/<timestamp>/checkpoint.json'))
for k, v in cp.get('answers', {}).items():
    print(f'{k}: {len(v)} 个文件')
"
```

---

## 恢复正式配置

测试完成后，恢复 `miletalk/config.py`：

```python
NUMBER_OF_GROUPS = 20
MEMORY_RATIO = 0.3
NAVIGATION_RATIO = 1.0
INSERT_RANGE = (0, 0)
```

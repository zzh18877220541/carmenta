# 2026-03-23 Script.topics 类型兼容 + Allocator 分配修复

> 交接报告，供后续 agent 参考。对应聊天：[topics类型与allocator修复](d39a1398-9d2b-48b6-97b1-28b4dc9d99c3)

## 背景

`benchmark-build --profile smoke` 在 Stage 3 (Screenwriter) 崩溃。用户贴出的错误：

```
pydantic_core.ValidationError: 64 validation errors for Script
topics.0.GeneralTopic
  Input should be a valid dictionary or instance of GeneralTopic
  [input_value='life_hacks', input_type=str]
```

## 已完成的修复（8 个文件）

### 1. Script.topics 类型兼容（3 文件）

Phase 2-4 重构把 `Script.topics` 从 `List[str]` 改成了 `List[TopicUnion]`（Pydantic 模型），
但三处下游代码仍假设 topics 是字符串：

| 文件 | 问题 | 修复 |
|------|------|------|
| `miletalk/presentation/output_manager.py:490` | `', '.join(script.topics)` | 改为 `getattr(t, 'id', str(t))` |
| `miletalk/evaluation/pipeline/orchestrator.py:285` | `list(session.script.topics)` 放进要 `json.dumps` 的 dict | 改为提取 ID 列表 |
| `miletalk/presentation/workload_report.py:627,1038` | HTML/CLI 报告假设 topic 是 string | 兼容 dict 和 string 格式 |

**注意**：用户最初看到的 64 个 ValidationError 是旧 `.pyc` 缓存问题。清缓存后 `Script()` 构造本身没问题，
但暴露了上述三处下游 bug。

### 2. Allocator 排除 memory/navigation session（1 文件）

**文件**：`miletalk/evaluation/testcase_allocator.py`

**根因**：`_allocate_chain_setups`、`_allocate_chain_recalls`、`_allocate_chain_updates`、
`_allocate_post_update_recalls`、`_allocate_second_round` 在选候选 session 时
没有排除 `memory` 和 `navigation` 类型。这导致 `preference/setup` 被分配到 `memory` session，
screenwriter 被同时要求生成 `schedule_recall:` 和 `preference_setup:` 两种前缀 stage，
LLM 做不到，合约验证崩溃。

**修复**：
- 新增 `_CHAIN_EXCLUDED_SCHEDULE_TYPES = frozenset({"memory", "navigation"})`
- 新增 `_is_chain_eligible(slot)` 方法
- 所有 chain 分配方法的候选过滤加入 `self._is_chain_eligible(s)`
- `_allocate_reasoning` 的 setup 改为先尝试 `any_type=False`，recall 也加了过滤

### 3. Screenwriter 合约重试（1 文件）

**文件**：`miletalk/evaluation/agents/screenwriter.py`

`_validate_prefixed_stage_contract` 检查 LLM 生成的 stages 是否包含所有必要前缀。
LLM 偶尔丢前缀（已知是 LLM 合规性问题，非 prompt 缺陷），加了重试机制：

- LLM 调用 + 验证包在循环里，`max_contract_retries = 4`（共 5 次尝试）
- 失败时 log warning 并重试，耗尽后 raise 原始错误
- 同时给 ValueError 加了 debug 信息（schedule_type、assignments 详情）

### 4. 之前 session 的遗留修复（3 文件，非本次新增）

上一轮 review-diff 修复的内容仍在 diff 中：
- `scripts/run_eval.py`：清理 `_run_pipeline` 传参
- `miletalk/configs/pipeline.py` + `__init__.py`：删除死配置

## pytest 结果

47 passed / 1 failed（`test_order_takeout_tool_exists_and_supports_virtual_meituan_orders`——预存 bug，与本次修改无关）

## 未解决的问题

### Screenwriter LLM 偶发丢前缀

**严重程度**：中。已有重试兜底，但不能保证 5 次内一定通过。

**现象**：当一个 standard session 同时收到多个需要前缀的 assignment
（如 `preference_recall` + `procedural_recall_explicit`），LLM 有概率只输出其中一个前缀。

**已有缓解**：5 次重试。

**可选后续方案**：
1. 在 prompt 中对必须输出的前缀做更强调（如加 `## 必须输出的前缀列表: ...` 动态段）
2. 让 allocator 软性避免同 session 多 recall 堆叠（`prefer_clean` 模式）
3. 在验证失败后做 stage 注入（自动补缺失的 prefixed stage）

### smoke 构建仍在运行

最后一次 `benchmark-build --profile smoke`（PID 10885）仍在 Stage 3 执行中，
因对话时间限制未能等到完成。后续 agent 可通过以下方式检查：

```bash
tail -50 /Users/zhouzihao/.cursor/projects/Users-zhouzihao-dev-agent-memory-evaluation/terminals/450557.txt
```

如果以 exit_code=0 结束，说明所有修复生效。如果仍有 contract mismatch，
需要从上述三个后续方案中选一个实施。

## 修改文件清单

```
miletalk/evaluation/testcase_allocator.py     # allocator 排除 memory/navigation
miletalk/evaluation/agents/screenwriter.py    # 合约重试 + debug 信息
miletalk/evaluation/pipeline/orchestrator.py  # topics 序列化
miletalk/presentation/output_manager.py       # topics join
miletalk/presentation/workload_report.py      # topics 展示兼容
scripts/run_eval.py                           # 之前 session 的遗留修复
miletalk/configs/pipeline.py                  # 之前 session 的遗留修复
miletalk/configs/__init__.py                  # 之前 session 的遗留修复
```

# 📅 MileTalk 开发日志 - 2025-12-31

## 🎯 今日完成的功能

### 1. 话题选择数量配置化
**涉及文件**：
- `prompts/TopicSelector/topic_selector.md`
- `miletalk/agents/topic_selector.py`
- `miletalk/agents/screenwriter.py`
- `miletalk/workflows/pipeline.py`
- `scripts/run_pipeline.py`

**改动**：
- 将话题选择数量从硬编码改为可配置参数
- 新增 `TOPIC_COUNTS` 配置项，包含 `general_count`、`tool_count`、`preference_count`
- 参数通过 pipeline → screenwriter → topic_selector 传递

---

### 2. Memory 脚本唤醒词逻辑优化
**涉及文件**：`miletalk/agents/user.py`

**改动**：
- 原逻辑：memory 脚本首阶段所有 turn 都硬编码返回"面壁同学"
- 新逻辑：仅在 session 的**第一个 turn** 硬编码，后续 turn 正常调用 LLM

---

### 3. 场景验证 Agent（ScenarioValidator）
**涉及文件**：
- `miletalk/agents/scenario_validator.py`（新建）
- `prompts/ScenarioValidator/scenario_validator.md`（新建）
- `miletalk/workflows/scheduler.py`
- `miletalk/llmconfig.py`

**改动**：
- 删除了硬编码的 `_user_has_children()` 场景过滤
- 新增 `ScenarioValidatorAgent`，通过 LLM 语义判断场景是否适合用户
- 验证失败时自动重试（最多 10 次）

---

### 4. 导航场景描述动态构建
**涉及文件**：`miletalk/agents/screenwriter.py`

**改动**：
- NavigationSchedule 的场景描述不再使用静态文本
- 根据 `past_time_expression` 和 `ground_truth_destination` 动态生成：
  - correct=True: "用户询问{时间}去过的{地点}，助手搜索导航信息给出正确导航。"
  - correct=False: "用户询问{时间}去过的{错误地点}，助手搜索导航信息给出正确导航。"

---

### 5. 导航固定地点强制 correct=False
**涉及文件**：
- `miletalk/agents/screenwriter.py`
- `miletalk/core/navigationtools.py`

**改动**：
- 新增 `FIXED_DESTINATIONS = {"家", "学校", "公司"}`
- 如果目的地是固定地点，强制 `correct=False`
- 固定地点不会被选为干扰项

---

### 6. 统一提示词加载
**涉及文件**：
- `miletalk/agents/navigator.py`
- `miletalk/agents/topic_selector.py`

**改动**：
- 删除所有 `_get_default_prompt()` 类方法
- 统一从 `.md` 文件加载提示词，移除冗余的硬编码默认提示词

---

### 7. 删除 confidence 字段
**涉及文件**：
- `prompts/Navigator/navigator_extract.md`
- `prompts/Navigator/navigator_recall.md`
- `miletalk/agents/navigator.py`
- `miletalk/workflows/pipeline.py`

**改动**：
- 从导航提取输出中删除 `confidence` 字段
- 删除 pipeline 中基于置信度的记录过滤逻辑

---

### 8. ManagerAgent reason 字段预处理补丁
**涉及文件**：`miletalk/core/memorytools.py`

**改动**：
- 新增 `_preprocess_reason_field()` 方法
- 将 reason 字段内部的双引号替换为单引号，避免正则解析失败

---

### 9. User Agent 提示词路由
**涉及文件**：
- `prompts/User/user_standard.md`（新建）
- `prompts/User/user_pre.md`（新建）
- `prompts/User/user.md`（删除）
- `miletalk/agents/user.py`

**改动**：
- 实现提示词路由：`pre` → `user_pre.md`，其他 → `user_standard.md`
- `user_pre.md` 专门处理 pre_memories，明确主线/副线关系
- `user_standard.md` 更简洁，不包含 pre 相关逻辑

---

### 10. 性能监控模块（Profiler）
**涉及文件**：
- `miletalk/profiler.py`（新建）
- `miletalk/presentation/output_manager.py`
- `scripts/run_pipeline.py`

**改动**：
- 新增 `Profiler` 类，监控所有 LLM 调用耗时
- 通过 LangChain Callbacks 机制实现（零侵入 Agent 代码）
- 环境变量 `MILETALK_PROFILING=1` 启用
- 输出到 `output/{timestamp}/profiling.log`
- 实时写入 + 最终统计报告

---

### 11. 并发显示问题修复
**涉及文件**：`miletalk/workflows/pipeline.py`

**改动**：
- 修复 "会话 1/0" 的竞态条件
- 将 `scripts_produced += 1` 移到 `screenwriter.run()` 之前

---

### 12. 导航等待日志优化
**涉及文件**：`miletalk/agents/screenwriter.py`

**改动**：
- 移除循环内的等待日志（原每 5 秒输出一次）
- 改为静默等待，仅在开始和结束时输出日志

---

## 📊 性能分析发现

通过新增的性能监控模块，发现以下性能瓶颈：

| Agent | 平均耗时 | Tokens | 问题 |
|-------|---------|--------|------|
| user | ~38s | ~4500 | 使用 CLAUDE + 大量 token |
| assistant | ~46s | ~5400 | 使用 CLAUDE + 大量 token |
| recaller | ~19s | ~1600 | 使用 CLAUDE |
| manager | ~18s | ~1700 | 使用 CLAUDE |

**优化建议**：
1. 高频 Agent 切换到 DeepSeek
2. 精简工具列表减少 token
3. 限制对话历史长度

---

## 📁 新增文件清单

```
miletalk/
├── agents/
│   └── scenario_validator.py    # 场景验证 Agent
├── profiler.py                  # 性能监控模块

prompts/
├── ScenarioValidator/
│   └── scenario_validator.md    # 场景验证提示词
├── User/
│   ├── user_standard.md         # 标准场景用户提示词
│   └── user_pre.md              # Pre 场景用户提示词
```

## 🗑️ 删除文件清单

```
prompts/User/user.md             # 被 user_standard.md 和 user_pre.md 替代
```

---

*日志整理时间：2025-12-31*

---

# 📅 MileTalk 开发日志 - 2026-01-04

## 🎯 今日完成的功能

### 1. 重构工具目录结构
**涉及文件**：
- `miletalk/utils/__init__.py`（新建）
- `miletalk/utils/profiler.py`（从根目录移动）
- `miletalk/utils/checkpoint.py`（新建）
- `miletalk/profiler.py`（删除）

**改动**：
- 创建 `miletalk/utils/` 工具目录
- 将 `profiler.py` 移动到新目录
- 更新所有引用路径

---

### 2. Checkpoint 断点恢复功能
**涉及文件**：
- `miletalk/utils/checkpoint.py`（新建）
- `miletalk/workflows/pipeline.py`
- `scripts/run_pipeline.py`

**新增类**：
- `PipelineState`: 可序列化的 Pipeline 状态
- `CheckpointManager`: 状态保存/恢复管理器

**功能**：
- 自动保存：每 N 个会话保存一次
- 中断保存：Ctrl+C 时自动保存
- 恢复运行：从 checkpoint 继续执行
- 状态内容：用户档案、对话、记忆、导航记录、配置

**使用方式**：
```python
# run_pipeline.py
ENABLE_CHECKPOINT = True
CHECKPOINT_INTERVAL = 5
CHECKPOINT_PATH = "output/xxx/checkpoint.json"  # 恢复时设置
```

---

## 📁 目录结构变更

```
miletalk/
├── utils/                  # 新建
│   ├── __init__.py
│   ├── profiler.py         # 从根目录移动
│   └── checkpoint.py       # 新建
└── profiler.py             # 删除
```

---

*日志整理时间：2026-01-04*



# 开发日记 2026-01-05

## 📋 本日开发内容总结

### 1. 导航功能时序改进

#### 1.1 问题分析

用户对导航功能进行了深入分析，指出当前实现存在以下问题：

> "地点在 schedule 层级就被填写了并且在这个层级等待，应该移动到 script 层级"
> "目前的程序无法确定在生成当前 script 之前几个 script 对应的对话是否已完成"

**核心问题**：`target_session_index` 在 scheduler 中计算，基于 `schedule_count`（创建计数），而非基于实际的 `script_id`。这导致等待条件语义不清晰。

#### 1.2 解决方案

**将等待条件计算从 scheduler 移动到 screenwriter**：

| 改动前 | 改动后 |
|--------|--------|
| scheduler 计算 `target_session_index = pre_link_number` | scheduler 只生成 `pre_link_number` |
| screenwriter 等待 `sessions_completed >= target_session_index` | screenwriter 动态计算 `wait_for_session = script_id - pre_link_number` |

#### 1.3 修改的文件

1. **`miletalk/core/models.py`**
   - `NavigationSchedule.target_session_index` 改为 `Optional[int]`
   - 标记为废弃字段

2. **`miletalk/workflows/scheduler.py`**
   - 移除 `target_session_index` 的复杂计算逻辑
   - 简化 `create_navigation_schedule()` 方法

3. **`miletalk/agents/screenwriter.py`**
   - `run_navigation_schedule()` 使用 `script_id - pre_link_number` 动态计算等待条件
   - 添加安全检查（`wait_for_session < 1` 时调整为 1）

#### 1.4 新的时序逻辑

```
Schedule 创建时 (scheduler):
  - 随机 pre_link_number (1-7)
  - 随机 correct (True/False)
  - 生成 user_time_expression
  - ⚠️ 不再计算 target_session_index

Script 生成时 (screenwriter):
  - 动态计算: wait_for_session = script_id - pre_link_number
  - 等待: sessions_completed >= wait_for_session
  - 查询导航记录: nav_tools.query_by_date(user_date)
  - 填充: destination, actual_date, actual_time_expression
```

**示例**：
```
script_id = 10, pre_link_number = 3
→ wait_for_session = 10 - 3 = 7
→ 意义: Day 10 的 3 天前是 Day 7，需要等待 session 7 完成
```

---

### 2. LLM 日期计算错误修复

#### 2.1 问题发现

用户发现助手回复中日期计算错误：
- 当前时间：6.20
- 用户说"四天前"
- 助手回复："四天前（6月15日）" ❌
- 正确应该是：6.16

#### 2.2 问题原因

代码计算是正确的：`6.20 - 4 = 6.16`
但 LLM 自己做日期减法时算错了。

#### 2.3 解决方案

**在 `navigation_context` 中直接告诉助手计算好的日期**：

```python
# pipeline.py
navigation_context = (
    f"- 用户说的时间: {nav_schedule.user_time_expression}\n"
    f"- 真实日期: {nav_schedule.actual_date.strftime('%Y-%m-%d')}\n"  # 直接传递
    ...
)
```

这样 LLM 就不需要自己计算日期了。

---

### 3. 代码梳理

#### 3.1 导航相关代码全局搜索

| 文件 | 匹配数 | 主要功能 |
|------|--------|----------|
| `core/navigationtools.py` | 50 | 核心工具类：导航记录的存储、查询、管理 |
| `agents/navigator.py` | 26 | Navigator Agent：目的地提取、导航回溯 |
| `workflows/pipeline.py` | 82 | 管道集成：导航上下文传递、导航记录处理 |
| `agents/screenwriter.py` | 53 | 脚本生成：NavigationSchedule 阻塞等待、导航场景描述 |
| `workflows/scheduler.py` | 45 | 调度创建：create_navigation_schedule、导航概率 |
| `utils/checkpoint.py` | 27 | 断点恢复：导航记录的保存/恢复 |
| `core/models.py` | 11 | 数据模型：NavigationSchedule、NavigationRecord |
| `agents/assistant.py` | 4 | 助手：接收 navigation_context 参数 |

#### 3.2 调用关系图

```
scheduler.py                 screenwriter.py                pipeline.py
     │                              │                            │
     ▼                              ▼                            ▼
create_navigation_schedule()  NavigationSyncState()      process_navigation_for_turn()
     │                              │                            │
     │                              │                            ▼
     │                              │                   navigation_tools.add_record()
     │                              │                            │
     ▼                              ▼                            │
NavigationSchedule ───────► run_navigation_schedule() ◄─────────┘
                                    │
                                    ▼
                           navigation_tools.query_by_date()
                                    │
                                    ▼
                           生成带导航上下文的脚本
```

---

### 4. 用户的导航功能开发分析

用户提供了导航功能的设计思路：

#### 工程化方案（当前采用）
- 直接告诉助手答案，不需要 ReAct
- Schedule 部分：生成时随机过去时间，程序搜索正确地址
- Script 部分：阻塞等待对应的会话完成后查询导航记录

#### ReAct 方案（暂不实现）
- 时序问题仍需解决
- 助手调用 `NavigationTools.search()` 自行查询

**结论**：先完善时序，实现工程化方案。

---

### 5. AGENT.md 更新

更新了以下内容：

1. **NavigationSchedule 数据模型**：更新字段说明，标记 `target_session_index` 为废弃
2. **导航回溯流程**：使用新的动态计算方式描述
3. **新增补丁**：4.3 导航上下文直接传递真实日期
4. **新增已知问题修复**：7.2 NavigationSchedule 等待条件改进
5. **更新最后修改日期**

---

## 📊 本日工作统计

| 类型 | 数量 |
|------|------|
| 修改文件 | 4 |
| 新增补丁 | 1 |
| 废弃字段 | 1 |
| 文档更新 | 1 |

## 🔮 后续计划

1. 测试新的等待条件逻辑在各种场景下的表现
2. 考虑是否需要实现 ReAct 模式
3. 优化导航回忆场景的用户体验






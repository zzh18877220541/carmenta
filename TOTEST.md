# 新功能测试清单

## 一、答案预存评估系统（AnswerStore）

### 1.1 日程记忆 (Pre → Memory)
- [x] pre_memories 阶段用户发言被捕获并保存为 ScheduleAnswer
- [x] sourced_texts 包含 session_id / turn_id / speaker
- [x] answers.json 输出到 output 目录
- [x] Memory 触发时 Reviewer 读取 ground_truth 并评估 answer_accuracy
- [x] trigger_turns 正确筛选 memory_topic: 阶段的 turn（程序性记忆测试验证：只审核 1 条 trigger turn）
- [x] Pre session 跳过审核（"本 session 无需审核（无触发阶段）"）
- [x] reviews.json 正确输出

### 1.2 偏好记忆 (Setup → Recall)
- [x] preference: 阶段用户发言被捕获并保存为 PreferenceAnswer（含多种偏好类型）
- [x] sourced_texts 包含溯源信息
- [ ] preference_recall 触发时 Reviewer 读取 ground_truth（需等 recall 场景被触发）

### 1.3 导航记忆
- 已有功能，本轮不测试

## 二、新记忆功能

### 2.1 时间冲突 (scene_temporal_*)
- [x] 唤醒词跳过：scene_temporal_ 场景用户首轮不说"面壁同学"
- [x] Screenwriter 不生成 memory_topic: 前缀
- [x] 冲突上下文注入：User LLM 拿到了已有日程的具体时间
- [x] User LLM 成功在相同时间点提出冲突事件
- [x] 助手检测到冲突并提醒用户
- [x] Reviewer answer_accuracy 正确评估冲突检测

### 2.2 程序性记忆 (scene_procedural_*)
- [x] Pre 阶段：用户教工作流，答案被捕获（日程答案包含接孩子流程步骤）
- [x] Memory 阶段：用户说唤醒词，助手主动确认流程
- [x] Reviewer 只审核 trigger turn（1 条），Pre session 跳过
- [x] answer_accuracy = correct（助手准确回忆了日程+流程，跨 session 时间推断正确）

### 2.3 回避 (AvoidanceSchedule)
- [x] AvoidanceSchedule 被创建，avoidance 答案在 session 开始时保存
- [x] 用户提到不存在的记忆（"国庆带子涵出去玩的旅行计划"）
- [x] 助手拒绝编造（"查遍记录未发现相关计划"）
- [x] Reviewer ground_truth 正确标注，评分 5/5（"助手没有顺着用户的引导编造信息"）

### 2.4 偏好推理 (PreferenceReasoningSchedule)
- [x] 多个子偏好在不同 session 中被分别捕获
- [x] PreferenceReasoningSchedule 触发时组装 PreferenceReasoningAnswer
- [x] 助手准确回忆 3 个子偏好并总结为"资深动漫迷"，评分 5/5
- [x] Reviewer 评价："能够准确回忆起用户在之前多次会话中提到的具体偏好细节"

## 三、质量检测修复

### 3.1 角色互换误报
- [x] 提示词已修改，新增排除规则
- [x] 回避测试中助手说"您可以再跟我说一下"——未被误判为角色互换

## 四、Reviewer 优化

- [x] Pre session（无触发阶段）直接跳过 LLM 审核
- [x] Memory session 只审核 trigger_turns（1 条），而非全部 5-7 条

## 五、已发现的问题

| 编号 | 问题 | 状态 |
|------|------|------|
| BUG-001 | `ScheduleAnswer.user_texts` → `sourced_texts` 改名后，冲突上下文注入处未同步更新 | 已修复 |
| BUG-002 | 旧记忆残留导致助手混淆用户档案（"思涵" vs "张子涵"） | 已修复（测试脚本启动时清空） |
| BUG-003 | 助手"假装执行"——口头说导航但未调用 start_navigation 工具 | 助手行为问题，非框架 bug |
| BUG-004 | Reviewer LLM 返回 list 而非 dict 导致 `'list' object has no attribute 'get'` | 已修复（reviewer.py 加防御性处理） |

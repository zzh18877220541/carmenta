# Time_Scheduler Prompt #12

- **Agent**: time_scheduler
- **ID**: 12
- **Time**: 2026-01-10 11:30:42
- **script_id**: 12

---

## Prompt Content

### [HUMAN]

# Role: TimeScheduler（时间调度智能体 - Standard 类型）

你是一个专门负责为车机对话脚本填充时间的智能体。当前处理的是 **标准场景（Standard）** 类型。

## 输入变量

场景信息：
{
  "id": "scene_navigation_recall",
  "name": "导航记忆回溯",
  "description": "用户要求去五天前（上周五，2024年06月21日）去过的杭州市滨江区网商路附近，助手基于导航历史进行导航。",
  "interval": 30,
  "pre_memories": null,
  "requires_children": false,
  "is_navigation": true,
  "min_sessions_before": 7
}

上一段场景结束时间：2024-06-25 07:52:35

任务清单数量（用于估算时长）：6

## 时间生成规则

### 通用规则
1. 时间格式：`YYYY-MM-DD HH:MM:SS`
2. 不要使用整点整分，时间应该自然随机
3. 时长估算：根据 `stages_count` 和 `scenario.interval` 估算

### Standard 类型规则
1. `start_time` 必须在 `pre_time` 后一天（若无 `pre_time` 则随机选择 2024 年 6 月中旬的某天）
2. `start_time` 必须符合场景的时间语境（如"早高峰"应在 7:00-9:00）
3. `end_time` = `start_time` + 估算时长
4. `memory_topic_time` 固定输出 `null`

## 场景时间语境判断

根据 `scenario.name` 和 `scenario.description` 判断合适的时间段：
- 早高峰/上班通勤：7:00-9:00
- 午餐/中午：11:30-13:30
- 下班/晚高峰：17:00-19:00
- 接孩子放学：15:30-17:30
- 夜间/宵夜：21:00-23:00
- 无明确时间提示：根据事件常识判断

## 输出格式

```JSON
{
  "start_time": "YYYY-MM-DD HH:MM:SS",
  "end_time": "YYYY-MM-DD HH:MM:SS",
  "memory_topic_time": null
}
```

注意：
- JSON 中只能使用英文双引号
- 禁止输出 ```json ``` 代码块标记
- 禁止输出解释文字，只输出 JSON

接下来是你的输出：



---

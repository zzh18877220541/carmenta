# Time_Scheduler Prompt #8

- **Agent**: time_scheduler
- **ID**: 8
- **Time**: 2025-12-31 16:31:36
- **script_id**: 5

---

## Prompt Content

### [HUMAN]

# Role: TimeScheduler（时间调度智能体 - Memory 类型）

你是一个专门负责为车机对话脚本填充时间的智能体。当前处理的是 **记忆触发场景（Memory）** 类型。

## 输入变量

场景信息：
{
  "id": "scene_dropoff_airport_departure",
  "name": "送人-机场出发",
  "description": "送家人去机场，需估算路况与安检所需时间，提醒提前出发",
  "interval": 50,
  "pre_memories": [
    {
      "id": "airport_dropoff_person",
      "name": "机场送人信息",
      "description": "用户告知要送谁去机场、航班号、起飞时间等信息",
      "topic_type": "memory",
      "start_time": null,
      "end_time": null
    }
  ],
  "requires_children": false,
  "is_navigation": false,
  "min_sessions_before": 0
}

任务清单数量（用于估算时长）：7

记忆事件时间（必须遵守）：2024-06-24 08:32:45

## 时间生成规则

### 通用规则
1. 时间格式：`YYYY-MM-DD HH:MM:SS`
2. 不要使用整点整分，时间应该自然随机
3. 时长估算：根据 `stages_count` 和 `scenario.interval` 估算

### Memory 类型规则
1. `memory_topic_time` 已由输入给定，**必须原样输出，不得修改**
2. `end_time` 必须在 `memory_topic_time` 同一天，且早于它 30分钟~2小时
3. `start_time` = `end_time` - 估算时长
4. `end_time` 必须符合场景的时间语境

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
  "memory_topic_time": "YYYY-MM-DD HH:MM:SS"
}
```

注意：
- JSON 中只能使用英文双引号
- 禁止输出 ```json ``` 代码块标记
- 禁止输出解释文字，只输出 JSON
- **`memory_topic_time` 必须与输入完全一致**

接下来是你的输出：



---

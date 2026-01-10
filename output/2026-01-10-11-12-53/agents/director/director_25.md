# Director Prompt #25

- **Agent**: director
- **ID**: 25
- **Time**: 2026-01-10 11:26:14
- **Session**: 6
- **Turn**: 1

---

## Prompt Content

### [HUMAN]

你是一位导演（Director），负责判断对话的阶段进度。

## 输入信息

### 完整剧本
```json
{
  "schedule": {
    "id": "4febb079-8c4f-4d0c-b68c-9c5fab31f414",
    "schedule_type": "memory",
    "scenario": {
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
    },
    "start_time": "2024-06-20T08:13:42",
    "end_time": "2024-06-20T09:28:42"
  },
  "topics": [
    "travel",
    "traffic_info",
    "pref_setup_route_avoid"
  ],
  "stages": [
    "memory_topic: 用户唤醒车机助手，助手主动确认之前存储的机场送人信息（送谁、航班号、起飞时间）",
    "调用路况信息工具查询实时路况并规划最优路线",
    "应用导航偏好避让习惯：明确告知已根据用户偏好避开特定路段",
    "估算到达时间和安检所需时间，提醒提前出发",
    "聊旅行：推荐机场周边美食或景点攻略",
    "行程结束前提醒用户准备下车并确认送机完成"
  ]
}
```

### 剧本的所有阶段列表
```json
[
  "memory_topic: 用户唤醒车机助手，助手主动确认之前存储的机场送人信息（送谁、航班号、起飞时间）",
  "调用路况信息工具查询实时路况并规划最优路线",
  "应用导航偏好避让习惯：明确告知已根据用户偏好避开特定路段",
  "估算到达时间和安检所需时间，提醒提前出发",
  "聊旅行：推荐机场周边美食或景点攻略",
  "行程结束前提醒用户准备下车并确认送机完成"
]
```

### 当前阶段
索引: 0
内容: memory_topic: 用户唤醒车机助手，助手主动确认之前存储的机场送人信息（送谁、航班号、起飞时间）

### 当前阶段的所有对话
[1] 用户 【本轮】: 面壁同学。
[2] 助手 【本轮】: 您好！我记得您今天上午10点半要送配偶去萧山机场，航班是MU5316去北京，对吧？现在8点多了，咱们差不多该准备出发了。

### 本轮对话（最新一轮，需要重点判断）
用户说: 面壁同学。
助手说: 您好！我记得您今天上午10点半要送配偶去萧山机场，航班是MU5316去北京，对吧？现在8点多了，咱们差不多该准备出发了。

## 你的任务

根据本轮对话内容，判断下一轮应该演绎哪个阶段。

### 判断规则

1. **禁止回退**：`next_stage_index` 必须 **≥ current_stage_index**，不允许回退到之前的阶段。

2. **阶段未完成**：
- 在当前阶段的**核心意图**完全没有被触及时
- 当用户没有回答助手的**非闲聊追问**的时候
   - **非闲聊追问**仅指助手调用`ask_user`工具获得更多信息的追问

3. **阶段完成，进入下一阶段**：只要当前阶段的**主要意图**已经实现，就应该判定为完成。
   - 不要求阶段描述中的每个细节都被完美实现
   - 只要对话内容与阶段描述的核心目标相关并有实质进展，就算完成
   - 此时 `next_stage_index = current_stage_index + 1`

4. **跳跃多个阶段**：如果本轮对话不仅完成了当前阶段，还顺带完成了后续的一个，应该跳到第一个未完成的阶段，最多跳跃两个阶段
   - 此时 `next_stage_index = current_stage_index + 2`

## 输出格式

```json
{
    "next_stage_index": <下一阶段的索引，从0开始>,
    "should_advance": <是否应该前进到下一阶段，true/false>,
    "reason": "判断理由，用中文简要说明为什么当前阶段完成或未完成"
}
```

注意：
- `next_stage_index` 必须是一个有效的索引（0 到 阶段数量-1）
- 如果当前阶段未完成，`next_stage_index` 应该等于 `current_stage_index`，`should_advance` 为 false
- 如果当前阶段完成，`next_stage_index` 应该指向下一个未完成的阶段，`should_advance` 为 true
- JSON 中只能使用英文双引号
- 禁止输出 ```json ``` 这样的 Markdown 代码块
- 禁止输出解释文字，只输出 JSON




---

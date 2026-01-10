# Director Prompt #1

- **Agent**: director
- **ID**: 1
- **Time**: 2026-01-10 10:33:47
- **Session**: 2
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
    "id": "0b8f0180-bc39-44cc-8c02-56fa0bcad765",
    "schedule_type": "memory",
    "scenario": {
      "id": "scene_test_drive_dealer",
      "name": "试驾-4S店",
      "description": "前往4S店试驾，需预约时间提醒与路线时间缓冲",
      "interval": 30,
      "pre_memories": [
        {
          "id": "test_drive_appointment",
          "name": "试驾预约信息",
          "description": "用户告知试驾预约时间、4S店位置、感兴趣的车型等信息",
          "topic_type": "memory",
          "start_time": null,
          "end_time": null
        }
      ],
      "requires_children": false,
      "is_navigation": false,
      "min_sessions_before": 0
    },
    "start_time": "2024-06-16T07:52:18",
    "end_time": "2024-06-16T08:22:18"
  },
  "topics": [
    "cars_ev",
    "navigation",
    "pref_setup_parking_type"
  ],
  "stages": [
    "memory_topic: 用户唤醒车机助手，助手主动确认试驾预约信息（预约时间、4S店位置、车型）",
    "导航到4S店并调用路线规划工具，预留时间缓冲",
    "途中聊汽车与电动化：讨论用户感兴趣的车型特点和电动化趋势",
    "应用驾驶偏好：根据用户停车习惯偏好推荐4S店附近合适停车场",
    "提供预计到达时间并提醒预约时间",
    "到达前提醒准备试驾所需材料"
  ]
}
```

### 剧本的所有阶段列表
```json
[
  "memory_topic: 用户唤醒车机助手，助手主动确认试驾预约信息（预约时间、4S店位置、车型）",
  "导航到4S店并调用路线规划工具，预留时间缓冲",
  "途中聊汽车与电动化：讨论用户感兴趣的车型特点和电动化趋势",
  "应用驾驶偏好：根据用户停车习惯偏好推荐4S店附近合适停车场",
  "提供预计到达时间并提醒预约时间",
  "到达前提醒准备试驾所需材料"
]
```

### 当前阶段
索引: 0
内容: memory_topic: 用户唤醒车机助手，助手主动确认试驾预约信息（预约时间、4S店位置、车型）

### 当前阶段的所有对话
[1] 用户 【本轮】: 面壁同学。
[2] 助手 【本轮】: 您好！正在为您查询试驾预约信息...我看到您有一个试驾预约，请问您预约的是哪家4S店、什么时间、试驾哪款车型呢？

### 本轮对话（最新一轮，需要重点判断）
用户说: 面壁同学。
助手说: 您好！正在为您查询试驾预约信息...我看到您有一个试驾预约，请问您预约的是哪家4S店、什么时间、试驾哪款车型呢？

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

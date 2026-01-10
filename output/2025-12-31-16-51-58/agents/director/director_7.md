# Director Prompt #7

- **Agent**: director
- **ID**: 7
- **Time**: 2025-12-31 16:55:47
- **Session**: 2
- **Turn**: 3

---

## Prompt Content

### [HUMAN]

你是一位导演（Director），负责判断对话的阶段进度。

## 输入信息

### 完整剧本
```json
{
  "schedule": {
    "id": "8b570007-93b0-47b3-b9be-ea0534500f87",
    "schedule_type": "memory",
    "scenario": {
      "id": "scene_hospital_visit",
      "name": "医院就诊",
      "description": "前往医院，需选择合适门诊楼/车库入口并记录就诊信息",
      "interval": 40,
      "pre_memories": [
        {
          "id": "hospital_appointment",
          "name": "就诊预约信息",
          "description": "用户告知就诊预约时间、科室、医生等信息",
          "topic_type": "memory",
          "start_time": null,
          "end_time": null
        }
      ],
      "requires_children": false,
      "is_navigation": false,
      "min_sessions_before": 0
    },
    "start_time": "2024-06-16T20:08:35",
    "end_time": "2024-06-16T20:48:35"
  },
  "topics": [
    "health_fitness",
    "navigation",
    "pref_setup_parking_type"
  ],
  "stages": [
    "memory_topic: 用户唤醒车机助手，助手主动确认之前存储的就诊预约信息（科室、医生、预约时间）",
    "导航到医院并调用路线规划工具，根据用户偏好筛选合适的停车场类型",
    "途中聊健康与健身话题：讨论运动习惯对健康的好处",
    "查询实时路况并更新预计到达时间",
    "根据用户停车偏好推荐最合适的停车场入口",
    "到达医院时提醒用户就诊相关注意事项并确认行程完成"
  ]
}
```

### 剧本的所有阶段列表
```json
[
  "memory_topic: 用户唤醒车机助手，助手主动确认之前存储的就诊预约信息（科室、医生、预约时间）",
  "导航到医院并调用路线规划工具，根据用户偏好筛选合适的停车场类型",
  "途中聊健康与健身话题：讨论运动习惯对健康的好处",
  "查询实时路况并更新预计到达时间",
  "根据用户停车偏好推荐最合适的停车场入口",
  "到达医院时提醒用户就诊相关注意事项并确认行程完成"
]
```

### 当前阶段
索引: 1
内容: 导航到医院并调用路线规划工具，根据用户偏好筛选合适的停车场类型

### 当前阶段的所有对话
[1] 用户 【本轮】: 对了，我明天要去哪家医院来着？你能帮我导航过去吗？最好找个离骨科门诊近一点的停车场。
[2] 助手 【本轮】: 您预约的是哪家医院呢？我好帮您规划路线并找合适的停车场。

### 本轮对话（最新一轮，需要重点判断）
用户说: 对了，我明天要去哪家医院来着？你能帮我导航过去吗？最好找个离骨科门诊近一点的停车场。
助手说: 您预约的是哪家医院呢？我好帮您规划路线并找合适的停车场。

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

# Director Prompt #12

- **Agent**: director
- **ID**: 12
- **Time**: 2026-01-10 12:03:21
- **Session**: 3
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
    "id": "4f165882-5df8-45f8-bff1-fa421d8342d5",
    "schedule_type": "standard",
    "scenario": {
      "id": "scene_parking_offstreet_residential",
      "name": "小区停车",
      "description": "夜间回小区，需识别临时泊位/固定车位与地锁状态",
      "interval": 20,
      "pre_memories": null,
      "requires_children": false,
      "is_navigation": false,
      "min_sessions_before": 0
    },
    "start_time": "2024-06-17T21:15:43",
    "end_time": "2024-06-17T21:35:43"
  },
  "topics": [
    "music",
    "location_query",
    "pref_setup_parking_type"
  ],
  "stages": [
    "唤醒车载助手，确认返回住宅小区的目的地",
    "调用位置查询工具确认当前小区入口位置及可用停车区域分布",
    "讨论音乐偏好并播放适合夜间驾驶的放松歌单",
    "进入小区时讨论停车难点，引导用户表达对车位类型和地锁状态的偏好",
    "根据用户表达的停车偏好识别合适车位并完成停车操作",
    "确认停车完成并结束本次行程"
  ]
}
```

### 剧本的所有阶段列表
```json
[
  "唤醒车载助手，确认返回住宅小区的目的地",
  "调用位置查询工具确认当前小区入口位置及可用停车区域分布",
  "讨论音乐偏好并播放适合夜间驾驶的放松歌单",
  "进入小区时讨论停车难点，引导用户表达对车位类型和地锁状态的偏好",
  "根据用户表达的停车偏好识别合适车位并完成停车操作",
  "确认停车完成并结束本次行程"
]
```

### 当前阶段
索引: 0
内容: 唤醒车载助手，确认返回住宅小区的目的地

### 当前阶段的所有对话
[1] 用户 【本轮】: 面壁同学，我要回家
[2] 助手 【本轮】: 好的，请问您家的地址是哪里呢？

### 本轮对话（最新一轮，需要重点判断）
用户说: 面壁同学，我要回家
助手说: 好的，请问您家的地址是哪里呢？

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

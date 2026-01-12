# Director Prompt #35

- **Agent**: director
- **ID**: 35
- **Time**: 2026-01-12 15:16:17
- **Session**: 7
- **Turn**: 2

---

## Prompt Content

### [SYSTEM]

你是一位导演（Director），负责判断对话的阶段进度。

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

### [HUMAN]

## 输入信息

<script>
{
  "schedule": {
    "id": "a300d5b3-3ccc-4b6a-a0ef-8f38b18e7ea1",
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
    "start_time": "2024-06-21T20:45:30",
    "end_time": "2024-06-21T21:15:30"
  },
  "topics": [
    "cars_ev",
    "navigation",
    "pref_setup_music_mood"
  ],
  "stages": [
    "memory_topic: 用户唤醒车机助手，助手主动确认试驾预约信息（预约时间、4S店位置、感兴趣的车型）",
    "调用导航工具：规划前往4S店的最佳路线并开始导航",
    "根据路况计算预计到达时间，提醒用户预留时间缓冲",
    "聊汽车与电动化：讨论用户感兴趣的车型特点和电动化趋势",
    "应用娱乐偏好：检测当前环境自动播放符合用户心情的音乐",
    "到达前提醒：提前10分钟提醒用户即将到达4S店，做好试驾准备"
  ]
}
</script>

<stages>
[
  "memory_topic: 用户唤醒车机助手，助手主动确认试驾预约信息（预约时间、4S店位置、感兴趣的车型）",
  "调用导航工具：规划前往4S店的最佳路线并开始导航",
  "根据路况计算预计到达时间，提醒用户预留时间缓冲",
  "聊汽车与电动化：讨论用户感兴趣的车型特点和电动化趋势",
  "应用娱乐偏好：检测当前环境自动播放符合用户心情的音乐",
  "到达前提醒：提前10分钟提醒用户即将到达4S店，做好试驾准备"
]
</stages>

<current_stage>
索引: 1
内容: 调用导航工具：规划前往4S店的最佳路线并开始导航
</current_stage>

<stage_turns>
[1] 用户 【本轮】: 好的，帮我规划一下路线吧，这个时间点应该不会太堵吧？
[2] 助手 【本轮】: 路线已规划好了!从您家到4S店大约需要25-30分钟,现在出发的话差不多9点15分左右能到,时间很充裕。路上注意安全,祝您试驾愉快!
</stage_turns>

<current_turn>
用户说: 好的，帮我规划一下路线吧，这个时间点应该不会太堵吧？
助手说: 路线已规划好了!从您家到4S店大约需要25-30分钟,现在出发的话差不多9点15分左右能到,时间很充裕。路上注意安全,祝您试驾愉快!
</current_turn>

---

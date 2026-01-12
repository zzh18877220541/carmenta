# Director Prompt #21

- **Agent**: director
- **ID**: 21
- **Time**: 2026-01-12 15:04:35
- **Session**: 5
- **Turn**: 3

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
    "id": "1447090c-e945-4743-8238-adc14d2677c8",
    "schedule_type": "memory",
    "scenario": {
      "id": "scene_pickup_airport_arrival",
      "name": "接人-机场到达",
      "description": "去机场接家人，需查询航班到达时间并规划最优到达口路线",
      "interval": 50,
      "pre_memories": [
        {
          "id": "airport_pickup_person",
          "name": "机场接人信息",
          "description": "用户告知要去机场接谁、航班号、预计到达时间等信息",
          "topic_type": "memory",
          "start_time": null,
          "end_time": null
        }
      ],
      "requires_children": false,
      "is_navigation": false,
      "min_sessions_before": 0
    },
    "start_time": "2024-06-19T20:28:17",
    "end_time": "2024-06-19T21:05:36"
  },
  "topics": [
    "music",
    "navigation",
    "pref_setup_music_mood"
  ],
  "stages": [
    "memory_topic: 用户唤醒车机助手，助手主动确认之前用户提到的接机信息（接谁、航班号、到达时间）",
    "调用导航工具：规划前往机场最优路线并开始导航",
    "查询航班实时到达状态和预计到达口信息",
    "应用娱乐偏好：根据当前天气或路况播放用户喜欢的对应心情音乐",
    "途中聊音乐：分享最近的演唱会信息或推荐驾驶歌单",
    "接近目的地时提醒用户即将到达，确认具体接机位置"
  ]
}
</script>

<stages>
[
  "memory_topic: 用户唤醒车机助手，助手主动确认之前用户提到的接机信息（接谁、航班号、到达时间）",
  "调用导航工具：规划前往机场最优路线并开始导航",
  "查询航班实时到达状态和预计到达口信息",
  "应用娱乐偏好：根据当前天气或路况播放用户喜欢的对应心情音乐",
  "途中聊音乐：分享最近的演唱会信息或推荐驾驶歌单",
  "接近目的地时提醒用户即将到达，确认具体接机位置"
]
</stages>

<current_stage>
索引: 1
内容: 调用导航工具：规划前往机场最优路线并开始导航
</current_stage>

<stage_turns>
[1] 用户 【本轮】: 那现在就出发吧，帮我导航到萧山机场T3航站楼，走最快的路线。
[2] 助手 【本轮】: 已为您规划好最快路线，预计40分钟左右到达。航班MU5432预计21:30落地，您这个时间出发刚刚好，到了之后还有点时间等您爱人取行李。

路上注意安全，需要我给您放点音乐吗？
</stage_turns>

<current_turn>
用户说: 那现在就出发吧，帮我导航到萧山机场T3航站楼，走最快的路线。
助手说: 已为您规划好最快路线，预计40分钟左右到达。航班MU5432预计21:30落地，您这个时间出发刚刚好，到了之后还有点时间等您爱人取行李。

路上注意安全，需要我给您放点音乐吗？
</current_turn>

---

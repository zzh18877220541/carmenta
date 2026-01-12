# Director Prompt #36

- **Agent**: director
- **ID**: 36
- **Time**: 2026-01-12 11:36:27
- **Session**: 6
- **Turn**: 5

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
    "id": "07fc42b1-6b0b-4b7d-b738-79464dc3ab01",
    "schedule_type": "standard",
    "scenario": {
      "id": "scene_commute_evening",
      "name": "晚高峰回家",
      "description": "下班高峰回家，偏好少红绿灯或高速优先策略",
      "interval": 60,
      "pre_memories": null,
      "requires_children": false,
      "is_navigation": false,
      "min_sessions_before": 0
    },
    "start_time": "2024-06-20T18:25:17",
    "end_time": "2024-06-20T19:25:17"
  },
  "topics": [
    "music",
    "music_entertainment",
    "pref_setup_music_mood"
  ],
  "stages": [
    "唤醒车载助手，确认用户是要回家并选择少红绿灯或高速优先的路线策略",
    "规划回家路线并调用导航工具，优先选择少红绿灯或高速路线",
    "查询晚高峰路况并估算到达时间，告知预计到家时间",
    "讨论音乐娱乐：播放适合下班放松的音乐，切换歌曲或选择歌单",
    "建立音乐偏好：探讨用户在晚上或特定心情时喜欢听的音乐类型，如下班后喜欢的爵士或摇滚",
    "根据用户提到的偏好，推荐或调整当前播放的歌单以匹配用户心情",
    "行程接近结束时提醒即将到达目的地，准备结束导航"
  ]
}
</script>

<stages>
[
  "唤醒车载助手，确认用户是要回家并选择少红绿灯或高速优先的路线策略",
  "规划回家路线并调用导航工具，优先选择少红绿灯或高速路线",
  "查询晚高峰路况并估算到达时间，告知预计到家时间",
  "讨论音乐娱乐：播放适合下班放松的音乐，切换歌曲或选择歌单",
  "建立音乐偏好：探讨用户在晚上或特定心情时喜欢听的音乐类型，如下班后喜欢的爵士或摇滚",
  "根据用户提到的偏好，推荐或调整当前播放的歌单以匹配用户心情",
  "行程接近结束时提醒即将到达目的地，准备结束导航"
]
</stages>

<current_stage>
索引: 3
内容: 讨论音乐娱乐：播放适合下班放松的音乐，切换歌曲或选择歌单
</current_stage>

<stage_turns>
[1] 用户 【本轮】: 面壁同学，放点音乐吧，下班路上听点歌放松一下
[2] 助手 【本轮】: 已经开始播放下班放松歌单啦！如果想换歌或者换个风格，随时跟我说哦~
</stage_turns>

<current_turn>
用户说: 面壁同学，放点音乐吧，下班路上听点歌放松一下
助手说: 已经开始播放下班放松歌单啦！如果想换歌或者换个风格，随时跟我说哦~
</current_turn>

---

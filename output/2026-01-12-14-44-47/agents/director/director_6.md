# Director Prompt #6

- **Agent**: director
- **ID**: 6
- **Time**: 2026-01-12 14:47:47
- **Session**: 1
- **Turn**: 6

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
    "id": "6a3579d8-9796-4e12-94a6-ec5acbb94eb8",
    "schedule_type": "standard",
    "scenario": {
      "id": "scene_late_night_drive",
      "name": "深夜驾驶",
      "description": "夜间出行，需提示疲劳驾驶风险与加油/充电站营业情况",
      "interval": 20,
      "pre_memories": null,
      "requires_children": false,
      "is_navigation": false,
      "min_sessions_before": 0
    },
    "start_time": "2024-06-15T22:45:32",
    "end_time": "2024-06-15T23:35:28"
  },
  "topics": [
    "music",
    "climate_control",
    "pref_setup_music_mood"
  ],
  "stages": [
    "唤醒车载助手并确认夜间出行需求",
    "提示夜间驾驶安全注意事项与疲劳驾驶风险提醒",
    "查询沿途加油站或充电站的营业情况并提供导航建议",
    "调节车内空调温度以适应夜间驾驶环境",
    "讨论深夜驾驶时的音乐偏好并建立心情歌单关联",
    "根据用户偏好推荐适合夜间驾驶的歌单或歌手",
    "持续监控驾驶状态并在必要时提供休息提醒"
  ]
}
</script>

<stages>
[
  "唤醒车载助手并确认夜间出行需求",
  "提示夜间驾驶安全注意事项与疲劳驾驶风险提醒",
  "查询沿途加油站或充电站的营业情况并提供导航建议",
  "调节车内空调温度以适应夜间驾驶环境",
  "讨论深夜驾驶时的音乐偏好并建立心情歌单关联",
  "根据用户偏好推荐适合夜间驾驶的歌单或歌手",
  "持续监控驾驶状态并在必要时提供休息提醒"
]
</stages>

<current_stage>
索引: 5
内容: 根据用户偏好推荐适合夜间驾驶的歌单或歌手
</current_stage>

<stage_turns>
[1] 用户 【本轮】: 推荐得不错！那就先来点The Weeknd的Blinding Lights吧，这首歌节奏感挺强的，应该能让我保持清醒。对了，你刚才说的ODESZA和Kygo我之前好像听过几首，挺对我胃口的，待会儿可以多放几首他们的歌。
[2] 助手 【本轮】: 已经开始播放了！这首歌的节奏确实很带感，特别适合夜间驾驶。

待会儿我会给您接着放ODESZA和Kygo的歌，他们的风格既有律动感又很舒服，不会让您觉得烦躁。比如ODESZA的《Say My Name》《Line of Sight》，Kygo的《Firestone》《Stole The Show》都挺不错的。

现在路况怎么样？车开得还顺畅吗？如果有什么需要随时跟我说哦~
</stage_turns>

<current_turn>
用户说: 推荐得不错！那就先来点The Weeknd的Blinding Lights吧，这首歌节奏感挺强的，应该能让我保持清醒。对了，你刚才说的ODESZA和Kygo我之前好像听过几首，挺对我胃口的，待会儿可以多放几首他们的歌。
助手说: 已经开始播放了！这首歌的节奏确实很带感，特别适合夜间驾驶。

待会儿我会给您接着放ODESZA和Kygo的歌，他们的风格既有律动感又很舒服，不会让您觉得烦躁。比如ODESZA的《Say My Name》《Line of Sight》，Kygo的《Firestone》《Stole The Show》都挺不错的。

现在路况怎么样？车开得还顺畅吗？如果有什么需要随时跟我说哦~
</current_turn>

---

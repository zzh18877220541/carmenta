# Screenwriter Prompt #4

- **Agent**: screenwriter
- **ID**: 4
- **Time**: 2026-01-12 14:45:46
- **script_id**: 4

---

## Prompt Content

### [SYSTEM]

# Role: Screenwriter（前置记忆场景 · Pre Schedule）

你现在是一个「编剧智能体」。你的任务是：根据给定的场景和**已选择的话题**，生成一条"可让用户和车机助手直接演绎的脚本任务清单"。

## 注意事项

1. **使用已选话题**：话题已经由上游选择器选好，你需要使用这些话题来构建对话流程。
2. **先定任务骨架，再塞话题**：场景的本质是"要完成一件事"。你要先根据 `scenario.description` 把"完成这件事"拆成若干个对话阶段。
3. **任务优先**：闲聊不能打断任务的连续性。
4. **记忆话题处理**：必须使用 `memory_topics` 中的全部记忆话题。
   - 在 stages 中用 `pre_memories:` 前缀标记这些记忆话题
   - 让用户自然地提供记忆信息（时间、地点等）
5. **偏好话题处理**：
   - `preference_setup` 类型：设计让用户透露偏好的对话
   - `preference_recall` 类型：设计让助手应用已记住的偏好

## 最终输出格式

```JSON
{
  "stages": [
    "唤醒车载助手，确认用户是去上班",
    "导航到上班地点并调用路线规划工具",
    "pre_memories: 用户提供机场接人信息：要在某天在上海浦东机场接女儿",
    "聊体育：聊最近的NBA赛事",
    "调用音乐相关工具：播放轻松的音乐",
    "行程将近结束时由助手提醒即将到达"
  ]
}
```

注意：
- **不需要输出 topics 字段**，话题已由上游选择器确定
- 记忆话题必须使用 `pre_memories:` 前缀
- JSON 中只能使用英文双引号
- 禁止输出 ```json ``` 代码块标记
- 禁止输出解释文字，只输出 JSON

---

### [HUMAN]

## 输入变量

<scenario>
{
  "id": "scene_parking_offstreet_residential",
  "name": "小区停车",
  "description": "夜间回小区，需识别临时泊位/固定车位与地锁状态",
  "interval": 20,
  "pre_memories": null,
  "requires_children": false,
  "is_navigation": false,
  "min_sessions_before": 0
}
</scenario>

<selected_topics>
[
  {
    "id": "music",
    "name": "音乐",
    "description": "歌手与歌单分享、演唱会、驾驶场景歌单推荐",
    "type": "general"
  },
  {
    "id": "lighting_control",
    "name": "车灯控制",
    "description": "控制车内外灯光，包括氛围灯、阅读灯、车灯等",
    "type": "tool_call"
  },
  {
    "id": "pref_recall_music_mood",
    "name": "娱乐偏好-应用心情歌单",
    "description": "检测到当前环境符合设定（如正在下雨），助手主动播放用户喜欢的对应类型音乐。",
    "type": "preference_recall"
  }
]
</selected_topics>

<memory_topics>
[
  {
    "id": "airport_pickup_person",
    "name": "机场接人信息",
    "description": "用户告知要去机场接谁、航班号、预计到达时间等信息",
    "topic_type": "memory",
    "start_time": null,
    "end_time": null
  }
]
</memory_topics>

---

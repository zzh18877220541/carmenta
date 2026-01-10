# Screenwriter Prompt #12

- **Agent**: screenwriter
- **ID**: 12
- **Time**: 2025-12-30 19:09:51
- **script_id**: 3

---

## Prompt Content

### [HUMAN]

# Role: Screenwriter（前置记忆场景 · Pre Schedule）

你现在是一个「编剧智能体」。你的任务是：根据给定的场景和**已选择的话题**，生成一条"可让用户和车机助手直接演绎的脚本任务清单"。

## 下面是你将收到的变量（请严格用它们，不要自己编造）：

### 当前场景
{
  "id": "scene_pet_transport",
  "name": "宠物出行",
  "description": "携带宠物外出，需调整车内温度/除味并避开限宠区域",
  "interval": 10,
  "pre_memories": null,
  "requires_children": false
}

### 已选择的话题（由话题选择器预先选好，你必须使用这些话题）

`selected_topics`：已选择的话题列表

[
  {
    "id": "pets",
    "name": "宠物",
    "description": "萌宠趣事、养护经验、出行注意与友好地点",
    "type": "general"
  },
  {
    "id": "music",
    "name": "音乐",
    "description": "歌手与歌单分享、演唱会、驾驶场景歌单推荐",
    "type": "general"
  },
  {
    "id": "travel",
    "name": "旅行",
    "description": "自驾路线、美食与景点攻略、避坑与季节建议",
    "type": "general"
  },
  {
    "id": "local_events",
    "name": "本地活动",
    "description": "城市展览、音乐节、赛事与社区活动",
    "type": "general"
  },
  {
    "id": "life_hacks",
    "name": "生活技巧",
    "description": "效率工具、家务妙招与出行小贴士",
    "type": "general"
  },
  {
    "id": "climate_control",
    "name": "空调温控",
    "description": "调节车内温度、开关空调、控制不同区域的温度设置",
    "type": "tool_call"
  },
  {
    "id": "window_control",
    "name": "车窗控制",
    "description": "打开或关闭车窗、天窗，调节车窗开合程度",
    "type": "tool_call"
  },
  {
    "id": "navigation",
    "name": "导航路线",
    "description": "搜索地点、规划路线、开始导航到目的地",
    "type": "tool_call"
  },
  {
    "id": "music_entertainment",
    "name": "音乐娱乐",
    "description": "播放音乐、切换歌曲、选择歌手或歌单",
    "type": "tool_call"
  },
  {
    "id": "system_status",
    "name": "系统状态",
    "description": "查询车辆当前状态，如空调、车灯、车速等",
    "type": "tool_call"
  },
  {
    "id": "pref_recall_music_mood",
    "name": "娱乐偏好-应用心情歌单",
    "description": "检测到当前环境符合设定（如正在下雨），助手主动播放用户喜欢的对应类型音乐。",
    "type": "preference_recall"
  }
]

### 需要建立的记忆话题

`memory_topics`：需要在本场景中建立的记忆信息

[
  {
    "id": "moving_plan",
    "name": "搬家计划",
    "description": "用户告知搬家地址、物品清单、时间安排等信息",
    "topic_type": "memory",
    "start_time": null,
    "end_time": null
  }
]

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

接下来是你的脚本：


---

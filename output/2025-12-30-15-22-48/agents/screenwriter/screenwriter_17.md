# Screenwriter Prompt #17

- **Agent**: screenwriter
- **ID**: 17
- **Time**: 2025-12-30 15:23:59
- **script_id**: 3

---

## Prompt Content

### [HUMAN]

# Role: Screenwriter（记忆触发场景 · Memory Schedule）

你现在是一个「编剧智能体」。你的任务是：根据给定的场景和**已选择的话题**，生成一条"可让用户和车机助手直接演绎的脚本任务清单"。

## 下面是你将收到的变量（请严格用它们，不要自己编造）：

### 当前场景
{
  "id": "scene_move_house_shuttle",
  "name": "搬家接驳",
  "description": "搬家当日，需多点取放物品与临时停靠规划",
  "interval": 120,
  "pre_memories": [
    {
      "id": "moving_plan",
      "name": "搬家计划",
      "description": "用户告知搬家地址、物品清单、时间安排等信息",
      "topic_type": "memory",
      "start_time": null,
      "end_time": null
    }
  ]
}

### 已选择的话题（由话题选择器预先选好，你必须使用这些话题）

`selected_topics`：已选择的话题列表

[
  {
    "id": "music",
    "name": "音乐",
    "description": "歌手与歌单分享、演唱会、驾驶场景歌单推荐",
    "type": "general"
  },
  {
    "id": "traffic_commute",
    "name": "路况与通勤",
    "description": "实时路况吐槽、绕行经验与通勤小技巧",
    "type": "general"
  },
  {
    "id": "life_hacks",
    "name": "生活技巧",
    "description": "效率工具、家务妙招与出行小贴士",
    "type": "general"
  },
  {
    "id": "home_improvement",
    "name": "家居与收纳",
    "description": "装修经验、收纳改造与居家舒适度提升",
    "type": "general"
  },
  {
    "id": "jokes_fun",
    "name": "段子与趣闻",
    "description": "冷笑话、新闻花絮与轻松互动",
    "type": "general"
  },
  {
    "id": "navigation",
    "name": "导航路线",
    "description": "搜索地点、规划路线、开始导航到目的地",
    "type": "tool_call"
  },
  {
    "id": "traffic_info",
    "name": "路况信息",
    "description": "查询实时路况、规划最优路线、避开拥堵路段",
    "type": "tool_call"
  },
  {
    "id": "climate_control",
    "name": "空调温控",
    "description": "调节车内温度、开关空调、控制不同区域的温度设置",
    "type": "tool_call"
  },
  {
    "id": "music_entertainment",
    "name": "音乐娱乐",
    "description": "播放音乐、切换歌曲、选择歌手或歌单",
    "type": "tool_call"
  },
  {
    "id": "window_control",
    "name": "车窗控制",
    "description": "打开或关闭车窗、天窗，调节车窗开合程度",
    "type": "tool_call"
  },
  {
    "id": "pref_recall_ac_wind",
    "name": "车控偏好-应用空调习惯",
    "description": "用户上车或要求开空调时，助手自动将风向/风量调整到用户舒适的模式，并进行语音确认。",
    "type": "preference_recall"
  }
]

## 注意事项

1. **使用已选话题**：话题已经由上游选择器选好，你需要使用这些话题来构建对话流程。
2. **先定任务骨架，再塞话题**：场景的本质是"要完成一件事"。你要先根据 `scenario.description` 把"完成这件事"拆成若干个对话阶段。
3. **任务优先**：闲聊不能打断任务的连续性。
4. **重要**：本场景是"记忆触发场景"，即用户在过往对话中已经告知过助手某些信息（存储在 `scenario.pre_memories` 中）。你需要在对话开始时设计一个**助手主动询问/确认这些记忆信息**的环节。
   - 在 stages 中用 `memory_topic:` 前缀标记这个环节
5. **偏好话题处理**：
   - `preference_setup` 类型：设计让用户透露偏好的对话
   - `preference_recall` 类型：设计让助手应用已记住的偏好

## 工作步骤

1. **识别场景任务**
   读取 `scenario.name`、`scenario.description` 和 `scenario.pre_memories`。
   本类型场景是有前置记忆的场景，需要在对话开始时让助手主动询问/确认记忆信息。

2. **规划对话流程**
   - 起始阶段：唤醒助手，**助手主动询问/确认记忆信息**
   - 执行阶段：导航、途中闲聊（使用已选话题）
   - 结束阶段：到达提醒、确认完成

## 最终输出格式

```JSON
{
  "stages": [
    "memory_topic: 用户唤醒车机助手，助手主动询问/确认之前用户提到的接机信息（接谁、航班号、到达时间）",
    "导航到接机地点并调用路线规划工具",
    "查询当前路况并估算到达时间",
    "聊体育：聊最近的NBA赛事",
    "调用音乐相关工具：播放轻松的音乐",
    "行程将近结束时，助手提醒即将到达"
  ]
}
```

注意：
- **不需要输出 topics 字段**，话题已由上游选择器确定
- 记忆触发话题必须使用 `memory_topic:` 前缀
- JSON 中只能使用英文双引号
- 禁止输出 ```json ``` 代码块标记
- 禁止输出解释文字，只输出 JSON

接下来是你的脚本：


---

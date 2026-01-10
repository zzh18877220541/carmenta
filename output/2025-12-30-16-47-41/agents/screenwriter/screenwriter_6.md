# Screenwriter Prompt #6

- **Agent**: screenwriter
- **ID**: 6
- **Time**: 2025-12-30 16:49:31
- **script_id**: 1

---

## Prompt Content

### [HUMAN]

# Role: Screenwriter（记忆触发场景 · Memory Schedule）

你现在是一个「编剧智能体」。你的任务是：根据给定的场景和**已选择的话题**，生成一条"可让用户和车机助手直接演绎的脚本任务清单"。

## 下面是你将收到的变量（请严格用它们，不要自己编造）：

### 当前场景
{
  "id": "scene_dropoff_airport_departure",
  "name": "送人-机场出发",
  "description": "送家人去机场，需估算路况与安检所需时间，提醒提前出发",
  "interval": 50,
  "pre_memories": [
    {
      "id": "airport_dropoff_person",
      "name": "机场送人信息",
      "description": "用户告知要送谁去机场、航班号、起飞时间等信息",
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
    "id": "travel",
    "name": "旅行",
    "description": "自驾路线、美食与景点攻略、避坑与季节建议",
    "type": "general"
  },
  {
    "id": "traffic_commute",
    "name": "路况与通勤",
    "description": "实时路况吐槽、绕行经验与通勤小技巧",
    "type": "general"
  },
  {
    "id": "weather",
    "name": "天气",
    "description": "当天天气体感、出行穿搭与极端天气注意",
    "type": "general"
  },
  {
    "id": "local_events",
    "name": "本地活动",
    "description": "城市展览、音乐节、赛事与社区活动",
    "type": "general"
  },
  {
    "id": "podcasts",
    "name": "播客",
    "description": "通勤可听节目推荐、主播与选题讨论",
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
    "id": "weather_query",
    "name": "天气查询",
    "description": "查询当前天气、未来天气预报、24小时天气变化",
    "type": "tool_call"
  },
  {
    "id": "music_entertainment",
    "name": "音乐娱乐",
    "description": "播放音乐、切换歌曲、选择歌手或歌单",
    "type": "tool_call"
  },
  {
    "id": "schedule_management",
    "name": "日程管理",
    "description": "添加会议、约会、提醒等日程安排，查询和管理个人日程",
    "type": "tool_call"
  },
  {
    "id": "pref_recall_route",
    "name": "导航偏好-应用路线喜好",
    "description": "用户发起导航指令，助手在规划路线时明确告知已根据偏好避开了用户不喜欢的路段。",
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

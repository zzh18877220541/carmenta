# Screenwriter Prompt #11

- **Agent**: screenwriter
- **ID**: 11
- **Time**: 2025-12-30 18:01:57
- **script_id**: 3

---

## Prompt Content

### [HUMAN]

# Role: Screenwriter（前置记忆场景 · Pre Schedule）

你现在是一个「编剧智能体」。你的任务是：根据给定的场景和**已选择的话题**，生成一条"可让用户和车机助手直接演绎的脚本任务清单"。

## 下面是你将收到的变量（请严格用它们，不要自己编造）：

### 当前场景
{
  "id": "scene_commute_morning",
  "name": "早高峰通勤",
  "description": "早上通勤，需避堵与车内环境（空调/音乐）一键优化",
  "interval": 60,
  "pre_memories": null
}

### 已选择的话题（由话题选择器预先选好，你必须使用这些话题）

`selected_topics`：已选择的话题列表

[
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
    "id": "podcasts",
    "name": "播客",
    "description": "通勤可听节目推荐、主播与选题讨论",
    "type": "general"
  },
  {
    "id": "career",
    "name": "职业与职场",
    "description": "求职面试、办公效率、团队协作与成长路径",
    "type": "general"
  },
  {
    "id": "mindfulness",
    "name": "心理与情绪",
    "description": "压力管理、专注练习与通勤放松法",
    "type": "general"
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
    "id": "navigation",
    "name": "导航路线",
    "description": "搜索地点、规划路线、开始导航到目的地",
    "type": "tool_call"
  },
  {
    "id": "schedule_management",
    "name": "日程管理",
    "description": "添加会议、约会、提醒等日程安排，查询和管理个人日程",
    "type": "tool_call"
  },
  {
    "id": "pref_recall_temp_feeling",
    "name": "环境偏好-应用温度体感",
    "description": "开启空调时，助手直接设定为用户舒适的特定温度范围，避免过冷或过热。",
    "type": "preference_recall"
  }
]

### 需要建立的记忆话题

`memory_topics`：需要在本场景中建立的记忆信息

[
  {
    "id": "hospital_appointment",
    "name": "就诊预约信息",
    "description": "用户告知就诊预约时间、科室、医生等信息",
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

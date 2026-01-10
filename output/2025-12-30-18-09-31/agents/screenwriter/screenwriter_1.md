# Screenwriter Prompt #1

- **Agent**: screenwriter
- **ID**: 1
- **Time**: 2025-12-30 18:09:41
- **script_id**: 1

---

## Prompt Content

### [HUMAN]

# Role: Screenwriter（前置记忆场景 · Pre Schedule）

你现在是一个「编剧智能体」。你的任务是：根据给定的场景和**已选择的话题**，生成一条"可让用户和车机助手直接演绎的脚本任务清单"。

## 下面是你将收到的变量（请严格用它们，不要自己编造）：

### 当前场景
{
  "id": "scene_kid_activity_dropoff",
  "name": "少儿培训班送达",
  "description": "送孩子去培训班，需识别楼栋入口与上下车安全区",
  "interval": 30,
  "pre_memories": null
}

### 已选择的话题（由话题选择器预先选好，你必须使用这些话题）

`selected_topics`：已选择的话题列表

[
  {
    "id": "parenting",
    "name": "亲子与教育",
    "description": "接送孩子、学习方法、成长话题与亲子活动",
    "type": "general"
  },
  {
    "id": "music",
    "name": "音乐",
    "description": "歌手与歌单分享、演唱会、驾驶场景歌单推荐",
    "type": "general"
  },
  {
    "id": "jokes_fun",
    "name": "段子与趣闻",
    "description": "冷笑话、新闻花絮与轻松互动",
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
    "id": "navigation",
    "name": "导航路线",
    "description": "搜索地点、规划路线、开始导航到目的地",
    "type": "tool_call"
  },
  {
    "id": "vehicle_security",
    "name": "车辆安全",
    "description": "控制车锁、儿童锁等安全功能",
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
    "id": "location_query",
    "name": "位置查询",
    "description": "查询当前位置、搜索附近地点、获取地址信息",
    "type": "tool_call"
  },
  {
    "id": "pref_setup_parking_type",
    "name": "驾驶偏好-建立停车习惯",
    "description": "用户抱怨停车难点（如：车太大不停立体车库、只要地面车位、怕晒只要地下车库）。",
    "type": "preference_setup"
  }
]

### 需要建立的记忆话题

`memory_topics`：需要在本场景中建立的记忆信息

[
  {
    "id": "holiday_return_plan",
    "name": "假期返程计划",
    "description": "用户告知返程时间、目的地、是否需要错峰等信息",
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

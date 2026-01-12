# Screenwriter Prompt #9

- **Agent**: screenwriter
- **ID**: 9
- **Time**: 2026-01-12 14:46:57
- **script_id**: 9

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
  "id": "scene_cinema_parking",
  "name": "影院周边停车",
  "description": "临时起意去看电影，需寻找电影院附近步行距离最近的停车场",
  "interval": 25,
  "pre_memories": null,
  "requires_children": false,
  "is_navigation": false,
  "min_sessions_before": 0
}
</scenario>

<selected_topics>
[
  {
    "id": "movies",
    "name": "电影",
    "description": "新片口碑、经典回顾、类型片安利与观后感",
    "type": "general"
  },
  {
    "id": "location_query",
    "name": "位置查询",
    "description": "查询当前位置、搜索附近地点、获取地址信息",
    "type": "tool_call"
  },
  {
    "id": "pref_recall_parking_type",
    "name": "驾驶偏好-应用停车习惯",
    "description": "到达目的地寻找停车场时，助手优先筛选符合用户类型偏好（地面/地下/非立体）的停车场。",
    "type": "preference_recall"
  }
]
</selected_topics>

<memory_topics>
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
</memory_topics>

---

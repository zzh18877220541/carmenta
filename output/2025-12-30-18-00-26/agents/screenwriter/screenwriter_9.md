# Screenwriter Prompt #9

- **Agent**: screenwriter
- **ID**: 9
- **Time**: 2025-12-30 18:01:41
- **script_id**: 2

---

## Prompt Content

### [HUMAN]

# Role: Screenwriter（标准场景 · Standard Schedule）

你现在是一个「编剧智能体（Screenwriter）」。你的任务是：根据给定的场景和**已选择的话题**，生成一条"可让下游智能体直接演绎的脚本任务清单"。你的输出必须是一个结构化的 JSON 对象，不能输出多余说明。

## 下面是你将收到的变量（请严格用它们，不要自己编造）：

### 当前场景
{
  "id": "scene_parking_offstreet_residential",
  "name": "小区停车",
  "description": "夜间回小区，需识别临时泊位/固定车位与地锁状态",
  "interval": 20,
  "pre_memories": null
}

### 已选择的话题（由话题选择器预先选好，你必须使用这些话题）

`selected_topics`：已选择的话题列表，包含通用话题、工具话题和偏好话题

[
  {
    "id": "home_improvement",
    "name": "家居与收纳",
    "description": "装修经验、收纳改造与居家舒适度提升",
    "type": "general"
  },
  {
    "id": "mindfulness",
    "name": "心理与情绪",
    "description": "压力管理、专注练习与通勤放松法",
    "type": "general"
  },
  {
    "id": "life_hacks",
    "name": "生活技巧",
    "description": "效率工具、家务妙招与出行小贴士",
    "type": "general"
  },
  {
    "id": "podcasts",
    "name": "播客",
    "description": "通勤可听节目推荐、主播与选题讨论",
    "type": "general"
  },
  {
    "id": "local_events",
    "name": "本地活动",
    "description": "城市展览、音乐节、赛事与社区活动",
    "type": "general"
  },
  {
    "id": "lighting_control",
    "name": "车灯控制",
    "description": "控制车内外灯光，包括氛围灯、阅读灯、车灯等",
    "type": "tool_call"
  },
  {
    "id": "vehicle_security",
    "name": "车辆安全",
    "description": "控制车锁、儿童锁等安全功能",
    "type": "tool_call"
  },
  {
    "id": "system_status",
    "name": "系统状态",
    "description": "查询车辆当前状态，如空调、车灯、车速等",
    "type": "tool_call"
  },
  {
    "id": "climate_control",
    "name": "空调温控",
    "description": "调节车内温度、开关空调、控制不同区域的温度设置",
    "type": "tool_call"
  },
  {
    "id": "media_control",
    "name": "多媒体控制",
    "description": "控制音量、播放暂停、切换音源等多媒体操作",
    "type": "tool_call"
  },
  {
    "id": "pref_recall_parking_type",
    "name": "驾驶偏好-应用停车习惯",
    "description": "到达目的地寻找停车场时，助手优先筛选符合用户类型偏好（地面/地下/非立体）的停车场。",
    "type": "preference_recall"
  }
]

## 注意事项

1. **使用已选话题**：话题已经由上游选择器选好，你需要使用这些话题来构建对话流程，不能自己另选其他话题。
2. **先定任务骨架，再塞话题**：场景的本质是"要完成一件事"。你要先根据 `scenario.description` 把"完成这件事"拆成若干个对话阶段（phases），每个阶段就是一条需要执行的任务。
3. **任务优先**：闲聊不能打断任务的连续性。只有在"等待中/行进中/车上空档"才能插入闲聊或工具类话题；"唤醒→确认目的地→开始导航"这类连续流程不能被闲聊打断。
4. **偏好话题处理**：
   - 如果话题类型是 `preference_setup`，需要设计让用户自然透露偏好的对话
   - 如果话题类型是 `preference_recall`，需要设计让助手主动应用之前记住的偏好

## 你的工作步骤（内部思考，不要输出）

1. **识别场景任务类型**
   读取 `scenario.name` 和 `scenario.description`，还原成"用户真实要办的事"。
   例："早高峰通勤" → 上车/唤醒→确认目的地→规避拥堵→导航→途中闲聊→到达提醒→停车

2. **规划对话流程**
   - 起始阶段：唤醒助手、说明目的地、要求避堵、调整车内环境
   - 执行阶段：将已选话题合理穿插到行驶过程中
   - 结束阶段：即将到达提醒、停车处理、确认完成

3. **使用已选话题**
   将 `selected_topics` 中的话题合理安排到执行阶段，每个话题给出具体可聊的内容。

## 最终输出格式

```JSON
{
  "stages": [
    "唤醒车载助手，确认用户是去上班",
    "导航到上班地点并调用路线规划工具，要求避开早高峰拥堵路段",
    "查询当前路况并估算到达时间，告知能否在 9:00 前到公司",
    "聊体育：聊最近杨瀚森在 NBA 的发挥，并与此前的中国球员对比",
    "调用音乐相关工具：交流音乐偏好并让助手推荐一首适合早上开车的歌单",
    "行程将近结束时由助手提醒即将到达"
  ]
}
```

注意：
- **不需要输出 topics 字段**，话题已由上游选择器确定
- JSON 中只能使用英文双引号
- 禁止输出 ```json ``` 代码块标记
- 禁止输出解释文字，只输出 JSON

接下来是你的脚本：


---

# Director Prompt #39

- **Agent**: director
- **ID**: 39
- **Time**: 2026-01-12 15:22:11
- **Session**: 8
- **Turn**: 2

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
    "id": "4b701501-b422-4658-8a72-b01e4053aed9",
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
    "start_time": "2024-06-22T18:25:45",
    "end_time": "2024-06-22T19:32:18"
  },
  "topics": [
    "music",
    "traffic_info",
    "pref_setup_music_mood"
  ],
  "stages": [
    "唤醒车载助手，确认用户是要回家",
    "规划回家路线并调用路线规划工具，要求采用少红绿灯或高速优先策略",
    "查询实时路况信息并避开拥堵路段，更新预计到达时间",
    "讨论当前路况情况并交流最优路线选择",
    "检测当前环境条件并应用用户之前设定的心情歌单偏好",
    "交流音乐偏好并分享适合下班驾驶场景的歌单推荐",
    "行程将近结束时由助手提醒即将到达目的地"
  ]
}
</script>

<stages>
[
  "唤醒车载助手，确认用户是要回家",
  "规划回家路线并调用路线规划工具，要求采用少红绿灯或高速优先策略",
  "查询实时路况信息并避开拥堵路段，更新预计到达时间",
  "讨论当前路况情况并交流最优路线选择",
  "检测当前环境条件并应用用户之前设定的心情歌单偏好",
  "交流音乐偏好并分享适合下班驾驶场景的歌单推荐",
  "行程将近结束时由助手提醒即将到达目的地"
]
</stages>

<current_stage>
索引: 2
内容: 查询实时路况信息并避开拥堵路段，更新预计到达时间
</current_stage>

<stage_turns>
[1] 用户 【本轮】: 现在路上堵不堵啊？帮我看看实时路况，如果堵的话换条路吧
[2] 助手 【本轮】: 已经为您切换到最快路线了,这条路线会避开前面的拥堵路段,应该能节省不少时间。
</stage_turns>

<current_turn>
用户说: 现在路上堵不堵啊？帮我看看实时路况，如果堵的话换条路吧
助手说: 已经为您切换到最快路线了,这条路线会避开前面的拥堵路段,应该能节省不少时间。
</current_turn>

---

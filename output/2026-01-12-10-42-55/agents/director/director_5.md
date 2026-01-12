# Director Prompt #5

- **Agent**: director
- **ID**: 5
- **Time**: 2026-01-12 10:46:27
- **Session**: 1
- **Turn**: 5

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
    "id": "6432a6f3-6bd5-4c28-86f4-5a4232e89320",
    "schedule_type": "standard",
    "scenario": {
      "id": "scene_courier_station_pickup",
      "name": "驿站临时取件",
      "description": "下班顺路去快递点取大件包裹，需寻找最近的临停点或后备箱开启准备",
      "interval": 15,
      "pre_memories": null,
      "requires_children": false,
      "is_navigation": false,
      "min_sessions_before": 0
    },
    "start_time": "2024-06-15T18:20:35",
    "end_time": "2024-06-15T18:35:42"
  },
  "topics": [
    "music",
    "location_query"
  ],
  "stages": [
    "唤醒车载助手并确认需要前往快递驿站取件",
    "查询当前位置并搜索最近的快递驿站及临时停车点",
    "导航至目标快递驿站并提供临时停车建议",
    "交流音乐偏好并推荐适合下班驾驶场景的歌单",
    "到达驿站附近时提醒准备开启后备箱并确认取件流程",
    "完成取件后确认行程结束"
  ]
}
</script>

<stages>
[
  "唤醒车载助手并确认需要前往快递驿站取件",
  "查询当前位置并搜索最近的快递驿站及临时停车点",
  "导航至目标快递驿站并提供临时停车建议",
  "交流音乐偏好并推荐适合下班驾驶场景的歌单",
  "到达驿站附近时提醒准备开启后备箱并确认取件流程",
  "完成取件后确认行程结束"
]
</stages>

<current_stage>
索引: 4
内容: 到达驿站附近时提醒准备开启后备箱并确认取件流程
</current_stage>

<stage_turns>
[1] 用户 【本轮】: 好的，麻烦你导航一下，我现在就过去。
[2] 助手 【本轮】: 好的，已经为您开启导航了！跟着导航指引就能到地下停车场。

到了之后记得：
1. 后备箱已经打开了，取完快递直接放进去就行
2. 菜鸟驿站在负1层，应该离停车场很近

祝您顺利取件！
</stage_turns>

<current_turn>
用户说: 好的，麻烦你导航一下，我现在就过去。
助手说: 好的，已经为您开启导航了！跟着导航指引就能到地下停车场。

到了之后记得：
1. 后备箱已经打开了，取完快递直接放进去就行
2. 菜鸟驿站在负1层，应该离停车场很近

祝您顺利取件！
</current_turn>

---

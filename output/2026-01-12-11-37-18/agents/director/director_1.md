# Director Prompt #1

- **Agent**: director
- **ID**: 1
- **Time**: 2026-01-12 11:37:52
- **Session**: 1
- **Turn**: 1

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
    "id": "30ed35e3-b1de-439b-999d-40fc1c70b291",
    "schedule_type": "standard",
    "scenario": {
      "id": "scene_food_pickup_takeout",
      "name": "外卖自取",
      "description": "去门店自取餐品，需门店短停点与取餐时间同步",
      "interval": 20,
      "pre_memories": null,
      "requires_children": false,
      "is_navigation": false,
      "min_sessions_before": 0
    },
    "start_time": "2024-06-15T12:20:35",
    "end_time": "2024-06-15T12:45:15"
  },
  "topics": [
    "food",
    "music_entertainment",
    "pref_setup_bubble_tea"
  ],
  "stages": [
    "唤醒车载助手，确认用户需要前往餐厅自取外卖",
    "规划前往餐厅的路线并关注取餐时间同步问题",
    "讨论美食话题：交流餐厅特色菜品与地方小吃推荐",
    "处理饮食偏好建立：引导用户透露奶茶饮用习惯的具体配方",
    "调用音乐娱乐工具：播放适合驾驶氛围的音乐或歌单",
    "接近餐厅时进行到达提醒，协调停车与取餐时间同步"
  ]
}
</script>

<stages>
[
  "唤醒车载助手，确认用户需要前往餐厅自取外卖",
  "规划前往餐厅的路线并关注取餐时间同步问题",
  "讨论美食话题：交流餐厅特色菜品与地方小吃推荐",
  "处理饮食偏好建立：引导用户透露奶茶饮用习惯的具体配方",
  "调用音乐娱乐工具：播放适合驾驶氛围的音乐或歌单",
  "接近餐厅时进行到达提醒，协调停车与取餐时间同步"
]
</stages>

<current_stage>
索引: 0
内容: 唤醒车载助手，确认用户需要前往餐厅自取外卖
</current_stage>

<stage_turns>
[1] 用户 【本轮】: 面壁同学，我在外卖app上点了份午饭，想去店里自己取，你帮我导航过去吧。
[2] 助手 【本轮】: 好的，我来帮您导航到取餐地点。请问您订的是哪家餐厅呢？可以告诉我店铺名称或地址吗？
</stage_turns>

<current_turn>
用户说: 面壁同学，我在外卖app上点了份午饭，想去店里自己取，你帮我导航过去吧。
助手说: 好的，我来帮您导航到取餐地点。请问您订的是哪家餐厅呢？可以告诉我店铺名称或地址吗？
</current_turn>

---

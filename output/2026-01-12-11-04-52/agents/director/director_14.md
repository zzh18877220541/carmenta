# Director Prompt #14

- **Agent**: director
- **ID**: 14
- **Time**: 2026-01-12 11:18:46
- **Session**: 3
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
    "id": "f33d2ca5-9f28-4c3e-91c1-6768bec550ea",
    "schedule_type": "standard",
    "scenario": {
      "id": "scene_cinema_parking",
      "name": "影院周边停车",
      "description": "临时起意去看电影，需寻找电影院附近步行距离最近的停车场",
      "interval": 25,
      "pre_memories": null,
      "requires_children": false,
      "is_navigation": false,
      "min_sessions_before": 0
    },
    "start_time": "2024-06-17T20:15:28",
    "end_time": "2024-06-17T20:48:43"
  },
  "topics": [
    "movies",
    "navigation",
    "pref_setup_parking_type"
  ],
  "stages": [
    "唤醒车载助手，确认用户想要去看电影并需要寻找附近停车场",
    "调用导航工具搜索电影院位置并规划路线",
    "讨论停车偏好：了解用户对停车位的具体要求（地面/地下/立体车库等）",
    "调用停车搜索功能寻找电影院附近步行距离最近的合适停车场",
    "前往停车场途中讨论电影：交流近期上映新片口碑和观影选择建议",
    "到达停车场附近时进行最终确认和停车指引"
  ]
}
</script>

<stages>
[
  "唤醒车载助手，确认用户想要去看电影并需要寻找附近停车场",
  "调用导航工具搜索电影院位置并规划路线",
  "讨论停车偏好：了解用户对停车位的具体要求（地面/地下/立体车库等）",
  "调用停车搜索功能寻找电影院附近步行距离最近的合适停车场",
  "前往停车场途中讨论电影：交流近期上映新片口碑和观影选择建议",
  "到达停车场附近时进行最终确认和停车指引"
]
</stages>

<current_stage>
索引: 0
内容: 唤醒车载助手，确认用户想要去看电影并需要寻找附近停车场
</current_stage>

<stage_turns>
[1] 用户 【本轮】: 面壁同学，帮我查一下附近有什么电影院，顺便看看哪里有停车场
[2] 助手 【本轮】: 找到了！附近有个万达影城CBD店，就在建国路93号万达广场B座3层。而且楼下就有万达广场地下停车场，非常方便，下车走几步就到电影院了。

您是打算现在过去看电影吗？需要我帮您导航到那边吗？
</stage_turns>

<current_turn>
用户说: 面壁同学，帮我查一下附近有什么电影院，顺便看看哪里有停车场
助手说: 找到了！附近有个万达影城CBD店，就在建国路93号万达广场B座3层。而且楼下就有万达广场地下停车场，非常方便，下车走几步就到电影院了。

您是打算现在过去看电影吗？需要我帮您导航到那边吗？
</current_turn>

---

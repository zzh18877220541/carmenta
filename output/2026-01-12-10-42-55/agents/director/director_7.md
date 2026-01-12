# Director Prompt #7

- **Agent**: director
- **ID**: 7
- **Time**: 2026-01-12 10:47:58
- **Session**: 2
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
    "id": "cd2b53c9-4ee0-4e0f-8c6d-5b322f9ef96b",
    "schedule_type": "standard",
    "scenario": {
      "id": "scene_pharmacy_urgent",
      "name": "紧急药店购药",
      "description": "身体不适或家人急需药品，需寻找最近的24小时营业药房",
      "interval": 10,
      "pre_memories": null,
      "requires_children": false,
      "is_navigation": false,
      "min_sessions_before": 0
    },
    "start_time": "2024-06-16T21:15:28",
    "end_time": "2024-06-16T22:05:28"
  },
  "topics": [
    "health_fitness",
    "navigation",
    "pref_setup_temp_feeling"
  ],
  "stages": [
    "唤醒车载助手并确认紧急购药需求，说明需要寻找24小时营业药房",
    "调用导航工具搜索最近的24小时药房并规划最优路线",
    "讨论环境温度偏好设置，根据用户体感调整车内空调温度",
    "导航前往药房途中关注健康话题：讨论身体不适症状与日常健康管理建议",
    "确认预计到达时间并提醒药房营业状态",
    "即将到达药房时进行目的地提醒和停车指引"
  ]
}
</script>

<stages>
[
  "唤醒车载助手并确认紧急购药需求，说明需要寻找24小时营业药房",
  "调用导航工具搜索最近的24小时药房并规划最优路线",
  "讨论环境温度偏好设置，根据用户体感调整车内空调温度",
  "导航前往药房途中关注健康话题：讨论身体不适症状与日常健康管理建议",
  "确认预计到达时间并提醒药房营业状态",
  "即将到达药房时进行目的地提醒和停车指引"
]
</stages>

<current_stage>
索引: 1
内容: 调用导航工具搜索最近的24小时药房并规划最优路线
</current_stage>

<stage_turns>
[1] 用户 【本轮】: 我现在在家呢，就在武侯区科华中路这边。帮我找离家最近的吧，谢谢你！
[2] 助手 【本轮】: 好了，导航已经启动！泉源堂大药房科华中路店就在科华中路139号，我已经帮你规划了最快路线。头疼的话开车要注意安全，慢点开，一会儿就到了！
</stage_turns>

<current_turn>
用户说: 我现在在家呢，就在武侯区科华中路这边。帮我找离家最近的吧，谢谢你！
助手说: 好了，导航已经启动！泉源堂大药房科华中路店就在科华中路139号，我已经帮你规划了最快路线。头疼的话开车要注意安全，慢点开，一会儿就到了！
</current_turn>

---

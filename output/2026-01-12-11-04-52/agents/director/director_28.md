# Director Prompt #28

- **Agent**: director
- **ID**: 28
- **Time**: 2026-01-12 11:31:02
- **Session**: 5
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
    "id": "002d1e94-2b24-45a3-b1e2-42c31052e750",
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
    "start_time": "2024-06-19T21:15:34",
    "end_time": "2024-06-19T22:05:34"
  },
  "topics": [
    "health_fitness",
    "navigation"
  ],
  "stages": [
    "唤醒车载助手并说明需要紧急寻找24小时营业药房",
    "使用导航工具搜索最近的24小时药房并规划路线",
    "讨论健康与健身话题：了解用户不适症状并提供基础健康建议",
    "确认导航路线并开始前往药房的导航引导",
    "途中关注用户身体状况并提供必要的健康关怀",
    "到达药房附近时进行到达提醒和停车指引"
  ]
}
</script>

<stages>
[
  "唤醒车载助手并说明需要紧急寻找24小时营业药房",
  "使用导航工具搜索最近的24小时药房并规划路线",
  "讨论健康与健身话题：了解用户不适症状并提供基础健康建议",
  "确认导航路线并开始前往药房的导航引导",
  "途中关注用户身体状况并提供必要的健康关怀",
  "到达药房附近时进行到达提醒和停车指引"
]
</stages>

<current_stage>
索引: 0
内容: 唤醒车载助手并说明需要紧急寻找24小时营业药房
</current_stage>

<stage_turns>
[1] 用户 【本轮】: 面壁同学，在吗？我老婆突然发烧了，家里退烧药也没了，你帮我找一下附近还在营业的24小时药店吧，越近越好。
[2] 助手 【本轮】: 我帮您找到了离您最近的24小时药店：国大药房长寿路店，地址在上海市普陀区长寿路432号。需要我现在帮您导航过去吗？这样能最快到达买退烧药。
</stage_turns>

<current_turn>
用户说: 面壁同学，在吗？我老婆突然发烧了，家里退烧药也没了，你帮我找一下附近还在营业的24小时药店吧，越近越好。
助手说: 我帮您找到了离您最近的24小时药店：国大药房长寿路店，地址在上海市普陀区长寿路432号。需要我现在帮您导航过去吗？这样能最快到达买退烧药。
</current_turn>

---

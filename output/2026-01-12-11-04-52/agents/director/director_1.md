# Director Prompt #1

- **Agent**: director
- **ID**: 1
- **Time**: 2026-01-12 11:05:32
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
    "id": "3691ec4a-7daf-40e1-a806-150e67deb854",
    "schedule_type": "standard",
    "scenario": {
      "id": "scene_gas_station_refuel",
      "name": "加油站补给",
      "description": "油量预警（针对混动/燃油车），需寻找顺路且油价合适的加油站",
      "interval": 15,
      "pre_memories": null,
      "requires_children": false,
      "is_navigation": false,
      "min_sessions_before": 0
    },
    "start_time": "2024-06-15T10:23:45",
    "end_time": "2024-06-15T11:53:45"
  },
  "topics": [
    "cars_ev",
    "navigation",
    "pref_setup_gas_brand"
  ],
  "stages": [
    "车辆油量预警触发，助手主动提醒需要寻找加油站进行补给",
    "讨论用户对加油站品牌和油品规格的偏好要求，建立加油习惯设置",
    "调用导航工具搜索顺路且符合用户偏好的加油站，比较油价和距离",
    "确认最终加油站选择并规划前往路线，提供预计到达时间和所需油量",
    "行驶途中讨论汽车电动化趋势，对比燃油车与电动车的补能体验差异",
    "到达加油站前的最后确认和准备工作，完成加油补给任务"
  ]
}
</script>

<stages>
[
  "车辆油量预警触发，助手主动提醒需要寻找加油站进行补给",
  "讨论用户对加油站品牌和油品规格的偏好要求，建立加油习惯设置",
  "调用导航工具搜索顺路且符合用户偏好的加油站，比较油价和距离",
  "确认最终加油站选择并规划前往路线，提供预计到达时间和所需油量",
  "行驶途中讨论汽车电动化趋势，对比燃油车与电动车的补能体验差异",
  "到达加油站前的最后确认和准备工作，完成加油补给任务"
]
</stages>

<current_stage>
索引: 0
内容: 车辆油量预警触发，助手主动提醒需要寻找加油站进行补给
</current_stage>

<stage_turns>
[1] 用户 【本轮】: 面壁同学，仪表盘上油量警告灯亮了，帮我找找附近有没有顺路的加油站？
[2] 助手 【本轮】: 我帮您找到了附近的中国石化加油站，在西湖区西溪路550号，距离您比较近。您要现在就导航过去加油吗？
</stage_turns>

<current_turn>
用户说: 面壁同学，仪表盘上油量警告灯亮了，帮我找找附近有没有顺路的加油站？
助手说: 我帮您找到了附近的中国石化加油站，在西湖区西溪路550号，距离您比较近。您要现在就导航过去加油吗？
</current_turn>

---

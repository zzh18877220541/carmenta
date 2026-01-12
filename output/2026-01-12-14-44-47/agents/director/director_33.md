# Director Prompt #33

- **Agent**: director
- **ID**: 33
- **Time**: 2026-01-12 15:14:37
- **Session**: 6
- **Turn**: 8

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
    "id": "2a6b068c-9018-48b1-8103-c158231b371f",
    "schedule_type": "pre",
    "scenario": {
      "id": "scene_parking_offstreet_residential",
      "name": "小区停车",
      "description": "夜间回小区，需识别临时泊位/固定车位与地锁状态",
      "interval": 20,
      "pre_memories": null,
      "requires_children": false,
      "is_navigation": false,
      "min_sessions_before": 0
    },
    "start_time": "2024-06-20T21:15:42",
    "end_time": "2024-06-20T21:35:18"
  },
  "topics": [
    "home_improvement",
    "vehicle_security",
    "pref_setup_parking_type"
  ],
  "stages": [
    "唤醒车载助手，确认用户已进入小区需要停车",
    "调用车辆安全工具：检查车门锁和儿童锁状态",
    "pre_memories: 用户提到周末要去4S店试驾某车型的预约信息",
    "聊家居与收纳：讨论车内物品收纳和居家整理经验",
    "preference_setup: 用户透露停车偏好（如避免立体车库、偏好地面车位等）",
    "助手提供停车位识别和引导服务，确认地锁状态",
    "停车完成后提醒用户锁车并确认安全"
  ]
}
</script>

<stages>
[
  "唤醒车载助手，确认用户已进入小区需要停车",
  "调用车辆安全工具：检查车门锁和儿童锁状态",
  "pre_memories: 用户提到周末要去4S店试驾某车型的预约信息",
  "聊家居与收纳：讨论车内物品收纳和居家整理经验",
  "preference_setup: 用户透露停车偏好（如避免立体车库、偏好地面车位等）",
  "助手提供停车位识别和引导服务，确认地锁状态",
  "停车完成后提醒用户锁车并确认安全"
]
</stages>

<current_stage>
索引: 5
内容: 助手提供停车位识别和引导服务，确认地锁状态
</current_stage>

<stage_turns>
[1] 用户 【本轮】: 对，就是这个意思！你理解得很到位。以后就按这个顺序来，先找地面的，实在没有了再看地下的。今天晚上就是因为固定车位被占了才停地下的，平时我还是更喜欢停外面。好了，时间不早了，我先上楼了，晚安！
[2] 助手 【本轮】: 好的，明白了！以后帮您找车位就按这个优先级来。您慢走，注意安全！

对了，**别忘了明天（6月21日）晚上9点25分您要去滨江区滨盛路3888号小鹏汽车4S店试驾小鹏G9**，明天我会提前提醒您的。

晚安，祝您休息好！😊
</stage_turns>

<current_turn>
用户说: 对，就是这个意思！你理解得很到位。以后就按这个顺序来，先找地面的，实在没有了再看地下的。今天晚上就是因为固定车位被占了才停地下的，平时我还是更喜欢停外面。好了，时间不早了，我先上楼了，晚安！
助手说: 好的，明白了！以后帮您找车位就按这个优先级来。您慢走，注意安全！

对了，**别忘了明天（6月21日）晚上9点25分您要去滨江区滨盛路3888号小鹏汽车4S店试驾小鹏G9**，明天我会提前提醒您的。

晚安，祝您休息好！😊
</current_turn>

---

# Director Prompt #1

- **Agent**: director
- **ID**: 1
- **Time**: 2026-01-05 15:08:30
- **Session**: 8
- **Turn**: 1

---

## Prompt Content

### [HUMAN]

你是一位导演（Director），负责判断对话的阶段进度。

## 输入信息

### 完整剧本
```json
{
  "schedule": {
    "id": "328a1ca3-7ccf-4edf-959f-9aef04ffc6b4",
    "schedule_type": "navigation",
    "scenario": {
      "id": "scene_navigation_recall",
      "name": "导航记忆回溯",
      "description": "用户询问过去某个时间点去过的地方，助手基于导航历史回答。需要从历史会话的导航记录中获取真实地点。",
      "interval": 30,
      "pre_memories": null,
      "requires_children": false,
      "is_navigation": true,
      "min_sessions_before": 7
    },
    "start_time": "2024-06-20T08:37:42",
    "end_time": "2024-06-20T08:42:42"
  },
  "topics": [
    "career",
    "navigation",
    "pref_setup_charge_limit"
  ],
  "stages": [
    "唤醒车载助手并确认导航需求",
    "搜索用户上周访问过的充电站记录",
    "规划前往充电站的导航路线并开始引导",
    "讨论职业发展话题：职场充电与技能提升的重要性",
    "确认用户充电习惯偏好并记录电池保养设置",
    "提供到达提醒并结束导航流程"
  ]
}
```

### 剧本的所有阶段列表
```json
[
  "唤醒车载助手并确认导航需求",
  "搜索用户上周访问过的充电站记录",
  "规划前往充电站的导航路线并开始引导",
  "讨论职业发展话题：职场充电与技能提升的重要性",
  "确认用户充电习惯偏好并记录电池保养设置",
  "提供到达提醒并结束导航流程"
]
```

### 当前阶段
索引: 0
内容: 唤醒车载助手并确认导航需求

### 当前阶段的所有对话
[1] 用户 【本轮】: 面壁同学，你好
[2] 助手 【本轮】: 你好！我是面壁同学，很高兴为您服务。有什么可以帮您的吗？

### 本轮对话（最新一轮，需要重点判断）
用户说: 面壁同学，你好
助手说: 你好！我是面壁同学，很高兴为您服务。有什么可以帮您的吗？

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

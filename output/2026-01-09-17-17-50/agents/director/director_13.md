# Director Prompt #13

- **Agent**: director
- **ID**: 13
- **Time**: 2026-01-09 17:25:08
- **Session**: 3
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
    "id": "5ae96d2a-eb90-4917-ba9d-3ba7c5216935",
    "schedule_type": "pre",
    "scenario": {
      "id": "scene_carwash_detour",
      "name": "顺路洗车",
      "description": "路过洗车店，需评估排队时长与是否值得绕行",
      "interval": 15,
      "pre_memories": null,
      "requires_children": false,
      "is_navigation": false,
      "min_sessions_before": 0
    },
    "start_time": "2024-06-17T08:27:18",
    "end_time": "2024-06-17T08:42:18"
  },
  "topics": [
    "traffic_commute",
    "navigation",
    "pref_setup_route_avoid"
  ],
  "stages": [
    "唤醒车载助手，用户询问前方洗车店排队情况",
    "助手根据实时路况评估洗车店排队时长与绕行成本",
    "用户决定绕行洗车，助手启动导航到洗车店路线",
    "preference_recall: 助手告知已根据用户习惯避开拥堵路段",
    "pre_memories: 用户透露周末要去机场接家人，询问长途出行建议",
    "聊通勤技巧：分享避开早高峰的绕行经验",
    "导航途中助手提醒预计到达洗车店时间"
  ]
}
```

### 剧本的所有阶段列表
```json
[
  "唤醒车载助手，用户询问前方洗车店排队情况",
  "助手根据实时路况评估洗车店排队时长与绕行成本",
  "用户决定绕行洗车，助手启动导航到洗车店路线",
  "preference_recall: 助手告知已根据用户习惯避开拥堵路段",
  "pre_memories: 用户透露周末要去机场接家人，询问长途出行建议",
  "聊通勤技巧：分享避开早高峰的绕行经验",
  "导航途中助手提醒预计到达洗车店时间"
]
```

### 当前阶段
索引: 0
内容: 唤醒车载助手，用户询问前方洗车店排队情况

### 当前阶段的所有对话
[1] 用户 【本轮】: 面壁同学，帮我查一下前面这家洗车店现在排队情况怎么样？
[2] 助手 【本轮】: 好的，我需要确认一下您说的是前方哪家洗车店呢？可以告诉我具体名称或位置吗？

### 本轮对话（最新一轮，需要重点判断）
用户说: 面壁同学，帮我查一下前面这家洗车店现在排队情况怎么样？
助手说: 好的，我需要确认一下您说的是前方哪家洗车店呢？可以告诉我具体名称或位置吗？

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

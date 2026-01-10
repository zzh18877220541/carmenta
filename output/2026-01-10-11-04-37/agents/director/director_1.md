# Director Prompt #1

- **Agent**: director
- **ID**: 1
- **Time**: 2026-01-10 11:05:08
- **Session**: 1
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
    "id": "d8a1c631-e227-4103-b632-1b9ca13b4d1d",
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
    "start_time": "2024-06-15T17:42:35",
    "end_time": "2024-06-15T18:42:35"
  },
  "topics": [
    "music",
    "traffic_info",
    "pref_setup_music_mood"
  ],
  "stages": [
    "唤醒车载助手并确认目的地为家庭住址",
    "调用路线规划工具选择红绿灯最少或高速优先的回家路线",
    "查询实时路况信息并估算到达时间，告知拥堵路段情况",
    "讨论音乐偏好并建立特定心情下的歌单类型",
    "根据当前驾驶场景推荐合适的歌单并进行媒体播放操作",
    "行程接近结束时进行到达提醒及停车引导"
  ]
}
```

### 剧本的所有阶段列表
```json
[
  "唤醒车载助手并确认目的地为家庭住址",
  "调用路线规划工具选择红绿灯最少或高速优先的回家路线",
  "查询实时路况信息并估算到达时间，告知拥堵路段情况",
  "讨论音乐偏好并建立特定心情下的歌单类型",
  "根据当前驾驶场景推荐合适的歌单并进行媒体播放操作",
  "行程接近结束时进行到达提醒及停车引导"
]
```

### 当前阶段
索引: 0
内容: 唤醒车载助手并确认目的地为家庭住址

### 当前阶段的所有对话
[1] 用户 【本轮】: 面壁同学，带我回家
[2] 助手 【本轮】: 好的，请问您家的地址是？

### 本轮对话（最新一轮，需要重点判断）
用户说: 面壁同学，带我回家
助手说: 好的，请问您家的地址是？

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

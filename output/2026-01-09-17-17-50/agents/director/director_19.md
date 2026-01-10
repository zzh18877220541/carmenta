# Director Prompt #19

- **Agent**: director
- **ID**: 19
- **Time**: 2026-01-09 17:28:33
- **Session**: 4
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
    "id": "3c8e32a6-b858-4544-90d3-a0ae45dc04da",
    "schedule_type": "memory",
    "scenario": {
      "id": "scene_highway_long_trip",
      "name": "高速长途",
      "description": "跨城高速出行，需服务区规划与限速/施工提醒",
      "interval": 180,
      "pre_memories": [
        {
          "id": "long_trip_plan",
          "name": "长途出行计划",
          "description": "用户告知长途出行目的地、预计时间、同行人员等信息",
          "topic_type": "memory",
          "start_time": null,
          "end_time": null
        }
      ],
      "requires_children": false,
      "is_navigation": false,
      "min_sessions_before": 0
    },
    "start_time": "2024-06-18T06:42:18",
    "end_time": "2024-06-18T07:42:18"
  },
  "topics": [
    "music",
    "navigation",
    "pref_setup_route_avoid"
  ],
  "stages": [
    "memory_topic: 用户唤醒车机助手，助手主动确认之前提到的长途出行计划（目的地、预计时间、同行人员）",
    "调用导航路线工具：规划前往目的地的最佳路线",
    "preference_recall: 助手告知已根据用户偏好避开特定路段（如收费站或拥堵路段）",
    "途中聊音乐：推荐适合长途驾驶的歌单或分享歌手信息",
    "监控路况并提供限速/施工提醒，建议服务区休息点",
    "行程接近目的地时，助手提供到达时间预估和结束提醒"
  ]
}
```

### 剧本的所有阶段列表
```json
[
  "memory_topic: 用户唤醒车机助手，助手主动确认之前提到的长途出行计划（目的地、预计时间、同行人员）",
  "调用导航路线工具：规划前往目的地的最佳路线",
  "preference_recall: 助手告知已根据用户偏好避开特定路段（如收费站或拥堵路段）",
  "途中聊音乐：推荐适合长途驾驶的歌单或分享歌手信息",
  "监控路况并提供限速/施工提醒，建议服务区休息点",
  "行程接近目的地时，助手提供到达时间预估和结束提醒"
]
```

### 当前阶段
索引: 0
内容: memory_topic: 用户唤醒车机助手，助手主动确认之前提到的长途出行计划（目的地、预计时间、同行人员）

### 当前阶段的所有对话
[1] 用户 【本轮】: 面壁同学。
[2] 助手 【本轮】: 早上好！我记得您今天早上8点半要带儿子和老婆从家里出发去千岛湖游玩，另外9点还要去萧山机场T3航站楼接父母，他们坐CA1532航班从北京过来。现在快7点了，需要我帮您查看一下路况或者规划路线吗？

### 本轮对话（最新一轮，需要重点判断）
用户说: 面壁同学。
助手说: 早上好！我记得您今天早上8点半要带儿子和老婆从家里出发去千岛湖游玩，另外9点还要去萧山机场T3航站楼接父母，他们坐CA1532航班从北京过来。现在快7点了，需要我帮您查看一下路况或者规划路线吗？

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

# Director Prompt #10

- **Agent**: director
- **ID**: 10
- **Time**: 2026-01-12 14:51:36
- **Session**: 2
- **Turn**: 4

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
    "id": "7100c2ec-6e68-4aad-85f2-daeaa7724e01",
    "schedule_type": "standard",
    "scenario": {
      "id": "scene_new_area_exploration",
      "name": "陌生区域探索",
      "description": "驶入从未去过的城市区域，需介绍周边地标建筑或热门商圈",
      "interval": 20,
      "pre_memories": null,
      "requires_children": false,
      "is_navigation": false,
      "min_sessions_before": 0
    },
    "start_time": "2024-06-16T15:42:17",
    "end_time": "2024-06-16T17:02:17"
  },
  "topics": [
    "music",
    "location_query",
    "pref_setup_music_mood"
  ],
  "stages": [
    "唤醒车载助手，确认进入陌生区域并开启探索模式",
    "调用位置查询工具获取当前位置信息，并搜索周边热门地标与商圈",
    "介绍当前区域特色建筑与商业设施，提供周边探索建议",
    "根据当前环境检测结果，主动应用用户偏好的心情歌单并播放音乐",
    "讨论音乐偏好并推荐适合探索陌生区域时听的歌单",
    "持续提供周边地点查询服务，协助用户探索新区域"
  ]
}
</script>

<stages>
[
  "唤醒车载助手，确认进入陌生区域并开启探索模式",
  "调用位置查询工具获取当前位置信息，并搜索周边热门地标与商圈",
  "介绍当前区域特色建筑与商业设施，提供周边探索建议",
  "根据当前环境检测结果，主动应用用户偏好的心情歌单并播放音乐",
  "讨论音乐偏好并推荐适合探索陌生区域时听的歌单",
  "持续提供周边地点查询服务，协助用户探索新区域"
]
</stages>

<current_stage>
索引: 4
内容: 讨论音乐偏好并推荐适合探索陌生区域时听的歌单
</current_stage>

<stage_turns>
[1] 用户 【本轮】: 这个挺好听的，最近我开车总听流行或者电子的，你有没有适合这种探索新地方时候听的歌单推荐？感觉需要点新鲜感。
[2] 助手 【本轮】: 好主意！探索新地方确实需要点新鲜感。根据您喜欢流行和电子的风格，我给您推荐几个适合的歌单方向：

**探索主题歌单：**
- **「公路旅行」歌单**：混合了欧美indie pop和轻电子，像Imagine Dragons、OneRepublic这种，有探险感又不会太heavy
- **「City Pop」风格**：日系都市流行，轻松复古又时髦，特别适合在城市里穿梭的感觉

**或者按心情选：**
- **轻松探索**：可以试试Chill Pop歌单，像Lauv、LANY这些，旋律清新
- **活力探索**：试试Nu Disco或Future Bass，比如Daft Punk、Madeon，节奏感强但很有质感

您想试试哪种风格？我可以直接给您播放相应的歌单~
</stage_turns>

<current_turn>
用户说: 这个挺好听的，最近我开车总听流行或者电子的，你有没有适合这种探索新地方时候听的歌单推荐？感觉需要点新鲜感。
助手说: 好主意！探索新地方确实需要点新鲜感。根据您喜欢流行和电子的风格，我给您推荐几个适合的歌单方向：

**探索主题歌单：**
- **「公路旅行」歌单**：混合了欧美indie pop和轻电子，像Imagine Dragons、OneRepublic这种，有探险感又不会太heavy
- **「City Pop」风格**：日系都市流行，轻松复古又时髦，特别适合在城市里穿梭的感觉

**或者按心情选：**
- **轻松探索**：可以试试Chill Pop歌单，像Lauv、LANY这些，旋律清新
- **活力探索**：试试Nu Disco或Future Bass，比如Daft Punk、Madeon，节奏感强但很有质感

您想试试哪种风格？我可以直接给您播放相应的歌单~
</current_turn>

---

# Director Prompt #23

- **Agent**: director
- **ID**: 23
- **Time**: 2026-01-12 15:05:45
- **Session**: 5
- **Turn**: 5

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
    "id": "1447090c-e945-4743-8238-adc14d2677c8",
    "schedule_type": "memory",
    "scenario": {
      "id": "scene_pickup_airport_arrival",
      "name": "接人-机场到达",
      "description": "去机场接家人，需查询航班到达时间并规划最优到达口路线",
      "interval": 50,
      "pre_memories": [
        {
          "id": "airport_pickup_person",
          "name": "机场接人信息",
          "description": "用户告知要去机场接谁、航班号、预计到达时间等信息",
          "topic_type": "memory",
          "start_time": null,
          "end_time": null
        }
      ],
      "requires_children": false,
      "is_navigation": false,
      "min_sessions_before": 0
    },
    "start_time": "2024-06-19T20:28:17",
    "end_time": "2024-06-19T21:05:36"
  },
  "topics": [
    "music",
    "navigation",
    "pref_setup_music_mood"
  ],
  "stages": [
    "memory_topic: 用户唤醒车机助手，助手主动确认之前用户提到的接机信息（接谁、航班号、到达时间）",
    "调用导航工具：规划前往机场最优路线并开始导航",
    "查询航班实时到达状态和预计到达口信息",
    "应用娱乐偏好：根据当前天气或路况播放用户喜欢的对应心情音乐",
    "途中聊音乐：分享最近的演唱会信息或推荐驾驶歌单",
    "接近目的地时提醒用户即将到达，确认具体接机位置"
  ]
}
</script>

<stages>
[
  "memory_topic: 用户唤醒车机助手，助手主动确认之前用户提到的接机信息（接谁、航班号、到达时间）",
  "调用导航工具：规划前往机场最优路线并开始导航",
  "查询航班实时到达状态和预计到达口信息",
  "应用娱乐偏好：根据当前天气或路况播放用户喜欢的对应心情音乐",
  "途中聊音乐：分享最近的演唱会信息或推荐驾驶歌单",
  "接近目的地时提醒用户即将到达，确认具体接机位置"
]
</stages>

<current_stage>
索引: 4
内容: 途中聊音乐：分享最近的演唱会信息或推荐驾驶歌单
</current_stage>

<stage_turns>
[1] 用户 【本轮】: 对了，最近有什么好听的新歌吗？我平时工作太忙，都没怎么关注音乐圈的动态了。
[2] 助手 【本轮】: 最近新歌倒是不少！六月份有几首挺火的：

周杰伦刚发了新专辑的主打歌，还是他那个中国风加流行的味道；林俊杰也有新单曲，抒情风格的，很适合开车听。

欧美这边，The Weeknd和Dua Lipa都有新作品，节奏感都挺强的。如果您喜欢轻电子的话，Kygo最近也出了几首summer vibe的歌，阳光轻快那种感觉。

另外最近City Pop风格挺流行的，就是日系都市流行那种，复古又时髦，开车听也挺有感觉的。

您想听听哪个？我可以给您放放看。
</stage_turns>

<current_turn>
用户说: 对了，最近有什么好听的新歌吗？我平时工作太忙，都没怎么关注音乐圈的动态了。
助手说: 最近新歌倒是不少！六月份有几首挺火的：

周杰伦刚发了新专辑的主打歌，还是他那个中国风加流行的味道；林俊杰也有新单曲，抒情风格的，很适合开车听。

欧美这边，The Weeknd和Dua Lipa都有新作品，节奏感都挺强的。如果您喜欢轻电子的话，Kygo最近也出了几首summer vibe的歌，阳光轻快那种感觉。

另外最近City Pop风格挺流行的，就是日系都市流行那种，复古又时髦，开车听也挺有感觉的。

您想听听哪个？我可以给您放放看。
</current_turn>

---

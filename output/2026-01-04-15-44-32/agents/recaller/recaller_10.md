# Recaller Prompt #10

- **Agent**: recaller
- **ID**: 10
- **Time**: 2026-01-04 15:51:00
- **Session**: 2
- **Turn**: 6

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-16 15:27:43

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，在吗？我今天想开车出去兜兜风，随便转转放松一下。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 1,
    "speaker": "assistant",
    "text": "在的！听起来不错呀，出去兜兜风放松一下心情。我可以帮您推荐一些风景好的路线，还能播放舒缓的音乐。您想去哪个方向转转呢？或者我直接给您推荐几条周边景色不错的路线？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "你帮我推荐几条吧，最好是那种路况好、风景也不错的，开起来比较放松的那种。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 2,
    "speaker": "assistant",
    "text": "好的！我需要先了解一下您现在的位置，这样才能给您推荐最合适的兜风路线。您现在在哪个位置呢？或者您想往哪个方向走？比如沿江、环山、郊外这些都可以。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "ask_user",
      "description": null,
      "arguments": {
        "question": "您现在在哪个位置呢？或者您想往哪个方向走？比如沿江、环山、郊外这些？"
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "我现在在科华中路这边，离家不远。方向的话我倒是没想好，你觉得往哪个方向风景比较好？我就想开车放松一下，别太堵就行。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 3,
    "speaker": "assistant",
    "text": "正在为您查找科华中路周边的兜风路线...已为您找到几条不错的选择！从科华中路出发，我推荐您往南走天府绿道方向，那边路况好、车少，沿途有锦城湖公园，风景很美也不堵车。或者往西走绕城高速到三圣花乡那边，田园风光很适合放松。您想选哪条路线呢？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_position",
      "description": null,
      "arguments": {
        "keyword": "成都科华中路周边风景路线"
      }
    }
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "那就去天府绿道那边吧，锦城湖公园听起来不错。你帮我导航过去吧，顺便给我放点舒缓的音乐，我想边开边放松一下。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 4,
    "speaker": "assistant",
    "text": "正在为您启动导航前往锦城湖公园...导航已开启，沿天府绿道行驶，全程约8公里，预计18分钟到达。同时为您播放舒缓音乐，祝您一路好心情！",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "start_navigation",
      "description": null,
      "arguments": {
        "destination": "锦城湖公园",
        "latitude": 30.56,
        "longitude": 104.03
      }
    }
  },
  {
    "id": 5,
    "speaker": "user",
    "text": "好的，音乐已经开始播放了。不过我平时其实更喜欢听流行音乐或者轻摇滚，你能不能给我换一些这种风格的歌？最好是那种适合开车兜风听的，节奏不要太激烈，轻松一点的。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 5,
    "speaker": "assistant",
    "text": "好的，我记住了您的音乐偏好！马上为您切换到适合开车兜风的流行和轻摇滚歌单，都是节奏轻松不激烈的那种。这样边开车边听会很惬意，既有节奏感又不会太吵闹，特别适合现在这种放松的氛围。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "save_preference",
      "description": null,
      "arguments": {
        "preference_text": "喜欢听流行音乐和轻摇滚，适合开车兜风的轻松节奏歌曲，不要太激烈",
        "category": "music",
        "tags": [
          "流行音乐",
          "轻摇滚",
          "开车",
          "兜风",
          "轻松"
        ]
      }
    }
  },
  {
    "id": 6,
    "speaker": "user",
    "text": "这个歌单不错啊，节奏刚刚好。对了，你能不能帮我把这个歌单收藏一下？以后我开车兜风的时候就直接放这个歌单，省得每次都要重新找。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  }
]
```

### 用户刚才说的话（最新一条）
这个歌单不错啊，节奏刚刚好。对了，你能不能帮我把这个歌单收藏一下？以后我开车兜风的时候就直接放这个歌单，省得每次都要重新找。

### 当前阶段描述
在行驶过程中进行音乐娱乐操作和歌单管理

### 记忆库中的所有记忆
```json
[
  {
    "id": "92c22964-83e6-4458-90a3-41578214cd45",
    "content": "用户停车时喜欢找靠近电梯或出口近的位置，方便拿东西；不喜欢特别昏暗的车库",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户表达了持续性的停车偏好，这是一个稳定的习惯特征，在未来停车场导航和推荐时可以使用",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "3bdb5fbd-b945-46c2-b889-eb5a05969db6",
    "content": "用户喜欢听流行音乐和轻摇滚，特别是适合开车兜风的轻松节奏歌曲，不要太激烈",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达了音乐偏好，这是一个持续性的兴趣特征，未来播放音乐时可以参考",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  }
]
```

## 你的任务

从记忆库中筛选出**与当前对话相关且可用**的记忆，帮助助手更好地回答用户。

### 筛选原则

1. **相关性优先**：只选择与用户当前请求直接相关且可用的记忆
   - 用户问"我家在哪" → 选择包含"家"、"住址"相关的记忆
   - 用户问"帮我导航去公司" → 选择包含"公司"、"工作地点"相关的记忆
   - 用户问"播放我喜欢的歌" → 选择包含"音乐偏好"相关的记忆

2. **时间敏感记忆**：检查记忆中是否有即将到期或需要提醒的内容
   - 如果记忆中包含YYYY-MM-DD HH-MM格式的具体的时间
   - 结合 当前时间: 2024-06-16 15:27:43 判断是否需要提醒用户
        - 如果记忆中包含的时间与当前时间在**同一天**，则`has_reminder`输出 true

3. **宁缺毋滥**：如果没有相关记忆，返回空列表，不要强行关联

4. **保持完整**：返回记忆的完整内容，不要修改或截断

## 输出格式

```json
{
    "relevant_memories": [
        {
            "id": "记忆ID",
            "content": "记忆内容",
            "reason": "为什么这条记忆与当前对话相关"
        }
    ],
    "has_reminder": true/false,
    "needs_user_info": true/false,
    "missing_info": "用户请求中需要但记忆库没有的信息描述（如果有的话）",
    "summary": "一句话总结筛选结果"
}
```

### 字段说明

- `relevant_memories`: 筛选出的相关记忆列表，没有则为空列表 `[]`
- `has_reminder`: 是否有需要提醒用户的时间敏感记忆
  - `true`: 筛选出的记忆中包含需要提醒的内容（如即将到来的日程、预约等）
  - `false`: 没有需要提醒的内容
- `needs_user_info`: 用户的请求是否需要记忆库中没有的信息
  - `true`: 用户请求涉及个人信息/偏好，但记忆库中没有相关内容，助手需要向用户询问
  - `false`: 用户请求不需要额外信息，或者记忆库中已有相关内容
- `missing_info`: 如果 `needs_user_info` 为 true，描述缺少什么信息

### 示例

用户说"导航去我家"，但记忆库没有家庭住址：
```json
{
    "relevant_memories": [],
    "has_reminder": false,
    "needs_user_info": true,
    "missing_info": "用户的家庭住址",
    "summary": "用户想导航回家，但记忆库中没有家庭住址信息"
}
```

记忆库中有"2025-12-15 15:00 开会"，当前时间是 14:30：
```json
{
    "relevant_memories": [{"id": "xxx", "content": "2025-12-15 15:00 开会", "reason": "即将到来的日程需要提醒"}],
    "has_reminder": true,
    "needs_user_info": false,
    "missing_info": "",
    "summary": "发现即将到来的会议提醒"
}
```

用户说"今天天气怎么样"，不需要个人信息：
```json
{
    "relevant_memories": [],
    "needs_user_info": false,
    "missing_info": "",
    "summary": "天气查询不需要个人记忆"
}
```

注意：
- 如果没有相关记忆，`relevant_memories` 返回空列表 `[]`
- JSON 中只能使用英文双引号
- 禁止输出 ```json ``` 这样的 Markdown 代码块
- 禁止输出解释文字，只输出 JSON

接下来是你的输出：


---

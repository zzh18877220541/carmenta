# Recaller Prompt #6

- **Agent**: recaller
- **ID**: 6
- **Time**: 2026-01-10 11:59:58
- **Session**: 1
- **Turn**: 6

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-15 08:42:36

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，现在路面好滑啊，感觉有结冰",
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
    "text": "收到，路面结冰确实很危险。我建议您降低车速，保持安全车距，需要我帮您开启雪地模式吗？",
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
    "text": "好的，麻烦帮我开启一下。对了，这种路况需要装防滑链吗？我车上好像有，但不太确定什么时候该用",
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
    "text": "正在为您开启雪地模式...已开启，车辆已切换到雪地驾驶模式，系统会自动调整牵引力控制。关于防滑链，一般在积雪或结冰特别严重、车辆打滑明显的情况下才需要安装。如果只是薄冰或湿滑路面，开启雪地模式、降低车速就够了。您现在路面情况严重吗？如果积雪很厚或坡道打滑厉害，建议装上防滑链更安全。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "car_control",
      "description": null,
      "arguments": {
        "part": "drive_mode",
        "action": "set",
        "mode": "snow"
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "挡风玻璃起雾了，视线有点不太清楚，能帮我除一下雾吗？顺便把温度调高一点，车里有点冷",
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
    "text": "正在为您开启除霜除雾功能并调高温度...已开启，前挡风玻璃除雾已启动，同时已将空调温度调高，很快就会暖和起来，视线也会变清晰。冰雪天气记得保持安全车距哦。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "car_control",
      "description": null,
      "arguments": {
        "part": "airconditioner",
        "action": "set",
        "defrost": "on",
        "temperature": "increase"
      }
    }
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "谢谢，现在舒服多了。对了，这种天气开车有点紧张，能不能放点舒缓的音乐帮我放松一下？",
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
    "text": "好的，没问题。不过我想先了解一下，您平时喜欢听什么类型的舒缓音乐呢？比如轻音乐、古典乐、钢琴曲，或者有特别喜欢的歌手吗？这样我可以为您推荐更合适的音乐。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "ask_user",
      "description": null,
      "arguments": {
        "question": "您平时喜欢听什么类型的舒缓音乐呢？比如轻音乐、古典乐、钢琴曲，或者有特别喜欢的歌手吗？"
      }
    }
  },
  {
    "id": 5,
    "speaker": "user",
    "text": "我平时喜欢听轻音乐和民谣，像赵雷、陈粒那种，或者纯音乐也行。这种天气开车确实需要放松点，但也不能太催眠，你有什么推荐吗？",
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
    "text": "明白了，您喜欢赵雷、陈粒这种风格。考虑到现在是冰雪路况，我给您推荐一些舒缓但不会太催眠的民谣和轻音乐，既能帮您放松紧张情绪，又能保持适度的注意力。正在为您播放适合当前驾驶场景的音乐...已开始播放，音量已调到合适档位，祝您安全驾驶。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "music_play",
      "description": null,
      "arguments": {
        "genre": "轻音乐/民谣",
        "artist": "赵雷/陈粒",
        "mood": "舒缓放松"
      }
    }
  },
  {
    "id": 6,
    "speaker": "user",
    "text": "好的，那就按这个风格来吧。以后下雪天开车的时候，你能不能记住自动给我放这类音乐？每次都要说一遍还挺麻烦的",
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
好的，那就按这个风格来吧。以后下雪天开车的时候，你能不能记住自动给我放这类音乐？每次都要说一遍还挺麻烦的

### 当前阶段描述
根据冰雪路面行驶特点建立心情歌单偏好

### 记忆库中的所有记忆
```json
[
  {
    "id": "0cfdd304-b994-4305-9805-6b617ab7adea",
    "content": "用户在2024年6月15日遇到路面结冰情况",
    "retention_type": "episodic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是一个具体时间点发生的单一事件，记录用户遇到的路况情况，可能对后续安全提醒有参考价值",
      "time_normalized": false
    },
    "invalid_at": "2024-06-15T00:00:00",
    "vector": null
  },
  {
    "id": "7e09760c-71d0-44d9-8f51-073988fbcf4b",
    "content": "用户车上配有防滑链，但不确定使用时机",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是关于用户车辆配置的持续性信息，属于稳定的事实知识，未来在类似路况下可以提供针对性建议",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "f699b2ac-a144-4401-bafa-24b7cc5213cf",
    "content": "用户在2024年6月15日驾驶时遇到挡风玻璃起雾和车内温度低的问题",
    "retention_type": "episodic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是一个具体时间点发生的单一事件，记录用户在冰雪天气驾驶时遇到的具体问题，与已有的路面结冰情节记忆形成完整的事件链",
      "time_normalized": false
    },
    "invalid_at": "2024-06-15T00:00:00",
    "vector": null
  },
  {
    "id": "cdd75882-c3aa-4737-9294-e6669f6b0f75",
    "content": "用户在紧张的驾驶情况下（如恶劣天气）喜欢通过听舒缓音乐来放松",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户的一个持续性偏好，表明用户在特定驾驶场景下的放松方式，未来在类似情况下可以主动提供音乐建议",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "4dc8841e-65cf-484d-b721-70c9bce1f6a6",
    "content": "用户喜欢听轻音乐和民谣，喜欢的歌手包括赵雷、陈粒，也喜欢纯音乐",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户的音乐偏好，属于持续性的兴趣爱好，未来可以用于音乐推荐和个性化服务",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "3d8831d8-8c5e-4203-92fa-6318f613d644",
    "content": "用户在开车时偏好舒缓但不太催眠的音乐，需要在放松和保持注意力之间取得平衡",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户在驾驶场景下对音乐的具体要求，体现了安全意识，可以与已有的'紧张驾驶时听舒缓音乐'记忆形成补充，未来推荐音乐时需要考虑这个平衡点",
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
   - 结合 当前时间: 2024-06-15 08:42:36 判断是否需要提醒用户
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

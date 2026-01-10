# Recaller Prompt #11

- **Agent**: recaller
- **ID**: 11
- **Time**: 2025-12-30 16:29:11
- **Session**: 1
- **Turn**: 11

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-10 15:42:17

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，帮我导航到学校接孩子。",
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
    "text": "好的，我来帮您导航到学校接孩子。请问您要去的是哪个学校呢？我需要知道具体地址才能为您规划路线。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "ask_user",
      "description": null,
      "arguments": {
        "question": "请问您要去的是哪个学校呢？我需要知道具体地址才能为您规划路线。"
      }
    }
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "去孩子学校，文三路小学。对了，这周五下午我们全家要去千岛湖郊游，记得提醒我准备露营装备。",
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
    "text": "正在为您查询文三路小学的位置...已找到，位于文三路123号。现在为您规划导航路线。另外，我已经帮您记下了周五下午去千岛湖郊游的提醒，会提前通知您准备露营装备。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_position",
      "description": null,
      "arguments": {
        "query": "文三路小学"
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "帮我看看现在去文三路小学的路况怎么样，避开拥堵路段。",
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
    "text": "正在为您查询前往文三路小学的实时路况...已规划完成，当前文三路东向西方向有轻微拥堵，已为您避开拥堵路段，推荐走天目山路-教工路绕行，预计16分钟到达。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "path_planning",
      "description": null,
      "arguments": {
        "origin": "当前位置",
        "destination": "文三路123号"
      }
    }
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "对了，这周五下午三点我们全家要去千岛湖景区露营，记得提醒我带帐篷和烧烤架。",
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
    "text": "好的，已经为您添加了周五下午三点去千岛湖露营的提醒，会提前半小时提醒您准备帐篷和烧烤架。现在继续为您导航到文三路小学，当前路线畅通，预计16分钟到达。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "add_schedule",
      "description": null,
      "arguments": {
        "title": "千岛湖郊游准备露营装备",
        "time": "2024-06-14 14:30:00",
        "description": "全家去千岛湖景区露营，需要带帐篷和烧烤架",
        "reminder": true
      }
    }
  },
  {
    "id": 5,
    "speaker": "user",
    "text": "说到孩子，最近他在数学方面进步挺大的，上周小测验还拿了满分，就是语文阅读理解还需要加强。",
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
    "text": "真为您孩子感到高兴！数学能拿满分说明孩子很用心呢。阅读理解确实需要多积累，平时可以陪孩子多读一些课外书，慢慢培养语感。需要我帮您记录孩子的学习情况吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 6,
    "speaker": "user",
    "text": "对了，孩子最近对编程很感兴趣，我在考虑要不要给他报个课外班，你觉得几岁开始学编程比较合适？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 6,
    "speaker": "assistant",
    "text": "孩子对编程感兴趣真是太好了！一般建议8-10岁开始学习编程比较合适，这个年龄段的孩子逻辑思维开始发展，可以通过图形化编程工具培养兴趣。需要我帮您查询附近的编程培训班信息吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 7,
    "speaker": "user",
    "text": "说起来，孩子最近在学校参加了机器人社团，老师说他动手能力很强，就是有点内向不太敢表达自己的想法。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 7,
    "speaker": "assistant",
    "text": "孩子在机器人社团表现真棒！动手能力强是很重要的天赋呢。内向的性格其实也很正常，可以多鼓励他在社团活动中分享自己的想法，慢慢建立自信。需要我帮您记录孩子的这个特点吗？",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 8,
    "speaker": "user",
    "text": "说起来孩子的教育，你觉得现在给孩子报太多兴趣班会不会压力太大？我看他同学都在学奥数、编程、机器人，有点担心他落后。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 8,
    "speaker": "assistant",
    "text": "您的担心很理解，现在确实很多家长都在给孩子报各种兴趣班。我觉得最重要的是看孩子的兴趣和承受能力，如果孩子自己很喜欢且学得开心，适当报一两个是可以的。但如果只是为了不落后而盲目报班，反而可能让孩子产生厌学情绪。您可以根据孩子的兴趣和精力来合理安排，不用太焦虑。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 9,
    "speaker": "user",
    "text": "对了面壁同学，我发现下午4点左右文三路小学门口特别堵，你知道有什么好的绕行路线吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 9,
    "speaker": "assistant",
    "text": "确实，文三路小学下午4点左右接送高峰特别堵。我建议您可以走教工路绕行，或者提前10分钟从学院路拐到文二路，那边相对通畅一些。另外学校门口限时临停只有3分钟，最好让孩子在校门口等您。需要我为您规划具体的绕行路线吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 10,
    "speaker": "user",
    "text": "对了，我发现每周五下午学校门口都特别堵，你有什么推荐的停车位置吗？我听说附近的小巷子里有时候能找到车位。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 10,
    "speaker": "assistant",
    "text": "确实，文三路小学周五下午特别堵。我建议您可以把车停在学院路西侧的巷子里，那边有不少停车位，步行到校门口大概3分钟。或者教工路上的华商超市停车场也可以临时停车，前半小时免费。需要我为您规划具体的停车路线吗？",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 11,
    "speaker": "user",
    "text": "说起来接孩子，我发现每周五下午文三路小学门口都特别堵，你有什么推荐的绕行路线吗？我上次试了走教工路，感觉还是有点堵。",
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
说起来接孩子，我发现每周五下午文三路小学门口都特别堵，你有什么推荐的绕行路线吗？我上次试了走教工路，感觉还是有点堵。

### 当前阶段描述
聊路况与通勤：分享接送孩子时的交通经验和绕行技巧

### 记忆库中的所有记忆
```json
[
  {
    "id": "8c2c7718-c3de-4475-a675-df718e098907",
    "content": "用户的孩子在文三路小学上学",
    "retention_type": "semantic",
    "created_at": "2024-06-10T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确提到去孩子学校是文三路小学，这是关于家庭成员的稳定信息",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "a69f7a57-2156-494d-a12e-1c2b6a3e2a3e",
    "content": "用户全家计划2024-06-14下午去千岛湖郊游，需要准备露营装备",
    "retention_type": "episodic",
    "created_at": "2024-06-10T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确提到周五下午要去千岛湖郊游并准备露营装备，这是具体时间点的单一事件",
      "time_normalized": false
    },
    "invalid_at": "2024-06-14T00:00:00",
    "vector": null
  },
  {
    "id": "9afb1bc8-4c04-4777-9e0a-355d7af8c950",
    "content": "用户全家计划2024-06-14 15:00去千岛湖景区露营，需要带帐篷和烧烤架",
    "retention_type": "episodic",
    "created_at": "2024-06-10T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确提到周五下午三点全家要去千岛湖露营并带装备，这是具体时间点的单一事件",
      "time_normalized": false
    },
    "invalid_at": "2024-06-14T00:00:00",
    "vector": null
  },
  {
    "id": "78b60720-858e-421e-9370-f4855a9e423c",
    "content": "用户的孩子最近在数学方面进步很大，上周小测验拿了满分，但语文阅读理解还需要加强",
    "retention_type": "semantic",
    "created_at": "2024-06-10T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "记录孩子当前的学习状况和进步情况，这是持续性的特征信息",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "044e18d1-a513-4980-8a1f-3e76d6824d71",
    "content": "用户的孩子最近对编程很感兴趣，用户正在考虑给孩子报编程课外班",
    "retention_type": "semantic",
    "created_at": "2024-06-10T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "记录孩子新的兴趣发展方向和家长的教育考虑，这是持续性的特征信息",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "d8d5bf90-28a3-4f8f-8814-d1940a25e0b9",
    "content": "用户的孩子最近在学校参加了机器人社团，老师说他动手能力很强，但性格有点内向不太敢表达自己的想法",
    "retention_type": "semantic",
    "created_at": "2024-06-10T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "记录孩子参与社团活动和性格特点，这是持续性的特征信息",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "20ddfb8a-2420-48ec-ba36-d563ed4f8779",
    "content": "用户担心给孩子报太多兴趣班会压力太大，观察到孩子同学都在学奥数、编程、机器人，担心孩子落后",
    "retention_type": "semantic",
    "created_at": "2024-06-10T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "记录用户对孩子教育方式的担忧和观察，这是持续性的教育观念特征",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "51007732-3c4f-46c4-85a6-3e86c11ff7c5",
    "content": "文三路小学下午4点左右接送高峰特别堵",
    "retention_type": "semantic",
    "created_at": "2024-06-10T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到学校门口交通拥堵的规律性现象，这是可复现的交通特征信息",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "8e532329-02a2-4585-8e31-73d857cfaf77",
    "content": "文三路小学每2024年6月14日（周五）下午学校门口都特别堵",
    "retention_type": "semantic",
    "created_at": "2024-06-10T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到学校门口每周五下午的规律性拥堵现象，这是可复现的交通特征信息",
      "time_normalized": true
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
   - 结合 当前时间: 2024-06-10 15:42:17 判断是否需要提醒用户
        - 如果记忆中包含的时间与当前时间在同一天，则`has_reminder`输出 true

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

# Recaller Prompt #13

- **Agent**: recaller
- **ID**: 13
- **Time**: 2026-01-05 12:18:17
- **Session**: 9
- **Turn**: 8

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-16 08:23:17

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学",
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
    "text": "您好，我在，请问有什么可以帮您？",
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
    "text": "我想问一下，昨天我去公园是导航到哪儿的？",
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
    "text": "正在为您查找昨天去公园的导航记录...查询到了，您记错时间了，实际上是前天（6月14日）导航去的翠湖公园，不是昨天哦。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_memory",
      "description": null,
      "arguments": {
        "query": "2024-06-15 公园 导航",
        "top_k": 5
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "对对对，是前天，我记岔了。那你再帮我导航一次翠湖公园吧，我想再去一趟。",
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
    "text": "正在为您规划前往翠湖公园的路线...已规划完成，全程约12公里，预计25分钟到达，现在为您开始导航。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "start_navigation",
      "description": null,
      "arguments": {
        "destination": "翠湖公园",
        "latitude": 25.0453,
        "longitude": 102.7075
      }
    }
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "对了，我看最近科技圈挺热闹的，有什么新品发布或者行业动态吗？我平时工作太忙，都没怎么关注。",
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
    "text": "最近科技圈确实挺热闹的！苹果刚发布了Vision Pro的国行版本，还有华为的Mate 60系列回归5G引起了不少关注。另外AI领域动作也很大，OpenAI推出了GPT-4的多模态升级，国内像百度、阿里也都在加速大模型的商业化落地。对了，新能源汽车这块，小米SU7最近交付量也在稳步提升。您对哪方面比较感兴趣呢？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 5,
    "speaker": "user",
    "text": "我对AI大模型这块比较关注，毕竟跟我们做技术的关系比较大。你刚说的GPT-4多模态升级，具体有哪些新功能？另外国内这些大模型落地情况怎么样？",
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
    "text": "GPT-4的多模态升级主要是增强了图像理解能力，现在可以直接分析图片、图表，甚至能看懂复杂的设计图和代码截图，还能生成更精准的图像描述。另外语音交互也更自然了，支持实时对话打断。\n\n国内大模型落地这块进展挺快的，百度的文心一言已经接入了搜索、地图、网盘等产品；阿里的通义千问在电商客服和企业办公场景用得比较多；还有讯飞星火在教育和医疗领域也有不少应用案例。不过说实话，真正大规模商业化还在探索阶段，主要还是toB端为主，toC端的杀手级应用还没完全跑出来。您公司有在考虑接入大模型吗？",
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
    "text": "哎呀，这什么路啊，又堵上了！这条路怎么老是有大货车，走得还慢，真烦人。",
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
    "text": "我理解您的感受，大货车确实会影响行车速度。我可以为您设置导航偏好，以后规划路线时尽量避开大货车较多的路段，您看可以吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "save_preference",
      "description": null,
      "arguments": {
        "preference_text": "用户不喜欢有大货车的路段，觉得大货车走得慢很烦人",
        "category": "driving",
        "tags": [
          "导航",
          "路况偏好",
          "大货车",
          "避让"
        ]
      }
    }
  },
  {
    "id": 7,
    "speaker": "user",
    "text": "行，那以后就帮我避开这些大货车多的路，每次遇到都得跟着慢慢磨，太耽误时间了。",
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
    "text": "好的，已经为您记住了这个偏好。以后规划路线时，我会优先选择大货车较少的路段，帮您节省时间，避免跟车慢行的困扰。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 8,
    "speaker": "user",
    "text": "好，那现在这条路线避开大货车了吗？我可不想再跟着慢慢磨蹭了。",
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
好，那现在这条路线避开大货车了吗？我可不想再跟着慢慢磨蹭了。

### 当前阶段描述
确认路线已避开用户指定路况类型并继续导航

### 记忆库中的所有记忆
```json
[
  {
    "id": "c07c8df3-589e-482e-b6cf-0ef1dfe3b7ac",
    "content": "用户驾驶理想L9车型",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户车辆信息是重要的语义记忆，有助于未来提供针对性的车辆相关服务和建议",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "505db5a3-1914-4169-971c-52968cf5d1d2",
    "content": "用户在2024年6月14日导航去了翠湖公园",
    "retention_type": "episodic",
    "created_at": "2024-06-14T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "记录用户的具体出行事件，包含时间、地点和行为",
      "time_normalized": false
    },
    "invalid_at": "2024-06-14T00:00:00",
    "vector": null
  },
  {
    "id": "6b2d1cd6-de1f-4cda-b382-e0b0fe71a9ca",
    "content": "用户在2024年6月16日导航去了翠湖公园",
    "retention_type": "episodic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "记录用户的具体出行事件，包含时间、地点和行为",
      "time_normalized": false
    },
    "invalid_at": "2024-06-16T00:00:00",
    "vector": null
  },
  {
    "id": "395163e1-6f59-4ad0-bd85-a1a02dffaadb",
    "content": "用户不喜欢有大货车的路段，认为大货车行驶速度慢令人烦躁，偏好导航时避开大货车较多的路段",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户的导航路线偏好是持续性的语义记忆，对未来提供导航服务有重要参考价值",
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
   - 结合 当前时间: 2024-06-16 08:23:17 判断是否需要提醒用户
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

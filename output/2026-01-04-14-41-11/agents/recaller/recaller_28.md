# Recaller Prompt #28

- **Agent**: recaller
- **ID**: 28
- **Time**: 2026-01-04 15:06:48
- **Session**: 4
- **Turn**: 8

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-18 19:23:47

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，帮我找一下附近电影院的停车场",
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
    "text": "好的，正在为您搜索附近电影院的停车场...我帮您查找一下周边合适的停车位置。",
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
    "text": "你对停车场有什么偏好吗？比如地面的、地下的，还是立体车库？我想找个方便的地方。",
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
    "text": "您对停车场有什么偏好吗？比如地面的、地下的，还是立体车库？我帮您找个方便的地方。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "ask_user",
      "description": null,
      "arguments": {
        "question": "您对停车场有什么偏好吗？比如地面的、地下的，还是立体车库？"
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "我比较喜欢地下停车场，遮阳又不怕下雨，而且离电影院入口一般都比较近",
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
    "text": "好的，我记住了您喜欢地下停车场。正在为您搜索电影院附近的地下停车场...已找到几个合适的地下停车场，万达影城地下停车场距离最近，步行约2分钟，现在还有充足车位。需要我为您导航过去吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "save_preference",
      "description": null,
      "arguments": {
        "preference_text": "用户比较喜欢地下停车场，因为遮阳又不怕下雨，而且离电影院入口一般都比较近",
        "category": "parking",
        "tags": [
          "停车场",
          "地下停车场",
          "电影院"
        ]
      }
    }
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "对了面壁同学，现在有什么好看的电影吗？最近热映的片子你了解吗？",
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
    "text": "现在热映的片子挺多的！比如有动作大片、温馨的爱情片、还有科幻悬疑类的。您平时比较喜欢看哪种类型的电影呢？我可以根据您的喜好给您推荐几部口碑不错的。",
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
    "text": "我平时挺喜欢看科幻片和动作片的，最近有什么这类型的新片吗？口碑怎么样？",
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
    "text": "科幻和动作片确实很带劲！最近有几部口碑不错的：《沙丘2》视觉效果炸裂，科幻史诗感十足；还有《猩球崛起4》动作场面很燃。您是想看特效震撼的，还是偏剧情烧脑的那种？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "save_preference",
      "description": null,
      "arguments": {
        "preference_text": "用户平时挺喜欢看科幻片和动作片",
        "category": "movie",
        "tags": [
          "电影",
          "科幻片",
          "动作片"
        ]
      }
    }
  },
  {
    "id": 6,
    "speaker": "user",
    "text": "我比较喜欢特效震撼的，像《沙丘2》这种视觉效果炸裂的看起来比较过瘾。这部片子现在还在上映吗？",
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
    "text": "《沙丘2》确实很震撼！这部片子现在还在热映中，万达影城就有排片。IMAX厅的视觉效果更炸裂，沙漠星球的场景特别壮观。今晚还有几场，最近的一场是20:15开场，要不要我帮您看看座位情况？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "save_preference",
      "description": null,
      "arguments": {
        "preference_text": "用户比较喜欢特效震撼的科幻电影，像《沙丘2》这种视觉效果炸裂的看起来比较过瘾",
        "category": "movie",
        "tags": [
          "电影",
          "科幻片",
          "特效",
          "视觉效果"
        ]
      }
    }
  },
  {
    "id": 7,
    "speaker": "user",
    "text": "好啊，那就导航去万达影城地下停车场吧，正好赶上20:15那场。对了面壁同学，你说现在杭州停车是不是越来越难了？我感觉每次出来都要找半天车位",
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
    "text": "好的，正在为您导航至万达影城地下停车场...导航已开始，预计5分钟到达，时间充裕。说到停车难的问题，确实杭州这几年车越来越多了，尤其是商圈和热门地段，周末找车位真是个挑战。不过您选地下停车场这个习惯挺好的，一般车位会相对多一些，而且提前查好停车场位置能省不少时间。您平时出门也经常遇到这种情况吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "start_navigation",
      "description": null,
      "arguments": {
        "destination": "万达影城地下停车场",
        "latitude": 30.2741,
        "longitude": 120.1551
      }
    }
  },
  {
    "id": 8,
    "speaker": "user",
    "text": "是的，尤其周末去商场或者热门商圈，真的是绕好几圈才能找到车位。有时候还得停到很远的地方再走过来，特别麻烦。所以我现在出门都会提前看看停车情况，或者直接找那种有地下停车场的地方",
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
是的，尤其周末去商场或者热门商圈，真的是绕好几圈才能找到车位。有时候还得停到很远的地方再走过来，特别麻烦。所以我现在出门都会提前看看停车情况，或者直接找那种有地下停车场的地方

### 当前阶段描述
记录用户停车偏好习惯（如避免立体车库/偏好地下车库等）用于未来推荐

### 记忆库中的所有记忆
```json
[
  {
    "id": "835d4202-3e2c-42f8-9451-25e9a17200bb",
    "content": "用户有一只狗，这只狗比较怕热",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-15T00:00:00",
    "metadata": {
      "reason": "用户明确提到'我家狗子比较怕热'，这是关于其宠物的长期稳定特征，需要更新现有记忆以补充完善",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "f0326e4f-0079-4049-9892-4ec7d4dd9841",
    "content": "用户养了一只金毛犬（大型犬）",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确说明家里养的是金毛，属于大型犬，这是关于宠物的稳定特征信息，需要补充到现有宠物记忆中",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "e74a2002-62ef-4436-95f4-901bb5deb5c9",
    "content": "用户偏好车内温度20度",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表示'现在温度20度我感觉挺舒服的'，这是关于其温度偏好的稳定信息，对未来车辆温控设置有参考价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "ecf8610f-55ac-4ecf-be06-61b84e0614ee",
    "content": "用户居住在杭州西湖区",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到'我现在在西湖区家附近'，表明其居住地在杭州西湖区，这是稳定的地理位置信息，对未来提供本地化服务有价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "d5d2b6e8-0175-4098-8071-feeddfcb5a1e",
    "content": "用户喜欢开车兜风来放松心情，偏好湖边或山路等风景路线",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户表达了通过开车兜风来换心情、呼吸新鲜空气的需求，并明确偏好湖边或山路风景，这是其休闲放松的稳定偏好，对未来推荐活动有参考价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "341f98ac-ee44-4b32-9b58-ffce468fca2f",
    "content": "用户平时喜欢流行音乐和轻电子音乐，开车时觉得带劲；兜风放松时偏好舒缓轻松的音乐；晚上开车时更喜欢听舒缓的歌曲（民谣或轻音乐）以缓解疲劳；雨天驾驶时喜欢有氛围感的电子音乐，享受雨声与音乐混合的意境",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": "2024-06-16T00:00:00",
    "metadata": {
      "reason": "用户补充了不同场景下的音乐偏好：晚上开车偏好民谣/轻音乐，雨天偏好氛围感电子音乐，这是对现有音乐偏好记忆的重要补充和完善",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "b0114795-42fb-4ea1-bab3-93e9b09b728c",
    "content": "用户2024年6月17日肠胃不太舒服，不想吃太辣的食物",
    "retention_type": "episodic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到今天肠胃不舒服不想吃辣，这是一个具体时间点的临时身体状况，属于情节记忆",
      "time_normalized": false
    },
    "invalid_at": "2024-06-18T00:00:00",
    "vector": null
  },
  {
    "id": "ed1bfcc5-9e84-4d19-89d8-cbd0b0fad49f",
    "content": "用户比较喜欢地下停车场，因为遮阳、不怕下雨，且离电影院入口一般都比较近",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达了对地下停车场的持续性偏好及原因，这是稳定的停车场选择偏好，对未来推荐停车场有参考价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "1971763e-c477-4d1e-bbe2-a31a099d37a1",
    "content": "用户平时喜欢看科幻片和动作片，特别喜欢特效震撼、视觉效果炸裂的电影（如《沙丘2》）",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": "2024-06-18T00:00:00",
    "metadata": {
      "reason": "用户进一步明确了在科幻动作片中更偏好特效震撼、视觉效果炸裂的类型，这是对现有观影偏好记忆的重要补充和细化",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "0858b636-c31a-4227-9f39-bf99c3a4bd2d",
    "content": "用户2024年6月18日晚上去万达影城观看20:15场次的《沙丘2》电影",
    "retention_type": "episodic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表示要赶20:15那场《沙丘2》，这是一个具体时间点的单一观影事件",
      "time_normalized": false
    },
    "invalid_at": "2024-06-19T00:00:00",
    "vector": null
  },
  {
    "id": "b4fcc22a-61c0-4393-b292-dd389b687752",
    "content": "用户认为杭州停车越来越难，每次出来都要找半天车位",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户表达了对杭州停车难问题的持续性感受和体验，这是关于其所在城市停车状况的稳定认知，对未来提供停车建议有参考价值",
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
   - 结合 当前时间: 2024-06-18 19:23:47 判断是否需要提醒用户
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

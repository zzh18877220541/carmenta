# Recaller Prompt #39

- **Agent**: recaller
- **ID**: 39
- **Time**: 2026-01-04 15:15:39
- **Session**: 6
- **Turn**: 5

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-20 18:47:32

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，在吗？",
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
    "text": "在的，有什么可以帮您？",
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
    "text": "我准备去公司，帮我看看现在路上堵不堵？",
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
    "text": "好的，我来帮您查看路况。不过我需要先确认一下，您公司的地址是哪里呢？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "ask_user",
      "description": null,
      "arguments": {
        "question": "您公司的地址是哪里呢？"
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "我公司在滨江区网商路699号阿里巴巴园区。对了，我看前面有个洗车店，你帮我查查现在排队的人多不多？",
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
    "text": "好的，我来帮您查查洗车店的排队情况。不过您说的洗车店具体在哪里呢？我需要知道位置才能帮您查看。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "ask_user",
      "description": null,
      "arguments": {
        "question": "您说的洗车店具体在哪里呢？我帮您查查排队情况和绕行时间。"
      }
    }
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "就在文三路上，离颐高数码广场不远那个，好像叫车之翼洗车店。你能查查现在排队情况吗？我看看值不值得现在去洗。",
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
    "text": "正在为您查询车之翼洗车店的位置和排队情况...查到了，这家店在文三路颐高数码广场附近。目前店内有3辆车在排队，预计等待时间约15分钟。从您当前位置绕过去洗车再到公司，会增加大约20分钟的路程。您看是现在去洗，还是下班后再过来？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_position",
      "description": null,
      "arguments": {
        "keyword": "车之翼洗车店 文三路 颐高数码广场",
        "city": "杭州"
      }
    }
  },
  {
    "id": 5,
    "speaker": "user",
    "text": "那我还是现在洗吧，15分钟也不算太久。反正现在去公司也快下班了，晚点到也没事。你帮我导航到这个洗车店吧。",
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
那我还是现在洗吧，15分钟也不算太久。反正现在去公司也快下班了，晚点到也没事。你帮我导航到这个洗车店吧。

### 当前阶段描述
根据路况信息提供建议：立即洗车可能延误15分钟或建议下班后绕行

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
    "id": "b4fcc22a-61c0-4393-b292-dd389b687752",
    "content": "用户认为杭州停车越来越难，尤其周末去商场或热门商圈时经常需要绕好几圈才能找到车位，有时候还得停到很远的地方再走过来；因此现在出门都会提前查看停车情况，或者直接找有地下停车场的地方",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": "2024-06-18T00:00:00",
    "metadata": {
      "reason": "用户补充了停车难的具体场景（周末商圈）和应对策略（提前查看停车情况、选择地下停车场），这是对现有停车体验记忆的重要补充和完善",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "e1126e49-f488-486a-a8b8-3d7098968875",
    "content": "用户家庭住址：西湖区文三路369号颐高数码广场公寓",
    "retention_type": "semantic",
    "created_at": "2024-06-19T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确提供了家庭详细地址，这是稳定的居住信息，可更新现有的'用户居住在杭州西湖区'记忆，使地址更加精确，对未来导航回家、推荐周边服务等场景有重要价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "3fdb1c9e-54e6-4ee1-9fe3-aa4626b97544",
    "content": "用户喜欢做川菜，特别是水煮鱼",
    "retention_type": "semantic",
    "created_at": "2024-06-19T00:00:00",
    "updated_at": "2024-06-19T00:00:00",
    "metadata": {
      "reason": "用户在上一轮提到想做川菜，本轮进一步明确想做水煮鱼，这是对其烹饪偏好的具体补充，更新现有记忆使其更加精确",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "27f94f2c-f7cc-4c8e-87aa-8eeeae9d2725",
    "content": "用户公司地址：滨江区网商路699号阿里巴巴园区",
    "retention_type": "semantic",
    "created_at": "2024-06-20T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确提供了公司详细地址，这是稳定的工作地点信息，对未来导航、路况查询、通勤规划等场景有重要价值",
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
   - 结合 当前时间: 2024-06-20 18:47:32 判断是否需要提醒用户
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

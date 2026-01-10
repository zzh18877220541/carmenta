# Recaller Prompt #12

- **Agent**: recaller
- **ID**: 12
- **Time**: 2025-12-31 16:58:03
- **Session**: 2
- **Turn**: 8

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-16 20:08:35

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
    "text": "您好！我看到您明天晚上九点多有就诊预约，请问是哪个科室和哪位医生呢？",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "是的，明天晚上9点24分，我预约了骨科的李医生。",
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
    "text": "好的，我已经帮您记录下来了：明天（6月17日）晚上9点24分，骨科李医生的就诊预约。到时候我会提醒您的。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "add_schedule",
      "description": null,
      "arguments": {
        "title": "骨科就诊 - 李医生",
        "start_time": "2024-06-17 21:24:00",
        "end_time": "2024-06-17 22:24:00",
        "description": "骨科李医生就诊预约",
        "location": "医院",
        "schedule_type": "appointment"
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "对了，我明天要去哪家医院来着？你能帮我导航过去吗？最好找个离骨科门诊近一点的停车场。",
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
    "text": "您预约的是哪家医院呢？我好帮您规划路线并找合适的停车场。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "ask_user",
      "description": null,
      "arguments": {
        "question": "您预约的是哪家医院呢？我好帮您规划路线并找合适的停车场。"
      }
    }
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "是浙江省人民医院，在朝晖院区。你帮我规划一下路线，找个离骨科门诊楼近的停车场。",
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
    "text": "好的，正在为您查询浙江省人民医院朝晖院区的位置信息...已查询到，医院位于上塘路158号。根据您的偏好，我会帮您找地下车库，避开立体车位。现在为您规划路线。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_position",
      "description": null,
      "arguments": {
        "keyword": "浙江省人民医院朝晖院区"
      }
    }
  },
  {
    "id": 5,
    "speaker": "user",
    "text": "说起来，我最近在黄龙健身房锻炼的时候，教练说我这个膝盖问题可能跟平时运动强度不够有关系。你说运动习惯对健康影响真的有这么大吗？",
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
    "text": "运动习惯对健康的影响确实非常大！适当的运动可以增强肌肉力量、改善关节灵活性，还能促进血液循环。不过膝盖问题也可能跟运动方式有关，比如运动强度突然增加、热身不充分，或者动作姿势不对都可能造成损伤。您在黄龙健身房锻炼多久了？平时主要做哪些运动呢？",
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
    "text": "我去黄龙健身房快半年了吧，平时主要是跑步和力量训练。不过说实话，我这个人锻炼起来有时候比较激进，可能热身做得不够充分。你觉得我这个膝盖问题，会不会就是因为这个？",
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
    "text": "很有可能！热身不充分是导致膝盖受伤的常见原因之一。跑步和力量训练对膝关节的压力都比较大，如果肌肉还没有充分预热就开始运动，关节周围的肌肉和韧带保护性就会不足。建议您每次运动前至少做10-15分钟的热身，包括动态拉伸和轻度有氧运动。这次去看李医生的时候，可以详细问问他的专业建议，看看是否需要调整运动方式或者做一些康复训练。",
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
    "text": "对了，现在路上堵不堵？明天晚上9点多，从咱们西溪园区过去大概要多久？",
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
    "text": "正在为您查询明天晚上9点从西溪园区到浙江省人民医院朝晖院区的路况...已查询完成，明天晚上9点左右路况较为通畅，预计需要25-30分钟左右就能到达。您的预约是9点24分，建议您8点50分左右出发比较稳妥。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "path_planning",
      "description": null,
      "arguments": {
        "start_location": "西溪园区",
        "end_location": "浙江省人民医院朝晖院区",
        "end_latitude": 30.2936,
        "end_longitude": 120.1801
      }
    }
  },
  {
    "id": 8,
    "speaker": "user",
    "text": "好的，那你帮我找一下地下停车场的入口，最好是那种普通车位多的，别给我找立体车库，我停不好那种。",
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
好的，那你帮我找一下地下停车场的入口，最好是那种普通车位多的，别给我找立体车库，我停不好那种。

### 当前阶段描述
根据用户停车偏好推荐最合适的停车场入口

### 记忆库中的所有记忆
```json
[
  {
    "id": "80c27b4d-f93c-4d9c-bb52-bd61b63e02cf",
    "content": "2024年6月17日晚上9点24分预约了骨科李医生的就诊",
    "retention_type": "episodic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-16T00:00:00",
    "metadata": {
      "reason": "用户补充了就诊预约的完整信息，包括具体时间、科室和医生姓名，需要更新原有模糊记忆",
      "time_normalized": false
    },
    "invalid_at": "2024-06-17T00:00:00",
    "vector": null
  },
  {
    "id": "6b10b609-1a53-47c0-8c62-6d02d5614d38",
    "content": "习惯停地下车库，不喜欢立体车位。地面车位太少且夏天晒得厉害",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户的停车偏好是一个持续性的习惯和偏好，会在未来反复使用",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "2d4f6fb8-6376-41d9-ae7c-daf78c6955f3",
    "content": "停车时喜欢听轻松舒缓的音乐来缓解紧张感",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户表达了停车时的音乐偏好，这是一个持续性的偏好，未来停车场景可以主动提供此服务",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "740b8242-4690-4cc3-b367-a60793f3c138",
    "content": "2024年6月17日要去浙江省人民医院朝晖院区（上塘路158号）看骨科",
    "retention_type": "episodic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确了明天就诊的具体医院和院区信息，这是一个具体时间点的事件，与已有的骨科李医生预约记忆相关联",
      "time_normalized": false
    },
    "invalid_at": "2024-06-17T00:00:00",
    "vector": null
  },
  {
    "id": "ed73f8fc-42da-4b64-8de3-a318e8b6739f",
    "content": "在黄龙健身房锻炼已有半年，主要进行跑步和力量训练。锻炼时比较激进，热身常做得不够充分",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": "2024-06-16T00:00:00",
    "metadata": {
      "reason": "用户补充了健身的详细信息：锻炼时长（半年）、具体运动类型（跑步和力量训练）以及运动习惯特点（激进、热身不足），这些是持续性特征，需要更新现有记忆以便未来提供更精准的健康建议",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "fb48075e-49f8-4efc-b715-d4bb7e70bbf1",
    "content": "工作地点在西溪园区",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到'从咱们西溪园区过去'，表明这是其工作或常驻地点，是持续性的地理信息，未来路线规划和出行建议会反复使用",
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
   - 结合 当前时间: 2024-06-16 20:08:35 判断是否需要提醒用户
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

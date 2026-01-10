# Recaller Prompt #19

- **Agent**: recaller
- **ID**: 19
- **Time**: 2025-12-31 15:27:24
- **Session**: 3
- **Turn**: 5

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-17 18:32:45

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，我想去趟超市买点东西，帮我导航到科华中路那个伊藤洋华堂。",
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
    "text": "好的，正在为您查找科华中路伊藤洋华堂的位置...已找到，位于科华中路，我这就为您规划路线并启动导航。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_position",
      "description": null,
      "arguments": {
        "keyword": "科华中路伊藤洋华堂",
        "city": "成都"
      }
    }
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "对了，明天晚上我打算带儿子去公园玩，我老婆也一起去。周末嘛，想让孩子多接触接触大自然。",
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
    "text": "好的，明天晚上一家三口去公园，让孩子亲近大自然，这个安排挺好的。需要我帮您查一下明天的天气情况吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "save_memory",
      "description": null,
      "arguments": {
        "content": "用户计划明天（2024-06-18）晚上带儿子和妻子一起去公园玩，目的是让孩子多接触大自然",
        "tags": [
          "家庭活动",
          "公园",
          "周末计划",
          "儿子",
          "妻子"
        ]
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "嗯，查一下吧。对了，超市那边有没有方便停车的地方？最好是地面停车场，我不太喜欢停地下，进出不方便。",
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
    "text": "正在为您查找伊藤洋华堂周边的地面停车场...已找到，科华中路伊藤洋华堂有配套的地面停车场，车位充足，离电梯也很近，很方便进出。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_position",
      "description": null,
      "arguments": {
        "keyword": "伊藤洋华堂 地面停车场",
        "city": "成都"
      }
    }
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "那正好，我这次去超市可以给孩子买点零食和饮料，明天去公园玩的时候带上。你说买点什么好？饼干、薯片还是水果？",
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
    "text": "考虑到明天去公园玩，我建议您可以买点水果，比如儿子喜欢的荔枝，还有香蕉、小番茄这些方便携带的。零食方面可以准备一些饼干和小面包，薯片容易碎而且吃了容易口渴。另外别忘了多带几瓶水或者买点运动饮料，孩子在户外玩耍会比较消耗体力。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "save_memory",
      "description": null,
      "arguments": {
        "content": "用户计划在2024-06-18去公园时为儿子准备零食和饮料，正在考虑购买饼干、薯片或水果",
        "tags": [
          "郊游准备",
          "儿子",
          "零食",
          "公园活动"
        ]
      }
    }
  },
  {
    "id": 5,
    "speaker": "user",
    "text": "好，那我就按你说的买点水果和饼干，再带几瓶水。对了，你帮我设个提醒吧，我估计在超市里待个半小时左右，到时候提醒我一下，别买太久了，家里还等着做饭呢。",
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
好，那我就按你说的买点水果和饼干，再带几瓶水。对了，你帮我设个提醒吧，我估计在超市里待个半小时左右，到时候提醒我一下，别买太久了，家里还等着做饭呢。

### 当前阶段描述
助手设置超市停靠时间提醒并预估返回车辆时间

### 记忆库中的所有记忆
```json
[
  {
    "id": "744ecc1a-e694-4848-b2be-65d63cf929a0",
    "content": "用户停车偏好：不喜欢停地下停车场（进出不方便），偏好地面停车场；优先选择车位多的入口，最好离电梯近",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-17T00:00:00",
    "metadata": {
      "reason": "用户明确表达了对地面停车场的偏好和不喜欢地下停车场的原因，这是对现有停车偏好记忆的重要补充",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "b7b8d2e5-7092-4f04-98e2-c322adc2f839",
    "content": "用户有儿子，9岁，小学三年级，特别喜欢动手拼装类玩具（尤其是乐高），喜欢吃荔枝",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-16T00:00:00",
    "metadata": {
      "reason": "补充儿子的饮食偏好信息，喜欢吃荔枝是一个稳定的口味特征，与已有的儿子信息相关，应合并更新",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "d6f73fb3-e650-4541-a369-f166c19e0c93",
    "content": "用户计划2024年6月18日晚上带儿子和妻子一起去公园玩，目的是让孩子多接触大自然",
    "retention_type": "episodic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是一个发生在具体时间点（明天晚上）的单次家庭活动计划，属于情节记忆",
      "time_normalized": false
    },
    "invalid_at": "2024-06-19T00:00:00",
    "vector": null
  },
  {
    "id": "2ee40a7b-60c4-46bc-a485-5c829f0332f4",
    "content": "用户计划2024年6月18日去公园时为儿子准备零食和饮料，考虑购买饼干、薯片或水果",
    "retention_type": "episodic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是针对明天（2024-06-18）去公园这一具体事件的准备活动，是发生在特定时间点的单次事件",
      "time_normalized": false
    },
    "invalid_at": "2024-06-19T00:00:00",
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
   - 结合 当前时间: 2024-06-17 18:32:45 判断是否需要提醒用户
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

# Recaller Prompt #20

- **Agent**: recaller
- **ID**: 20
- **Time**: 2026-01-04 14:59:04
- **Session**: 3
- **Turn**: 5

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-17 11:42:18

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，我在美团上点了个外卖，店家说可以到店自取，你帮我导航过去吧，我得赶在中午前取到。",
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
    "text": "好的，我来帮您导航到取餐地点。请问您要去哪家餐厅取餐呢？可以告诉我店名或者地址吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "ask_user",
      "description": null,
      "arguments": {
        "question": "请问您要去哪家餐厅取餐呢？可以告诉我店名或者地址吗？"
      }
    }
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "是杭州市西湖区文一路的一家川菜馆，叫蜀香居，你能查到位置吗？",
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
    "text": "正在为您查询蜀香居的位置信息...已找到，蜀香居位于杭州市西湖区文一路238号，现在为您规划路线，预计11分钟到达，赶在中午前取餐完全来得及。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_position",
      "description": null,
      "arguments": {
        "keyword": "蜀香居 杭州市西湖区文一路"
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "对了面壁同学，既然是川菜馆，你觉得他们家的菜会不会很辣？我今天肠胃有点不太舒服，不太想吃太辣的。",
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
    "text": "理解您的担心。川菜馆确实以辣味为主，不过一般店家都会提供不同辣度选择。您取餐时可以跟店家说明要微辣或不辣的，他们通常都能调整。或者也可以选择一些清淡的川菜，比如开水白菜、白油豆腐这类的，既是川菜又不辣。您看这样安排可以吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "save_preference",
      "description": null,
      "arguments": {
        "preference_text": "用户今天肠胃不太舒服，不太想吃太辣的",
        "category": "food",
        "tags": [
          "饮食偏好",
          "口味",
          "健康状况"
        ]
      }
    }
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "嗯，好的，那我到时候问问店家能不能做微辣的。对了，按照你刚才说的11分钟车程，我大概11点53左右能到店吧？这个点儿取餐应该不用等太久吧？",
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
    "text": "是的，按照预计11分钟的车程，您11点53左右到店。这个时间点正好是午餐高峰期，不过外卖自取一般比堂食快很多，您的餐应该已经提前做好了，到店直接报单号取餐，估计等个三五分钟就能拿到，不会耽误太久的。",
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
    "text": "张明，您即将到达蜀香居，前方100米左右就是目的地了。您这边取餐码准备好了吗？我帮您确认一下订单信息，免得到店手忙脚乱的。",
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
张明，您即将到达蜀香居，前方100米左右就是目的地了。您这边取餐码准备好了吗？我帮您确认一下订单信息，免得到店手忙脚乱的。

### 当前阶段描述
到达餐厅附近时提醒用户准备停车，确认取餐码和订单详情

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
   - 结合 当前时间: 2024-06-17 11:42:18 判断是否需要提醒用户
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

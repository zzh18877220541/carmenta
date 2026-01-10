# Recaller Prompt #30

- **Agent**: recaller
- **ID**: 30
- **Time**: 2025-12-31 15:31:46
- **Session**: 5
- **Turn**: 3

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-19 09:27:43

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，我待会儿要带我家狗狗出去，你帮我把车内温度调低一点，还有把空气净化打开吧。",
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
    "text": "好的，我这就帮您调低温度并打开空气净化。正在为您调节车内环境...已完成，温度已调低至22度，空气净化系统已开启，这样狗狗会更舒适哦。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "car_control",
      "description": null,
      "arguments": {
        "domain": "airconditioner",
        "action": "turn_on"
      }
    }
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "对了面壁同学，我明天早上大概9点半要带狗狗回老家一趟，目的地是成都市青羊区宽窄巷子西胜街18号我父母家，你帮我记一下。最好能帮我规划一条避开宠物限行区域的路线。",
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
    "text": "好的，我已经记下了，明天早上9点半带狗狗回成都市青羊区宽窄巷子西胜街18号您父母家。请问您现在在哪里？我需要知道出发地才能为您规划避开宠物限行区域的路线。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "ask_user",
      "description": null,
      "arguments": {
        "question": "请问您现在在哪里？我需要知道出发地才能为您规划避开宠物限行区域的路线。"
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "我明天从家里出发，就是成都市武侯区科华中路9号王府花园。你帮我规划一下路线吧，注意避开那些不让带宠物的区域。",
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
我明天从家里出发，就是成都市武侯区科华中路9号王府花园。你帮我规划一下路线吧，注意避开那些不让带宠物的区域。

### 当前阶段描述
聊宠物话题：讨论宠物出行注意事项和友好地点推荐

### 记忆库中的所有记忆
```json
[
  {
    "id": "744ecc1a-e694-4848-b2be-65d63cf929a0",
    "content": "用户停车偏好：喜欢停地面停车场（进出方便、光线好），不喜欢地下车库（光线不好）；优先选择车位多的入口，最好离电梯近",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-18T00:00:00",
    "metadata": {
      "reason": "用户再次强调了喜欢地面停车场的原因（进出方便）并补充了不喜欢地下车库的新理由（光线不好），完善停车偏好的具体原因",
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
    "content": "用户计划2024年6月18日15:42从武侯区科华中路9号王府花园出发，带儿子和妻子一起去郊野公园玩，目的是让孩子多接触大自然和进行自然教育（观察植物昆虫、收集自然材料做手工），选择东门地面停车场，预计16:27到达，全程约45分钟",
    "retention_type": "episodic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": "2024-06-18T00:00:00",
    "metadata": {
      "reason": "补充出行的具体出发时间、预计到达时间和行程时长信息，完善同一事件的详细内容",
      "time_normalized": false
    },
    "invalid_at": "2024-06-19T00:00:00",
    "vector": null
  },
  {
    "id": "2ee40a7b-60c4-46bc-a485-5c829f0332f4",
    "content": "用户计划2024年6月18日去公园时为儿子准备零食和饮料，决定购买水果（荔枝等）、饼干和瓶装水",
    "retention_type": "episodic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": "2024-06-17T00:00:00",
    "metadata": {
      "reason": "用户确定了具体的购买清单，从考虑阶段进入决定阶段，需要更新同一事件的详细信息",
      "time_normalized": false
    },
    "invalid_at": "2024-06-19T00:00:00",
    "vector": null
  },
  {
    "id": "efbbccae-f82b-4ead-8ae5-0d8b48cd142f",
    "content": "用户有狗狗（宠物狗），会带狗狗出行（包括乘车），出行时需要规划避开宠物限行区域的路线",
    "retention_type": "semantic",
    "created_at": "2024-06-19T00:00:00",
    "updated_at": "2024-06-19T00:00:00",
    "metadata": {
      "reason": "补充用户带狗狗出行时的路线规划需求，这是一个持续性的出行偏好",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "1fb6cd9a-3e86-40b1-ab0d-f20cf16f2e13",
    "content": "用户计划2024年6月20日早上9点半带狗狗回成都市青羊区宽窄巷子西胜街18号父母家",
    "retention_type": "episodic",
    "created_at": "2024-06-19T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "具体时间点的单次出行计划，包含明确的时间、目的地和出行目的",
      "time_normalized": false
    },
    "invalid_at": "2024-06-21T00:00:00",
    "vector": null
  },
  {
    "id": "6b85cec2-b6e4-4a40-9a27-ba09a89125db",
    "content": "用户父母家住在成都市青羊区宽窄巷子西胜街18号",
    "retention_type": "semantic",
    "created_at": "2024-06-19T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户父母的居住地址是稳定的家庭信息，未来可能在导航、探亲等场景中使用",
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
   - 结合 当前时间: 2024-06-19 09:27:43 判断是否需要提醒用户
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

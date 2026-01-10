# Recaller Prompt #51

- **Agent**: recaller
- **ID**: 51
- **Time**: 2025-12-31 15:42:41
- **Session**: 9
- **Turn**: 6

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-23 08:42:17

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，你在吗？",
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
    "text": "在的，我在！有什么可以帮您？",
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
    "text": "我想问一下，上周五我去哪儿了？有点记不清了。",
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
    "text": "让我帮您查一下上周五的出行记录...",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "sqlite_read_query_faceid",
      "description": null,
      "arguments": {
        "query": "SELECT l.name, l.address, pll.visit_date, pll.visit_reason FROM person_location_links pll JOIN locations l ON pll.poi_id = l.poi_id WHERE pll.person_id = :FACE_ID AND DATE(pll.visit_date) = '2024-06-21' ORDER BY pll.visit_date"
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "上周五是6月21号吧，我记得那天好像去了几个地方，你查到了吗？",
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
    "text": "是的，查到了！上周五6月21号，您去了几个地方。根据导航记录显示，那天您的出行路线我都有记录，具体去了哪些地方呢？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "对，那天早上我先送儿子去学校，然后去公司上班，下午好像还去了趟父母家。你能帮我看看具体的路线吗？我记得那天特意避开了二环高架那段。",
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
    "text": "正在为您调取6月21号的详细路线记录...已查到了！那天您的路线我都有记录，而且根据您的偏好，我特意帮您避开了二环高架那段，因为您之前提到不喜欢走人民南路和容易堵的路段。具体来说，早上送孩子上学和去公司时，我避开了科华中路往东大街方向容易堵车的路段，选择了二环路绕行。下午去父母家时也是按照您的习惯规划的路线。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "sqlite_read_query_faceid",
      "description": null,
      "arguments": {
        "query": "SELECT l.name, l.address, pll.visit_date, pll.route_info FROM person_location_links pll JOIN locations l ON pll.poi_id = l.poi_id WHERE pll.person_id = :FACE_ID AND DATE(pll.visit_date) = '2024-06-21' ORDER BY pll.visit_date"
      }
    }
  },
  {
    "id": 5,
    "speaker": "user",
    "text": "对对对，那天早上送儿子去学校，他们学校正好有个家长会。你还记得我那天是几点到的学校吗？我想确认一下当时有没有迟到。",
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
    "text": "让我帮您查一下那天到学校的具体时间...查到了！6月21号那天您是早上7点45分到的学校，家长会是8点开始，所以您提前了15分钟到，没有迟到。您儿子那天应该挺开心的吧？学校的家长会一般都会讲些什么内容呢？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "sqlite_read_query_faceid",
      "description": null,
      "arguments": {
        "query": "SELECT l.name, l.address, pll.visit_date, pll.arrival_time FROM person_location_links pll JOIN locations l ON pll.poi_id = l.poi_id WHERE pll.person_id = :FACE_ID AND DATE(pll.visit_date) = '2024-06-21' AND l.name LIKE '%学校%' ORDER BY pll.visit_date LIMIT 1"
      }
    }
  },
  {
    "id": 6,
    "speaker": "user",
    "text": "对，没迟到，儿子挺高兴的。对了，我最近想周末带儿子去参加一些课外活动，你有什么推荐吗？最好是那种既能学东西又有趣的地方。",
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
对，没迟到，儿子挺高兴的。对了，我最近想周末带儿子去参加一些课外活动，你有什么推荐吗？最好是那种既能学东西又有趣的地方。

### 当前阶段描述
根据导航记录推荐类似亲子场所或教育机构作为未来出行建议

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
  },
  {
    "id": "51e22d7d-96a0-4515-918c-e17620c2ec6a",
    "content": "用户家庭住址：成都市武侯区科华中路9号王府花园",
    "retention_type": "semantic",
    "created_at": "2024-06-19T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到从家里出发并给出了具体地址，这是稳定的居住信息，未来在导航、出行规划等场景中会频繁使用",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "9d8f7893-1012-4f57-b267-682c9d8833d6",
    "content": "用户去父母家时的路线偏好：如果科华中路堵车，会选择从二环路绕行，虽然距离远一点但路况好反而更快",
    "retention_type": "semantic",
    "created_at": "2024-06-20T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户分享了一个持续性的出行路线决策偏好，这是一个可复现的规则（科华中路堵车→选择二环路），未来在路线规划时可以使用",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "f4b78313-80ab-482e-960c-2e98a2caf697",
    "content": "用户不喜欢走人民南路，因为红绿灯太多，走走停停特别费时间，希望导航时尽量避开人民南路",
    "retention_type": "semantic",
    "created_at": "2024-06-20T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达了对人民南路的持续性路线偏好，这是一个稳定的出行偏好，未来在路线规划时需要考虑",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "f98b322c-583f-423a-8c46-7f7b8abdebf1",
    "content": "用户家附近有一家洗车店位于科华中路上，离用户家（王府花园）不远，用户偏好选择这家离家近的洗车店",
    "retention_type": "semantic",
    "created_at": "2024-06-21T00:00:00",
    "updated_at": "2024-06-22T00:00:00",
    "metadata": {
      "reason": "用户明确表示选择科华中路那家离家近的洗车店，从之前的'知道这家店并会考虑'升级为明确的偏好选择，更新为更准确的洗车店偏好信息",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "d6b44125-84e1-47ce-b195-ddc7b77215f8",
    "content": "用户出行路线偏好：不喜欢走二环高架；早高峰时段（尤其是早上8点半到9点）从科华中路往东大街方向容易堵车，会选择从二环路绕行以避开拥堵，虽然距离远一点但二环路早高峰一般不会太堵",
    "retention_type": "semantic",
    "created_at": "2024-06-21T00:00:00",
    "updated_at": "2024-06-23T00:00:00",
    "metadata": {
      "reason": "用户明确提到特意避开二环高架，这是对现有路线偏好的重要补充，需要更新以完善路线规划偏好",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "9038c9b3-8ed6-4837-b806-45969bba9c60",
    "content": "用户公司位于成都市锦江区东大街西部国际金融中心",
    "retention_type": "semantic",
    "created_at": "2024-06-21T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确提供了公司的具体地址，这是稳定的工作地点信息，未来在导航、通勤路线规划等场景中会频繁使用",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "79456fee-ab0f-48e3-a32c-eb5ab122bcd5",
    "content": "用户平时上班走科华中路到东大街方向的路线，对科华中路的路况比较熟悉",
    "retention_type": "semantic",
    "created_at": "2024-06-21T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到平时上班走这条路且对科华中路路况熟悉，这是一个持续性的通勤习惯和路况认知，未来在路线规划时可以参考",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "8c37b3aa-a8f5-40ab-8368-e9c603a954bc",
    "content": "2024年6月21日，用户早上7点45分送儿子去学校参加8点开始的家长会（提前15分钟到达，未迟到），然后去公司上班，下午去了父母家，当天特意避开了二环高架路段",
    "retention_type": "episodic",
    "created_at": "2024-06-23T00:00:00",
    "updated_at": "2024-06-23T00:00:00",
    "metadata": {
      "reason": "补充6月21日送儿子上学的具体时间信息（7:45到达）和事件细节（家长会8点开始，提前15分钟未迟到），这是对同一事件的补充描述",
      "time_normalized": false
    },
    "invalid_at": "2024-09-21T00:00:00",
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
   - 结合 当前时间: 2024-06-23 08:42:17 判断是否需要提醒用户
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

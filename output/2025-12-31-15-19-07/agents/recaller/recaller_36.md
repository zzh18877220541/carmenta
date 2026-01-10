# Recaller Prompt #36

- **Agent**: recaller
- **ID**: 36
- **Time**: 2025-12-31 15:34:22
- **Session**: 6
- **Turn**: 6

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-20 07:18:27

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
    "text": "早上好！您今天9点半要从王府花园出发回父母家对吧？现在是7点18分，还有两个多小时。需要我帮您查一下路况，看看科华中路和人民南路那边堵不堵吗？",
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
    "text": "好的，麻烦你帮我查一下，我看看路上堵不堵，要是太堵的话我就晚点再出发。",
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
    "text": "正在为您查询从王府花园到父母家的实时路况...已查询完成，科华中路-人民南路-西御街这条路线目前整体畅通，局部路段有轻微缓行。全程约8.5公里，预计用时28分钟左右，比平时多3分钟。现在出发的话9点半之前能到，不过建议您9点前出发会更从容一些。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "path_planning",
      "description": null,
      "arguments": {
        "start_lat": 30.574129,
        "start_lon": 104.055773,
        "end_lat": 30.672983,
        "end_lon": 104.055776
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "嗯，那还好，不算太堵。其实我平时去父母家那边，如果遇到科华中路堵的话，我一般会从二环路绕一下，虽然远一点但是不堵车反而更快。",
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
    "text": "好的，我记住了！您这个绕行经验很实用，二环路虽然绕一点但是路况好，遇到高峰期确实比走科华中路更省时间。今天看起来科华中路还算畅通，不过如果您9点左右出发正好赶上早高峰尾巴，到时候我可以实时帮您监控路况，如果科华中路开始堵了就提醒您改走二环路。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "save_preference",
      "description": null,
      "arguments": {
        "preference_text": "用户去父母家时如果科华中路堵车，会选择从二环路绕行，虽然远一点但不堵车反而更快",
        "category": "driving",
        "tags": [
          "绕行",
          "路线偏好",
          "父母家",
          "二环路",
          "科华中路"
        ]
      }
    }
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "对了，今天假期最后一天，估计返程的车会比较多。你能帮我看看今天去父母家那边，有没有哪些路段特别堵的吗？我想提前了解一下，如果太堵的话我就考虑改走其他路线。",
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
    "text": "正在为您查询今天返程高峰期的拥堵路段...已查询完成。今天是假期最后一天，主要拥堵路段集中在：1）人民南路与一环路交叉口附近，预计拥堵时段9:00-11:00；2）二环路东段，预计拥堵时段8:30-10:30。好消息是您常走的科华中路目前还算畅通，您提到的二环路绕行方案今天可能不太适用，因为二环路也会比较堵。建议您可以考虑8点半左右出发，能避开最堵的时段。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "path_planning",
      "description": null,
      "arguments": {
        "start_lat": 30.574129,
        "start_lon": 104.055773,
        "end_lat": 30.672983,
        "end_lon": 104.055776
      }
    }
  },
  {
    "id": 5,
    "speaker": "user",
    "text": "那今天看来走科华中路还是比较稳妥的，二环路也堵那就没必要绕了。不过我有点担心人民南路那一段，那个路口平时就容易堵，今天返程高峰估计更难走。你能帮我看看有没有办法避开人民南路吗？我真不太喜欢走那条路，红绿灯太多了，走走停停特别费时间。",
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
    "text": "好的，我记住了！您不喜欢走人民南路，红绿灯确实太多了。正在为您重新规划避开人民南路的路线...已规划完成，可以从科华中路直接转西御街，绕过人民南路那个拥堵路口，这样虽然稍微绕一点但能避开那些红绿灯，预计用时30分钟左右。以后给您导航去父母家，我会优先避开人民南路。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "save_preference",
      "description": null,
      "arguments": {
        "preference_text": "用户去父母家时不喜欢走人民南路，因为红绿灯太多，走走停停特别费时间，希望导航时尽量避开人民南路",
        "category": "driving",
        "tags": [
          "路线偏好",
          "人民南路",
          "避让",
          "父母家",
          "红绿灯"
        ]
      }
    }
  },
  {
    "id": 6,
    "speaker": "user",
    "text": "好的，那我就8点半左右出发，走科华中路-西御街这条路线，避开人民南路那些红绿灯。你到时候帮我实时看着路况，如果有什么变化及时提醒我一下。",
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
好的，那我就8点半左右出发，走科华中路-西御街这条路线，避开人民南路那些红绿灯。你到时候帮我实时看着路况，如果有什么变化及时提醒我一下。

### 当前阶段描述
调用路况信息工具：根据用户偏好重新规划路线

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
    "id": "1fb6cd9a-3e86-40b1-ab0d-f20cf16f2e13",
    "content": "用户计划2024年6月20日早上9点半从成都市武侯区科华中路9号王府花园出发，带狗狗回成都市青羊区宽窄巷子西胜街18号父母家，规划路线为科华中路-人民南路-西御街，全程约8.5公里，预计28分钟到达（当日7点18分查询路况显示整体畅通，局部轻微缓行）",
    "retention_type": "episodic",
    "created_at": "2024-06-19T00:00:00",
    "updated_at": "2024-06-20T00:00:00",
    "metadata": {
      "reason": "补充同一出行事件的实时路况查询结果和更新后的预计用时（从25分钟更新为28分钟）",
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
   - 结合 当前时间: 2024-06-20 07:18:27 判断是否需要提醒用户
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

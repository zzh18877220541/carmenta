# Recaller Prompt #18

- **Agent**: recaller
- **ID**: 18
- **Time**: 2026-01-09 18:37:30
- **Session**: 4
- **Turn**: 6

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-18 07:35:24

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学。",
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
    "text": "您好！我看到您今天早上8点50分要去萧山机场T3航站楼接表弟，他乘坐的是MU5432航班，预计9点半到达。现在是7点35分，需要我帮您查询一下航班实时动态或者规划去机场的路线吗？",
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
    "text": "帮我规划一下去机场的路线吧，不要走高速，走普通道路就行。",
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
    "text": "好的，正在为您规划不走高速的普通道路路线...已规划完成，建议走机场快速路和市区道路，全程约45公里，预计1小时10分钟到达萧山机场T3航站楼。现在出发的话，大约8点45分能到，时间很充裕。需要现在出发吗？",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "start_navigation",
      "description": null,
      "arguments": {
        "destination": "萧山机场T3航站楼",
        "route_preference": "避开高速"
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "好的，那现在出发吧。对了，帮我查一下现在路上的实时路况怎么样，会不会堵车？我得确保能准时接到表弟。",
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
    "text": "正在为您查询实时路况信息...已查询完成，当前路线整体畅通，机场快速路车流量适中，市区道路有轻微缓行，但不影响通行。按照目前路况，预计1小时10分钟能顺利到达，8点45分左右到机场，完全来得及接到表弟，您放心。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "get_system_status",
      "description": null,
      "arguments": {
        "status_type": "traffic"
      }
    }
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "对了，这周末我想带儿子去博物馆或者科技馆转转，他最近对航天挺感兴趣的。你有什么好推荐吗？",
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
    "text": "航天主题确实很有意思！杭州有浙江省科技馆和中国杭州低碳科技馆，都有航天航空相关的展区，孩子会很喜欢。不过我想给您更精准的推荐，您儿子今年多大了？这样我能帮您选个最适合他年龄段的场馆和展区。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_poi",
      "description": null,
      "arguments": {
        "keyword": "航天博物馆 科技馆"
      }
    }
  },
  {
    "id": 5,
    "speaker": "user",
    "text": "他今年9岁，上三年级。最近学校科学课正好讲到神舟飞船，他天天回家跟我念叨，还说长大了要当航天员呢。",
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
    "text": "9岁正是对科学充满好奇的年纪！那我强烈推荐浙江省科技馆，他们有专门的航天航空展区，有神舟飞船的模型、火箭发射模拟体验，还有互动项目可以让孩子亲手操作。周末去的话建议早点去，人会比较多。要不要我帮您查一下这周末的天气和开放时间？",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 6,
    "speaker": "user",
    "text": "好，那这周六我就带他去省科技馆。对了，他最近学习怎么样？数学成绩有点下滑，我看他做题总是粗心大意，你说我该怎么引导他？",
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
好，那这周六我就带他去省科技馆。对了，他最近学习怎么样？数学成绩有点下滑，我看他做题总是粗心大意，你说我该怎么引导他？

### 当前阶段描述
聊亲子与教育：讨论孩子的学习近况和周末亲子活动计划

### 记忆库中的所有记忆
```json
[
  {
    "id": "6bdc7874-6868-4f1e-bb57-f9e4e3753c67",
    "content": "用户偏好在路线规划时避开高架和隧道，认为这些路段在上下班时间特别容易拥堵",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户的一个持续性导航偏好，不限于某个具体时间点，会在未来多次路线规划中使用。虽然助手调用了save_memory工具，但记忆系统需要独立保存此偏好信息",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "aa17ba3e-0552-4e44-852f-172f92f8e6c1",
    "content": "浙江省人民医院停车比较紧张，特别是上午就诊高峰期，地下车库入口在朝晖路那边相对好停，建议提前半小时到达",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是关于浙江省人民医院停车情况的知识性信息，属于可复用的地点特征，未来如果再去该医院可以参考",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "368653a5-0244-4803-897c-66b29b9c89d7",
    "content": "用户需要在2024年6月18日早上8点50分去萧山机场T3航站楼接表弟，表弟乘坐MU5432航班，预计9点半到达",
    "retention_type": "episodic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是一个具体时间点的单一事件，包含明确的时间、地点、人物和航班信息，需要提前提醒用户出发，具有明确的使用价值",
      "time_normalized": false
    },
    "invalid_at": "2024-06-18T00:00:00",
    "vector": null
  },
  {
    "id": "c783a7c1-e0fe-41ca-a7a6-465c74850d3b",
    "content": "用户偏好在路线规划时不走高速，选择普通道路",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户的一个持续性导航偏好，类似于已有的避开高架隧道偏好，属于可在未来多次路线规划中使用的语义记忆。虽然助手调用了导航工具，但记忆系统需要独立保存此偏好信息",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "bdd84460-524b-46ff-9f8f-062836195b19",
    "content": "用户有一个儿子，今年9岁，上三年级，对航天非常感兴趣，学校科学课正在学习神舟飞船，梦想长大后当航天员",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": "2024-06-18T00:00:00",
    "metadata": {
      "reason": "补充儿子的具体年龄、年级和更详细的兴趣描述，这些是长期稳定的家庭成员信息，未来在推荐教育内容、活动场馆时可以更精准地匹配年龄段",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "09efc4a9-4fea-4ffa-b30f-568a8cddd1f7",
    "content": "用户计划在2024年6月22日或23日周末带儿子去博物馆或科技馆，希望参观航天相关展区",
    "retention_type": "episodic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是一个具体时间范围内的计划事件，包含明确的时间（本周末）、活动内容和目的，可用于提醒和推荐",
      "time_normalized": false
    },
    "invalid_at": "2024-06-23T00:00:00",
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
   - 结合 当前时间: 2024-06-18 07:35:24 判断是否需要提醒用户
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

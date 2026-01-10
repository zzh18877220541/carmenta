# Recaller Prompt #4

- **Agent**: recaller
- **ID**: 4
- **Time**: 2026-01-10 10:34:12
- **Session**: 2
- **Turn**: 3

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-16 07:52:18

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
    "text": "您好！正在为您查询试驾预约信息...我看到您有一个试驾预约，请问您预约的是哪家4S店、什么时间、试驾哪款车型呢？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_schedules",
      "description": null,
      "arguments": {
        "keyword": "试驾"
      }
    }
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "哦对，我预约的是今天上午10点，在滨江区的宝马4S店，想试驾新款的X3。",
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
    "text": "好的，我记下了！今天上午10点在滨江区宝马4S店试驾新款X3。现在是7点52分，距离预约还有2小时左右，需要我帮您规划一下去4S店的路线吗？这样可以预留足够的时间。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "save_memory",
      "description": null,
      "arguments": {
        "type": "schedule",
        "content": "用户预约今天上午10点在滨江区宝马4S店试驾新款X3"
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "好的，麻烦帮我导航过去吧。我想早点到，路上时间够吗？",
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
好的，麻烦帮我导航过去吧。我想早点到，路上时间够吗？

### 当前阶段描述
导航到4S店并调用路线规划工具，预留时间缓冲

### 记忆库中的所有记忆
```json
[
  {
    "id": "6bdc7874-6868-4f1e-bb57-f9e4e3753c67",
    "content": "用户偏好在路线规划时避开高架和隧道，认为这些路段在上下班时间特别容易拥堵",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2026-01-09T18:37:53.252066",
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
    "updated_at": "2026-01-09T18:37:53.252099",
    "metadata": {
      "reason": "这是关于浙江省人民医院停车情况的知识性信息，属于可复用的地点特征，未来如果再去该医院可以参考",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "c783a7c1-e0fe-41ca-a7a6-465c74850d3b",
    "content": "用户偏好在路线规划时不走高速，选择普通道路",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": "2026-01-09T18:37:53.252121",
    "metadata": {
      "reason": "这是用户的一个持续性导航偏好，类似于已有的避开高架隧道偏好，属于可在未来多次路线规划中使用的语义记忆。虽然助手调用了导航工具，但记忆系统需要独立保存此偏好信息",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "bdd84460-524b-46ff-9f8f-062836195b19",
    "content": "用户有一个儿子，今年9岁，上三年级，对航天非常感兴趣，学校科学课正在学习神舟飞船，梦想长大后当航天员；最近数学成绩有所下滑，做题时容易粗心大意",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": "2024-06-18T00:00:00",
    "metadata": {
      "reason": "补充儿子的学习状况信息，数学粗心是一个持续性的学习特征，未来在教育建议和学习辅导方面有参考价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "09efc4a9-4fea-4ffa-b30f-568a8cddd1f7",
    "content": "用户计划在2024年6月22日2024年6月22日（周六）带儿子去浙江省科技馆参观航天航空展区",
    "retention_type": "episodic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": "2024-06-18T00:00:00",
    "metadata": {
      "reason": "用户明确确定了具体日期（这周六）和地点（省科技馆），需要更新之前模糊的周末计划为具体的行程安排",
      "time_normalized": true
    },
    "invalid_at": "2024-06-23T00:00:00",
    "vector": null
  },
  {
    "id": "84296d93-6857-4398-8e43-5a6bfdba039e",
    "content": "用户预约在2024年6月16日上午10点，在滨江区宝马4S店试驾新款X3",
    "retention_type": "episodic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是一个发生在具体时间点的单一事件，属于情节记忆。虽然助手调用了save_memory工具，但记忆系统需要独立保存此预约信息，以便在未来提供相关提醒和服务",
      "time_normalized": false
    },
    "invalid_at": "2024-06-16T00:00:00",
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
   - 结合 当前时间: 2024-06-16 07:52:18 判断是否需要提醒用户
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

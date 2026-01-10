# Recaller Prompt #12

- **Agent**: recaller
- **ID**: 12
- **Time**: 2026-01-09 18:34:46
- **Session**: 3
- **Turn**: 4

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-17 08:42:17

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，这雾也太大了，前面基本看不清了，现在怎么开比较安全？",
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
    "text": "主人，现在能见度确实很低，我建议您立即开启前后雾灯，降低车速至40公里以内，并保持安全车距。正在为您开启雾灯...已开启，同时我会加强雷达预警功能，有危险会及时提醒您。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "car_control",
      "description": null,
      "arguments": {
        "part": "headlights",
        "action": "fog_light_on"
      }
    }
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "好的，那帮我查一下现在这条路的能见度和路况怎么样，看看前面还堵不堵。对了顺便提醒你一下，明天早上8点50分我要去萧山机场T3航站楼接我表弟，他坐的是MU5432航班，大概9点半到，你到时候提前提醒我出发。",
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
    "text": "好的，正在为您查询当前道路能见度和路况信息...已查询完成，目前能见度仅50米左右，前方2公里处有轻微拥堵，建议您继续保持低速行驶。另外提醒您一下，明天早上8点50分您要去萧山机场T3航站楼接表弟，MU5432航班9点半到，我会提前提醒您出发的。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "get_weather",
      "description": null,
      "arguments": {
        "query_type": "current",
        "location": "当前位置"
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "嗯，这大雾天气确实挺影响出行的。对了，我突然想起来，明天这种天气会不会影响航班啊？我表弟明天早上9点半到萧山机场，东航MU5432那趟，你帮我查一下大雾天气对航班起降有没有影响，我要不要调整一下接机时间？",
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
    "text": "您考虑得很周到！大雾天气确实对航班起降影响很大，能见度低于一定标准时航班会延误甚至取消。正在为您查询明天萧山机场的天气情况以及对MU5432航班的影响...查询完成，明天萧山机场预计上午有轻雾，能见度在300米左右，对航班起降会有一定影响，建议您出发前先确认一下航班动态。我建议您明天早上7点半左右再查一次航班实时信息，如果航班延误的话，我会及时提醒您调整出发时间，避免在机场等太久。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "get_weather",
      "description": null,
      "arguments": {
        "query_type": "forecast",
        "location": "萧山机场",
        "date": "2024-06-18"
      }
    }
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "嗯好，那你到时候帮我实时监控一下航班动态。现在这能见度太低了，我感觉车速有点快，你帮我盯紧前面，有情况马上提醒我。",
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
嗯好，那你到时候帮我实时监控一下航班动态。现在这能见度太低了，我感觉车速有点快，你帮我盯紧前面，有情况马上提醒我。

### 当前阶段描述
持续监控雷达预警并提醒保持安全车距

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
   - 结合 当前时间: 2024-06-17 08:42:17 判断是否需要提醒用户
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

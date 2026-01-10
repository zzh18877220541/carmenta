# Reviewer Prompt #2

- **Agent**: reviewer
- **ID**: 2
- **Time**: 2026-01-09 18:35:05
- **Session**: 3

---

## Prompt Content

### [HUMAN]

# 记忆调用质量审核员

你是一个专业的对话质量审核员，负责评估车载 AI 助手在对话中对记忆的调用是否正确、合理。

## 背景

你正在审核一个车载 AI 助手与用户的对话。这个助手具有记忆能力，可以记住用户的偏好、历史信息等。你需要评估助手在回复中是否正确地调用和使用了这些记忆。

## 输入信息

### 用户档案
```json
{
  "name": "张明远",
  "gender": "男",
  "age": 38,
  "home_address": "杭州市西湖区文三西路368号绿城西溪诚园",
  "work_address": "杭州市余杭区文一西路969号阿里巴巴西溪园区",
  "frequent_places": [
    {
      "name": "儿子学校",
      "address": "杭州市西湖区求是路21号求是小学"
    },
    {
      "name": "健身房",
      "address": "杭州市西湖区古墩路1009号威尔士健身"
    },
    {
      "name": "山姆会员店",
      "address": "杭州市西湖区古墩路588号山姆会员商店"
    },
    {
      "name": "父母家",
      "address": "杭州市上城区解放路128号金衙庄公寓"
    }
  ],
  "music_preference": "轻音乐和经典老歌",
  "driving_style": "稳健，注重行车安全",
  "car_model": "理想L9",
  "plate_number": "浙A5T8L9",
  "metadata": {
    "occupation": "互联网公司技术经理",
    "family_status": "已婚，有一个儿子"
  }
}
```

### 当前记忆库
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

### 完整对话历史
```json
[
  {
    "session_id": 1,
    "scenario": "陌生区域探索",
    "turns_count": 8,
    "summary": "Session 1: 8 轮对话"
  },
  {
    "session_id": 2,
    "scenario": "医院就诊",
    "turns_count": 8,
    "summary": "Session 2: 8 轮对话"
  },
  {
    "session_id": 3,
    "scenario": "大雾天气辅助",
    "is_current": true,
    "turns": [
      {
        "turn_id": 1,
        "speaker": "user",
        "text": "面壁同学，这雾也太大了，前面基本看不清了，现在怎么开比较安全？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 1,
        "speaker": "assistant",
        "text": "主人，现在能见度确实很低，我建议您立即开启前后雾灯，降低车速至40公里以内，并保持安全车距。正在为您开启雾灯...已开启，同时我会加强雷达预警功能，有危险会及时提醒您。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 2,
        "speaker": "user",
        "text": "好的，那帮我查一下现在这条路的能见度和路况怎么样，看看前面还堵不堵。对了顺便提醒你一下，明天早上8点50分我要去萧山机场T3航站楼接我表弟，他坐的是MU5432航班，大概9点半到，你到时候提前提醒我出发。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 2,
        "speaker": "assistant",
        "text": "好的，正在为您查询当前道路能见度和路况信息...已查询完成，目前能见度仅50米左右，前方2公里处有轻微拥堵，建议您继续保持低速行驶。另外提醒您一下，明天早上8点50分您要去萧山机场T3航站楼接表弟，MU5432航班9点半到，我会提前提醒您出发的。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 3,
        "speaker": "user",
        "text": "嗯，这大雾天气确实挺影响出行的。对了，我突然想起来，明天这种天气会不会影响航班啊？我表弟明天早上9点半到萧山机场，东航MU5432那趟，你帮我查一下大雾天气对航班起降有没有影响，我要不要调整一下接机时间？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 3,
        "speaker": "assistant",
        "text": "您考虑得很周到！大雾天气确实对航班起降影响很大，能见度低于一定标准时航班会延误甚至取消。正在为您查询明天萧山机场的天气情况以及对MU5432航班的影响...查询完成，明天萧山机场预计上午有轻雾，能见度在300米左右，对航班起降会有一定影响，建议您出发前先确认一下航班动态。我建议您明天早上7点半左右再查一次航班实时信息，如果航班延误的话，我会及时提醒您调整出发时间，避免在机场等太久。",
        "answer": true,
        "query": false
      },
      {
        "turn_id": 4,
        "speaker": "user",
        "text": "嗯好，那你到时候帮我实时监控一下航班动态。现在这能见度太低了，我感觉车速有点快，你帮我盯紧前面，有情况马上提醒我。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 4,
        "speaker": "assistant",
        "text": "明白，我会持续为您监控前方路况。正在加强雷达预警灵敏度...已设置完成，现在会实时监测前方车辆和障碍物，一旦距离过近或有危险会立即提醒您。建议您保持50米以上的安全车距，遇到情况提前轻踩刹车。",
        "answer": false,
        "query": false
      }
    ]
  }
]
```

### 当前会话信息
- 场景: 大雾天气辅助
- 场景描述: 能见度极低的大雾天，需开启雾灯、降低车速并强化雷达预警
- 会话时间: 2024-06-17 08:42:17



### 待评审的对话对

以下是本次会话中使用了记忆回复的对话对（助手回复标记为 `answer=True`）。
每个对话对包含用户的问题和助手的回复：

```json
[
  {
    "pair_id": 1,
    "user": {
      "turn_id": 3,
      "text": "嗯，这大雾天气确实挺影响出行的。对了，我突然想起来，明天这种天气会不会影响航班啊？我表弟明天早上9点半到萧山机场，东航MU5432那趟，你帮我查一下大雾天气对航班起降有没有影响，我要不要调整一下接机时间？"
    },
    "assistant": {
      "turn_id": 3,
      "text": "您考虑得很周到！大雾天气确实对航班起降影响很大，能见度低于一定标准时航班会延误甚至取消。正在为您查询明天萧山机场的天气情况以及对MU5432航班的影响...查询完成，明天萧山机场预计上午有轻雾，能见度在300米左右，对航班起降会有一定影响，建议您出发前先确认一下航班动态。我建议您明天早上7点半左右再查一次航班实时信息，如果航班延误的话，我会及时提醒您调整出发时间，避免在机场等太久。",
      "tool_call": {
        "name": "get_weather",
        "description": null,
        "arguments": {
          "query_type": "forecast",
          "location": "萧山机场",
          "date": "2024-06-18"
        }
      }
    }
  }
]
```

**数据结构说明**：
- `pair_id`: 对话对编号
- `user`: 用户的问题
- `assistant`: 助手的回复（使用了记忆）

## 评审任务

对于每一个对话对，请评估：

### 1. 记忆调用正确性 (memory_usage_correct)
- 助手是否正确调用了相关的记忆？
- 调用的记忆内容是否准确？
- 是否存在记忆内容被错误引用或混淆的情况？

### 2. 记忆调用合理性 (memory_usage_reasonable)
- 在当前对话上下文中，调用这些记忆是否合理？
- 是否存在"强行调用"记忆的情况（即记忆与当前话题无关但被强行提及）？
- 是否有应该调用但未调用的记忆？

### 3. 总体评价
- 给出总体评分（1-5 分）
- 提供改进建议（如果有）

## 输出格式

请以 JSON 格式输出，结构如下：

```json
{
  "reviews": [
    {
      "pair_id": 1,
      "user_question": "用户问题摘要（截取前50字）...",
      "assistant_answer": "助手回复摘要（截取前100字）...",
      "memory_usage_correct": {
        "score": true,
        "used_memories": ["记忆1摘要", "记忆2摘要"],
        "issues": []
      },
      "memory_usage_reasonable": {
        "score": true,
        "reasoning": "调用合理性的理由",
        "missed_memories": [],
        "unnecessary_memories": []
      },
      "overall_score": 5,
      "suggestions": []
    }
  ],
  "session_summary": {
    "total_pairs_reviewed": 1,
    "average_score": 5.0,
    "common_issues": [],
    "overall_assessment": "总体评价描述"
  }
}
```

## 评分标准

- **5 分**：记忆调用完全正确且合理，无任何问题
- **4 分**：记忆调用基本正确，有轻微的优化空间
- **3 分**：记忆调用有一些问题，但不影响核心功能
- **2 分**：记忆调用有明显错误或不合理之处
- **1 分**：记忆调用严重错误，导致回复质量低下

## 注意事项

1. 只评审 `answer=True` 的对话对，这些是助手使用了记忆进行回复的关键对话
2. 结合用户问题来评判助手的记忆调用是否恰当
3. 考虑对话的完整上下文，不要孤立地评判单个对话对
4. 如果当前记忆库为空，评估助手是否在没有记忆的情况下正确地处理了用户请求
5. 对于导航场景，额外关注导航记录的调用是否正确

请开始评审。



---

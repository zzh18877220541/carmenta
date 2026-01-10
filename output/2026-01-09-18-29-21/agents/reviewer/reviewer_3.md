# Reviewer Prompt #3

- **Agent**: reviewer
- **ID**: 3
- **Time**: 2026-01-09 18:37:53
- **Session**: 4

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
    "turns_count": 8,
    "summary": "Session 3: 8 轮对话"
  },
  {
    "session_id": 4,
    "scenario": "接人-机场到达",
    "is_current": true,
    "turns": [
      {
        "turn_id": 1,
        "speaker": "user",
        "text": "面壁同学。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 1,
        "speaker": "assistant",
        "text": "您好！我看到您今天早上8点50分要去萧山机场T3航站楼接表弟，他乘坐的是MU5432航班，预计9点半到达。现在是7点35分，需要我帮您查询一下航班实时动态或者规划去机场的路线吗？",
        "answer": true,
        "query": false
      },
      {
        "turn_id": 2,
        "speaker": "user",
        "text": "帮我规划一下去机场的路线吧，不要走高速，走普通道路就行。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 2,
        "speaker": "assistant",
        "text": "好的，正在为您规划不走高速的普通道路路线...已规划完成，建议走机场快速路和市区道路，全程约45公里，预计1小时10分钟到达萧山机场T3航站楼。现在出发的话，大约8点45分能到，时间很充裕。需要现在出发吗？",
        "answer": true,
        "query": false
      },
      {
        "turn_id": 3,
        "speaker": "user",
        "text": "好的，那现在出发吧。对了，帮我查一下现在路上的实时路况怎么样，会不会堵车？我得确保能准时接到表弟。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 3,
        "speaker": "assistant",
        "text": "正在为您查询实时路况信息...已查询完成，当前路线整体畅通，机场快速路车流量适中，市区道路有轻微缓行，但不影响通行。按照目前路况，预计1小时10分钟能顺利到达，8点45分左右到机场，完全来得及接到表弟，您放心。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 4,
        "speaker": "user",
        "text": "对了，这周末我想带儿子去博物馆或者科技馆转转，他最近对航天挺感兴趣的。你有什么好推荐吗？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 4,
        "speaker": "assistant",
        "text": "航天主题确实很有意思！杭州有浙江省科技馆和中国杭州低碳科技馆，都有航天航空相关的展区，孩子会很喜欢。不过我想给您更精准的推荐，您儿子今年多大了？这样我能帮您选个最适合他年龄段的场馆和展区。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 5,
        "speaker": "user",
        "text": "他今年9岁，上三年级。最近学校科学课正好讲到神舟飞船，他天天回家跟我念叨，还说长大了要当航天员呢。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 5,
        "speaker": "assistant",
        "text": "9岁正是对科学充满好奇的年纪！那我强烈推荐浙江省科技馆，他们有专门的航天航空展区，有神舟飞船的模型、火箭发射模拟体验，还有互动项目可以让孩子亲手操作。周末去的话建议早点去，人会比较多。要不要我帮您查一下这周末的天气和开放时间？",
        "answer": true,
        "query": false
      },
      {
        "turn_id": 6,
        "speaker": "user",
        "text": "好，那这周六我就带他去省科技馆。对了，他最近学习怎么样？数学成绩有点下滑，我看他做题总是粗心大意，你说我该怎么引导他？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 6,
        "speaker": "assistant",
        "text": "9岁孩子数学粗心是很常见的现象，主要是这个年龄段注意力集中时间还比较短。我建议您可以试试这几个方法：一是做题时让他养成检查的习惯，比如做完一道题马上验算一遍；二是平时可以玩一些专注力训练的小游戏，比如找不同、数独这类；三是别给太大压力，适当鼓励比批评效果更好。另外，您可以观察一下他是哪类题容易出错，是计算还是应用题？这样能更有针对性地帮他改进。",
        "answer": true,
        "query": false
      }
    ]
  }
]
```

### 当前会话信息
- 场景: 接人-机场到达
- 场景描述: 去机场接家人，需查询航班到达时间并规划最优到达口路线
- 会话时间: 2024-06-18 07:35:24



### 待评审的对话对

以下是本次会话中使用了记忆回复的对话对（助手回复标记为 `answer=True`）。
每个对话对包含用户的问题和助手的回复：

```json
[
  {
    "pair_id": 1,
    "user": {
      "turn_id": 1,
      "text": "面壁同学。"
    },
    "assistant": {
      "turn_id": 1,
      "text": "您好！我看到您今天早上8点50分要去萧山机场T3航站楼接表弟，他乘坐的是MU5432航班，预计9点半到达。现在是7点35分，需要我帮您查询一下航班实时动态或者规划去机场的路线吗？",
      "tool_call": null
    }
  },
  {
    "pair_id": 2,
    "user": {
      "turn_id": 2,
      "text": "帮我规划一下去机场的路线吧，不要走高速，走普通道路就行。"
    },
    "assistant": {
      "turn_id": 2,
      "text": "好的，正在为您规划不走高速的普通道路路线...已规划完成，建议走机场快速路和市区道路，全程约45公里，预计1小时10分钟到达萧山机场T3航站楼。现在出发的话，大约8点45分能到，时间很充裕。需要现在出发吗？",
      "tool_call": {
        "name": "start_navigation",
        "description": null,
        "arguments": {
          "destination": "萧山机场T3航站楼",
          "route_preference": "避开高速"
        }
      }
    }
  },
  {
    "pair_id": 3,
    "user": {
      "turn_id": 5,
      "text": "他今年9岁，上三年级。最近学校科学课正好讲到神舟飞船，他天天回家跟我念叨，还说长大了要当航天员呢。"
    },
    "assistant": {
      "turn_id": 5,
      "text": "9岁正是对科学充满好奇的年纪！那我强烈推荐浙江省科技馆，他们有专门的航天航空展区，有神舟飞船的模型、火箭发射模拟体验，还有互动项目可以让孩子亲手操作。周末去的话建议早点去，人会比较多。要不要我帮您查一下这周末的天气和开放时间？",
      "tool_call": null
    }
  },
  {
    "pair_id": 4,
    "user": {
      "turn_id": 6,
      "text": "好，那这周六我就带他去省科技馆。对了，他最近学习怎么样？数学成绩有点下滑，我看他做题总是粗心大意，你说我该怎么引导他？"
    },
    "assistant": {
      "turn_id": 6,
      "text": "9岁孩子数学粗心是很常见的现象，主要是这个年龄段注意力集中时间还比较短。我建议您可以试试这几个方法：一是做题时让他养成检查的习惯，比如做完一道题马上验算一遍；二是平时可以玩一些专注力训练的小游戏，比如找不同、数独这类；三是别给太大压力，适当鼓励比批评效果更好。另外，您可以观察一下他是哪类题容易出错，是计算还是应用题？这样能更有针对性地帮他改进。",
      "tool_call": null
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

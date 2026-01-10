# Reviewer Prompt #1

- **Agent**: reviewer
- **ID**: 1
- **Time**: 2026-01-10 11:06:09
- **Session**: 1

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
  "name": "张明宇",
  "gender": "男",
  "age": 32,
  "home_address": "杭州市西湖区文三路369号绿城西溪诚园",
  "work_address": "杭州市余杭区文一西路969号阿里巴巴西溪园区",
  "frequent_places": [
    {
      "name": "健身房",
      "address": "杭州市西湖区黄龙体育中心活力多健身"
    },
    {
      "name": "盒马鲜生",
      "address": "杭州市西湖区古墩路1001号银泰城B1层"
    },
    {
      "name": "父母家",
      "address": "杭州市上城区解放路178号金衙庄公寓"
    },
    {
      "name": "西湖景区",
      "address": "杭州市西湖区北山街断桥残雪"
    }
  ],
  "music_preference": "流行音乐和电子音乐",
  "driving_style": "稳健，注重驾驶舒适性",
  "car_model": "蔚来ES6",
  "plate_number": "浙A5F8H2",
  "metadata": {
    "occupation": "互联网公司技术经理",
    "family_status": "已婚，暂无子女"
  }
}
```

### 当前记忆库
```json
[
  {
    "id": "c04f0749-0c6e-4178-9116-07fd5eaceb06",
    "content": "用户的家庭地址是西湖区文三路369号，绿城西溪诚园",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户的家庭地址是重要的个人信息，属于长期稳定的事实性知识，未来可能频繁使用（如导航回家、快递配送等场景）",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "3e6c53dd-2fa1-407f-8e6a-0f54d2e4e983",
    "content": "用户下班后喜欢听轻松的流行音乐来放松心情，平时喜欢周杰伦、林俊杰的歌曲，也喜欢欧美流行歌曲和电音",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-15T00:00:00",
    "metadata": {
      "reason": "用户提供了更详细的音乐偏好信息，包括具体喜欢的歌手和音乐类型，这是对现有音乐偏好记忆的补充和细化",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "71200c49-a95f-498c-8a2c-c4bfb7eee520",
    "content": "用户喜欢听适合开车的歌单，偏好节奏感强的音乐",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户询问适合开车的歌单推荐，表明这是一个使用场景偏好，属于可复现的语义记忆，未来在驾车场景中可以主动推荐相应歌单",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  }
]
```

### 完整对话历史
```json
[
  {
    "session_id": 1,
    "scenario": "晚高峰回家",
    "is_current": true,
    "turns": [
      {
        "turn_id": 1,
        "speaker": "user",
        "text": "面壁同学，带我回家",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 1,
        "speaker": "assistant",
        "text": "好的，请问您家的地址是？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 2,
        "speaker": "user",
        "text": "西湖区文三路369号，绿城西溪诚园",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 2,
        "speaker": "assistant",
        "text": "好的，正在为您规划回家的路线...已规划完成，根据晚高峰情况为您选择了少红绿灯路线，全程约25分钟，现在出发正合适。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 3,
        "speaker": "user",
        "text": "对了，路上放点音乐吧，来点轻松的流行音乐，下班了想放松一下",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 3,
        "speaker": "assistant",
        "text": "好的，正在为您播放轻松的流行音乐...已开始播放，希望能让您放松心情。对了，您平时下班路上比较喜欢听哪些歌手或者歌单呢？我可以帮您记住，以后回家路上直接播放。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 4,
        "speaker": "user",
        "text": "嗯，我平时比较喜欢周杰伦、林俊杰这些，还有一些欧美流行歌曲，偶尔也听听电音。对了，有没有那种适合开车的歌单推荐？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 4,
        "speaker": "assistant",
        "text": "好的，我记住了您的音乐偏好。为您推荐几个适合开车的歌单：「驾车节奏」收录了节奏感强的流行歌曲，「欧美公路」有很多经典的欧美驾驶音乐，还有「电音驾驶」适合想要提神的时候听。我先为您播放一个综合驾车歌单，里面有周杰伦、林俊杰的热门歌曲，还混合了一些欧美流行和电音，您听听看喜不喜欢？",
        "answer": true,
        "query": false
      }
    ]
  }
]
```

### 当前会话信息
- 场景: 晚高峰回家
- 场景描述: 下班高峰回家，偏好少红绿灯或高速优先策略
- 会话时间: 2024-06-15 17:42:35



### 待评审的对话对

以下是本次会话中使用了记忆回复的对话对（助手回复标记为 `answer=True`）。
每个对话对包含用户的问题和助手的回复：

```json
[
  {
    "pair_id": 1,
    "user": {
      "turn_id": 4,
      "text": "嗯，我平时比较喜欢周杰伦、林俊杰这些，还有一些欧美流行歌曲，偶尔也听听电音。对了，有没有那种适合开车的歌单推荐？"
    },
    "assistant": {
      "turn_id": 4,
      "text": "好的，我记住了您的音乐偏好。为您推荐几个适合开车的歌单：「驾车节奏」收录了节奏感强的流行歌曲，「欧美公路」有很多经典的欧美驾驶音乐，还有「电音驾驶」适合想要提神的时候听。我先为您播放一个综合驾车歌单，里面有周杰伦、林俊杰的热门歌曲，还混合了一些欧美流行和电音，您听听看喜不喜欢？",
      "tool_call": {
        "name": "music_play",
        "description": null,
        "arguments": {
          "playlist": "驾车歌单",
          "artists": "周杰伦,林俊杰",
          "genre": "流行,欧美流行,电音"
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

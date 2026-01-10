# Reviewer Prompt #1

- **Agent**: reviewer
- **ID**: 1
- **Time**: 2026-01-10 11:15:14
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
  "name": "张静",
  "gender": "女",
  "age": 32,
  "home_address": "杭州市西湖区文三路368号华星时代广场",
  "work_address": "杭州市滨江区网商路699号阿里巴巴园区",
  "frequent_places": [
    {
      "name": "瑜伽馆",
      "address": "杭州市西湖区黄龙体育中心游泳健身馆"
    },
    {
      "name": "父母家",
      "address": "杭州市上城区望江家园东园35幢"
    },
    {
      "name": "山姆会员店",
      "address": "杭州市西湖区古墩路588号"
    },
    {
      "name": "闺蜜家",
      "address": "杭州市余杭区未来科技城EFC欧美金融城"
    }
  ],
  "music_preference": "轻音乐和流行歌曲",
  "driving_style": "平稳谨慎，注重安全",
  "car_model": "宝马3系",
  "plate_number": "浙A5W8X2",
  "metadata": {
    "occupation": "互联网公司用户体验设计师",
    "family_status": "已婚，暂无子女"
  }
}
```

### 当前记忆库
```json
[
  {
    "id": "068fcf10-6d1f-4af9-877d-5239897988f5",
    "content": "用户偏好中石化加油站，认为油品更靠谱",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户的持续性偏好，属于语义记忆，在未来推荐加油站时可以优先推荐中石化",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "4c448dba-8e2a-4851-ac24-422496da3872",
    "content": "用户在滨江上班",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到去滨江上班，这是一个稳定的工作地点信息，属于语义记忆，未来可用于路线规划、推荐服务等场景",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "619f01bf-6e9b-4cab-ab7f-d04ba9fa4978",
    "content": "用户上班路上喜欢听轻松舒缓的音乐，偏好纯音乐和轻柔的流行歌，喜欢抒情的慢歌，早高峰开车时需要既不犯困又能保持心情平和的音乐",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-15T00:00:00",
    "metadata": {
      "reason": "用户提供了更详细的音乐偏好信息，对现有的音乐偏好记忆进行补充和细化，更新后可以更精准地为用户推荐音乐",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "91e0e526-2d1d-4f72-89e1-e21c57d95eff",
    "content": "用户喜欢谭维维演唱的《如果有来生》",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达了对特定歌曲和演唱者的喜好，这是一个稳定的音乐偏好，属于语义记忆，未来可用于音乐推荐和歌单定制",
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
    "scenario": "加油站补给",
    "is_current": true,
    "turns": [
      {
        "turn_id": 1,
        "speaker": "user",
        "text": "面壁同学，油表灯亮了，帮我找个加油站吧",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 1,
        "speaker": "assistant",
        "text": "好的，正在为您搜索附近的加油站...已找到几个选项，最近的一家距离您2.3公里，油价比较实惠。需要我为您导航过去吗？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 2,
        "speaker": "user",
        "text": "最近的这家是什么品牌的？我平时比较喜欢去中石化，油品感觉更靠谱一些",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 2,
        "speaker": "assistant",
        "text": "好的，我记住了您偏好中石化加油站。正在为您筛选附近的中石化加油站...找到了一家中石化加油站，距离您3.1公里，92号汽油价格7.65元/升，需要为您导航过去吗？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 3,
        "speaker": "user",
        "text": "好的，那就导航到这家中石化吧。顺便问一下，这家加油站在去公司的路上吗？我现在要去滨江上班",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 3,
        "speaker": "assistant",
        "text": "好的，正在为您规划路线...已为您规划好了，这家中石化加油站正好在您去滨江公司的路上，只需绕行500米，不会耽误太多时间。现在开始为您导航。",
        "answer": true,
        "query": false
      },
      {
        "turn_id": 4,
        "speaker": "user",
        "text": "面壁同学，现在路上有点堵，帮我放点轻松的音乐吧，上班路上听点舒缓的比较好",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 4,
        "speaker": "assistant",
        "text": "好的，正在为您播放适合上班路上的轻松舒缓音乐...已为您找到「晨间驾驶轻音乐」歌单，包含轻柔的钢琴曲和新世纪音乐，很适合堵车时放松心情。您平时喜欢听哪种类型的舒缓音乐呢？比如纯音乐、轻音乐还是慢节奏的流行歌曲？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 5,
        "speaker": "user",
        "text": "我平时比较喜欢纯音乐和轻柔一点的流行歌，像一些抒情的慢歌也挺好的。对了，你能给我推荐一些适合早高峰开车听的歌单吗？最好是那种不会让人犯困，又能保持心情平和的",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 5,
        "speaker": "assistant",
        "text": "好的，我记住了您的偏好。为您推荐几个适合早高峰驾驶的歌单：「清晨驾驶精选」包含轻柔的抒情慢歌和钢琴曲，「通勤好心情」融合了舒缓的流行歌和新世纪音乐，还有「晨间轻音乐」都是纯音乐为主。这些歌单节奏适中，既不会让人昏昏欲睡，又能让心情保持平和放松。您想先试听哪个歌单呢？",
        "answer": true,
        "query": false
      },
      {
        "turn_id": 6,
        "speaker": "user",
        "text": "那就先听「通勤好心情」这个吧，听名字感觉挺适合现在的。对了，这个歌单里有没有我之前喜欢的那首《如果有来生》？我记得谭维维唱的那个版本挺好听的",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 6,
        "speaker": "assistant",
        "text": "好的，正在为您播放「通勤好心情」歌单...已开始播放。关于《如果有来生》这首歌，我查了一下这个歌单，里面暂时没有收录谭维维的版本。不过我可以帮您单独播放这首歌，或者把它加入到播放列表中，您看怎么样？",
        "answer": false,
        "query": false
      }
    ]
  }
]
```

### 当前会话信息
- 场景: 加油站补给
- 场景描述: 油量预警（针对混动/燃油车），需寻找顺路且油价合适的加油站
- 会话时间: 2024-06-15 08:27:35



### 待评审的对话对

以下是本次会话中使用了记忆回复的对话对（助手回复标记为 `answer=True`）。
每个对话对包含用户的问题和助手的回复：

```json
[
  {
    "pair_id": 1,
    "user": {
      "turn_id": 3,
      "text": "好的，那就导航到这家中石化吧。顺便问一下，这家加油站在去公司的路上吗？我现在要去滨江上班"
    },
    "assistant": {
      "turn_id": 3,
      "text": "好的，正在为您规划路线...已为您规划好了，这家中石化加油站正好在您去滨江公司的路上，只需绕行500米，不会耽误太多时间。现在开始为您导航。",
      "tool_call": {
        "name": "start_navigation",
        "description": null,
        "arguments": {
          "destination": "中石化加油站",
          "route_preference": "顺路"
        }
      }
    }
  },
  {
    "pair_id": 2,
    "user": {
      "turn_id": 5,
      "text": "我平时比较喜欢纯音乐和轻柔一点的流行歌，像一些抒情的慢歌也挺好的。对了，你能给我推荐一些适合早高峰开车听的歌单吗？最好是那种不会让人犯困，又能保持心情平和的"
    },
    "assistant": {
      "turn_id": 5,
      "text": "好的，我记住了您的偏好。为您推荐几个适合早高峰驾驶的歌单：「清晨驾驶精选」包含轻柔的抒情慢歌和钢琴曲，「通勤好心情」融合了舒缓的流行歌和新世纪音乐，还有「晨间轻音乐」都是纯音乐为主。这些歌单节奏适中，既不会让人昏昏欲睡，又能让心情保持平和放松。您想先试听哪个歌单呢？",
      "tool_call": {
        "name": "save_memory",
        "description": null,
        "arguments": {
          "type": "偏好记忆",
          "content": "用户喜欢纯音乐和轻柔的流行歌，喜欢抒情的慢歌，早高峰开车时偏好既不犯困又能保持心情平和的音乐"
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

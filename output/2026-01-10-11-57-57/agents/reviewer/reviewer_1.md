# Reviewer Prompt #1

- **Agent**: reviewer
- **ID**: 1
- **Time**: 2026-01-10 12:00:21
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
  "home_address": "杭州市西湖区文三西路绿城西溪诚园",
  "work_address": "杭州市余杭区文一西路969号阿里巴巴西溪园区",
  "frequent_places": [
    {
      "name": "瑜伽馆",
      "address": "杭州市西湖区古墩路印象城购物中心三楼"
    },
    {
      "name": "山姆会员店",
      "address": "杭州市西湖区古墩路588号"
    },
    {
      "name": "父母家",
      "address": "杭州市上城区望江路金色家园"
    },
    {
      "name": "西湖景区",
      "address": "杭州市西湖区龙井路1号"
    }
  ],
  "music_preference": "轻音乐和民谣",
  "driving_style": "平稳谨慎，注重安全",
  "car_model": "特斯拉Model Y",
  "plate_number": "浙A5F8K2",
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
    "id": "7e09760c-71d0-44d9-8f51-073988fbcf4b",
    "content": "用户车上配有防滑链，但不确定使用时机",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是关于用户车辆配置的持续性信息，属于稳定的事实知识，未来在类似路况下可以提供针对性建议",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "cdd75882-c3aa-4737-9294-e6669f6b0f75",
    "content": "用户希望在冰雪天气驾驶时自动播放轻音乐和民谣（如赵雷、陈粒风格的舒缓音乐），要求既能放松又不影响注意力",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-15T00:00:00",
    "metadata": {
      "reason": "用户明确要求在冰雪天气驾驶时自动播放特定风格音乐，这是对已有记忆'用户在紧张的驾驶情况下喜欢通过听舒缓音乐来放松'的具体化和补充，将场景、音乐风格、自动化需求整合为更完整的偏好设置",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "4dc8841e-65cf-484d-b721-70c9bce1f6a6",
    "content": "用户喜欢听轻音乐和民谣，喜欢的歌手包括赵雷、陈粒，也喜欢纯音乐",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户的音乐偏好，属于持续性的兴趣爱好，未来可以用于音乐推荐和个性化服务",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "3d8831d8-8c5e-4203-92fa-6318f613d644",
    "content": "用户在开车时偏好舒缓但不太催眠的音乐，需要在放松和保持注意力之间取得平衡",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户在驾驶场景下对音乐的具体要求，体现了安全意识，可以与已有的'紧张驾驶时听舒缓音乐'记忆形成补充，未来推荐音乐时需要考虑这个平衡点",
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
    "scenario": "冰雪天气行驶",
    "is_current": true,
    "turns": [
      {
        "turn_id": 1,
        "speaker": "user",
        "text": "面壁同学，现在路面好滑啊，感觉有结冰",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 1,
        "speaker": "assistant",
        "text": "收到，路面结冰确实很危险。我建议您降低车速，保持安全车距，需要我帮您开启雪地模式吗？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 2,
        "speaker": "user",
        "text": "好的，麻烦帮我开启一下。对了，这种路况需要装防滑链吗？我车上好像有，但不太确定什么时候该用",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 2,
        "speaker": "assistant",
        "text": "正在为您开启雪地模式...已开启，车辆已切换到雪地驾驶模式，系统会自动调整牵引力控制。关于防滑链，一般在积雪或结冰特别严重、车辆打滑明显的情况下才需要安装。如果只是薄冰或湿滑路面，开启雪地模式、降低车速就够了。您现在路面情况严重吗？如果积雪很厚或坡道打滑厉害，建议装上防滑链更安全。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 3,
        "speaker": "user",
        "text": "挡风玻璃起雾了，视线有点不太清楚，能帮我除一下雾吗？顺便把温度调高一点，车里有点冷",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 3,
        "speaker": "assistant",
        "text": "正在为您开启除霜除雾功能并调高温度...已开启，前挡风玻璃除雾已启动，同时已将空调温度调高，很快就会暖和起来，视线也会变清晰。冰雪天气记得保持安全车距哦。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 4,
        "speaker": "user",
        "text": "谢谢，现在舒服多了。对了，这种天气开车有点紧张，能不能放点舒缓的音乐帮我放松一下？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 4,
        "speaker": "assistant",
        "text": "好的，没问题。不过我想先了解一下，您平时喜欢听什么类型的舒缓音乐呢？比如轻音乐、古典乐、钢琴曲，或者有特别喜欢的歌手吗？这样我可以为您推荐更合适的音乐。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 5,
        "speaker": "user",
        "text": "我平时喜欢听轻音乐和民谣，像赵雷、陈粒那种，或者纯音乐也行。这种天气开车确实需要放松点，但也不能太催眠，你有什么推荐吗？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 5,
        "speaker": "assistant",
        "text": "明白了，您喜欢赵雷、陈粒这种风格。考虑到现在是冰雪路况，我给您推荐一些舒缓但不会太催眠的民谣和轻音乐，既能帮您放松紧张情绪，又能保持适度的注意力。正在为您播放适合当前驾驶场景的音乐...已开始播放，音量已调到合适档位，祝您安全驾驶。",
        "answer": true,
        "query": false
      },
      {
        "turn_id": 6,
        "speaker": "user",
        "text": "好的，那就按这个风格来吧。以后下雪天开车的时候，你能不能记住自动给我放这类音乐？每次都要说一遍还挺麻烦的",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 6,
        "speaker": "assistant",
        "text": "好的，我已经记住了。以后遇到冰雪天气驾驶时，我会自动为您播放轻音乐和民谣风格的歌曲，既能帮您放松又不会影响注意力。您专心开车就好，安全第一。",
        "answer": true,
        "query": false
      }
    ]
  }
]
```

### 当前会话信息
- 场景: 冰雪天气行驶
- 场景描述: 遭遇冰雪湿滑路面，需开启雪地模式、提示防滑链使用及除霜除雾
- 会话时间: 2024-06-15 08:42:36



### 待评审的对话对

以下是本次会话中使用了记忆回复的对话对（助手回复标记为 `answer=True`）。
每个对话对包含用户的问题和助手的回复：

```json
[
  {
    "pair_id": 1,
    "user": {
      "turn_id": 5,
      "text": "我平时喜欢听轻音乐和民谣，像赵雷、陈粒那种，或者纯音乐也行。这种天气开车确实需要放松点，但也不能太催眠，你有什么推荐吗？"
    },
    "assistant": {
      "turn_id": 5,
      "text": "明白了，您喜欢赵雷、陈粒这种风格。考虑到现在是冰雪路况，我给您推荐一些舒缓但不会太催眠的民谣和轻音乐，既能帮您放松紧张情绪，又能保持适度的注意力。正在为您播放适合当前驾驶场景的音乐...已开始播放，音量已调到合适档位，祝您安全驾驶。",
      "tool_call": {
        "name": "music_play",
        "description": null,
        "arguments": {
          "genre": "轻音乐/民谣",
          "artist": "赵雷/陈粒",
          "mood": "舒缓放松"
        }
      }
    }
  },
  {
    "pair_id": 2,
    "user": {
      "turn_id": 6,
      "text": "好的，那就按这个风格来吧。以后下雪天开车的时候，你能不能记住自动给我放这类音乐？每次都要说一遍还挺麻烦的"
    },
    "assistant": {
      "turn_id": 6,
      "text": "好的，我已经记住了。以后遇到冰雪天气驾驶时，我会自动为您播放轻音乐和民谣风格的歌曲，既能帮您放松又不会影响注意力。您专心开车就好，安全第一。",
      "tool_call": {
        "name": "save_memory",
        "description": null,
        "arguments": {
          "content": "用户希望在冰雪天气驾驶时自动播放轻音乐和民谣（如赵雷、陈粒风格），要求舒缓但不催眠，能放松心情又保持注意力",
          "retention_type": "semantic",
          "metadata": {
            "reason": "用户明确要求在特定场景（冰雪天气驾驶）下自动播放特定风格的音乐，这是一个场景化的个性化偏好设置",
            "scene": "冰雪天气驾驶"
          }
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

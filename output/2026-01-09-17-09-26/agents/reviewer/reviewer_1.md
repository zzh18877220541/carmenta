# Reviewer Prompt #1

- **Agent**: reviewer
- **ID**: 1
- **Time**: 2026-01-09 17:13:46
- **Session**: 2
- **Turn**: 0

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
  "home_address": "杭州市西湖区文三路128号紫金小区",
  "work_address": "杭州市滨江区网商路699号阿里巴巴园区",
  "frequent_places": [
    {
      "name": "瑜伽馆",
      "address": "杭州市西湖区黄龙体育中心D区"
    },
    {
      "name": "父母家",
      "address": "杭州市上城区解放路98号金衙庄公寓"
    },
    {
      "name": "山姆会员店",
      "address": "杭州市西湖区古墩路588号"
    },
    {
      "name": "闺蜜家",
      "address": "杭州市余杭区文一西路969号万科星空公寓"
    }
  ],
  "music_preference": "轻音乐和民谣",
  "driving_style": "谨慎平稳，注重安全",
  "car_model": "特斯拉Model Y",
  "plate_number": "浙A7E8V2",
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
    "id": "f6ff4a6a-e5f0-4fa9-8238-6b9a7fbe2864",
    "content": "用户有山姆会员店的会员资格，会去山姆会员店购物",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到要去山姆会员店购物，说明用户是山姆会员店的会员，这是一个持续性的用户特征信息，未来可能用于推荐购物地点或规划路线",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "af6b8751-1a41-44b3-9d4f-7e15009e590c",
    "content": "用户的公司在滨江区",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到现在在滨江区公司，这是一个稳定的地理位置信息，未来可用于路线规划、通勤建议等场景",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "1e07add1-6463-4b1c-8c9d-1b5f932e36aa",
    "content": "用户的家在古墩路山姆会员店附近",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到古墩路山姆离家近，这是关于用户居住地的重要位置信息，未来可用于路线规划、推荐服务等",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "4a61a10c-5b90-44d2-8a0a-12e109b156a9",
    "content": "用户常去的星巴克门店：西湖银泰店（杭州市西湖区延安路530号西湖银泰城1层）",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户主动提到这家星巴克门店，表明可能是常去的地点，这是一个持续性的偏好信息，未来可用于推荐附近服务、规划路线等场景",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "6be5d83a-63dd-4369-a965-e0d89c073c9c",
    "content": "用户的饮食偏好：喜欢清淡口味，喜欢粤菜、日料、江浙菜；不喜欢太辣的川菜湘菜，不喜欢油太重的菜",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户明确表达的饮食偏好和口味特征，属于长期稳定的个人特征，未来在推荐餐厅、点餐建议等场景中有重要参考价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "7b46a5e8-970a-46da-9ce7-46eeabec656b",
    "content": "用户注重健康饮食，偏好低热量、高纤维的食物选择（如燕麦奶、全麦面包等）",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户主动强调自己的饮食是健康选择，并详细说明了选择燕麦拿铁和全麦三明治的健康考量，这反映了用户持续性的健康饮食偏好，未来可用于餐饮推荐、饮食建议等场景",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "7c124ca8-dd76-4f6b-9d8f-ee00513aa8c7",
    "content": "用户每周去瑜伽馆锻炼",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到每周去瑜伽馆锻炼，这是一个持续性的运动习惯，未来可用于健康建议、日程规划、周边服务推荐等场景",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "a396b775-96af-44be-bc0b-83423b5d5981",
    "content": "用户久坐办公室工作，因此注重通过饮食控制和运动来保持健康",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到久坐办公室需要控制饮食和运动，这是关于用户工作状态和健康管理理念的重要信息，可用于健康建议、生活方式推荐等场景",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "189866f2-37aa-4ff5-b12b-4ecfb784d83c",
    "content": "用户对燕麦奶的口感不太习惯，觉得与牛奶有区别",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到燕麦奶口感不太习惯，这是关于用户饮品偏好的细节信息，未来在推荐饮品时可以作为参考",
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
    "scenario": "顺路超市购物",
    "turns_count": 8,
    "summary": "Session 1: 8 轮对话"
  },
  {
    "session_id": 2,
    "scenario": "外卖自取",
    "is_current": true,
    "turns": [
      {
        "turn_id": 1,
        "speaker": "user",
        "text": "面壁同学，我点的外卖到了，帮我导航去店里取一下餐",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 1,
        "speaker": "assistant",
        "text": "好的，我来帮您导航去取餐。请问您点的是哪家店呢？告诉我店名或者具体位置就行。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 2,
        "speaker": "user",
        "text": "是星巴克，西湖银泰那家，你帮我查一下地址导航过去吧",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 2,
        "speaker": "assistant",
        "text": "正在为您查询西湖银泰星巴克的位置...已查到，位于杭州市西湖区延安路530号西湖银泰城1层。现在为您规划路线，全程约15分钟，预计11:57到达，正好赶上取餐时间。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 3,
        "speaker": "user",
        "text": "对了，顺便问一下，这附近有没有其他好吃的店？我看看下次可以试试别的",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 3,
        "speaker": "assistant",
        "text": "好的，我帮您看看附近有什么好吃的。对了，您平时喜欢吃什么口味的呢？比如川菜、粤菜、日料这些，有没有特别不喜欢的菜系？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 4,
        "speaker": "user",
        "text": "我平时比较喜欢清淡一点的，像粤菜、日料、江浙菜这些都挺喜欢的。太辣的川菜湘菜我吃不太惯，油太重的也不太行",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 4,
        "speaker": "assistant",
        "text": "正在为您搜索西湖银泰附近的清淡口味餐厅...已找到几家不错的店：附近有外婆家（江浙菜，人均70元）、绿茶餐厅（江浙菜融合，人均80元）、还有一家日式料理店鮨一，环境和口味都不错。这几家都是清淡口味，应该挺适合您的。",
        "answer": true,
        "query": false
      },
      {
        "turn_id": 5,
        "speaker": "user",
        "text": "嗯，这几家我都知道，外婆家和绿茶我都去过。对了，我今天点的星巴克其实也算是健康选择，我点的是燕麦拿铁配全麦三明治，比普通的全脂牛奶热量低不少呢",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 5,
        "speaker": "assistant",
        "text": "您这个搭配确实挺健康的！燕麦拿铁用燕麦奶代替全脂牛奶，不仅热量低，膳食纤维也更丰富，对肠胃也好。全麦三明治的碳水化合物吸收更慢，饱腹感更持久，不会像精制面包那样容易血糖飙升。星巴克这两年在健康餐品上确实下了功夫，像低脂、无糖、植物基这些选择越来越多了。您平时也是比较注重饮食健康的吗？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 6,
        "speaker": "user",
        "text": "对啊，我平时挺注意饮食健康的，毕竟久坐办公室，不控制一下很容易发胖。而且我每周还去瑜伽馆锻炼，饮食和运动得配合起来才行。不过说实话，燕麦奶刚开始喝不太习惯，口感跟牛奶还是有点区别的",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 6,
        "speaker": "assistant",
        "text": "您这个生活方式真的很健康！久坐办公确实需要运动来平衡，瑜伽配合饮食控制效果会很好。燕麦奶的口感确实跟牛奶不太一样，它会稍微稀一点，有种淡淡的谷物甜味。不过习惯了之后，很多人反而觉得燕麦奶更清爽，不会有牛奶那种厚重感。如果您觉得口感不够浓郁，可以试试咖啡师燕麦奶版本，它专门为咖啡调配的，打奶泡效果更好，口感也更顺滑一些。",
        "answer": false,
        "query": false
      }
    ]
  }
]
```

### 当前会话信息
- 场景: 外卖自取
- 场景描述: 去门店自取餐品，需门店短停点与取餐时间同步
- 会话时间: 2024-06-16 11:42:15



### 待评审的对话对

以下是本次会话中使用了记忆回复的对话对（助手回复标记为 `answer=True`）。
每个对话对包含用户的问题和助手的回复：

```json
[
  {
    "pair_id": 1,
    "user": {
      "turn_id": 4,
      "text": "我平时比较喜欢清淡一点的，像粤菜、日料、江浙菜这些都挺喜欢的。太辣的川菜湘菜我吃不太惯，油太重的也不太行"
    },
    "assistant": {
      "turn_id": 4,
      "text": "正在为您搜索西湖银泰附近的清淡口味餐厅...已找到几家不错的店：附近有外婆家（江浙菜，人均70元）、绿茶餐厅（江浙菜融合，人均80元）、还有一家日式料理店鮨一，环境和口味都不错。这几家都是清淡口味，应该挺适合您的。",
      "tool_call": {
        "name": "search_poi",
        "description": null,
        "arguments": {
          "keyword": "粤菜 日料 江浙菜",
          "city": "杭州",
          "nearby": "西湖银泰"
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

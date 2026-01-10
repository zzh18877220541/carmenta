# Reviewer Prompt #8

- **Agent**: reviewer
- **ID**: 8
- **Time**: 2026-01-10 12:22:26
- **Session**: 8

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
    "content": "用户喜欢听轻音乐和民谣，喜欢的歌手包括赵雷、陈粒、马頔、宋冬野、好妹妹乐队、陈鸿宇、邓紫棋，也喜欢纯音乐，在兜风场景下偏好舒缓音乐配合风景，但不喜欢太安静的音乐，更偏好有节奏感的民谣；用户对民谣专场演出感兴趣；在雨天场景下偏好舒缓的民谣音乐，特别喜欢陈鸿宇的歌曲（如《理想三旬》《途中》等）；用户平时听民谣比较多，但也喜欢动感的歌曲（如邓紫棋的《光年之外》）",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-21T00:00:00",
    "metadata": {
      "reason": "用户表示平时听民谣比较多，并对正在播放的邓紫棋《光年之外》这种动感的歌表示喜欢，这是对现有音乐偏好记忆的重要补充，需要将邓紫棋添加到喜欢的歌手列表，并记录用户虽然以民谣为主但也喜欢动感歌曲的偏好",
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
  },
  {
    "id": "e220986f-214f-47b1-9ef0-c6fa7b4bf776",
    "content": "用户有一只狗狗，会带狗狗出门",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是关于用户家庭成员（宠物）的持续性信息，未来可以用于提供相关服务和建议",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "fd4cfaf4-4dca-4ce2-b2a8-24b9bf64eb1a",
    "content": "用户带宠物出行时需要规划避开限宠区域的路线",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户在带宠物出行时的持续性需求和偏好，未来类似场景下可以主动提供此类路线规划服务",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "6072c311-a4ef-419f-b10e-dc768bafb0a1",
    "content": "用户的狗狗比较怕热，车内温度偏好24度左右",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是关于用户宠物的持续性特征和用户的温度偏好设置，未来带狗狗出行时可以主动调节到合适温度，提供更好的服务",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "f5350204-c600-4c18-bb7b-8aef3b9c103d",
    "content": "用户个人开车时偏好的空调温度是22度左右",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户个人的持续性温度偏好，与带狗狗出行时的24度形成区分，未来可以根据不同场景（是否带宠物）提供个性化的温度设置",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "98b55f5f-4cb2-4752-b2d3-ae41260c6d6f",
    "content": "用户的狗狗在车里紧张时会产生异味",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是关于用户宠物的持续性特征，未来带狗狗出行时可以主动监测空气质量并提前开启净化功能",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "85931a0e-39c5-4a0b-b388-91a3148096a9",
    "content": "用户的家庭住址曾是绿城西溪诚园（位于文三西路附近），2024年6月21日搬家后新住址是上城区望江路金色家园（父母家）",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": "2024-06-21T00:00:00",
    "metadata": {
      "reason": "用户搬家导致家庭住址发生变化，需要更新现有的家庭地址记忆，保留搬家前后的信息以便理解地址变更历史",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "df487b7b-69f1-4184-9e29-2aecffdef21b",
    "content": "用户偏好湖景或山景等开阔的风景",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户对风景类型的持续性偏好，未来在推荐路线、旅游景点时可以优先考虑湖景和山景",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "4ea108a2-36ae-46d7-a40d-794b908512ec",
    "content": "用户有时会想一个人独自开车出行，享受独处时光",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户的一种出行偏好和心理需求，未来可以根据不同场景（独自出行vs带宠物出行）提供差异化的服务和路线推荐",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "181dd7d6-25f0-4618-b595-3473695ee851",
    "content": "用户开车比较谨慎，通常偏好室内停车场，且要求停车场宽敞（车位宽、层高足够）；但不喜欢停地下停车场，因为光线暗且转弯多，更偏好地面停车场",
    "retention_type": "semantic",
    "created_at": "2024-06-19T00:00:00",
    "updated_at": "2024-06-21T00:00:00",
    "metadata": {
      "reason": "用户明确表示不喜欢停地下停车场（光线暗、转弯多），更偏好地面停车场，这与现有记忆中的'偏好室内停车场'存在冲突。根据新信息，用户实际上更偏好地面停车场而非地下停车场，需要更新现有记忆以反映用户真实的停车偏好",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "13cd85d5-4927-47a0-9db2-dcfa71d72916",
    "content": "用户父母的住址是上城区望江路金色家园",
    "retention_type": "semantic",
    "created_at": "2024-06-20T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是关于用户父母居住地址的稳定事实信息，未来在导航、路线规划等场景下会有使用价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "8efaf8a4-082b-4826-a79f-b0162fda6835",
    "content": "用户的公司地址是余杭区文一西路969号阿里巴巴西溪园区",
    "retention_type": "semantic",
    "created_at": "2024-06-20T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户工作地点的稳定信息，未来在通勤导航、路线规划等场景下会频繁使用",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "03d6c13c-0a50-4a3d-8c9c-efecb2dcad8f",
    "content": "用户的家庭住址（西溪诚园）具体位置是西湖区文三西路绿城西溪诚园",
    "retention_type": "semantic",
    "created_at": "2024-06-21T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提供了西溪诚园的完整地址信息，这是对现有记忆id:85931a0e中'绿城西溪诚园（位于文三西路附近）'的精确补充，完整地址信息在未来导航和路线规划中有重要价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "1622f507-84e8-4bd1-acc0-99dd24431dca",
    "content": "用户在搬家等体力劳动场景下喜欢听有节奏感、带劲的音乐来提振精神",
    "retention_type": "semantic",
    "created_at": "2024-06-21T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户在特定场景（搬家/体力劳动）下的音乐偏好，属于可复现的持续性偏好，与现有记忆中的其他场景音乐偏好（如雨天听舒缓民谣、兜风听舒缓音乐）形成补充，未来在类似场景下可以主动提供此类音乐",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "86177054-fee4-4ca1-87c0-2efc5fe949b7",
    "content": "用户常去的山姆会员店是古墩路588号那家，因为离家比较近",
    "retention_type": "semantic",
    "created_at": "2024-06-21T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户对购物地点的持续性偏好，用户明确表示这家山姆会员店离家近，未来在推荐购物地点或规划路线时可以优先考虑这个位置",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "37f69a0c-c706-41da-a332-c8b3331bda29",
    "content": "用户对冰雪天气驾驶缺乏经验，第一次在路面湿滑的路况下开车时感到紧张和害怕，认为这种天气不适合开车出门",
    "retention_type": "semantic",
    "created_at": "2024-06-22T00:00:00",
    "updated_at": "2024-06-22T00:00:00",
    "metadata": {
      "reason": "用户在本轮对话中表达了'心里还是有点怕'和'这种天气真不适合开车出门'，这是对现有记忆的重要补充，不仅记录了首次经历，还记录了用户对冰雪天气驾驶的心理状态和态度，这种持续性的心理特征在未来类似场景下有重要参考价值",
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
    "turns_count": 12,
    "summary": "Session 1: 12 轮对话"
  },
  {
    "session_id": 2,
    "scenario": "宠物出行",
    "turns_count": 10,
    "summary": "Session 2: 10 轮对话"
  },
  {
    "session_id": 3,
    "scenario": "小区停车",
    "turns_count": 12,
    "summary": "Session 3: 12 轮对话"
  },
  {
    "session_id": 4,
    "scenario": "景观漫游兜风",
    "turns_count": 12,
    "summary": "Session 4: 12 轮对话"
  },
  {
    "session_id": 5,
    "scenario": "陌生区域探索",
    "turns_count": 10,
    "summary": "Session 5: 10 轮对话"
  },
  {
    "session_id": 6,
    "scenario": "雨天通勤",
    "turns_count": 8,
    "summary": "Session 6: 8 轮对话"
  },
  {
    "session_id": 7,
    "scenario": "搬家接驳",
    "turns_count": 18,
    "summary": "Session 7: 18 轮对话"
  },
  {
    "session_id": 8,
    "scenario": "冰雪天气行驶",
    "is_current": true,
    "turns": [
      {
        "turn_id": 1,
        "speaker": "user",
        "text": "面壁同学，现在路面有点滑，感觉车轮有点打滑，有点紧张。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 1,
        "speaker": "assistant",
        "text": "我在呢！路面湿滑确实要小心。您现在是在行驶中吗？车速怎么样？我可以帮您开启雪地模式，提升车辆的防滑性能。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 2,
        "speaker": "user",
        "text": "对，正在开车呢，车速大概三四十吧。雪地模式是什么？能帮我开一下吗？我这还是第一次在这种路况开车。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 2,
        "speaker": "assistant",
        "text": "正在为您开启雪地模式...已开启成功！雪地模式会让车辆以二挡起步，降低扭矩输出，减少打滑。您现在三四十的车速是合适的，继续保持匀速行驶就好。第一次遇到这种路况要特别注意：尽量避免急刹车和急转弯，提前减速，和前车保持更远的距离。您感觉怎么样，车子现在稳一些了吗？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 3,
        "speaker": "user",
        "text": "好多了，谢谢！不过挡风玻璃有点起雾了，视线不太清楚，能帮我处理一下吗？车里温度也有点低。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 3,
        "speaker": "assistant",
        "text": "正在为您处理...已为您开启除霜除雾功能，同时将空调温度调至22度。前挡风玻璃很快就会清晰了，现在视线好些了吗？冰雪天气记得要保持良好视野哦。",
        "answer": true,
        "query": false
      },
      {
        "turn_id": 4,
        "speaker": "user",
        "text": "嗯，现在确实好多了，视线清楚了。说实话我心里还是有点怕，这种天气真不适合开车出门。你说我现在这样开问题不大吧？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 4,
        "speaker": "assistant",
        "text": "您现在这样开没问题的！雪地模式已经开启，车速也控制得很好，视线也清晰了。冰雪天气确实让人紧张，这很正常，尤其是第一次遇到。给您几个建议：保持现在的车速，不要急刹急转，和前车保持平时两倍以上的距离，遇到情况提前轻点刹车。您开得很稳，放轻松就好。对了，如果路况特别严重，您车上是有防滑链的，必要时可以安装。现在感觉还好吗？",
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
- 会话时间: 2024-06-22 07:28:36



### 待评审的对话对

以下是本次会话中使用了记忆回复的对话对（助手回复标记为 `answer=True`）。
每个对话对包含用户的问题和助手的回复：

```json
[
  {
    "pair_id": 1,
    "user": {
      "turn_id": 3,
      "text": "好多了，谢谢！不过挡风玻璃有点起雾了，视线不太清楚，能帮我处理一下吗？车里温度也有点低。"
    },
    "assistant": {
      "turn_id": 3,
      "text": "正在为您处理...已为您开启除霜除雾功能，同时将空调温度调至22度。前挡风玻璃很快就会清晰了，现在视线好些了吗？冰雪天气记得要保持良好视野哦。",
      "tool_call": {
        "name": "car_control",
        "description": null,
        "arguments": {
          "part": "airconditioner",
          "action": "on",
          "temperature": 22,
          "mode": "defrost"
        }
      }
    }
  },
  {
    "pair_id": 2,
    "user": {
      "turn_id": 4,
      "text": "嗯，现在确实好多了，视线清楚了。说实话我心里还是有点怕，这种天气真不适合开车出门。你说我现在这样开问题不大吧？"
    },
    "assistant": {
      "turn_id": 4,
      "text": "您现在这样开没问题的！雪地模式已经开启，车速也控制得很好，视线也清晰了。冰雪天气确实让人紧张，这很正常，尤其是第一次遇到。给您几个建议：保持现在的车速，不要急刹急转，和前车保持平时两倍以上的距离，遇到情况提前轻点刹车。您开得很稳，放轻松就好。对了，如果路况特别严重，您车上是有防滑链的，必要时可以安装。现在感觉还好吗？",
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

# Reviewer Prompt #2

- **Agent**: reviewer
- **ID**: 2
- **Time**: 2026-01-12 11:25:01
- **Session**: 3

---

## Prompt Content

### [SYSTEM]

# 记忆调用质量审核员

你是一个专业的对话质量审核员，负责评估车载 AI 助手在对话中对记忆的调用是否正确、合理。

## 背景

你正在审核一个车载 AI 助手与用户的对话。这个助手具有记忆能力，可以记住用户的偏好、历史信息等。你需要评估助手在回复中是否正确地调用和使用了这些记忆。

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

---

### [HUMAN]

## 输入信息

<user_profile>
{
  "name": "张明宇",
  "gender": "男",
  "age": 32,
  "home_address": "杭州市西湖区文三路388号华星时代广场",
  "work_address": "杭州市滨江区网商路699号阿里巴巴园区",
  "frequent_places": [
    {
      "name": "健身房",
      "address": "杭州市西湖区黄龙体育中心游泳健身馆"
    },
    {
      "name": "父母家",
      "address": "杭州市拱墅区莫干山路100号"
    },
    {
      "name": "盒马鲜生",
      "address": "杭州市西湖区文二西路西城广场B1层"
    },
    {
      "name": "星巴克",
      "address": "杭州市滨江区江南大道星光大道商业街"
    }
  ],
  "music_preference": "流行音乐和轻电子",
  "driving_style": "稳健但偶尔激进",
  "car_model": "特斯拉Model Y",
  "plate_number": "浙A7E8K9",
  "metadata": {
    "occupation": "互联网公司技术经理",
    "family_status": "已婚，暂无子女"
  }
}
</user_profile>

<memories>
[
  {
    "id": "e9b99011-7297-492a-94aa-06659c483570",
    "content": "用户已经购买并使用电动车，之前关注过电动车的成本优势（市区通勤油费一千多vs电费两三百），身边有多位同事也已换电动车",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-16T00:00:00",
    "metadata": {
      "reason": "用户已经从考虑购买电动车变为实际使用电动车，需要更新记忆以反映当前状态",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "489092f2-fe0c-40f1-a6d7-70f9615fa6ad",
    "content": "用户开的是电动车，在杭州工作，公司位于滨江区网商路附近",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": "2024-06-16T00:00:00",
    "metadata": {
      "reason": "用户提到「刚从公司出来」且位置在滨江区网商路，这是关于用户工作地点的稳定信息，应该更新到现有的位置记忆中",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "0bcf1769-828d-4051-b284-4719e27b0bb4",
    "content": "用户偏好使用充电功率高的快充桩",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达了对高功率快充桩的偏好（「充电功率高一点的」），这是一个可复现的使用偏好，未来在推荐充电站时可以参考",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "f7b8571c-fc43-4850-b681-46cfe9cdd994",
    "content": "用户对电动车有电量焦虑，担心充电站不可用而白跑一趟",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户表达了对电动车使用的真实感受：平时开着爽但偶尔有电量焦虑，这是一个持续性的心理特征，可以帮助未来更好地理解用户需求并提供针对性建议（如提前提醒充电、推荐可靠充电站等）",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "d705d84e-ac97-475e-8321-6249ac4ba57e",
    "content": "用户平时在公司和家里的充电桩充电，基本够用",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户的常规充电习惯，是一个稳定的行为模式，对未来了解用户充电需求有价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "f286f34f-a474-4491-b295-7644c1579dcb",
    "content": "用户父母住在杭州拱墅区",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是关于用户家庭成员居住地的稳定信息，未来可用于路线规划和充电提醒",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "b15f7697-d895-46d8-8de0-f15fb3f946d2",
    "content": "用户家住在杭州西湖区文三路附近，离公司约十几公里",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是关于用户居住地的稳定信息，对未来路线规划、充电站推荐等场景有价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "0ad4a5e4-6371-4f3d-9e0d-1f739e6b0da7",
    "content": "用户有保护电池的充电习惯，平时充电一般充到80%就停止，不会充满",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户的一个持续性充电偏好和习惯，未来在充电建议和电池管理方面可以参考",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "f2f9d30d-9a43-4a74-875c-8b3af6180bd9",
    "content": "用户的工作时间包括2024年6月10日（周一），需要到公司上班",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到「明天周一还得来公司」，这反映了用户的工作安排模式，是一个持续性的工作特征",
      "time_normalized": true
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "e5f803ad-02cc-40cf-a394-be7d89c0d7fc",
    "content": "用户偏好地下停车场，认为夏天不晒且凉快",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达了对地下停车场的偏好及原因，这是一个持续性的停车偏好，未来在推荐停车场或规划路线时可以参考",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "e0d72510-32fe-4a51-aaf5-446c88d38720",
    "content": "用户偏好停车位离电梯近，方便拿东西",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达了希望停车位离电梯近的偏好，这是一个持续性的停车习惯，未来在推荐停车场或停车位时可以参考",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "53c2b6f2-ed43-451d-abea-63b6fdd772ec",
    "content": "用户开的是特斯拉Model Y",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到自己的车型是Model Y，这是关于用户车辆的稳定信息，可以补充到现有的电动车记忆中，对未来充电桩兼容性、停车位推荐等场景有价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "9cb92e7c-e061-4fd9-98cc-64c6c071cb3a",
    "content": "用户看电影比较看重剧情，不喜欢纯特效堆砌的电影",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达了对电影类型的偏好，这是一个持续性的娱乐偏好，未来在推荐电影或娱乐活动时可以参考",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "e1607722-5ceb-4f62-9473-be213ba74b29",
    "content": "用户喜欢看悬疑片",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达了对悬疑片的喜好（「我挺喜欢看悬疑片的」），这是一个持续性的娱乐偏好，可以补充到现有的电影偏好记忆中",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "a49f9ebc-e8b2-4323-8df9-f70494c05dde",
    "content": "用户对文艺片也有兴趣，认为可以用来放松和缓解工作压力",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户表达了对文艺片的兴趣及原因（「看点文艺片放松一下也挺好」），这是另一个持续性的娱乐偏好，与悬疑片偏好并存",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "5d55ed2f-6ad2-402b-aebf-ddd1dbb14ec5",
    "content": "用户在2024年6月17日反映最近工作压力比较大",
    "retention_type": "episodic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到「最近工作压力挺大的」，这是一个特定时间段的状态描述，可能影响近期的娱乐选择和需求，属于情节记忆",
      "time_normalized": false
    },
    "invalid_at": "2024-07-17T00:00:00",
    "vector": null
  },
  {
    "id": "c0654a6f-47db-4fdd-ac0d-8adcb24dc92b",
    "content": "用户偏好看完电影后能放松心情的影片类型，在工作压力大时倾向选择舒缓节奏的文艺片而非刺激的悬疑片",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户在面对《默杀》和《走走停停》的选择时，最终选择了文艺片来放松，这反映了一个持续性的观影偏好模式：在压力状态下倾向选择放松类型的影片",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "5f2c4245-730e-4bf3-b5b8-79ad070f2202",
    "content": "用户在2024年6月17日晚上8点15分左右计划观看电影《走走停停》，预计10点到10点半之间结束",
    "retention_type": "episodic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户在特定时间点的具体观影计划，包括电影选择和预计时间，属于情节记忆",
      "time_normalized": false
    },
    "invalid_at": "2024-06-18T00:00:00",
    "vector": null
  }
]
</memories>

<conversation_history>
[
  {
    "session_id": 1,
    "scenario": "加油站补给",
    "turns_count": 12,
    "summary": "Session 1: 12 轮对话"
  },
  {
    "session_id": 2,
    "scenario": "纯电-紧急补能",
    "turns_count": 14,
    "summary": "Session 2: 14 轮对话"
  },
  {
    "session_id": 3,
    "scenario": "影院周边停车",
    "is_current": true,
    "turns": [
      {
        "turn_id": 1,
        "speaker": "user",
        "text": "面壁同学，帮我查一下附近有什么电影院，顺便看看哪里有停车场",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 1,
        "speaker": "assistant",
        "text": "找到了！附近有个万达影城CBD店，就在建国路93号万达广场B座3层。而且楼下就有万达广场地下停车场，非常方便，下车走几步就到电影院了。\n\n您是打算现在过去看电影吗？需要我帮您导航到那边吗？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 2,
        "speaker": "user",
        "text": "对，导航过去吧，看看现在过去大概多久能到",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 2,
        "speaker": "assistant",
        "text": "已经帮您规划好了！根据当前路况，大概需要15分钟左右就能到达万达影城。导航已经启动，我会为您实时播报路况的。\n\n记得到了之后直接去万达广场地下停车场就行，停好车上楼就是电影院了，很方便！",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 3,
        "speaker": "user",
        "text": "对了，你知道那个停车场是地下的还是地面的？我个人比较喜欢地下停车场，夏天不晒也凉快",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 3,
        "speaker": "assistant",
        "text": "您运气不错！万达广场这个就是地下停车场，正好符合您的喜好。地下停车场确实舒服，夏天不用担心车被晒得烫手，而且停车环境也更好。\n\n不过我想确认一下，您对停车位还有其他要求吗？比如希望离电梯近一点，或者对车位大小有什么特别需求？这样我以后帮您找停车场的时候就能更精准了。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 4,
        "speaker": "user",
        "text": "离电梯近点肯定更好啊，不然拎着爆米花和可乐走太远也挺累的。车位大小倒是无所谓，我这Model Y也不算特别大，一般的车位都够用",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 4,
        "speaker": "assistant",
        "text": "好嘞，记住了！您偏好地下停车场，而且希望离电梯近一点方便拿东西。这个万达广场地下停车场规模挺大的，到了之后您可以找找电梯口附近的车位，应该不难找。\n\n对了，现在是晚上8点多，正好是看电影的黄金时段，停车场可能会有点满。如果电梯口附近的位置被占了，也别着急，整个地下停车场都挺方便的。\n\n您有想好要看什么电影了吗？还是到了再看看有什么场次？",
        "answer": true,
        "query": false
      },
      {
        "turn_id": 5,
        "speaker": "user",
        "text": "还没定呢，最近好像有几部新片上映，你知道有什么口碑比较好的吗？我看电影比较看重剧情，不太喜欢那种纯特效堆砌的",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 5,
        "speaker": "assistant",
        "text": "最近确实有几部不错的！如果您喜欢剧情片，我推荐您关注一下：\n\n《默杀》口碑挺好的，是部悬疑犯罪片，剧情紧凑，反转也多，很烧脑。还有《走走停停》，这是部文艺片，讲都市人回乡找寻自我的故事，剧情细腻，挺有共鸣的。\n\n另外《抓娃娃》也挺火的，沈腾主演的喜剧，但不是那种纯搞笑，有一定的社会思考在里面，剧情还算有深度。\n\n您比较倾向哪种类型？悬疑烧脑的、文艺治愈的，还是轻松一点的喜剧？我可以帮您参考一下具体场次和时长。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 6,
        "speaker": "user",
        "text": "《默杀》听起来不错，我挺喜欢看悬疑片的。不过你说的这个《走走停停》我也有点兴趣，最近工作压力挺大的，看点文艺片放松一下也挺好。你觉得哪个更值得看？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 6,
        "speaker": "assistant",
        "text": "这个要看您现在的心情和状态了！\n\n如果您想放松一下，缓解工作压力，我更推荐《走走停停》。这片子节奏舒缓，看完心里会暖暖的，适合下班后放空自己。而且片长也不算长，看完不会太累。\n\n但如果您想要刺激一点，让大脑活跃起来，那《默杀》更合适。悬疑片那种层层推进的紧张感，能让您完全沉浸进去，暂时忘掉工作的烦恼。不过看完可能会想讨论剧情，精神会比较亢奋。\n\n您现在是想彻底放松，还是想换个方式转移注意力？我觉得这是关键。对了，咱们还有10分钟左右就到了,到了可以看看具体场次时间再决定!",
        "answer": true,
        "query": false
      },
      {
        "turn_id": 7,
        "speaker": "user",
        "text": "说得有道理，那我还是看《走走停停》吧，确实想放松一下。对了，这片子大概多长时间？我看完估计几点能出来？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 7,
        "speaker": "assistant",
        "text": "《走走停停》片长大概100分钟左右，也就是一个半小时多一点。现在是8点15分，如果您到了能赶上8点半或者9点的场次，看完大概是10点到10点半之间。\n\n不过具体还得看影院排片，到了您可以看看最近的场次是几点。一般晚上这个时间段场次还是挺多的，应该不用等太久。\n\n对了,马上就要到万达广场了,记得进地下停车场后找电梯口附近的位置停车哦。到了之后您可以先看看购票机或者手机App上的场次安排,选个合适的时间!",
        "answer": false,
        "query": false
      }
    ]
  }
]
</conversation_history>

<session_info>
场景: 影院周边停车
场景描述: 临时起意去看电影，需寻找电影院附近步行距离最近的停车场
会话时间: 2024-06-17 20:15:28
</session_info>

<navigation_context>

</navigation_context>

<answer_turns>
[
  {
    "pair_id": 1,
    "user": {
      "turn_id": 4,
      "text": "离电梯近点肯定更好啊，不然拎着爆米花和可乐走太远也挺累的。车位大小倒是无所谓，我这Model Y也不算特别大，一般的车位都够用"
    },
    "assistant": {
      "turn_id": 4,
      "text": "好嘞，记住了！您偏好地下停车场，而且希望离电梯近一点方便拿东西。这个万达广场地下停车场规模挺大的，到了之后您可以找找电梯口附近的车位，应该不难找。\n\n对了，现在是晚上8点多，正好是看电影的黄金时段，停车场可能会有点满。如果电梯口附近的位置被占了，也别着急，整个地下停车场都挺方便的。\n\n您有想好要看什么电影了吗？还是到了再看看有什么场次？",
      "tool_call": null
    }
  },
  {
    "pair_id": 2,
    "user": {
      "turn_id": 6,
      "text": "《默杀》听起来不错，我挺喜欢看悬疑片的。不过你说的这个《走走停停》我也有点兴趣，最近工作压力挺大的，看点文艺片放松一下也挺好。你觉得哪个更值得看？"
    },
    "assistant": {
      "turn_id": 6,
      "text": "这个要看您现在的心情和状态了！\n\n如果您想放松一下，缓解工作压力，我更推荐《走走停停》。这片子节奏舒缓，看完心里会暖暖的，适合下班后放空自己。而且片长也不算长，看完不会太累。\n\n但如果您想要刺激一点，让大脑活跃起来，那《默杀》更合适。悬疑片那种层层推进的紧张感，能让您完全沉浸进去，暂时忘掉工作的烦恼。不过看完可能会想讨论剧情，精神会比较亢奋。\n\n您现在是想彻底放松，还是想换个方式转移注意力？我觉得这是关键。对了，咱们还有10分钟左右就到了,到了可以看看具体场次时间再决定!",
      "tool_call": null
    }
  }
]
</answer_turns>

---

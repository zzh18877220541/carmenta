# Recaller Prompt #30

- **Agent**: recaller
- **ID**: 30
- **Time**: 2025-12-30 17:34:21
- **Session**: 2
- **Turn**: 11

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-19 20:43:17

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，电量好像不太够了，还能跑多远？",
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
    "text": "正在为您查询当前电量和续航信息...当前电量剩余12%，预计还能行驶约15公里。电量确实比较低了，需要尽快充电，要不要我帮您找附近的快充站？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "get_system_status",
      "description": null,
      "arguments": {
        "item": "battery"
      }
    }
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "好的，麻烦帮我找一下最近的快充站，最好是直流快充，能快点充上电。",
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
    "text": "正在为您搜索附近的直流快充站...已找到，最近的是西溪数字文化产业园充电站，距离您约2.8公里，有6个直流快充桩可用，现在就帮您导航过去吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_position",
      "description": null,
      "arguments": {
        "keyword": "直流快充站",
        "search_type": "附近"
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "好的，现在就导航过去吧，抓紧时间充上电。",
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
    "text": "正在为您规划前往西溪数字文化产业园充电站的路线...路线规划完成，全程约2.8公里，预计7分钟到达，现在开始导航。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "start_navigation",
      "description": null,
      "arguments": {
        "destination": "西溪数字文化产业园充电站",
        "latitude": 30.28,
        "longitude": 120.08
      }
    }
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "面壁同学，充电的时候要等一会儿，现在那边天气怎么样？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 4,
    "speaker": "assistant",
    "text": "正在为您查询充电站附近的天气情况...已查询到，目前西溪那边多云，气温28度，比较闷热。建议您充电时可以开着空调在车里等，会比较舒适，快充大概半小时左右就能充到80%了。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "get_city_weather",
      "description": null,
      "arguments": {
        "adcode": "330106"
      }
    }
  },
  {
    "id": 5,
    "speaker": "user",
    "text": "说实话，开纯电车这种补能焦虑确实挺让人头疼的。不过我感觉现在快充技术进步挺大的，半小时就能充到80%，比前几年快多了。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 5,
    "speaker": "assistant",
    "text": "是的，快充技术这几年确实进步很大！现在主流的直流快充桩功率都能达到120kW以上，有些超充桩甚至能到350kW，充电速度比早期提升了好几倍。而且充电网络覆盖也越来越完善了，像您现在去的这个充电站，基本上城区里每隔几公里就能找到一个，高速服务区也都有配备，补能焦虑比以前好多了。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 6,
    "speaker": "user",
    "text": "面壁同学，前面去充电站的路上会不会堵车？现在电量不多，我想确保能尽快到那边。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 6,
    "speaker": "assistant",
    "text": "正在为您查询前往充电站的实时路况...已查询到，前方路况良好，没有拥堵情况，预计7分钟左右就能到达充电站，您的电量足够支撑过去，请放心。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "get_system_status",
      "description": null,
      "arguments": {
        "item": "navigation_status"
      }
    }
  },
  {
    "id": 7,
    "speaker": "user",
    "text": "对了，我听说现在有些车企在搞换电模式，好像几分钟就能搞定，比充电还快。你知道这个技术现在发展得怎么样了吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 7,
    "speaker": "assistant",
    "text": "换电模式确实是个很有意思的技术方向！目前蔚来在国内做得比较成熟，他们的换电站3分钟左右就能完成整个换电过程，比快充快多了。不过换电模式也有它的局限性，比如需要统一电池标准，前期建设成本高，而且换电站的覆盖密度还远不如充电桩。现在除了蔚来，吉利、北汽也在布局换电网络，特别是在出租车、网约车这些运营车辆领域推广得比较快。您觉得如果以后换电站普及了，会考虑换电模式吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 8,
    "speaker": "user",
    "text": "换电确实挺方便的，不过我觉得现在快充也够用了。对了，说到充电，你知道我平时充电有什么习惯吗？比如我一般都充到多少就停？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 8,
    "speaker": "assistant",
    "text": "这个我还真不太清楚呢，您平时充电一般喜欢充到多少？有些车主为了保养电池会只充到80%或90%，您有这样的习惯吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_memory",
      "description": null,
      "arguments": {
        "query": "充电习惯 充电上限 充电偏好"
      }
    }
  },
  {
    "id": 9,
    "speaker": "user",
    "text": "我一般都是充到90%就停了，听说这样对电池比较好，能延长使用寿命。你们车机系统能不能设置充电上限啊？这样到了90%自动停止充电就更方便了。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 9,
    "speaker": "assistant",
    "text": "好的，我记住了，您习惯充到90%停止充电来保养电池。关于充电上限设置，咱们车机系统是支持这个功能的，您可以在充电设置里设定上限为90%，这样充电桩充到90%后会自动停止，非常方便。需要我帮您打开充电设置界面吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "save_preference",
      "description": null,
      "arguments": {
        "preference_text": "充电时一般充到90%就停止，认为这样对电池比较好，能延长使用寿命",
        "category": "charging",
        "tags": [
          "充电习惯",
          "充电上限",
          "电池保养",
          "90%"
        ]
      }
    }
  },
  {
    "id": 10,
    "speaker": "user",
    "text": "面壁同学，快到充电站了吧？这次充到90%大概需要多长时间？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 10,
    "speaker": "assistant",
    "text": "正在为您查询当前电量和充电时长...已查询到，您即将到达西溪数字文化产业园充电站，当前电量12%，充到90%大概需要28分钟左右。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "get_system_status",
      "description": null,
      "arguments": {
        "item": "battery"
      }
    }
  },
  {
    "id": 11,
    "speaker": "user",
    "text": "等充电的时候确实挺无聊的，面壁同学，你有没有什么推荐的播客或者节目可以听听？最好是那种不需要一直盯着屏幕看的，我可以边充电边听。",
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
等充电的时候确实挺无聊的，面壁同学，你有没有什么推荐的播客或者节目可以听听？最好是那种不需要一直盯着屏幕看的，我可以边充电边听。

### 当前阶段描述
推荐播客节目：建议用户在充电等待期间可以听的播客内容，让等待时间更有价值

### 记忆库中的所有记忆
```json
[
  {
    "id": "ac61a879-1a31-4685-96d5-94b470c72b7b",
    "content": "用户住在杭州数字娱乐产业园，地址是文一西路75号",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户的居住地址是重要的个人信息，属于长期稳定的事实，未来可能用于导航、位置相关服务等场景",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "effa1186-72aa-4a13-8976-1e6975adf5d2",
    "content": "用户2024年6月23日（周日）晚上7点半在黄龙体育中心看球赛，座位是西看台C区",
    "retention_type": "episodic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": "2024-06-18T00:00:00",
    "metadata": {
      "reason": "用户补充了球赛的具体时间、地点和座位信息，更新原有的球赛记忆以包含完整详细信息",
      "time_normalized": false
    },
    "invalid_at": "2024-06-23T00:00:00",
    "vector": null
  },
  {
    "id": "c35065cc-c441-420d-8561-8c7aef8e683e",
    "content": "用户居住的小区（杭州数字娱乐产业园）停车位紧张，很多临时车位被人放地锁占用导致无法停车",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户的停车困扰是一个持续性问题，属于居住环境的长期特征，未来在涉及停车、出行安排时可以提供针对性建议",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "749a8ff2-f4f0-4a9a-840a-b56c86aff187",
    "content": "用户在杭州数字娱乐产业园拥有两个固定车位：地下车位B12号（地下一层）和地面车位A06号（2号楼东侧楼梯口附近）。用户不喜欢停地下车库（原因：潮湿、进出需要绕一大圈、太乱堆了很多杂物、停车需要小心翼翼），更偏好停地面车位A06，但该位置经常被访客或送外卖的临时占用，用户对此感到无奈。用户最近在考虑改造地下车库B12以改善使用体验",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": "2024-06-18T00:00:00",
    "metadata": {
      "reason": "用户补充了地下车位B12的新问题（太乱、堆满杂物、停车困难）以及有改造车库的意向，这些是对现有停车偏好记忆的重要补充信息",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "88c0e4e3-5592-49ef-905b-80e0e1fc2b6d",
    "content": "用户在2024年6月18日晚上将车停在A06车位，并让助手拍照记录位置以便第二天早上寻找",
    "retention_type": "episodic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是一个发生在具体时间点的停车事件，用户明确提到'明天早上'需要找车，具有明确的时间性和一次性特征",
      "time_normalized": false
    },
    "invalid_at": "2024-06-19T00:00:00",
    "vector": null
  },
  {
    "id": "9d0219e6-d211-4cf5-8769-42fc1e2d4953",
    "content": "用户2024年6月23日去黄龙体育中心看球赛，有兴趣在看球前后参观黄龙体育中心附近的展览或音乐节活动",
    "retention_type": "episodic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户询问6月23日球赛当天在黄龙体育中心附近的活动安排，这是与特定日期和事件相关的一次性计划，属于情节记忆",
      "time_normalized": false
    },
    "invalid_at": "2024-06-24T00:00:00",
    "vector": null
  },
  {
    "id": "1ba719bd-18a6-408c-a5a1-8f6d912d40f7",
    "content": "用户平时开车或睡前喜欢听播客",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户的播客收听习惯是一个持续性的兴趣偏好，未来可用于推荐相关内容和服务",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "1adba3ee-bef0-4ec3-a184-2b444cf767e5",
    "content": "用户喜欢科技互联网和商业财经类播客（因为从事技术工作），睡前偏好文化历史或故事类播客，喜欢轻松不烧脑的内容",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户的播客类型偏好是持续性的兴趣特征，可用于未来内容推荐和个性化服务",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "774a0ea8-c0f3-4079-abc2-b7aa4aec24b6",
    "content": "用户习惯将电动车充电到90%就停止，认为这样对电池比较好能延长使用寿命",
    "retention_type": "semantic",
    "created_at": "2024-06-19T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户的充电习惯是一个持续性的使用偏好，未来在充电提醒、电池管理等场景中可以提供个性化服务",
      "time_normalized": false
    },
    "invalid_at": null,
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
   - 结合 当前时间: 2024-06-19 20:43:17 判断是否需要提醒用户
        - 如果记忆中包含的时间与当前时间在同一天，则`has_reminder`输出 true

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

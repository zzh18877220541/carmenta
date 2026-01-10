# Recaller Prompt #19

- **Agent**: recaller
- **ID**: 19
- **Time**: 2025-12-31 17:01:54
- **Session**: 3
- **Turn**: 7

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-17 08:27:42

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，明天早上8点半左右我要从家里出发去公司，端午假期返程，估计路上车会比较多。你帮我记一下，到时候提醒我早点出发，最好能避开拥堵高峰。",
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
    "text": "好的，我帮您记下明天早上8点半左右从家出发去公司。不过我需要先确认一下，您家的地址是哪里呢？这样我才能准确计算路程和提醒您合适的出发时间。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "ask_user",
      "description": null,
      "arguments": {
        "question": "您家的地址是哪里呢？我需要知道出发地才能帮您规划路线和预估时间。"
      }
    }
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "哦对，我家在杭州市西湖区文三路368号东方通信大厦，公司是在余杭区文一西路969号阿里巴巴西溪园区。端午假期最后一天返程，我估计早高峰会更堵，你帮我看看明天8点半出发来得及吗？",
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
    "text": "好的，我帮您记下了明天早上8点半从东方通信大厦出发去西溪园区。正在为您规划路线并评估路况...已规划完成，从文三路到文一西路全程约12公里，正常情况下需要25分钟左右。不过端午返程日早高峰确实会比较拥堵，建议您提前到8点出发，预留充足时间。我会在明天早上7点45分提醒您准备出发。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "path_planning",
      "description": null,
      "arguments": {
        "origin": "120.131441,30.280210",
        "destination": "120.082417,30.279510"
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "对了，我平时开车不太喜欢走高架，尤其是早高峰的时候高架容易堵死。你帮我规划路线的时候，能不能尽量避开高架，走地面道路？虽然可能红绿灯多点，但至少不会一堵堵半小时。",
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
    "text": "明白了，我会帮您重新规划避开高架的路线。正在为您规划地面道路方案...已规划完成，为您推荐走地面道路：文三路-教工路-文一西路，全程约14公里，预计需要35分钟左右。虽然会经过十几个红绿灯，但避开了高架，不会出现长时间拥堵的情况，比较适合您的习惯。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "path_planning",
      "description": null,
      "arguments": {
        "origin": "120.131441,30.280210",
        "destination": "120.082417,30.279510"
      }
    }
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "诶，这路上怎么突然这么堵？前面是不是出什么事了？我看导航上显示前方道路一片红色，这要堵到什么时候啊...",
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
    "text": "我帮您看了一下，前方教工路与文一西路交叉口附近发生了交通事故，导致道路拥堵严重。目前拥堵路段大约2公里，预计需要延误15-20分钟左右。我可以为您重新规划绕行路线，绕行大约多走3公里，但能节省10分钟左右。您看需要绕行吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 5,
    "speaker": "user",
    "text": "那肯定要绕行啊，能省10分钟就省10分钟，这种事故堵起来真的没头。你帮我重新规划一下绕行路线吧，我现在在教工路上，快到出事的路口了。",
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
    "text": "好的，正在为您重新规划绕行路线...已规划完成，建议您从当前位置右转进入古翠路，然后走天目山路转文一西路，绕开事故路段。绕行路线全程约17公里，预计35分钟到达，比原路线多3公里但能节省约10分钟。请注意前方路口准备右转。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "path_planning",
      "description": null,
      "arguments": {
        "origin": "120.131441,30.280210",
        "destination": "120.082417,30.279510"
      }
    }
  },
  {
    "id": 6,
    "speaker": "user",
    "text": "好，那我就走这条绕行路线。对了，既然明天早上也要走这条路，你能不能提前帮我看看明天早上8点到8点半这个时间段，这几条路的路况怎么样？我想知道是走教工路好，还是走你刚才说的古翠路-天目山路这条绕行路线更靠谱。",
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
    "text": "好的，我帮您查一下明天早上8点到8点半这个时间段的路况情况。正在分析明天早高峰的路况预测...根据历史数据和节假日返程规律，明天早上8点到8点半，教工路-文一西路这条常规路线预计会比较拥堵，平均车速可能只有20公里/小时左右。而古翠路-天目山路这条绕行路线相对会好一些，预计平均车速能达到35公里/小时。建议您明天还是选择古翠路-天目山路这条绕行路线，虽然多3公里，但整体通行效率更高，能节省大约8-10分钟。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "area_to_weather",
      "description": null,
      "arguments": {
        "city": "杭州"
      }
    }
  },
  {
    "id": 7,
    "speaker": "user",
    "text": "好的，那明天我就走古翠路-天目山路这条路线。对了，你能不能把这个路线偏好也记一下？以后早高峰去公司的时候，优先推荐走古翠路-天目山路，避开教工路那边，我真的不太喜欢走高架和那种容易堵的主干道。",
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
好的，那明天我就走古翠路-天目山路这条路线。对了，你能不能把这个路线偏好也记一下？以后早高峰去公司的时候，优先推荐走古翠路-天目山路，避开教工路那边，我真的不太喜欢走高架和那种容易堵的主干道。

### 当前阶段描述
根据用户偏好的路况类型（如避开隧道或高架）调整绕行路线

### 记忆库中的所有记忆
```json
[
  {
    "id": "80c27b4d-f93c-4d9c-bb52-bd61b63e02cf",
    "content": "2024年6月17日晚上9点24分预约了骨科李医生的就诊",
    "retention_type": "episodic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-16T00:00:00",
    "metadata": {
      "reason": "用户补充了就诊预约的完整信息，包括具体时间、科室和医生姓名，需要更新原有模糊记忆",
      "time_normalized": false
    },
    "invalid_at": "2024-06-17T00:00:00",
    "vector": null
  },
  {
    "id": "6b10b609-1a53-47c0-8c62-6d02d5614d38",
    "content": "习惯停地下车库，不喜欢立体车位。地面车位太少且夏天晒得厉害。停车技术不太好，停不好立体车库",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-16T00:00:00",
    "metadata": {
      "reason": "用户补充了不喜欢立体车库的具体原因（停不好），这是对停车偏好的重要补充信息，更新现有记忆以便未来提供更精准的停车建议",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "2d4f6fb8-6376-41d9-ae7c-daf78c6955f3",
    "content": "停车时喜欢听轻松舒缓的音乐来缓解紧张感",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户表达了停车时的音乐偏好，这是一个持续性的偏好，未来停车场景可以主动提供此服务",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "740b8242-4690-4cc3-b367-a60793f3c138",
    "content": "2024年6月17日要去浙江省人民医院朝晖院区（上塘路158号）看骨科",
    "retention_type": "episodic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确了明天就诊的具体医院和院区信息，这是一个具体时间点的事件，与已有的骨科李医生预约记忆相关联",
      "time_normalized": false
    },
    "invalid_at": "2024-06-17T00:00:00",
    "vector": null
  },
  {
    "id": "ed73f8fc-42da-4b64-8de3-a318e8b6739f",
    "content": "在黄龙健身房锻炼已有半年，主要进行跑步和力量训练。锻炼时比较激进，热身常做得不够充分",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": "2024-06-16T00:00:00",
    "metadata": {
      "reason": "用户补充了健身的详细信息：锻炼时长（半年）、具体运动类型（跑步和力量训练）以及运动习惯特点（激进、热身不足），这些是持续性特征，需要更新现有记忆以便未来提供更精准的健康建议",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "fb48075e-49f8-4efc-b715-d4bb7e70bbf1",
    "content": "工作地点在余杭区文一西路969号阿里巴巴西溪园区",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": "2024-06-17T00:00:00",
    "metadata": {
      "reason": "用户补充了工作地点的完整地址信息，更新现有记忆以便未来提供更精准的路线规划",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "4754bde3-5b32-4c15-9883-34dd8539fc29",
    "content": "2024年6月18日早上8点半左右要从家（杭州市西湖区文三路368号东方通信大厦）出发去公司（余杭区文一西路969号阿里巴巴西溪园区），端午假期返程预计路上车多，需要提前出发避开拥堵高峰",
    "retention_type": "episodic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": "2024-06-17T00:00:00",
    "metadata": {
      "reason": "用户补充了出发地和目的地的详细地址信息，完善了明天出行计划的具体细节",
      "time_normalized": false
    },
    "invalid_at": "2024-06-18T00:00:00",
    "vector": null
  },
  {
    "id": "82f95980-59b4-400a-8424-5e07e83e1cb7",
    "content": "家庭住址：杭州市西湖区文三路368号东方通信大厦",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户首次明确提供了家庭住址信息，这是稳定的地理信息，未来出行规划会反复使用",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "375de363-40fb-4100-a042-32ba32f96eec",
    "content": "开车时不喜欢走高架，尤其是早高峰时段，认为高架容易堵死。偏好走地面道路，即使红绿灯多也能接受，因为不会长时间拥堵",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达了持续性的出行路线偏好，这是一个稳定的驾驶习惯，未来所有路线规划都需要考虑此偏好",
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
   - 结合 当前时间: 2024-06-17 08:27:42 判断是否需要提醒用户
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

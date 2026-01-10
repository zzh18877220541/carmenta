# Recaller Prompt #20

- **Agent**: recaller
- **ID**: 20
- **Time**: 2026-01-05 15:48:48
- **Session**: 11
- **Turn**: 6

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-23 08:27:35

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，上周我去充电的那个充电站在哪来着?能帮我导航过去吗?",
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
    "text": "您说的是上周，但根据导航记录，您实际是昨天去的充电站。是特来电充电站(天府三街地铁站)，需要我为您导航过去吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "sqlite_read_query_faceid",
      "description": null,
      "arguments": {
        "query": "SELECT l.name, l.address, l.latitude, l.longitude, pll.visit_time FROM person_location_links pll JOIN locations l ON pll.poi_id = l.poi_id WHERE pll.person_id = :FACE_ID AND l.name LIKE '%充电站%' ORDER BY pll.visit_time DESC LIMIT 1"
      }
    }
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "对对对，是昨天去的，我记混了。那个特来电充电站在天府三街地铁站那边是吧?帮我导航过去吧，谢谢。",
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
    "text": "正在为您规划前往特来电充电站(天府三街地铁站)的路线...已规划完成，全程约15分钟，路况良好，现在为您启动导航。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "start_navigation",
      "description": null,
      "arguments": {
        "destination": "特来电充电站(天府三街地铁站)",
        "latitude": 30.5631,
        "longitude": 104.0668
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "说起充电，我最近发现这个特来电站的快充桩还挺不错的，基本上半小时就能充到80%。你知道吗，我之前还试过几个其他品牌的充电站，体验差别还挺大的。",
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
    "text": "确实，特来电的快充桩功率比较稳定，半小时充到80%的速度算是不错的了。您说的体验差别大我也深有体会，有些充电站的桩功率虚标，或者设备老化，实际充电速度会慢很多。您平时还常去哪些充电站？我可以帮您记录下来，以后推荐路线时优先选择体验好的。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "save_memory",
      "description": null,
      "arguments": {
        "content": "用户对特来电充电站(天府三街地铁站)的快充桩评价很高，半小时可充到80%，并且试过多个品牌充电站，认为不同品牌体验差别较大",
        "retention_type": "semantic"
      }
    }
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "我现在主要去三个充电站,一个是你刚才说的特来电,还有就是公司楼下的星星充电,另外就是山姆会员店那边的国家电网充电站。我发现国网的桩虽然便宜,但是经常要排队,星星充电倒是方便,就是功率有时候不太稳定。",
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
    "text": "好的，我帮您记下了这三个充电站的特点。看来您对充电站的选择还是挺有心得的——特来电充电快、星星充电方便、国网便宜但要排队。以后给您规划路线时，我会根据您当时的时间和电量情况，优先推荐合适的充电站。对了，您一般会在电量剩多少的时候去充电呢？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "save_memory",
      "description": null,
      "arguments": {
        "content": "用户常去三个充电站：1)特来电充电站(天府三街地铁站)-快充桩体验好，半小时充到80%；2)公司楼下的星星充电站-方便但功率不稳定；3)山姆会员店的国家电网充电站-价格便宜但经常排队",
        "retention_type": "semantic"
      }
    }
  },
  {
    "id": 5,
    "speaker": "user",
    "text": "我一般是电量到30%左右就开始找充电站了，不想开太低，万一临时有事需要跑远路就麻烦了。对了，这个充电站有地下停车场吗？我不太喜欢停地下，上次在一个地下充电站充电，信号不好，手机都收不到消息。",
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
    "text": "我记得您不太喜欢停地下车库，信号不好确实挺不方便的。这个特来电充电站的停车场是地面还是地下的呢？如果是地下的话，我可以帮您看看附近有没有其他地面停车的充电站。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "ask_user",
      "description": null,
      "arguments": {
        "question": "特来电充电站(天府三街地铁站)的停车场是地面还是地下的？"
      }
    }
  },
  {
    "id": 6,
    "speaker": "user",
    "text": "这个充电站是地面停车场，室外的那种，信号肯定没问题。而且停车位也比较多，基本不用排队等车位。",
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
这个充电站是地面停车场，室外的那种，信号肯定没问题。而且停车位也比较多，基本不用排队等车位。

### 当前阶段描述
导航过程中根据用户停车偏好筛选合适停车场类型（地面/地下/非立体）

### 记忆库中的所有记忆
```json
[
  {
    "id": "c07c8df3-589e-482e-b6cf-0ef1dfe3b7ac",
    "content": "用户驾驶理想L9车型，车身较大，在一些老停车场停车比较费劲，对停车位宽敞度有较高要求；由于经常带金毛出行，偏好地面停车场而非地下车库",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-21T00:00:00",
    "metadata": {
      "reason": "用户在本次对话中再次体现了对停车场的需求，助手推荐了地面停车场并提到'带金毛进出会方便很多'，这与现有记忆4667d8c9（偏好地面车位）相关，应将车辆停车需求与带宠物出行的停车偏好整合到车辆使用特征中",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "395163e1-6f59-4ad0-bd85-a1a02dffaadb",
    "content": "用户不喜欢有大货车的路段，认为大货车行驶速度慢令人烦躁，偏好导航时避开大货车较多的路段",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户的导航路线偏好是持续性的语义记忆，对未来提供导航服务有重要参考价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "c097ddb2-a223-49ad-a1a8-e7e689070814",
    "content": "用户有儿子",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户的家庭成员信息是重要的语义记忆，有助于未来提供更个性化的服务",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "458cb21c-5f4a-457c-bd95-f60272449555",
    "content": "用户喜欢城西宠物乐园（西溪路288号），认为适合带孩子去",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户对特定地点的偏好是持续性的语义记忆，对未来推荐类似场所有参考价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "f8174d85-c5aa-426a-a6c0-2ecca9bc3fcc",
    "content": "文一西路在2024年6月中旬正在修路施工，交通拥堵严重，用户偏好导航时避开该路段",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确提出文一西路修路堵车的情况和避开该路段的偏好，这是持续性的导航偏好信息，与现有记忆395163e1（避开大货车路段）类似，都是用户的路线规划偏好，具有未来使用价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "1f2e05ad-1d83-4d7a-847a-6fcfdfa65514",
    "content": "用户已经养了一只金毛犬，儿子之前一直想养狗的愿望已实现",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": "2024-06-20T00:00:00",
    "metadata": {
      "reason": "用户实际已经养了金毛，之前记录的'儿子想养狗、计划去宠物公园熟悉'的状态已经过时，需要更新为当前实际情况",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "0567b9dc-9587-4f63-b311-b71a52eb08eb",
    "content": "用户担心工作太忙无法照顾宠物",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户的生活状态和顾虑是重要的语义记忆，有助于未来提供符合其实际情况的宠物饲养建议",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "c464149d-4067-4634-b77a-57620a9cdd26",
    "content": "用户偏好导航时避开古翠路，因为该路段交通拥堵严重",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确提出古翠路堵车严重并要求避开该路段，这是持续性的导航偏好信息，与现有记忆395163e1和f8174d85类似，都是用户的路线规划偏好，具有未来使用价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "2256fa49-a453-49a5-8ca6-75d661f3a4db",
    "content": "用户养了一只金毛犬，体型大，在地下车库光线暗的环境容易紧张",
    "retention_type": "semantic",
    "created_at": "2024-06-20T00:00:00",
    "updated_at": "2024-06-20T00:00:00",
    "metadata": {
      "reason": "用户补充了金毛的重要特征信息（体型大、在地下车库光线暗时容易紧张），这是对宠物性格和行为特征的重要补充，有助于未来提供更合适的出行和场所建议",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "c5ac6628-f01c-4905-a01d-c0c64f59c1f2",
    "content": "用户的金毛在城西宠物乐园洗澡时表现乖顺",
    "retention_type": "semantic",
    "created_at": "2024-06-20T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到金毛'上次在那洗澡挺乖的'，这是关于宠物性格特征的语义记忆，对未来选择宠物服务场所有参考价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "4667d8c9-def9-4d6a-8d48-40a4fedc7a5c",
    "content": "用户偏好停地面车位而非地下车库，原因包括：1)带金毛进出方便，地面操作空间大，且金毛在地下车库光线暗的环境容易紧张；2)地下车库信号不好，手机收不到消息",
    "retention_type": "semantic",
    "created_at": "2024-06-20T00:00:00",
    "updated_at": "2024-06-23T00:00:00",
    "metadata": {
      "reason": "用户补充了不喜欢地下停车场的新原因（信号不好），这是对现有停车偏好记忆的重要补充",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "efef1655-c009-4b5c-8c67-58a275f0fdba",
    "content": "用户的金毛最近老是挠耳朵，在城西宠物乐园洗澡时店员提示可能是耳螨",
    "retention_type": "semantic",
    "created_at": "2024-06-21T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "金毛出现耳螨症状是宠物健康状况的重要信息，这个健康问题可能需要持续关注和治疗，对未来提供宠物护理建议和相关服务推荐有参考价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "e3782003-7af2-450f-989b-81fb44817b64",
    "content": "用户的儿子养了一只小仓鼠,是在城西宠物乐园购买的;仓鼠头两天晚上一直在笼子里跑滚轮、吱吱叫个不停",
    "retention_type": "semantic",
    "created_at": "2024-06-22T00:00:00",
    "updated_at": "2024-06-22T00:00:00",
    "metadata": {
      "reason": "用户补充了仓鼠的购买地点(城西宠物乐园)和行为特征(晚上跑滚轮、叫个不停),这些是关于宠物的持续性信息,应更新到现有仓鼠记忆中",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "e08493e8-119d-44d9-9e8b-f7155e33f47d",
    "content": "用户在2024年6月22日去了特来电充电站(天府三街地铁站)充电",
    "retention_type": "episodic",
    "created_at": "2024-06-22T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是一个具体时间点发生的单一事件，用户去充电站充电的行为是情节记忆，虽然助手已查询数据库获取信息，但该事件本身值得记录以便未来了解用户的充电习惯和常去地点",
      "time_normalized": false
    },
    "invalid_at": "2024-06-22T00:00:00",
    "vector": null
  },
  {
    "id": "815af9a6-fead-4121-b032-2199aa2c7776",
    "content": "用户对特来电充电站(天府三街地铁站)的快充桩评价很高，认为半小时可充到80%的速度不错；用户试过多个品牌的充电站，认为不同品牌充电桩体验差别较大",
    "retention_type": "semantic",
    "created_at": "2024-06-23T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户对充电站品牌和充电体验的评价是持续性的偏好信息，对未来推荐充电站和规划充电路线有重要参考价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "b8a67dc6-4202-467c-8ab6-5999c2c4b72c",
    "content": "用户常去三个充电站：1)特来电充电站(天府三街地铁站)-快充桩体验好，半小时充到80%；2)公司楼下的星星充电站-方便但功率不稳定；3)山姆会员店的国家电网充电站-价格便宜但经常排队",
    "retention_type": "semantic",
    "created_at": "2024-06-23T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确说明了主要使用的三个充电站及各自特点，这是持续性的充电习惯和偏好信息，对未来规划充电路线和推荐充电站有重要参考价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "0d3b1512-fbc1-438d-b6e6-96b6abe70af1",
    "content": "用户习惯在电量剩余30%左右时开始寻找充电站，不喜欢电量过低，担心临时有远程出行需求",
    "retention_type": "semantic",
    "created_at": "2024-06-23T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户的充电习惯是持续性的行为模式，对未来提供充电提醒和路线规划服务有重要参考价值",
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
   - 结合 当前时间: 2024-06-23 08:27:35 判断是否需要提醒用户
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

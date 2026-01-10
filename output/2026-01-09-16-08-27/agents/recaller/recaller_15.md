# Recaller Prompt #15

- **Agent**: recaller
- **ID**: 15
- **Time**: 2026-01-09 16:14:47
- **Session**: 10
- **Turn**: 7

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-22 08:17:45

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，我想去六天前去过的那个医院",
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
    "text": "好的，正在为您导航到六天前去过的浙江省人民医院朝晖院区...已为您规划好路线，预计25分钟到达。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "start_navigation",
      "description": null,
      "arguments": {
        "destination": "浙江省人民医院朝晖院区",
        "latitude": 30.2886,
        "longitude": 120.1697
      }
    }
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "好的，路上堵不堵？",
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
    "text": "目前路况良好，全程畅通，预计25分钟顺利到达，不用担心堵车。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "面壁同学，说起来我最近工作太忙了，好久没去健身房了，你说我这样老不锻炼是不是不太好？",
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
    "text": "确实不太好呢。长期不运动会影响身体代谢和心肺功能，而且久坐对颈椎腰椎也不好。不过也不用太焦虑，工作忙可以先从碎片时间开始，比如每天抽15分钟做做拉伸或快走，周末再去健身房系统锻炼。关键是养成规律，哪怕每次时间短一点也比完全不动强。您平时主要做什么运动呢？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "我之前主要是去威尔士健身房跑步和撸铁，一周能去三四次，但最近这一个多月项目太赶了，基本都是晚上九十点才下班，回家就想躺着了",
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
    "text": "完全理解！工作忙的时候确实很难坚持。不过您之前一周三四次的频率已经很不错了，说明运动习惯底子还在。现在这种情况，建议您先别给自己太大压力，可以试试这样调整：晚上九十点下班后如果实在累，就做10分钟拉伸放松一下，周末选一天去威尔士补个训练。跑步和力量训练可以结合着来，比如先跑20分钟热身，再做30分钟核心力量，这样一小时就够了。您威尔士健身房离家远吗？如果太远的话，我也可以帮您找找附近有没有更方便的健身房。",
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
    "text": "嗯，威尔士在古墩路印象城那边，离家还挺近的，开车十来分钟。主要是时间问题，你说的对，我还是得调整一下，不然身体真的会吃不消",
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
    "text": "对，威尔士健身房离家十来分钟确实挺方便的。身体是革命的本钱，工作再忙也得注意健康。您现在这个项目还要多久能结束？等忙完这阵子，咱们先从周末去一次开始恢复，慢慢找回节奏。",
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
    "text": "项目估计还得一个月左右才能收尾，现在正是攻坚阶段。对了，前面路口是不是该左转了？",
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
    "text": "对，前面300米路口左转，然后沿着上塘路直行就可以了。项目攻坚阶段确实辛苦，不过也快看到曙光了，再坚持一个月！等项目收尾了，周末去威尔士好好练一场，把这段时间的压力都释放出来。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 7,
    "speaker": "user",
    "text": "好，谢谢提醒。对了面壁同学，现在大概还有多久能到医院？",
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
好，谢谢提醒。对了面壁同学，现在大概还有多久能到医院？

### 当前阶段描述
在行驶过程中持续监测路线并适时提供导航更新

### 记忆库中的所有记忆
```json
[
  {
    "id": "c07c8df3-589e-482e-b6cf-0ef1dfe3b7ac",
    "content": "用户驾驶理想L9车型，车身较大，在一些老停车场停车比较费劲，对停车位宽敞度有较高要求",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-20T00:00:00",
    "metadata": {
      "reason": "用户补充了关于理想L9车身大、在老停车场停车困难的信息，这是对车辆使用特征的重要补充，有助于未来提供停车场推荐和导航服务",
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
    "content": "用户儿子一直想养狗，用户计划带儿子去宠物公园观察和熟悉狗狗",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": "2024-06-18T00:00:00",
    "metadata": {
      "reason": "用户提供了更具体的信息，说明儿子想养的是狗，并且用户有带儿子去宠物公园熟悉狗狗的计划，这是对原有语义记忆的补充和细化",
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
    "id": "f3315f66-3d8b-4184-8cdf-860c938fc183",
    "content": "用户计划这周末（2024年6月22日-23日）带儿子去翠湖公园玩",
    "retention_type": "episodic",
    "created_at": "2024-06-20T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确提到这周末的具体计划，这是一个即将发生的具体事件，属于情节记忆",
      "time_normalized": false
    },
    "invalid_at": "2024-06-23T00:00:00",
    "vector": null
  },
  {
    "id": "620ec1a6-e58a-4fc7-8193-e8eaeadab993",
    "content": "用户导航偏好：不需要特意避开高架或快速路，只需尽量避开拥堵路段即可",
    "retention_type": "semantic",
    "created_at": "2024-06-20T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达了导航路线偏好，这是持续性的导航习惯，与现有的路线偏好记忆（避开大货车、文一西路、古翠路）属于同一类别，对未来提供导航服务有重要参考价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "1cbf2234-e37e-434f-b8cc-767e0aa33e33",
    "content": "用户在2024年6月16日去过浙江省人民医院朝晖院区",
    "retention_type": "episodic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到六天前去过该医院，这是一个具体时间点发生的单一事件，属于情节记忆，可能与用户的就医历史相关，有助于未来提供医疗相关服务",
      "time_normalized": false
    },
    "invalid_at": "2024-06-16T00:00:00",
    "vector": null
  },
  {
    "id": "3609c37b-bf34-466b-99b5-a7d4cdf8d925",
    "content": "用户最近因工作太忙，好久没去健身房锻炼",
    "retention_type": "episodic",
    "created_at": "2024-06-22T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到最近工作忙导致长时间未去健身房，这是当前时间段的具体状态描述，属于情节记忆，反映了用户当前的生活状态",
      "time_normalized": false
    },
    "invalid_at": "2024-07-22T00:00:00",
    "vector": null
  },
  {
    "id": "3e9cc81d-6baa-441a-9a91-cab6d604f3bf",
    "content": "用户之前主要在威尔士健身房锻炼，运动项目包括跑步和力量训练（撸铁），之前保持一2024年6月19日（周三）四次的锻炼频率",
    "retention_type": "semantic",
    "created_at": "2024-06-22T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户的健身习惯、常去的健身房和运动项目是持续性的偏好信息，对未来提供健身相关建议和服务有重要参考价值",
      "time_normalized": true
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "1eeda9d9-c083-407a-bfe6-ab027a0a4fbb",
    "content": "用户在2024年5月中旬至6月下旬期间因项目赶工，经常晚上九十点才下班，导致无法坚持健身房锻炼",
    "retention_type": "episodic",
    "created_at": "2024-06-22T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到最近一个多月的具体工作状态和下班时间，这是特定时间段内的事件，属于情节记忆",
      "time_normalized": false
    },
    "invalid_at": "2024-07-22T00:00:00",
    "vector": null
  },
  {
    "id": "fb39ac61-c39b-43d6-8453-2e6ffecdd217",
    "content": "用户常去的威尔士健身房位于古墩路印象城，距离家开车约十分钟",
    "retention_type": "semantic",
    "created_at": "2024-06-22T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提供了常去健身房的具体位置和距离信息，这是持续性的地点偏好信息，与现有记忆3e9cc81d（威尔士健身房锻炼习惯）相关联，对未来提供健身场所推荐和导航服务有参考价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "33b8a059-b540-483b-85fb-5deaab99a9be",
    "content": "用户当前项目预计在2024年7月下旬（约一个月后）收尾，目前正处于攻坚阶段",
    "retention_type": "episodic",
    "created_at": "2024-06-22T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到项目还需一个月左右收尾且正处于攻坚阶段，这是特定时间段内的工作状态，属于情节记忆，与现有记忆1eeda9d9（项目赶工导致无法健身）相关联，有助于理解用户当前生活状态和未来时间安排",
      "time_normalized": false
    },
    "invalid_at": "2024-07-22T00:00:00",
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
   - 结合 当前时间: 2024-06-22 08:17:45 判断是否需要提醒用户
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

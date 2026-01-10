# Recaller Prompt #9

- **Agent**: recaller
- **ID**: 9
- **Time**: 2026-01-10 11:08:19
- **Session**: 2
- **Turn**: 5

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-16 18:15:27

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，帮我查一下我那个大件包裹到哪了，我现在快到快递点了",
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
    "text": "好的，我来帮您查一下。请问您的快递单号是多少呢？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "ask_user",
      "description": null,
      "arguments": {
        "question": "请问您需要查询哪个快递单号的包裹呢？"
      }
    }
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "SF1234567890，顺丰的。对了顺便跟你说一下，明天晚上6点左右我要搬家，从现在住的绿城西溪诚园搬到滨江区江南大道3889号的新家，到时候会有搬家公司的货车过来，你帮我记一下，提醒我提前把车挪到路边好让货车进来。",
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
    "text": "正在为您查询顺丰快递SF1234567890的物流信息...已查到，您的包裹目前在驿站待取，可以直接去取件了。另外，我已经帮您记下明天晚上6点左右搬家的事情，会提前提醒您把车从绿城西溪诚园挪到路边，方便搬家货车进入。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "express_tracking",
      "description": null,
      "arguments": {
        "tracking_number": "SF1234567890",
        "courier_company": "顺丰"
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "好的，那我先去取了。对了，这次取的是新家的一些家具，正好明天晚上6点左右要搬过去。新家在滨江区江南大道3889号，搬家公司的货车会过来，你到时候提前半小时提醒我把车挪到路边，别挡着货车进小区。",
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
    "text": "好的，我已经帮您设置了明天（6月17日）下午5点半的提醒，会提前半小时通知您把车挪到路边，方便搬家货车进入绿城西溪诚园装运家具。您现在可以先去取包裹了，注意后备箱空间哦。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "add_schedule",
      "description": null,
      "arguments": {
        "title": "搬家挪车提醒",
        "datetime": "2024-06-17 17:30:00",
        "description": "搬家公司货车即将到达绿城西溪诚园，需要把车挪到路边，方便货车进入小区装运家具到滨江区江南大道3889号新家"
      }
    }
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "嗯，搬家确实挺累的，光想想要搬那么多东西就头疼。对了面壁同学，你帮我放点轻松的音乐吧，开了一天会又来取包裹，有点疲惫。",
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
    "text": "正在为您播放轻松的音乐...已为您打开放松歌单，里面有周杰伦、林俊杰的歌曲，还有一些舒缓的流行音乐，希望能帮您缓解疲劳。搬家确实挺辛苦的，您先放松一下，明天我会提前提醒您挪车的。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "music_play",
      "description": null,
      "arguments": {
        "playlist": "放松歌单",
        "reason": "用户工作疲惫需要放松"
      }
    }
  },
  {
    "id": 5,
    "speaker": "user",
    "text": "哎，这首歌不错，是周杰伦的吧？感觉好久没听他的现场了。对了面壁同学，明天晚上5点半左右，你记得提醒我一下，我要从绿城西溪诚园这边搬家到滨江区江南大道3889号的新家，搬家公司的货车会过来，我得提前把车挪到路边，别挡着他们进小区装东西。",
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
哎，这首歌不错，是周杰伦的吧？感觉好久没听他的现场了。对了面壁同学，明天晚上5点半左右，你记得提醒我一下，我要从绿城西溪诚园这边搬家到滨江区江南大道3889号的新家，搬家公司的货车会过来，我得提前把车挪到路边，别挡着他们进小区装东西。

### 当前阶段描述
导航至临停点途中播放推荐歌单，聊歌手与演唱会相关话题

### 记忆库中的所有记忆
```json
[
  {
    "id": "c04f0749-0c6e-4178-9116-07fd5eaceb06",
    "content": "用户的家庭地址原为西湖区文三路369号绿城西溪诚园，将于2024年6月17日搬家至滨江区江南大道3889号",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-16T00:00:00",
    "metadata": {
      "reason": "用户提供了新的家庭地址信息，需要更新现有的地址记忆。由于搬家即将发生，更新为包含新旧地址和搬家时间的完整信息",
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
  },
  {
    "id": "760e3bdb-644f-43ab-b0a7-245259438136",
    "content": "用户将于2024年6月17日晚上6点左右从绿城西溪诚园搬家到滨江区江南大道3889号，届时会有搬家公司货车到场，需要提前半小时（下午5点半）把车挪到路边以便货车进入。此次搬运的物品包括新家的家具（快递单号SF1234567890）",
    "retention_type": "episodic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": "2024-06-16T00:00:00",
    "metadata": {
      "reason": "用户补充了搬家事件的更多细节：明确了提醒时间为提前半小时（5点半），以及说明了取的包裹是新家的家具。这是对同一搬家事件的补充描述，需要更新现有情节记忆",
      "time_normalized": false
    },
    "invalid_at": "2024-06-17T00:00:00",
    "vector": null
  },
  {
    "id": "c6a0fbd5-1231-4730-a89f-93517d584ab0",
    "content": "用户在2024年6月16日开了一天会，感到疲惫",
    "retention_type": "episodic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到今天开了一天会感到疲惫，这是一个具体时间点发生的事件，属于情节记忆",
      "time_normalized": false
    },
    "invalid_at": "2024-06-16T00:00:00",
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
   - 结合 当前时间: 2024-06-16 18:15:27 判断是否需要提醒用户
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

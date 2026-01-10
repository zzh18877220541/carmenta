# Recaller Prompt #21

- **Agent**: recaller
- **ID**: 21
- **Time**: 2025-12-30 17:01:10
- **Session**: 2
- **Turn**: 7

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-19 17:43:28

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，帮我导航回家",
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
    "text": "好的，正在为您规划回家的路线...已规划完成，建议走德胜高架转上塘高架，全程约18公里，预计25分钟到达潮韵公馆，目前路况良好。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "sqlite_read_query_faceid",
      "description": null,
      "arguments": {
        "query": "SELECT l.name, l.latitude, l.longitude FROM person_location_links pll JOIN locations l ON pll.poi_id = l.poi_id WHERE pll.person_id = :FACE_ID AND pll.location_type = '家'"
      }
    }
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "现在是晚高峰，路上会不会很堵啊？能帮我看看实时路况吗？",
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
    "text": "正在为您查询实时路况...已获取最新路况信息，目前德胜高架和上塘高架都有轻微拥堵，预计通行时间会延长到35分钟左右。另外还有一条备选路线走文一西路，虽然距离稍远但路况更好，预计30分钟能到家。您选择哪条路线？",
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
    "text": "唉，说到高架，我每次走上塘高架晚高峰都堵得不行，从余杭往滨江方向那一段简直是停车场，经常要多花十几分钟。能不能以后帮我避开这条路啊？",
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
    "text": "好的，我记住了，以后晚高峰导航时会帮您避开上塘高架从余杭往滨江那一段。那这次咱们就走文一西路吧，虽然稍微远一点但路况好，30分钟能到家，比走高架还快5分钟呢。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "save_preference",
      "description": null,
      "arguments": {
        "preference_text": "晚高峰时避开上塘高架从余杭往滨江方向路段，该路段经常严重拥堵像停车场，会多花十几分钟",
        "category": "driving",
        "tags": [
          "导航",
          "晚高峰",
          "上塘高架",
          "路线偏好",
          "避开拥堵"
        ]
      }
    }
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "好的，那就走文一西路吧。不过说实话，我现在每天下班这个点出门，基本都要提前十几分钟做心理准备，就怕路上堵得心烦。你能不能以后在晚高峰时段，优先给我推荐那种少红绿灯或者能上高架的路线啊？虽然高架有时候也堵，但总比在市区走走停停强。",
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
    "text": "好的，我记住了！以后晚高峰导航时，会优先给您推荐高架路线或者红绿灯少的路段，尽量让您少走走停停。现在咱们就按文一西路这条线走，一路畅通回家~",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "save_preference",
      "description": null,
      "arguments": {
        "preference_text": "晚高峰时段偏好少红绿灯或能上高架的路线，虽然高架有时也堵但总比市区走走停停强",
        "category": "driving",
        "tags": [
          "导航",
          "晚高峰",
          "路线偏好",
          "高架优先",
          "少红绿灯"
        ]
      }
    }
  },
  {
    "id": 5,
    "speaker": "user",
    "text": "对了，现在车里有点闷热，帮我把空调温度调到23度吧，这个天气傍晚时候23度正好舒服。",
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
    "text": "好的，正在为您调节空调温度...已设置为23度，傍晚这个温度确实很舒适，一会儿就凉快了~",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "adjust_temperature",
      "description": null,
      "arguments": {
        "temperature": 23
      }
    }
  },
  {
    "id": 6,
    "speaker": "user",
    "text": "对了，刚才提到晚高峰，说实话今天下班后感觉有点累，一天开了好几个会，脑子都有点转不动了。你有没有什么办法能让我在开车路上放松一下？",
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
    "text": "理解您的感受，开了一天会确实很耗费精力。给您几个通勤放松的小建议：可以听点轻音乐或者您喜欢的播客节目，让大脑从工作状态切换出来；也可以把空调温度调得舒适一些，再把座椅调到一个放松的角度；或者干脆什么都不听，享受一下安静的独处时光，让思绪放空。您平时喜欢用什么方式放松呢？",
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
    "text": "嗯，说到放松，我平时开车回家还是比较喜欢听点音乐的。你能给我放点歌吗？最好是那种适合开车听的，节奏别太快，我现在想放松一下。",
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
嗯，说到放松，我平时开车回家还是比较喜欢听点音乐的。你能给我放点歌吗？最好是那种适合开车听的，节奏别太快，我现在想放松一下。

### 当前阶段描述
调用音乐娱乐工具，询问用户想听什么类型的音乐，播放适合晚高峰驾驶的放松歌单

### 记忆库中的所有记忆
```json
[
  {
    "id": "2cae412d-e32a-4243-bf1f-b7c6f0da0cbc",
    "content": "2024年6月23日2024年6月23日（周日）早上8点15分在黄龙体育中心体育馆观看CBA季后赛，座位是A区12排8号。停车建议：体育馆地下停车场经常满，可停在黄龙饭店或黄龙世纪广场停车场（距离五六百米）",
    "retention_type": "episodic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": "2024-06-18T00:00:00",
    "metadata": {
      "reason": "用户补充了同一事件的详细信息（具体时间8点15分、比赛类型CBA季后赛、座位号、停车方案），这是对现有情节记忆的完善",
      "time_normalized": true
    },
    "invalid_at": "2024-06-23T00:00:00",
    "vector": null
  },
  {
    "id": "004b0f98-83e7-4c8b-a333-80e31cc87d70",
    "content": "用户家住在潮韵公馆，工作地点是阿里巴巴西溪园区",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到从潮韵公馆到阿里巴巴西溪园区上班，这是稳定的居住地和工作地点信息，属于长期不变的事实性知识，未来可用于路线规划和日程安排",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "c178dff3-bf51-4da5-ac07-6c9be679ce93",
    "content": "用户在雨天出行时会主动避开天目山路低洼路段（曾遇到积水严重情况），偏好选择文一西路等排水系统好的路线，即使需要多绕路",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达了一个持续性的出行偏好和习惯（下大雨时的路线选择策略），这是可复现的行为模式，未来在雨天路线规划时可以参考",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "1643eb02-7aa8-4ab5-a8b0-8f984c1ce793",
    "content": "用户在雨天开车上班时会感到紧张和压力，主要担心路上积水和堵车迟到问题",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户表达了一个持续性的心理状态特征（每次下大雨开车上班都会紧张），这是可复现的情绪模式，未来可用于在雨天通勤场景下提供针对性的情绪支持和建议",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "b2dcd6fb-921e-4bcb-88fe-e9af8af56661",
    "content": "用户平时喜欢听流行和摇滚音乐，但在雨天开车时偏好节奏舒缓、带有抒情感觉的流行歌，认为这类音乐能让开车时心情更放松。特别喜欢陈奕迅、林俊杰的抒情歌，觉得雨天开车时听特别有氛围",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": "2024-06-18T00:00:00",
    "metadata": {
      "reason": "用户补充了具体喜欢的歌手信息（陈奕迅、林俊杰），这是对现有音乐偏好记忆的重要补充，可以提供更精准的个性化推荐",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "2eecd35f-e47f-447b-b74d-74a122fa5634",
    "content": "用户在通勤路上有时会听播客节目，认为听有内容的东西能让时间过得快一些，不会那么无聊",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户表达了一个持续性的通勤习惯（听播客），这是可复现的行为偏好，未来可用于提供个性化的播客推荐和通勤内容建议",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "d1ba6b5c-1658-4014-8482-c1a953382fc4",
    "content": "用户平时比较关注科技和互联网方面的内容（与工作相关），喜欢听《科技早知道》《硅谷101》等科技类播客了解行业动态，偶尔也会听《商业就是这样》等商业案例类播客获取启发，也听过《故事FM》",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达了持续性的内容偏好（科技、互联网、商业类播客）和具体喜欢的节目，这是稳定的兴趣特征，可用于未来提供个性化的播客和内容推荐",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "00ea399a-7cf8-4fca-b911-7476202b7f85",
    "content": "用户晚高峰时偏好避开上塘高架从余杭往滨江方向路段，该路段经常严重拥堵像停车场，通常会多花十几分钟",
    "retention_type": "semantic",
    "created_at": "2024-06-19T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达了一个持续性的晚高峰出行偏好（避开上塘高架特定路段），这是可复现的路线选择习惯，未来在晚高峰导航规划时可以参考",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "a8d541bb-508e-4a91-bf23-94411d90b45a",
    "content": "用户在晚高峰时段偏好选择少红绿灯或能上高架的路线，认为虽然高架有时也堵但总比在市区走走停停强",
    "retention_type": "semantic",
    "created_at": "2024-06-19T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户表达了一个持续性的晚高峰路线选择偏好（优先高架和少红绿灯路线），这是可复现的导航习惯，未来在晚高峰路线规划时可以参考",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "140d26ae-367a-468f-9228-0f36d7612cac",
    "content": "用户认为傍晚时候车内空调温度23度正好舒服",
    "retention_type": "semantic",
    "created_at": "2024-06-19T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达了对特定场景（傍晚）下的舒适温度偏好，这是一个可复现的环境偏好设置，未来在类似时段可以主动调节到此温度",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "d63bed6a-5e15-4292-857e-36022365bfbb",
    "content": "用户2024年6月19日（周三）(2024-06-19)下班后感觉累，一天开了好几个会，脑子转不动",
    "retention_type": "episodic",
    "created_at": "2024-06-19T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是发生在具体时间点(今天)的单一事件，记录用户当天的工作状态和疲劳感受",
      "time_normalized": true
    },
    "invalid_at": "2024-06-20T00:00:00",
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
   - 结合 当前时间: 2024-06-19 17:43:28 判断是否需要提醒用户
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

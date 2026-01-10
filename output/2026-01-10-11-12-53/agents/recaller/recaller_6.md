# Recaller Prompt #6

- **Agent**: recaller
- **ID**: 6
- **Time**: 2026-01-10 11:14:56
- **Session**: 1
- **Turn**: 6

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-15 08:27:35

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，油表灯亮了，帮我找个加油站吧",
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
    "text": "好的，正在为您搜索附近的加油站...已找到几个选项，最近的一家距离您2.3公里，油价比较实惠。需要我为您导航过去吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_poi",
      "description": null,
      "arguments": {
        "keyword": "加油站"
      }
    }
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "最近的这家是什么品牌的？我平时比较喜欢去中石化，油品感觉更靠谱一些",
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
    "text": "好的，我记住了您偏好中石化加油站。正在为您筛选附近的中石化加油站...找到了一家中石化加油站，距离您3.1公里，92号汽油价格7.65元/升，需要为您导航过去吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "save_memory",
      "description": null,
      "arguments": {
        "type": "偏好记忆",
        "content": "用户偏好中石化加油站，认为油品更靠谱"
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "好的，那就导航到这家中石化吧。顺便问一下，这家加油站在去公司的路上吗？我现在要去滨江上班",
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
    "text": "好的，正在为您规划路线...已为您规划好了，这家中石化加油站正好在您去滨江公司的路上，只需绕行500米，不会耽误太多时间。现在开始为您导航。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "start_navigation",
      "description": null,
      "arguments": {
        "destination": "中石化加油站",
        "route_preference": "顺路"
      }
    }
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "面壁同学，现在路上有点堵，帮我放点轻松的音乐吧，上班路上听点舒缓的比较好",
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
    "text": "好的，正在为您播放适合上班路上的轻松舒缓音乐...已为您找到「晨间驾驶轻音乐」歌单，包含轻柔的钢琴曲和新世纪音乐，很适合堵车时放松心情。您平时喜欢听哪种类型的舒缓音乐呢？比如纯音乐、轻音乐还是慢节奏的流行歌曲？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "music_play",
      "description": null,
      "arguments": {
        "type": "歌单",
        "keyword": "轻松舒缓驾驶音乐"
      }
    }
  },
  {
    "id": 5,
    "speaker": "user",
    "text": "我平时比较喜欢纯音乐和轻柔一点的流行歌，像一些抒情的慢歌也挺好的。对了，你能给我推荐一些适合早高峰开车听的歌单吗？最好是那种不会让人犯困，又能保持心情平和的",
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
    "text": "好的，我记住了您的偏好。为您推荐几个适合早高峰驾驶的歌单：「清晨驾驶精选」包含轻柔的抒情慢歌和钢琴曲，「通勤好心情」融合了舒缓的流行歌和新世纪音乐，还有「晨间轻音乐」都是纯音乐为主。这些歌单节奏适中，既不会让人昏昏欲睡，又能让心情保持平和放松。您想先试听哪个歌单呢？",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "save_memory",
      "description": null,
      "arguments": {
        "type": "偏好记忆",
        "content": "用户喜欢纯音乐和轻柔的流行歌，喜欢抒情的慢歌，早高峰开车时偏好既不犯困又能保持心情平和的音乐"
      }
    }
  },
  {
    "id": 6,
    "speaker": "user",
    "text": "那就先听「通勤好心情」这个吧，听名字感觉挺适合现在的。对了，这个歌单里有没有我之前喜欢的那首《如果有来生》？我记得谭维维唱的那个版本挺好听的",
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
那就先听「通勤好心情」这个吧，听名字感觉挺适合现在的。对了，这个歌单里有没有我之前喜欢的那首《如果有来生》？我记得谭维维唱的那个版本挺好听的

### 当前阶段描述
行驶途中讨论音乐偏好并推荐适合驾驶场景的歌单

### 记忆库中的所有记忆
```json
[
  {
    "id": "068fcf10-6d1f-4af9-877d-5239897988f5",
    "content": "用户偏好中石化加油站，认为油品更靠谱",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户的持续性偏好，属于语义记忆，在未来推荐加油站时可以优先推荐中石化",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "4c448dba-8e2a-4851-ac24-422496da3872",
    "content": "用户在滨江上班",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到去滨江上班，这是一个稳定的工作地点信息，属于语义记忆，未来可用于路线规划、推荐服务等场景",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "619f01bf-6e9b-4cab-ab7f-d04ba9fa4978",
    "content": "用户上班路上喜欢听轻松舒缓的音乐，偏好纯音乐和轻柔的流行歌，喜欢抒情的慢歌，早高峰开车时需要既不犯困又能保持心情平和的音乐",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-15T00:00:00",
    "metadata": {
      "reason": "用户提供了更详细的音乐偏好信息，对现有的音乐偏好记忆进行补充和细化，更新后可以更精准地为用户推荐音乐",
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
   - 结合 当前时间: 2024-06-15 08:27:35 判断是否需要提醒用户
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

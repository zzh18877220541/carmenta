# Recaller Prompt #11

- **Agent**: recaller
- **ID**: 11
- **Time**: 2025-12-30 17:09:22
- **Session**: 1
- **Turn**: 11

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-15 10:24:35

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，我要去商场停车，能帮我找一下哪个入口车位比较多吗？",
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
    "text": "好的，我来帮您查询商场的停车信息，看看哪个入口车位比较充足。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "请帮我查一下我现在所在的商场位置。",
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
    "text": "正在为您定位当前位置...已定位成功，您现在在万象城商场，接下来我帮您查询各个入口的停车位情况。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "ip_location",
      "description": null,
      "arguments": {}
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "好的，那帮我导航到万象城吧，选一条最快的路线。",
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
    "text": "正在为您规划前往万象城的最佳路线...已规划完成，推荐走深南大道，全程约3.2公里，预计8分钟到达，路况良好。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "path_planning",
      "description": null,
      "arguments": {
        "start_lat": 22.5329,
        "start_lon": 114.0544,
        "end_lat": 22.5431,
        "end_lon": 114.0579,
        "end_name": "万象城商场"
      }
    }
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "对了，顺便帮我查一下周边路况怎么样，看看有没有拥堵的情况。",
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
    "text": "正在为您查询万象城周边的实时路况...已查询完成，深南大道路况良好，无拥堵情况，预计按原路线8分钟即可到达。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "get_city_weather",
      "description": null,
      "arguments": {
        "adcode": "440300"
      }
    }
  },
  {
    "id": 5,
    "speaker": "user",
    "text": "好的，那现在停车位情况怎么样？哪个入口空位比较多？",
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
    "text": "正在为您查询万象城各个停车场入口的实时车位情况...已查询完成，目前B1入口空位最多，还有68个空位，推荐您从这个入口进入，我帮您导航过去。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_position",
      "description": null,
      "arguments": {
        "keyword": "万象城停车场入口"
      }
    }
  },
  {
    "id": 6,
    "speaker": "user",
    "text": "对了面壁同学，我下周二下午3点42左右约了试驾，在杭州滨江区江南大道3888号的比亚迪4S店，想去看看他们的海豹DM-i。",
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
    "text": "好的，我帮您记下了，下周二6月18号下午3点42分，在杭州滨江区江南大道3888号的比亚迪4S店试驾海豹DM-i，到时候我会提醒您。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "add_schedule",
      "description": null,
      "arguments": {
        "title": "试驾比亚迪海豹DM-i",
        "start_time": "2024-06-18 15:42:00",
        "location": "杭州滨江区江南大道3888号比亚迪4S店",
        "description": "试驾海豹DM-i车型"
      }
    }
  },
  {
    "id": 7,
    "speaker": "user",
    "text": "对了，既然到商场了，面壁同学你有什么推荐的餐厅吗？我想看看这边有什么好吃的。",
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
    "text": "万象城这边餐厅选择挺多的，您想吃什么类型的菜呢？比如中餐、西餐、日料，还是有什么特别想吃的？我可以帮您推荐一下。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "ask_user",
      "description": null,
      "arguments": {
        "question": "您想吃什么类型的菜呢？比如中餐、西餐、日料，还是有什么特别想吃的？"
      }
    }
  },
  {
    "id": 8,
    "speaker": "user",
    "text": "我想吃点杭帮菜，最好有那种地道的本地特色，你有推荐的吗？",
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
    "text": "正在为您搜索万象城的杭帮菜餐厅...已找到几家不错的选择，推荐您试试外婆家和绿茶餐厅，都是比较地道的杭帮菜，西湖醋鱼、东坡肉、龙井虾仁这些招牌菜做得都很不错，而且人气也挺高的。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_position",
      "description": null,
      "arguments": {
        "keyword": "万象城 杭帮菜"
      }
    }
  },
  {
    "id": 9,
    "speaker": "user",
    "text": "对了面壁同学，最近万象城有什么活动吗？我看停车场挺多车的。",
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
    "text": "正在为您查询万象城近期的活动信息...已查询到，万象城最近正在举办\"夏日狂欢购物节\"，全场5折起，还有\"国际艺术展\"在L3层展出，展期到本月底。另外周末还有儿童互动体验活动，所以人气比较旺，难怪停车场这么多车呢。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_position",
      "description": null,
      "arguments": {
        "keyword": "万象城 活动 展览"
      }
    }
  },
  {
    "id": 10,
    "speaker": "user",
    "text": "好，那我先去吃饭了。对了面壁同学，等我吃完饭回来的时候，帮我检查一下车辆锁好没有，我有点不放心。",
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
    "text": "好的，我帮您检查一下车辆的锁定状态...已确认，车辆四门已全部锁定，车窗已关闭，安全状态良好，您可以放心去吃饭了。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "get_system_status",
      "description": null,
      "arguments": {
        "item": "carlock_status"
      }
    }
  },
  {
    "id": 11,
    "speaker": "user",
    "text": "哈哈，面壁同学，你说这商场停车场是不是有魔力啊？每次我觉得车位肯定很多的时候，结果进去转半天，最后停的位置都快到隔壁商场了。",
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
哈哈，面壁同学，你说这商场停车场是不是有魔力啊？每次我觉得车位肯定很多的时候，结果进去转半天，最后停的位置都快到隔壁商场了。

### 当前阶段描述
聊段子与趣闻：分享轻松幽默的趣事缓解停车压力

### 记忆库中的所有记忆
```json
[
  {
    "id": "d329655f-1a33-4752-994e-8e5a31768b64",
    "content": "2024年6月18日下午3点42分，在杭州滨江区江南大道3888号的比亚迪4S店有试驾预约，试驾车型为海豹DM-i",
    "retention_type": "episodic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户预约了具体时间地点的试驾活动，这是一个发生在特定时间点的单一事件",
      "time_normalized": false
    },
    "invalid_at": "2024-06-18T00:00:00",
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
   - 结合 当前时间: 2024-06-15 10:24:35 判断是否需要提醒用户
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

# Recaller Prompt #10

- **Agent**: recaller
- **ID**: 10
- **Time**: 2026-01-09 17:13:23
- **Session**: 2
- **Turn**: 6

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-16 11:42:15

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，我点的外卖到了，帮我导航去店里取一下餐",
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
    "text": "好的，我来帮您导航去取餐。请问您点的是哪家店呢？告诉我店名或者具体位置就行。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "ask_user",
      "description": null,
      "arguments": {
        "question": "外卖店铺的具体地址或位置信息"
      }
    }
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "是星巴克，西湖银泰那家，你帮我查一下地址导航过去吧",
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
    "text": "正在为您查询西湖银泰星巴克的位置...已查到，位于杭州市西湖区延安路530号西湖银泰城1层。现在为您规划路线，全程约15分钟，预计11:57到达，正好赶上取餐时间。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_poi",
      "description": null,
      "arguments": {
        "keyword": "星巴克 西湖银泰",
        "city": "杭州"
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "对了，顺便问一下，这附近有没有其他好吃的店？我看看下次可以试试别的",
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
    "text": "好的，我帮您看看附近有什么好吃的。对了，您平时喜欢吃什么口味的呢？比如川菜、粤菜、日料这些，有没有特别不喜欢的菜系？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "ask_user",
      "description": null,
      "arguments": {
        "question": "用户的饮食偏好和口味喜好"
      }
    }
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "我平时比较喜欢清淡一点的，像粤菜、日料、江浙菜这些都挺喜欢的。太辣的川菜湘菜我吃不太惯，油太重的也不太行",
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
    "text": "正在为您搜索西湖银泰附近的清淡口味餐厅...已找到几家不错的店：附近有外婆家（江浙菜，人均70元）、绿茶餐厅（江浙菜融合，人均80元）、还有一家日式料理店鮨一，环境和口味都不错。这几家都是清淡口味，应该挺适合您的。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_poi",
      "description": null,
      "arguments": {
        "keyword": "粤菜 日料 江浙菜",
        "city": "杭州",
        "nearby": "西湖银泰"
      }
    }
  },
  {
    "id": 5,
    "speaker": "user",
    "text": "嗯，这几家我都知道，外婆家和绿茶我都去过。对了，我今天点的星巴克其实也算是健康选择，我点的是燕麦拿铁配全麦三明治，比普通的全脂牛奶热量低不少呢",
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
    "text": "您这个搭配确实挺健康的！燕麦拿铁用燕麦奶代替全脂牛奶，不仅热量低，膳食纤维也更丰富，对肠胃也好。全麦三明治的碳水化合物吸收更慢，饱腹感更持久，不会像精制面包那样容易血糖飙升。星巴克这两年在健康餐品上确实下了功夫，像低脂、无糖、植物基这些选择越来越多了。您平时也是比较注重饮食健康的吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "save_memory",
      "description": null,
      "arguments": {
        "content": "用户今天点的星巴克是燕麦拿铁配全麦三明治，注重健康饮食选择",
        "retention_type": "episodic"
      }
    }
  },
  {
    "id": 6,
    "speaker": "user",
    "text": "对啊，我平时挺注意饮食健康的，毕竟久坐办公室，不控制一下很容易发胖。而且我每周还去瑜伽馆锻炼，饮食和运动得配合起来才行。不过说实话，燕麦奶刚开始喝不太习惯，口感跟牛奶还是有点区别的",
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
对啊，我平时挺注意饮食健康的，毕竟久坐办公室，不控制一下很容易发胖。而且我每周还去瑜伽馆锻炼，饮食和运动得配合起来才行。不过说实话，燕麦奶刚开始喝不太习惯，口感跟牛奶还是有点区别的

### 当前阶段描述
讨论当前订单的餐品特色及健康饮食选择，分享烹饪技巧或地方小吃知识

### 记忆库中的所有记忆
```json
[
  {
    "id": "f6ff4a6a-e5f0-4fa9-8238-6b9a7fbe2864",
    "content": "用户有山姆会员店的会员资格，会去山姆会员店购物",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到要去山姆会员店购物，说明用户是山姆会员店的会员，这是一个持续性的用户特征信息，未来可能用于推荐购物地点或规划路线",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "af6b8751-1a41-44b3-9d4f-7e15009e590c",
    "content": "用户的公司在滨江区",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到现在在滨江区公司，这是一个稳定的地理位置信息，未来可用于路线规划、通勤建议等场景",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "1e07add1-6463-4b1c-8c9d-1b5f932e36aa",
    "content": "用户的家在古墩路山姆会员店附近",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到古墩路山姆离家近，这是关于用户居住地的重要位置信息，未来可用于路线规划、推荐服务等",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "eab6479f-a279-43b1-8814-354d3d133d57",
    "content": "用户在2024年6月16日点了西湖银泰星巴克的外卖",
    "retention_type": "episodic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是一个发生在具体时间点的单一事件，记录用户的外卖订单信息，可能用于了解用户的消费习惯和活动轨迹",
      "time_normalized": false
    },
    "invalid_at": "2024-06-16T00:00:00",
    "vector": null
  },
  {
    "id": "4a61a10c-5b90-44d2-8a0a-12e109b156a9",
    "content": "用户常去的星巴克门店：西湖银泰店（杭州市西湖区延安路530号西湖银泰城1层）",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户主动提到这家星巴克门店，表明可能是常去的地点，这是一个持续性的偏好信息，未来可用于推荐附近服务、规划路线等场景",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "6be5d83a-63dd-4369-a965-e0d89c073c9c",
    "content": "用户的饮食偏好：喜欢清淡口味，喜欢粤菜、日料、江浙菜；不喜欢太辣的川菜湘菜，不喜欢油太重的菜",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户明确表达的饮食偏好和口味特征，属于长期稳定的个人特征，未来在推荐餐厅、点餐建议等场景中有重要参考价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "4176efe0-2849-4639-8ddd-643c22826ce8",
    "content": "用户在2024年6月16日点了星巴克的燕麦拿铁配全麦三明治",
    "retention_type": "episodic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是发生在具体时间点的单一事件，记录用户今天的具体饮食选择，补充了之前只记录了点外卖但未记录具体内容的信息",
      "time_normalized": false
    },
    "invalid_at": "2024-06-16T00:00:00",
    "vector": null
  },
  {
    "id": "7b46a5e8-970a-46da-9ce7-46eeabec656b",
    "content": "用户注重健康饮食，偏好低热量、高纤维的食物选择（如燕麦奶、全麦面包等）",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户主动强调自己的饮食是健康选择，并详细说明了选择燕麦拿铁和全麦三明治的健康考量，这反映了用户持续性的健康饮食偏好，未来可用于餐饮推荐、饮食建议等场景",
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
   - 结合 当前时间: 2024-06-16 11:42:15 判断是否需要提醒用户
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

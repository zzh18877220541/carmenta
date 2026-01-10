# Recaller Prompt #16

- **Agent**: recaller
- **ID**: 16
- **Time**: 2026-01-09 17:17:43
- **Session**: 4
- **Turn**: 3

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-18 15:42:27

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，今天天气不错，我想出去随便开开车放松一下，你能帮我推荐个风景好的路线吗？",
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
    "text": "好的，很高兴为您推荐兜风路线！我看您家在古墩路附近，公司在滨江区，周边确实有不少风景不错的路线。不过想先确认一下，您想开多久呢？另外您更喜欢什么样的风景，比如湖景、山景还是田园风光？这样我能给您推荐更合适的路线。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "ask_user",
      "description": null,
      "arguments": {
        "question": "您想开多久呢？另外您更喜欢什么样的风景，比如湖景、山景还是田园风光？",
        "reason": "需要了解用户偏好的驾驶时长和风景类型，以便推荐合适的兜风路线"
      }
    }
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "嗯，我想开个一小时左右吧，不要太远。风景的话，我比较喜欢湖景，看着水面会让人心情舒畅。",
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
    "text": "正在为您规划路线...已为您找到一条很适合的湖景兜风路线！推荐您从古墩路出发，沿着天目山路往西湖方向开，经过西溪湿地，然后沿着杨公堤、北山街绕西湖一圈，全程大约50分钟，沿途可以欣赏西溪湿地和西湖的湖光山色，非常惬意。现在为您启动导航，祝您兜风愉快！",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "start_navigation",
      "description": null,
      "arguments": {
        "destination": "西湖",
        "route_preference": "风景优美"
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "对了，既然是放松兜风，能不能给我放点轻松的音乐？我平时比较喜欢听轻音乐和民谣，你有什么推荐吗？",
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
对了，既然是放松兜风，能不能给我放点轻松的音乐？我平时比较喜欢听轻音乐和民谣，你有什么推荐吗？

### 当前阶段描述
讨论音乐偏好并建立心情歌单，分享适合放松驾驶的歌手与曲风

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
  },
  {
    "id": "7c124ca8-dd76-4f6b-9d8f-ee00513aa8c7",
    "content": "用户每周去瑜伽馆锻炼",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到每周去瑜伽馆锻炼，这是一个持续性的运动习惯，未来可用于健康建议、日程规划、周边服务推荐等场景",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "a396b775-96af-44be-bc0b-83423b5d5981",
    "content": "用户久坐办公室工作，因此注重通过饮食控制和运动来保持健康",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到久坐办公室需要控制饮食和运动，这是关于用户工作状态和健康管理理念的重要信息，可用于健康建议、生活方式推荐等场景",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "189866f2-37aa-4ff5-b12b-4ecfb784d83c",
    "content": "用户对燕麦奶的口感不太习惯，觉得与牛奶有区别",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到燕麦奶口感不太习惯，这是关于用户饮品偏好的细节信息，未来在推荐饮品时可以作为参考",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "8c5db1ee-6d9a-45e6-928f-8cb7b433ae44",
    "content": "用户喜欢湖景，认为看着水面会让人心情舒畅",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达了对湖景的偏好，这是一个持续性的风景偏好特征，未来在推荐旅游路线、休闲场所、住宿地点等场景中有参考价值",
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
   - 结合 当前时间: 2024-06-18 15:42:27 判断是否需要提醒用户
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

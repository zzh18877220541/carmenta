# Recaller Prompt #24

- **Agent**: recaller
- **ID**: 24
- **Time**: 2025-12-31 17:04:07
- **Session**: 5
- **Turn**: 1

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-19 19:22:35

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，帮我找一下附近电影院最近的停车场，我想临时去看个电影。",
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
面壁同学，帮我找一下附近电影院最近的停车场，我想临时去看个电影。

### 当前阶段描述
用户唤醒车载助手并表达寻找电影院附近停车场的需求

### 记忆库中的所有记忆
```json
[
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
    "content": "开车时不喜欢走高架和容易堵的主干道（如教工路），尤其是早高峰时段。偏好走地面道路，即使红绿灯多也能接受。早高峰去公司时优先选择古翠路-天目山路路线。担心古墩路口与天目山路交叉口附近（特别是山姆会员店一带）容易拥堵，尤其是假期返程时",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": "2024-06-18T00:00:00",
    "metadata": {
      "reason": "用户补充了对古墩路口-山姆会员店区域的拥堵担忧，这是对驾驶路线偏好的重要补充信息，属于持续性的路况认知和规避偏好",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "1d8893ca-3a41-4e58-bd44-e1ff5f15ff69",
    "content": "假期返程时需要避开大型购物中心（如山姆会员店）附近的路段，这些区域在假期最后一天容易因采购人流导致拥堵。端午假期返程时古墩路口山姆会员店一带堵得厉害",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户总结了假期返程的拥堵规律和需要规避的地点类型，这是一个可复现的出行经验和偏好，未来每次假期返程都会用到",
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
   - 结合 当前时间: 2024-06-19 19:22:35 判断是否需要提醒用户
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

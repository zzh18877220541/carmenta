# Recaller Prompt #17

- **Agent**: recaller
- **ID**: 17
- **Time**: 2026-01-05 15:36:51
- **Session**: 12
- **Turn**: 2

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-24 08:42:13

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，上周我去的那个医院在哪来着？我想再去一趟，直接导航到地下停车场",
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
    "text": "好的，正在为您导航到浙江省人民医院朝晖院区地下停车场...已为您规划路线，这是您上周6月16号去过的地方，现在出发预计25分钟到达。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "start_navigation",
      "description": null,
      "arguments": {
        "destination": "浙江省人民医院朝晖院区地下停车场",
        "latitude": 30.2936,
        "longitude": 120.1801
      }
    }
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "对了，上次去医院检查完，医生说我血压有点偏高，让我多锻炼。我最近每周都去威尔士健身房跑步，感觉好多了。你能提醒我每周至少去三次吗？",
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
对了，上次去医院检查完，医生说我血压有点偏高，让我多锻炼。我最近每周都去威尔士健身房跑步，感觉好多了。你能提醒我每周至少去三次吗？

### 当前阶段描述
讨论健康与健身话题：询问上周医院就诊后的恢复情况及日常锻炼习惯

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
    "content": "用户有儿子，儿子是小学生",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": "2024-06-21T00:00:00",
    "metadata": {
      "reason": "用户提到带儿子来公园并询问适合小学生的活动，补充了儿子的年龄段信息（小学生），这是对现有家庭成员记忆的重要补充，有助于未来提供更精准的年龄适配服务",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "458cb21c-5f4a-457c-bd95-f60272449555",
    "content": "用户喜欢城西宠物乐园（西溪路288号）和黄龙体育中心宠物公园，认为适合带儿子去，儿子很喜欢这些地方。黄龙体育中心宠物公园设施齐全，有专门的遛狗区域，地面铺有防滑垫，但没有宠物饮水点，需要自备水壶",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": "2024-06-20T00:00:00",
    "metadata": {
      "reason": "用户补充了黄龙体育中心宠物公园的详细设施信息（遛狗区域、防滑垫、缺少饮水点），这是对已有偏好地点记忆的重要补充，有助于未来提供更精准的出行建议",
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
    "id": "6d5e3742-16f5-470e-b05d-6613f35fa494",
    "content": "用户不喜欢开隧道，觉得压抑，偏好导航时选择地面道路避开隧道",
    "retention_type": "semantic",
    "created_at": "2024-06-20T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达了对隧道的持续性偏好（不喜欢开隧道感觉压抑），这是稳定的导航路线偏好，与现有记忆中的其他路线偏好（避开大货车、文一西路、古翠路）类似，对未来提供导航服务有重要参考价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "01abc7b9-2f31-44a3-8529-c1ef61a75808",
    "content": "用户熟悉科技园路路况，知道该路段在早高峰时段容易堵车",
    "retention_type": "semantic",
    "created_at": "2024-06-22T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到以前经常走科技园路并了解其早高峰拥堵特征，这是用户对特定路段的持续性认知和经验，属于稳定的地理知识，对未来导航规划有参考价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "a4bf17d4-eb9e-488a-aa95-dc0b093ed6e7",
    "content": "用户曾在浙江省人民医院做过运动康复检查，医生指出其跑步姿势有问题",
    "retention_type": "semantic",
    "created_at": "2024-06-23T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户的健康状况和医疗建议是重要的语义记忆，这个信息对未来提供运动健康建议有参考价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "49be8385-c162-4013-ad54-bc59bc7642ca",
    "content": "用户最近去健身房跑步，跑步后经常感到小腿紧绷",
    "retention_type": "semantic",
    "created_at": "2024-06-23T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户的运动习惯和身体状况是持续性的健康信息，对未来提供运动建议和健康管理有重要参考价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "9fa91e0e-77c4-4952-aec6-6dea9f2f310d",
    "content": "用户在2024年6月16日去过浙江省人民医院朝晖院区",
    "retention_type": "episodic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是一个发生在具体时间点的单一事件，用户去过该医院是一个情节记忆，且用户询问该医院位置表明这个信息对其有价值",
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
   - 结合 当前时间: 2024-06-24 08:42:13 判断是否需要提醒用户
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

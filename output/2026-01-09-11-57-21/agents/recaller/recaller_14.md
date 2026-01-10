# Recaller Prompt #14

- **Agent**: recaller
- **ID**: 14
- **Time**: 2026-01-09 12:02:35
- **Session**: 10
- **Turn**: 5

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-22 08:27:45

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，我想去六天前去过的那个医院地下停车场",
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
    "text": "好的，正在为您导航到六天前去过的浙江省人民医院朝晖院区地下停车场...已为您规划好路线，现在开始导航。",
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
    "text": "最近公司在推组织架构调整，我们技术部门要拆分成几个小团队，说实话压力挺大的",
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
    "text": "组织架构调整确实会带来不少不确定性。拆分成小团队的话，你们现在大概有多少人？是按业务线还是技术方向来划分的？",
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
    "text": "我们现在技术团队有60多人，这次是按业务线拆，分成电商、支付、云服务三个方向。我主要负责协调拆分后的技术标准统一，怕到时候各自为政，代码规范都乱了",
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
    "text": "这确实是个挑战。60多人拆成三条线，技术标准统一是个大问题。你们打算怎么做？是建立一个技术委员会统一把控，还是定期做代码审查？我觉得如果没有强制机制，各团队独立后很容易各自发展。",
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
    "text": "我们准备成立一个技术委员会，每两周开一次技术评审会，但说实话我担心这种形式会流于表面。现在各业务线leader都想要更多自主权，怕到时候推不动",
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
    "text": "这确实是个两难的局面。我觉得关键是要让技术委员会有实际的约束力，而不只是个协调组织。比如可以把技术标准审查作为项目上线的必要条件，或者在绩效考核里加入技术规范遵守度的权重。另外，你可以先从最核心的几个标准入手，比如接口规范、数据库设计原则这些，别一开始就铺得太开，这样推动起来阻力会小一些。你们leader层面对这个事儿支持力度怎么样？",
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
    "text": "CTO倒是很支持，但他更关心的是拆分后能不能提高响应速度。说白了就是既要马儿跑得快，又要马儿不乱跑。我现在就是夹在中间，上面要效率，下面要自由",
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
CTO倒是很支持，但他更关心的是拆分后能不能提高响应速度。说白了就是既要马儿跑得快，又要马儿不乱跑。我现在就是夹在中间，上面要效率，下面要自由

### 当前阶段描述
讨论职业发展话题：近期工作压力、职业成长路径或团队协作经验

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
    "content": "用户喜欢城西宠物乐园（西溪路288号），认为设施齐全，有专门的大型犬和小型犬分区活动区域，适合带孩子去，用户的金毛在那里玩得很开心",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": "2024-06-20T00:00:00",
    "metadata": {
      "reason": "用户补充了对城西宠物乐园更详细的评价，包括设施齐全、分区合理、金毛玩得开心等具体信息，这些细节丰富了原有的地点偏好记忆",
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
    "id": "a82b75e8-7bcd-4270-9b2c-a2a519415e9a",
    "content": "用户家养有金毛犬",
    "retention_type": "semantic",
    "created_at": "2024-06-20T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到'我家金毛'，这是关于用户宠物的重要信息，是稳定的家庭成员信息，对未来提供宠物相关服务（如宠物公园推荐、宠物用品建议等）有重要参考价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "2d2b61cc-5f22-483d-a1e3-63016d1a149a",
    "content": "用户的金毛在夏天掉毛特别厉害，家里沙发上到处都是毛",
    "retention_type": "semantic",
    "created_at": "2024-06-20T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户宠物的季节性特征和困扰是持续性的问题，对未来提供宠物护理建议有参考价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "2b5268f1-0b88-4297-adb4-597de6cb4600",
    "content": "用户平时上班经常走古墩路一带，对该区域路况比较熟悉；早高峰时文一西路经常堵得厉害，古墩路相对好走，但印象城路段有时也会慢一点",
    "retention_type": "semantic",
    "created_at": "2024-06-21T00:00:00",
    "updated_at": "2024-06-21T00:00:00",
    "metadata": {
      "reason": "用户补充了更详细的通勤路线偏好信息，包括对文一西路早高峰拥堵的认知和印象城路段的路况特点，丰富了原有的路况熟悉度记忆",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "9c69418b-07aa-463a-a378-0cbdf48476b5",
    "content": "用户一般早上8点左右从家里出发去滨江的公司上班",
    "retention_type": "semantic",
    "created_at": "2024-06-21T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户的日常通勤时间和工作地点是稳定的语义信息，对未来提供导航、路线规划和时间管理服务有重要参考价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "85357570-ec7f-4091-b716-598bdbad2dc9",
    "content": "用户在2024年6月16日去过浙江省人民医院朝晖院区地下停车场",
    "retention_type": "episodic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是一个具体时间点发生的单一事件，用户提到'六天前'（当前时间2024-06-22，六天前为2024-06-16）去过该医院停车场，属于情节记忆，记录用户的历史行程轨迹",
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
   - 结合 当前时间: 2024-06-22 08:27:45 判断是否需要提醒用户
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

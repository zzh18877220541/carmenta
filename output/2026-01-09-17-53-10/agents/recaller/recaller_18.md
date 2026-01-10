# Recaller Prompt #18

- **Agent**: recaller
- **ID**: 18
- **Time**: 2026-01-09 18:04:17
- **Session**: 5
- **Turn**: 4

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-19 08:27:43

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，我这仪表盘上胎压警示灯突然亮了，这是什么情况？严重吗？",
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
    "text": "正在为您检测胎压状态...检测到右前轮胎压偏低，当前胎压为1.8bar，低于标准值2.3bar。这属于中等警告，建议您尽快找最近的维修点补气，暂时可以低速行驶，但不要上高速。需要我帮您搜索附近的维修点吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "get_system_status",
      "description": null,
      "arguments": {
        "status_type": "tire_pressure"
      }
    }
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "好的，麻烦你帮我找一下附近的维修点吧。我现在在天府三街这边，快到公司了。",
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
    "text": "正在为您搜索天府三街附近的维修点...已找到3家最近的维修点：1号车博士汽车服务中心距离您800米，天府三街288号；2号途虎养车工场店距离1.2公里，天府大道中段；3号米其林驰加距离1.5公里，益州大道。建议您去最近的车博士，营业中，大约3分钟车程。需要我为您导航过去吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_poi",
      "description": null,
      "arguments": {
        "keyword": "汽车维修 轮胎",
        "nearby": "天府三街"
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "好，那就去最近的车博士吧，麻烦帮我导航过去。对了，现在这个路况怎么样？我这胎压低，想走好走一点的路。",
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
    "text": "正在为您规划前往车博士的路线...已为您规划完成，考虑到您的胎压偏低，我已选择路况较好的路线。建议走天府三街直行，全程平坦少颠簸，距离800米，预计3分钟到达。当前路况良好，一路绿灯。温馨提示：请保持低速行驶，时速不要超过40公里。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "start_navigation",
      "description": null,
      "arguments": {
        "destination": "车博士汽车服务中心",
        "address": "天府三街288号",
        "route_preference": "避开拥堵路段"
      }
    }
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "对了面壁同学，我平时开车也不算多，这车子保养方面有什么要特别注意的吗？像胎压这种问题能提前发现吗？",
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
对了面壁同学，我平时开车也不算多，这车子保养方面有什么要特别注意的吗？像胎压这种问题能提前发现吗？

### 当前阶段描述
在前往维修点途中交流日常用车保养经验和电动汽车维护注意事项

### 记忆库中的所有记忆
```json
[
  {
    "id": "101b8909-b2f5-4204-81fc-4f849dcb38e8",
    "content": "用户喜欢川菜，但偏好不要太辣、相对清淡的口味",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户对川菜口味的持续性偏好，属于饮食习惯的语义记忆，未来推荐餐厅时可以参考",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "edb9eb8c-2b93-4d36-963d-fa8345b62e2d",
    "content": "用户车上配有防滑链",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是关于用户车辆配置的长期稳定信息，未来在冰雪天气或类似场景下可能需要参考",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "211b809b-db71-4ad9-b346-b307287b9fc4",
    "content": "用户有一个女儿",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是关于用户家庭成员的长期稳定信息，未来对话中可能需要参考",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "b7c3734e-4be7-4a9f-9992-89d6dd614b94",
    "content": "用户女儿在2024年6月17日发烧",
    "retention_type": "episodic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是发生在具体时间点的健康事件，短期内可能需要跟进关心",
      "time_normalized": false
    },
    "invalid_at": "2024-06-24T00:00:00",
    "vector": null
  },
  {
    "id": "ae4c5ab8-6a90-494c-8ef7-41cfe626af5f",
    "content": "用户居住在中海名城",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户的居住地信息，属于长期稳定的地理位置信息，未来推荐周边服务、餐厅、路线规划等场景都可能用到",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "10e5e0a3-ed5b-48c6-8aa7-1e49f2bb4e04",
    "content": "用户目前开的是宝马5系燃油版",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户当前车辆的长期稳定信息，未来在推荐车辆、维修保养、路线规划等场景可能需要参考",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "7438d477-757e-4249-a9f3-a66fd651254e",
    "content": "用户正在考虑下一辆车换成新能源车型",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户的购车意向和偏好，属于持续性的消费倾向，未来推荐车辆、充电桩、新能源政策等场景可能需要参考",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "4e29267e-e220-4cfd-9374-09ac4dd2385f",
    "content": "用户了解二环路南四段有商圈，晚上人流量大容易拥堵",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户对成都本地交通状况的认知，属于地理知识类的语义记忆，未来规划路线时可以参考用户的这一认知",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "c0b213b1-b379-41b3-b4b0-bf6ab990fd85",
    "content": "用户车辆在2024年6月19日出现右前轮胎压偏低问题（1.8bar，标准值2.3bar）",
    "retention_type": "episodic",
    "created_at": "2024-06-19T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是发生在具体时间点的车辆故障事件，短期内可能需要跟进是否已维修处理，过期时间设定为一周后，届时问题应该已经解决",
      "time_normalized": false
    },
    "invalid_at": "2024-06-26T00:00:00",
    "vector": null
  },
  {
    "id": "e3031ddf-4dcb-4825-b084-8631e34770b7",
    "content": "用户的公司位于天府三街附近",
    "retention_type": "semantic",
    "created_at": "2024-06-19T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到'快到公司了'且当前位置在天府三街，这是关于用户工作地点的长期稳定信息，未来推荐周边服务、路线规划、通勤相关场景都可能用到",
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
   - 结合 当前时间: 2024-06-19 08:27:43 判断是否需要提醒用户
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

# Recaller Prompt #9

- **Agent**: recaller
- **ID**: 9
- **Time**: 2026-01-09 17:59:17
- **Session**: 3
- **Turn**: 4

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-17 21:15:28

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，我女儿突然发烧了，你帮我找一下附近最近的24小时药房，我得赶紧去买点退烧药",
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
    "text": "别着急，我马上帮您找。请问您现在在哪个位置呢？我需要知道您的位置才能找到最近的24小时药房",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "ask_user",
      "description": null,
      "arguments": {
        "question": "您现在在哪个位置呢？我需要知道您的位置才能帮您找最近的24小时药房"
      }
    }
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "我现在在家里，中海名城这边。对了，明天晚上9点我约了四川路虎4S店试驾揽胜极光，店在成都市武侯区二环路南四段88号，你帮我记一下到时候提醒我。现在先帮我找药房，孩子烧得有点急。",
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
    "text": "好的，我已经帮您记下了明天晚上9点的试驾安排，到时会提前提醒您。现在正在为您查找中海名城附近的24小时药房...已找到，离您最近的是中海名城南门对面的康美24小时药房，距离约500米，步行5分钟就能到。另外人民路上还有一家仁和24小时药房，距离1.2公里。建议您去康美药房，最近最快。需要我为您导航过去吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "add_schedule",
      "description": null,
      "arguments": {
        "title": "四川路虎4S店试驾揽胜极光",
        "time": "2024-06-18 21:00:00",
        "location": "成都市武侯区二环路南四段88号",
        "remind_before": 30
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "好的，马上导航。孩子发烧确实不能耽搁，我把空调温度调低一点，你现在可能有点着急出汗。",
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
    "text": "我帮您把空调调到24度，这个温度比较舒适。您别太着急，安全第一，马上就能到药房了。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "car_control",
      "description": null,
      "arguments": {
        "part": "airconditioner",
        "action": "set_temperature",
        "temperature": 24
      }
    }
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "好的，我们这就出发。对了张明，孩子发烧的话，除了吃退烧药，还要注意多给她喝温开水，帮助散热。如果体温超过38.5度再吃退烧药，低于这个温度可以先物理降温，用温水擦拭额头、手心、脚心。另外要注意观察孩子的精神状态，如果持续高烧不退或者精神很差，就要及时去医院。",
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
好的，我们这就出发。对了张明，孩子发烧的话，除了吃退烧药，还要注意多给她喝温开水，帮助散热。如果体温超过38.5度再吃退烧药，低于这个温度可以先物理降温，用温水擦拭额头、手心、脚心。另外要注意观察孩子的精神状态，如果持续高烧不退或者精神很差，就要及时去医院。

### 当前阶段描述
结合健康话题：在导航途中提供相关病症的注意事项或保健建议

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
    "id": "e45e661b-2569-43e8-8638-baf036056af9",
    "content": "用户在2024年6月18日晚上9点约了四川路虎4S店试驾揽胜极光，地址是成都市武侯区二环路南四段88号",
    "retention_type": "episodic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是一个具体时间点的预约事件，需要记录以便后续可能的跟进（如询问试驾体验等）",
      "time_normalized": false
    },
    "invalid_at": "2024-06-18T00:00:00",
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
   - 结合 当前时间: 2024-06-17 21:15:28 判断是否需要提醒用户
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

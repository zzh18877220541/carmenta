# Recaller Prompt #54

- **Agent**: recaller
- **ID**: 54
- **Time**: 2025-12-30 18:44:51
- **Session**: 6
- **Turn**: 1

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-20 17:24:38

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，我看车有点脏了，想顺路洗个车，你能帮我查查附近有没有洗车店吗？",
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
面壁同学，我看车有点脏了，想顺路洗个车，你能帮我查查附近有没有洗车店吗？

### 当前阶段描述
唤醒车载助手，用户提出想顺路洗车的需求

### 记忆库中的所有记忆
```json
[
  {
    "id": "3593ee46-14aa-4cdc-b524-ed4e97ad0e93",
    "content": "用户关注科技圈动态，特别是苹果Vision Pro产品线的发展，对空间计算、AI集成、增强现实（AR）等前沿技术感兴趣，并关注这些技术在车载系统等实际场景中的应用前景；用户对自动驾驶技术进展高度关注，尤其是特斯拉FSD V12的端到端神经网络方案和纯视觉方案，对新技术接受度高；用户关注AI视觉技术在智能停车场的应用；用户对AI医疗技术感兴趣，特别是AI在骨科影像诊断（如MRI识别半月板损伤、软骨磨损）和数字孪生技术在康复计划中的应用",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-19T00:00:00",
    "metadata": {
      "reason": "用户询问AI辅助诊断骨科疾病的最新进展，并对AI影像识别、数字孪生等医疗技术表现出兴趣，这是对用户科技关注领域的重要补充，体现其对AI技术在医疗健康领域应用的关注",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "da176b97-ff41-4304-89e1-f69c79978b62",
    "content": "用户是一个15人技术团队的技术经理，团队涉及跨学科协作（算法工程师、硬件工程师、测试团队等不同技术栈），在团队管理中面临工作节奏同步、时间管理、任务分配以及跨技术栈沟通成本高等挑战；用户个人在工作生活平衡和时间管理方面存在困扰，感觉每天事情特别多，经常顾此失彼，最大的问题是会议太多、经常被打断；用户习惯使用数字工具（手机和电脑）进行时间管理",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-17T00:00:00",
    "metadata": {
      "reason": "补充用户时间管理困扰的具体原因（会议多、被打断）和工具使用偏好（数字工具），这些是稳定的工作特征和使用习惯",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "3137a254-3b04-47d1-977c-3c96bb3706c6",
    "content": "用户音乐偏好：白天喜欢节奏感强的流行音乐和电子音乐（特别是轻松的电子流行乐），深夜开车时更喜欢舒缓的音乐；购物前喜欢听能让人放松心情的轻松歌单；在紧张或焦虑情绪下偏好舒缓放松的音乐",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-19T00:00:00",
    "metadata": {
      "reason": "用户因明天去医院而感到紧张，主动请求播放舒缓音乐来放松，这补充了用户在特定情绪状态（紧张/焦虑）下的音乐偏好，是对现有音乐偏好记忆的完善",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "0ee8ff72-fe4e-4bcc-9168-351bbd16c82b",
    "content": "用户最近在控制饮食，关注健康饮食方式",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表示正在控制饮食并询问健康吃法，这是一个当前的持续性健康管理状态，对未来饮食建议和健康相关服务有参考价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "c363384c-3921-4f77-b8ac-edabd2798d10",
    "content": "用户有孩子，孩子在新东方少儿英语培训中心（杭州市西湖区文二路188号）上培训班；用户送孩子时注重安全，会使用后排儿童锁，在自动驾驶安全方案上更倾向于激光雷达的冗余安全保障；用户偏好的车内温度通常为25度，但在室外较热时会调低至23度左右",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": "2024-06-18T00:00:00",
    "metadata": {
      "reason": "用户今天因室外热调低空调至23度，这补充了用户在不同天气条件下的温度偏好细节，是对现有温度偏好记忆的完善",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "80ee4431-e406-4b4c-aafd-2dbec315efbd",
    "content": "用户团队氛围开放，对推行跨部门'破冰'交流（如技术开放日等跨技术栈沟通机制）持积极态度，愿意尝试新的团队协作方式",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达了团队氛围特征和对新协作方式的开放态度，这是一个稳定的团队文化特征，对未来提供团队管理建议有参考价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "d1203f73-00d0-43c3-97e6-e8538f867549",
    "content": "2024年6月26日（2024年6月26日（周三））下午3点有公司技术评审会，地点在滨江区网商路699号阿里巴巴园区3号楼会议室，需要提前半小时（2点半）准备材料",
    "retention_type": "episodic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确要求记录的具体时间点的会议事件，包含明确的时间、地点和准备事项",
      "time_normalized": true
    },
    "invalid_at": "2024-06-26T00:00:00",
    "vector": null
  },
  {
    "id": "c965f2db-6c7a-46f3-81fc-1b9bc90483dc",
    "content": "用户驾驶特斯拉电动车，在商场停车时有充电需求和习惯",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到开特斯拉并有在商场停车充电的习惯，这是一个稳定的车辆使用特征和充电偏好，对未来提供停车和充电相关服务有重要参考价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "33084bf8-a8a2-496c-8308-04e19faec9bf",
    "content": "用户偏好停在地下车位，原因是夏天不晒、冬天不结冰，且地下车位通常离电梯近方便拿取物品",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达的持续性停车偏好，这是一个稳定的、可复现的选择习惯，对未来提供停车建议和服务有重要参考价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "8230ad1e-2524-492f-8ba8-bc4212083ad9",
    "content": "2024年6月20日（周四）晚上10点28分有医院预约：浙江大学医学院附属第一医院骨科，李医生",
    "retention_type": "episodic",
    "created_at": "2024-06-19T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确要求记录的具体时间点的医院预约事件，这是一个新的预约（与现有记忆中6月19日的浙江省人民医院预约不同），需要添加到时间线中",
      "time_normalized": false
    },
    "invalid_at": "2024-06-20T00:00:00",
    "vector": null
  },
  {
    "id": "175e76a4-5490-4f57-92dc-2abb53a264b1",
    "content": "用户最近因跑步过度导致膝盖不适，正在寻求膝盖保养和运动康复建议",
    "retention_type": "semantic",
    "created_at": "2024-06-19T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到膝盖不舒服是因为最近跑步跑多了，并询问看完医生后的保养方法，这是一个当前的健康状态和持续性的康复需求，对未来提供健康建议和运动指导有重要参考价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "65bcba7e-4665-4540-b89a-6825eee2128f",
    "content": "用户2024年6月20日（周四）（2024年6月20日）开车去浙大一院",
    "retention_type": "episodic",
    "created_at": "2024-06-19T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确提到明天开车去浙大一院，这是一个具体时间点的单一事件，与现有记忆中6月20日晚上10点28分的浙大一院预约相关联，补充了出行方式信息",
      "time_normalized": true
    },
    "invalid_at": "2024-06-20T00:00:00",
    "vector": null
  },
  {
    "id": "e5f5583a-31d9-420e-a62a-68ad7d1bce7f",
    "content": "2024年6月20日（周四）晚上9点30分提醒出发前往浙大一院",
    "retention_type": "episodic",
    "created_at": "2024-06-19T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确要求设置的具体时间点的提醒事件，与6月20日晚上10点28分的浙大一院骨科预约相关联，是一个新的时间线事件",
      "time_normalized": false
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
   - 结合 当前时间: 2024-06-20 17:24:38 判断是否需要提醒用户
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

# Recaller Prompt #6

- **Agent**: recaller
- **ID**: 6
- **Time**: 2026-01-12 11:08:02
- **Session**: 1
- **Turn**: 6

---

## Prompt Content

### [SYSTEM]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 你的任务

从记忆库中筛选出**与当前对话相关且可用**的记忆，帮助助手更好地回答用户。

### 筛选原则

1. **相关性优先**：只选择与用户当前请求直接相关且可用的记忆
   - 用户问"我家在哪" → 选择包含"家"、"住址"相关的记忆
   - 用户问"帮我导航去公司" → 选择包含"公司"、"工作地点"相关的记忆
   - 用户问"播放我喜欢的歌" → 选择包含"音乐偏好"相关的记忆

2. **时间敏感记忆**：检查记忆中是否有即将到期或需要提醒的内容
   - 如果记忆中包含YYYY-MM-DD HH-MM格式的具体的时间
   - 结合当前时间判断是否需要提醒用户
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

---

### [HUMAN]

## 输入信息

<current_time>
2024-06-15 10:23:45
</current_time>

<conversation_history>
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，仪表盘上油量警告灯亮了，帮我找找附近有没有顺路的加油站？",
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
    "text": "我帮您找到了附近的中国石化加油站，在西湖区西溪路550号，距离您比较近。您要现在就导航过去加油吗？",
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
    "text": "嗯，等一下，我平时加油其实更习惯去壳牌，你能帮我看看附近有没有壳牌的吗？另外我这车加95号汽油。",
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
    "text": "找到了！附近有一家壳牌加油站，在朝阳公园南路10号，距离您不算太远。这家有95号汽油供应，您要导航过去吗?",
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
    "text": "行，就去这家壳牌吧。你帮我规划一下路线，看看大概几分钟能到？另外我油箱现在差不多快见底了，估计得加满，大概需要多少升？",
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
    "text": "路线已规划好，按照最快路线预计8分钟左右就能到达。\n\n关于加油量的话，您的车油箱容量大概是多少升呢?这样我能帮您估算一下大概需要加多少升95号汽油。",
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
    "text": "油箱容量是60升，现在油表显示快见底了，应该剩不到5升了吧，那就加满得加50多升。对了，这家壳牌的95号油价现在多少钱一升？",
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
    "text": "",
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
    "text": "说起加油，我有时候也在想，要是当初买了纯电车会不会更方便一些？你看我这特斯拉Model Y虽然不是燃油车，但每次找加油站还是挺麻烦的。电动车直接在家充电或者在公司充，感觉补能体验应该会好很多吧？",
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
    "text": "哈哈，您说的特斯拉Model Y可是纯电动车啊，不需要加油的。我看您刚才说油箱60升、要加95号汽油，您实际开的应该是燃油车或者混动车吧？能跟我确认一下您的车具体是什么型号吗？\n\n不过您说的电动车补能体验确实有优势，在家充电或者公司充电确实方便，不用专门跑加油站。但电动车也有自己的痛点，比如长途出行要规划充电桩，快充也得半小时起步，不像加油几分钟就搞定。各有利弊吧，关键看您的用车场景。您平时主要是市区通勤还是经常跑长途？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 6,
    "speaker": "user",
    "text": "哈哈，你说得对，我口误了。我这车确实是燃油车，不是特斯拉。不过我确实挺关注电动车的，身边好几个同事都换了电动车。他们说市区通勤的话，电动车成本确实低很多，我算了一下，我每个月光油费就得一千多，要是换电动车充电可能就两三百块钱。而且现在充电桩也越来越多了，你觉得从长远来看，电动车会不会完全取代燃油车？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  }
]
</conversation_history>

<user_text>
哈哈，你说得对，我口误了。我这车确实是燃油车，不是特斯拉。不过我确实挺关注电动车的，身边好几个同事都换了电动车。他们说市区通勤的话，电动车成本确实低很多，我算了一下，我每个月光油费就得一千多，要是换电动车充电可能就两三百块钱。而且现在充电桩也越来越多了，你觉得从长远来看，电动车会不会完全取代燃油车？
</user_text>

<current_stage>
行驶途中讨论汽车电动化趋势，对比燃油车与电动车的补能体验差异
</current_stage>

<memories>
[
  {
    "id": "12b3e95a-8511-4ed5-be56-7b5e515c4f82",
    "content": "用户更习惯去壳牌加油站加油",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户的一个持续性偏好，在未来需要推荐加油站时可以优先推荐壳牌",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "e101946d-9e54-46dd-9f21-794fa7a27dde",
    "content": "用户的车加95号汽油",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是关于用户车辆的稳定信息，在未来推荐加油站或提供相关服务时需要考虑95号汽油的供应",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "e67444c3-4dcb-41a6-a073-1b784809b55c",
    "content": "用户的车油箱容量是60升",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是关于用户车辆的稳定信息，在未来估算加油量、油耗等场景中会用到",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "e9b99011-7297-492a-94aa-06659c483570",
    "content": "用户曾考虑过购买纯电车，认为电动车在家或公司充电会更方便",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这反映了用户对电动车的态度和购车考虑因素，在未来讨论换车、用车体验等话题时有参考价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "13294b67-f4c4-45f2-8bec-938c3c1a0b40",
    "content": "用户认为找加油站比较麻烦，对补能便利性有较高要求",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户的一个痛点和偏好，在推荐服务或讨论用车体验时可以作为参考",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  }
]
</memories>

---

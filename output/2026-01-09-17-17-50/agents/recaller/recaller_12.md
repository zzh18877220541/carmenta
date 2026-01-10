# Recaller Prompt #12

- **Agent**: recaller
- **ID**: 12
- **Time**: 2026-01-09 17:23:30
- **Session**: 2
- **Turn**: 7

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-16 05:18:22

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学。",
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
    "text": "早上好！我看到您今天早上7点半要搬家，从绿城西溪诚园搬到滨江区江南大道3688号，搬家公司会过来帮忙搬运两张床、一套沙发、大件家具和纸箱。需要我帮您做些什么准备吗？比如规划一下路线或者设置提醒？",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "好的，搬家信息你都记对了。不过我想先去一趟父母家那边，把一些小件东西先拉过去，你能帮我规划一下路线吗？从父母家到新家那边。",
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
    "text": "好的，我帮您规划从父母家到新家的路线。请问您父母家的具体地址是哪里呢？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "ask_user",
      "description": null,
      "arguments": {
        "question": "您父母家的地址是哪里呢？"
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "哦对，你应该有记录的，就是拱墅区莫干山路锦绣新村那边。",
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
    "text": "好的，正在为您规划从拱墅区莫干山路锦绣新村到滨江区江南大道3688号的路线...已规划完成！建议路线是走德胜快速路转复兴大桥，全程约18公里，预计28分钟到达，路况良好。现在为您开始导航吗？",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "start_navigation",
      "description": null,
      "arguments": {
        "destination": "滨江区江南大道3688号",
        "waypoints": [
          "拱墅区莫干山路锦绣新村"
        ],
        "route_preference": "fastest"
      }
    }
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "对了，这次搬新家，我太太特别关心收纳的问题。新房子空间比老房子大一些，但东西也多了不少。你有什么好的收纳建议吗？特别是那些杂七杂八的小物件。",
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
    "text": "关于收纳小物件，我有几个实用建议：首先可以准备一些透明收纳盒或抽屉分隔板，按类别分装，比如数据线、充电器、文具等分开放，贴上标签一目了然。其次，利用墙面空间装洞洞板或挂钩，钥匙、包包这些常用物品随手就能挂上。还有就是床底、沙发下这些空间别浪费，用扁平收纳箱装换季物品特别合适。您家新房子哪些区域的收纳最让您头疼呢？我可以给您更有针对性的建议。",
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
    "text": "主要是厨房吧，我太太买了不少小家电和厨具，微波炉、空气炸锅、豆浆机这些，还有各种锅碗瓢盆。老房子厨房小，东西都堆在台面上，这次想好好规划一下。",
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
    "text": "厨房收纳确实很关键！针对您家的情况，我建议这样规划：首先把小家电按使用频率分类，常用的微波炉、空气炸锅放台面，不常用的豆浆机可以收进吊柜或地柜。其次，可以在橱柜里装几个可抽拉的置物架，把锅具竖着放能节省不少空间。还有个实用技巧，在吊柜门板内侧装挂钩或置物架，放保鲜膜、调料这些小东西特别方便。您家新厨房的橱柜多吗？如果台面够长，可以考虑留出一个专门的小家电操作区。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 6,
    "speaker": "user",
    "text": "对了，一会儿到了新家那边，你能帮我留意一下附近有没有合适临时停车的地方吗？我得来回搬几趟东西，最好是地面的车位，方便装卸。",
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
    "text": "好的，正在帮您搜索江南大道3688号附近的地面停车位...已找到几个合适的位置。新家楼下就有地面临时停车区，另外东侧50米处还有个小型地面停车场，都很方便装卸。到了之后我会提醒您这些位置，您看这样安排可以吗？",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_poi",
      "description": null,
      "arguments": {
        "keyword": "滨江区江南大道3688号附近地面停车场",
        "location": "滨江区江南大道3688号"
      }
    }
  },
  {
    "id": 7,
    "speaker": "user",
    "text": "好的，那就麻烦你了。对了，我看现在才5点多，一会儿等7点半搬家公司到老房子那边的时候，我应该能从父母家那边回来吧？你能帮我算算时间吗？",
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
好的，那就麻烦你了。对了，我看现在才5点多，一会儿等7点半搬家公司到老房子那边的时候，我应该能从父母家那边回来吧？你能帮我算算时间吗？

### 当前阶段描述
在搬运点之间导航时提供路线优化建议和预计时间

### 记忆库中的所有记忆
```json
[
  {
    "id": "898d683a-3422-4dc5-85c8-16b165656ace",
    "content": "用户的公司是阿里巴巴滨江园区（滨江网商路699号）",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-15T00:00:00",
    "metadata": {
      "reason": "用户明确了公司的具体地址是滨江网商路699号，需要更新之前模糊的公司地点信息",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "d6b5c790-e8d3-4a23-afa6-83b7495cccbf",
    "content": "用户当前（2024年6月15日之前）居住在文三西路588号绿城西溪诚园",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到现在住的地址，这是一个相对稳定的居住信息，属于语义记忆",
      "time_normalized": false
    },
    "invalid_at": "2024-06-16T00:00:00",
    "vector": null
  },
  {
    "id": "00721899-af60-48a7-8f46-63dc15f7cf47",
    "content": "用户将于2024年6月16日早上7点半搬家，从文三西路588号绿城西溪诚园搬到滨江区江南大道3688号，搬家公司会过来。需要搬运的物品包括：两张床、一套沙发、大件家具和纸箱",
    "retention_type": "episodic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-15T00:00:00",
    "metadata": {
      "reason": "用户补充了搬家需要搬运的具体物品清单，这是对同一搬家事件的补充信息，需要更新",
      "time_normalized": false
    },
    "invalid_at": "2024-06-16T00:00:00",
    "vector": null
  },
  {
    "id": "5427a33a-e7ca-4538-b0c3-9f6a7b7ec7ef",
    "content": "用户从2024年6月16日起居住在滨江区江南大道3688号",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到搬家后的新地址，这是一个相对稳定的居住信息，属于语义记忆",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "ffd9cc3a-89fe-4f5a-88bd-dbc44a1f81b0",
    "content": "用户希望会议提前半小时提醒，以避免路上堵车迟到",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户表达了对会议提醒时间的偏好（提前半小时），这是一个可能在未来重复使用的偏好设置",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "d5fa52dd-85f2-4983-b833-65a387af1380",
    "content": "用户早高峰通勤时希望避开高架路段，因为高架经常拥堵",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达了导航路线规划的偏好，希望以后规划路线时避开高架，这是一个持续性的偏好设置，会在未来多次使用",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "d0e39231-da85-4cd2-9613-0424f94f43ab",
    "content": "用户在堵车时喜欢听轻松的音乐来缓解烦躁情绪",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户在堵车场景下表达了音乐偏好，这是一个可能在未来类似场景下重复使用的偏好信息",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "bbd7e884-1df5-4968-8d55-a4c21d01c16f",
    "content": "用户偏好的空调温度是24度舒适模式",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户要求调节空调到舒服的温度，助手设置为24度舒适模式，这是一个可以在未来使用的温度偏好设置",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "53254081-0eff-4f89-aa2b-fe4c212fa82d",
    "content": "用户的父母家住在拱墅区莫干山路锦绣新村",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到父母家的地址，这是一个稳定的地理位置信息，未来可能需要用于路线规划或其他场景",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "92a000fd-14b1-4cc4-9568-c77b1612ab29",
    "content": "用户的太太（配偶）特别关心家居收纳问题",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到太太关心收纳问题，这是关于家庭成员偏好的稳定信息，未来在提供家居建议时可能有用",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "e43b2bd3-6499-4e86-a652-7c66291ca203",
    "content": "用户的新房子（滨江区江南大道3688号）空间比老房子大，但物品较多，特别需要小物件收纳方案",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到新房子的收纳需求特点，这是关于新居住环境的持续性信息，未来提供家居建议时有参考价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "058d15ff-ec4f-4974-8578-0821b33a094f",
    "content": "用户的太太购买了多种厨房小家电，包括微波炉、空气炸锅、豆浆机等，以及各种锅碗瓢盆",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到太太购买的厨房用品清单，这是关于家庭物品配置的稳定信息，未来在提供厨房收纳或家居建议时有参考价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "a8f02b42-386b-47c0-80e4-3ce53778d2e3",
    "content": "用户的老房子厨房空间小，物品常堆在台面上，希望在新房子好好规划厨房收纳",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达了对新房厨房收纳的重视和规划需求，这是一个持续性的家居改善目标，未来提供相关建议时可以参考",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "bb03dde3-9c14-444c-9f46-37414e1ce0c3",
    "content": "用户在2024年6月16日搬家时需要来回搬运多趟物品，需要在新家（滨江区江南大道3688号）附近找地面临时停车位方便装卸",
    "retention_type": "episodic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户在搬家当天的具体临时停车需求，是一个发生在特定时间点的单一事件",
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
   - 结合 当前时间: 2024-06-16 05:18:22 判断是否需要提醒用户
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

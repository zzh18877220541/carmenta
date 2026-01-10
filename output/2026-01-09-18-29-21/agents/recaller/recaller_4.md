# Recaller Prompt #4

- **Agent**: recaller
- **ID**: 4
- **Time**: 2026-01-09 18:30:52
- **Session**: 1
- **Turn**: 4

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-15 10:28:34

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，我这是到哪儿了？感觉周围的建筑和路都挺陌生的，你能给我介绍一下这附近有什么地标或者商圈吗？",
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
    "text": "正在为您查询周边的地标和商圈信息...已查到了，您现在位于钱江新城核心区域，附近有杭州国际会议中心、市民中心、来福士广场等地标建筑，往东是钱江世纪城商圈，购物餐饮都很方便。需要我为您导航到具体的地方吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_poi",
      "description": null,
      "arguments": {
        "keyword": "附近地标"
      }
    }
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "好的，那我先往来福士那边走走看看。对了顺便跟你说一下，明天上午9点半我约了浙江省人民医院心内科的李主任，你帮我记一下，医院地址是上塘路158号。",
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
    "text": "好的，我已经帮您记下了，明天上午9点半在浙江省人民医院心内科找李主任就诊，地址是上塘路158号。到时候我会提前提醒您的。现在为您导航去来福士广场。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "add_schedule",
      "description": null,
      "arguments": {
        "title": "就诊预约",
        "time": "2024-06-16 09:30:00",
        "location": "浙江省人民医院",
        "address": "上塘路158号",
        "description": "心内科 李主任"
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "这附近最近有什么活动吗？我看市民中心那边挺热闹的。",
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
    "text": "正在为您查询市民中心附近的活动信息...查到了，市民中心这周正在举办「2024杭州国际设计周」，有很多创意展览和互动装置，还有钱江新城音乐广场那边本周末有「仲夏音乐节」，有不少独立乐队和民谣歌手演出。您对哪个比较感兴趣？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_poi",
      "description": null,
      "arguments": {
        "keyword": "市民中心活动"
      }
    }
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "诶，这高架怎么又堵上了，刚才那个隧道也是堵得一塌糊涂。面壁同学，以后能不能帮我规划路线的时候尽量避开高架和隧道？感觉这些地方一到上下班时间就特别容易堵。",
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
诶，这高架怎么又堵上了，刚才那个隧道也是堵得一塌糊涂。面壁同学，以后能不能帮我规划路线的时候尽量避开高架和隧道？感觉这些地方一到上下班时间就特别容易堵。

### 当前阶段描述
导航偏好设置：用户抱怨高架/隧道拥堵，要求未来路线避开此类路况

### 记忆库中的所有记忆
```json
[
  {
    "id": "3645f6d7-2ff6-4a58-9eed-18b1b7d363b7",
    "content": "2024年6月16日（周日）上午9点半约了浙江省人民医院心内科的李主任，医院地址是上塘路158号",
    "retention_type": "episodic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是一个具体时间点的就诊预约事件，属于情节记忆。虽然助手调用了add_schedule工具，但记忆系统仍需独立保存此信息以便后续使用",
      "time_normalized": true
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
   - 结合 当前时间: 2024-06-15 10:28:34 判断是否需要提醒用户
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

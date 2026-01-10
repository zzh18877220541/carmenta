# Recaller Prompt #13

- **Agent**: recaller
- **ID**: 13
- **Time**: 2025-12-30 18:03:22
- **Session**: 3
- **Turn**: 3

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-17 17:42:15

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，我现在准备下班回家了。现在这个点外面估计挺堵的，帮我规划一下回银泰花园的路线吧，优先走高速或者红绿灯少一点的路，我开着舒服些。",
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
    "text": "没问题，面壁同学这就为您规划。现在正值晚高峰，我会为您优先寻找高速或红绿灯少的路线。不过为了保证规划更精准，需要确认一下您现在是从公司出发吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "ask_user",
      "description": null,
      "arguments": {
        "question": "没问题，面壁同学这就为您规划。不过为了避开拥堵点，我需要确认一下您现在的出发位置是公司吗？"
      }
    }
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "是的，我刚从来福士写字楼出来，现在就在地下车库准备出发。麻烦就按刚才说的，帮我找一条红绿灯少、开起来顺畅的路线回银泰花园吧。",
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
    "text": "收到，从来福士出发回银泰花园。正在为您搜索目的地的位置信息...已找到位置，正在为您规划红绿灯少且避开拥堵的顺畅路线。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_position",
      "description": null,
      "arguments": {
        "keyword": "银泰花园"
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "好的，麻烦尽快帮我看看。最好能对比一下绕城高速和剑南大道的实时路况，选一个红绿灯最少、不用走走停停的方案，我这会儿刚忙完，想稍微开得轻松点。",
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
好的，麻烦尽快帮我看看。最好能对比一下绕城高速和剑南大道的实时路况，选一个红绿灯最少、不用走走停停的方案，我这会儿刚忙完，想稍微开得轻松点。

### 当前阶段描述
调用导航路线工具规划回家路径，并结合路况信息工具实时查询当前晚高峰的拥堵情况

### 记忆库中的所有记忆
```json
[]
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
   - 结合 当前时间: 2024-06-17 17:42:15 判断是否需要提醒用户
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

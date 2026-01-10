# Recaller Prompt #14

- **Agent**: recaller
- **ID**: 14
- **Time**: 2025-12-31 15:25:22
- **Session**: 2
- **Turn**: 6

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-16 18:24:37

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，下班了准备回家，不过想先去趟超市买点东西。",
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
    "text": "好的，明白了。您想去哪家超市呢？我可以帮您查找附近合适的停车位。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "ask_user",
      "description": null,
      "arguments": {
        "question": "您想去哪家超市呢？"
      }
    }
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "帮我查查附近有哪些超市，推荐一个近点的吧。",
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
    "text": "正在为您查找附近的超市...已找到，附近有华联超市距离您800米，世纪联华超市距离您1.2公里，还有永辉超市距离您1.5公里。我推荐您去华联超市，最近也方便停车。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_position",
      "description": null,
      "arguments": {
        "keyword": "超市"
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "好的，那就去华联超市吧。帮我看看那边有没有合适的停车位，最好是离超市入口近一点的。",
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
    "text": "正在为您查找华联超市附近的停车位...已找到，华联超市地下停车场目前有充足车位，B1区靠近电梯口的位置还有15个空位，离超市入口最近，步行只需1分钟。我帮您推荐B1区电梯口附近的车位，方便您购物。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_position",
      "description": null,
      "arguments": {
        "keyword": "华联超市停车场"
      }
    }
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "好的，那就导航到华联超市吧。大概多久能到？我想快速买点东西，估计停留20分钟左右够吗？",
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
    "text": "正在为您导航至华联超市...导航已启动，预计5分钟到达。20分钟的停留时间是够的，我会在您到达后提醒您停靠时长，方便您控制购物时间。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "start_navigation",
      "description": null,
      "arguments": {
        "destination": "华联超市",
        "latitude": 30.2741,
        "longitude": 120.1551
      }
    }
  },
  {
    "id": 5,
    "speaker": "user",
    "text": "对了，这个季节华联超市有什么新鲜的食材推荐吗？我想买点应季的菜回去做晚饭。",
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
    "text": "现在正是六月初夏，华联超市的应季食材可丰富了。推荐您买点新鲜的茄子、豆角、黄瓜这些当季蔬菜，特别嫩；水果的话，现在的西瓜、荔枝、杨梅都很新鲜。如果想做点荤菜，他们家的鲈鱼和虾都是每天新到的，很适合清蒸。您想做什么菜呢？",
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
    "text": "嗯，我想做个清蒸鲈鱼，再炒个豆角。对了，他们家的荔枝怎么样？我儿子挺爱吃的，想给他带点回去。",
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
嗯，我想做个清蒸鲈鱼，再炒个豆角。对了，他们家的荔枝怎么样？我儿子挺爱吃的，想给他带点回去。

### 当前阶段描述
途中聊美食话题：讨论超市特色食材或推荐当季新鲜食品

### 记忆库中的所有记忆
```json
[
  {
    "id": "744ecc1a-e694-4848-b2be-65d63cf929a0",
    "content": "用户停车偏好：没有特别的入口偏好，优先选择车位多的入口，最好离电梯近",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户表达了持续性的停车偏好，这是一个可复现的选择标准，适用于未来所有停车场景",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "b7b8d2e5-7092-4f04-98e2-c322adc2f839",
    "content": "用户有儿子，9岁，小学三年级，特别喜欢动手拼装类玩具（尤其是乐高）",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-15T00:00:00",
    "metadata": {
      "reason": "补充儿子的年龄、年级和兴趣爱好等稳定特征信息，这些是长期有效的家庭成员特征，有助于未来提供更精准的推荐服务",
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
   - 结合 当前时间: 2024-06-16 18:24:37 判断是否需要提醒用户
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

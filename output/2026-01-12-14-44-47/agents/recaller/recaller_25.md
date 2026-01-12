# Recaller Prompt #25

- **Agent**: recaller
- **ID**: 25
- **Time**: 2026-01-12 15:06:58
- **Session**: 5
- **Turn**: 7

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
2024-06-19 20:28:17
</current_time>

<conversation_history>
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
    "text": "嗨，我在呢！今晚您要去萧山机场T3航站楼接您爱人对吧？航班号MU5432，预计21:30落地。现在快8点半了，需要我帮您查一下航班的最新到达时间吗？",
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
    "text": "对对对，帮我查一下吧，看看准点不准点。",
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
    "text": "好的，我帮您查一下航班MU5432的最新动态。\n\n稍等片刻... 不好意思，我现在无法直接查询实时航班信息。建议您可以：\n\n1. 打开航旅纵横或航空公司APP查看实时动态\n2. 或者我可以帮您导航到机场，路上您可以通过手机查看航班状态\n\n从现在出发到萧山机场T3航站楼，路上大概需要40-50分钟。如果航班准点21:30落地，旅客取完行李出来大约需要20-30分钟，也就是22:00左右。\n\n您现在要出发吗？还是再等等看航班情况？",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "那现在就出发吧，帮我导航到萧山机场T3航站楼，走最快的路线。",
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
    "text": "已为您规划好最快路线，预计40分钟左右到达。航班MU5432预计21:30落地，您这个时间出发刚刚好，到了之后还有点时间等您爱人取行李。\n\n路上注意安全，需要我给您放点音乐吗？",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "好啊，放点轻松的流行音乐吧，开车去机场路上听听挺舒服的。",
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
    "text": "音乐已经开始播放了。晚上去机场接人，听点舒缓的流行歌正合适，既不会太吵也不会犯困。路上大概40分钟，您可以放松一下，到了机场正好接您爱人。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 5,
    "speaker": "user",
    "text": "对了，最近有什么好听的新歌吗？我平时工作太忙，都没怎么关注音乐圈的动态了。",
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
    "text": "最近新歌倒是不少！六月份有几首挺火的：\n\n周杰伦刚发了新专辑的主打歌，还是他那个中国风加流行的味道；林俊杰也有新单曲，抒情风格的，很适合开车听。\n\n欧美这边，The Weeknd和Dua Lipa都有新作品，节奏感都挺强的。如果您喜欢轻电子的话，Kygo最近也出了几首summer vibe的歌，阳光轻快那种感觉。\n\n另外最近City Pop风格挺流行的，就是日系都市流行那种，复古又时髦，开车听也挺有感觉的。\n\n您想听听哪个？我可以给您放放看。",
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
    "text": "那给我放放Kygo的新歌吧，我挺喜欢那种轻电子的感觉，夏天开车听正合适。对了，杭州最近有没有什么演唱会啊？",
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
    "text": "好的,给您换上Kygo的新歌,轻快又舒服!\n\n杭州最近演唱会还挺多的!六月下旬到七月有几场:\n\n**奥体中心**这边,七月初有五月天的演唱会,票应该挺紧俏的。**黄龙体育中心**六月底有张学友的经典金曲巡演,老歌迷肯定喜欢。\n\n电音方面,**远洋国际中心**七月中有个电音节,会来不少国际DJ,像Alan Walker、Marshmello都在名单里,您喜欢轻电子的话应该会感兴趣。\n\n另外**杭州大剧院**最近也有些小型的live house演出,比较偏独立音乐和新晋歌手,氛围会更亲密一些。\n\n您对哪个比较感兴趣?我可以帮您记下来,回头查查票务信息。现在离机场还有二十多分钟,路况看起来还不错。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 7,
    "speaker": "user",
    "text": "电音节听起来不错啊，好久没去现场感受那种氛围了。不过要七月中，到时候得看看工作忙不忙。你能帮我记一下这个电音节的信息吗？回头我和老婆商量一下，要是她也有兴趣，咱俩一起去。",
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
电音节听起来不错啊，好久没去现场感受那种氛围了。不过要七月中，到时候得看看工作忙不忙。你能帮我记一下这个电音节的信息吗？回头我和老婆商量一下，要是她也有兴趣，咱俩一起去。
</user_text>

<current_stage>
途中聊音乐：分享最近的演唱会信息或推荐驾驶歌单
</current_stage>

<memories>
[
  {
    "id": "987cc5df-6eb1-41f5-8b2e-b046e03831fb",
    "content": "用户有时会加班到很晚",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "从对话中可以推断用户有加班的工作习惯，这是一个持续性的工作特征",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "c4480a30-e6a0-46b6-96bb-36f70c03f390",
    "content": "用户的工作地点位于杭州市滨江区网商路699号阿里巴巴园区，平时工作主要在滨江区域，较少去钱江新城江干区一带",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-16T00:00:00",
    "metadata": {
      "reason": "用户提到\"之前工作都在滨江，这边确实很少过来\"，补充了用户的工作活动范围信息，这是对现有工作地点记忆的有价值补充",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "74cacf18-36a5-42ad-bdc8-e2e71c491bf7",
    "content": "用户的家位于杭州市西湖区文三路368号东方通信大厦公寓",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户居住地址的稳定信息，属于长期有效的地理位置知识",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "dd2d4ae3-c218-4922-9cc1-db3d3c4b576f",
    "content": "用户拥有一辆小鹏P7电动汽车",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户的车辆信息，属于稳定的个人资产信息，在未来的出行建议中可能会用到",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "1fb03817-9dee-4be9-8074-facd15e8b5e6",
    "content": "用户偏好的车内空调温度是25度左右，风量适中",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户对车内环境的持续性偏好设置，属于可复现的个人习惯，未来在类似场景下可以主动按此偏好设置",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "7760ed85-41d3-4aca-86ad-06c6f2f4fb55",
    "content": "用户喜欢听流行音乐和轻电子音乐。华语流行喜欢周杰伦、林俊杰；欧美流行喜欢The Weeknd、Dua Lipa；轻电子音乐偏好节奏感强但不躁的风格，如ODESZA、Kygo。周末下午开车时特别喜欢Kygo的轻电子风格，认为节奏轻快又不会太躁，适合惬意驾驶。夏天开车时特别喜欢Kygo的轻电子音乐，认为正合适。开车时总听流行或电子音乐，在探索新地方时希望有新鲜感的音乐。对City Pop（日系都市流行）风格感兴趣，之前较少接触日系音乐。晚上开车去机场接人时喜欢听轻松的流行音乐，认为既不会太吵也不会犯困，适合放松。由于工作繁忙，平时较少关注音乐圈动态和新歌发布",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-19T00:00:00",
    "metadata": {
      "reason": "用户明确表示'我挺喜欢那种轻电子的感觉，夏天开车听正合适'，这是对Kygo轻电子音乐偏好的进一步确认和场景化补充（夏天开车），需要更新现有音乐偏好记忆",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "b4dc62b6-7727-49da-a453-603bb7f559e9",
    "content": "用户在夜间驾驶时偏好节奏适中、不会让人犯困但也不会太吵的音乐",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户在特定场景（夜间驾驶）下的音乐偏好，属于可复现的情境化习惯，未来在类似场景下可以主动推荐合适的音乐",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "fe5a8e4c-0c51-4db7-bade-6b82f1186c7a",
    "content": "用户在下班回家路上会顺路去超市购物，偏好选择在回家路线上的超市以节省时间",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户的一个购物习惯偏好，显示用户注重便利性和时间效率，这种偏好在未来的购物建议中可以使用",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "c36deba6-4532-4a4a-80cf-e087713eb4e3",
    "content": "用户在超市购物时偏好快速采购，希望停车方便并快速完成购物。通常购买水果、牛奶等日常用品，预计购物时间15-20分钟",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": "2024-06-17T00:00:00",
    "metadata": {
      "reason": "用户提到'也就买点水果和牛奶这些日常用品，应该很快的'，补充了用户的购物习惯细节，包括常购商品类型和预期时间，这是对现有购物偏好记忆的有价值补充",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "7175092e-b523-410a-bc39-333254a0e1d1",
    "content": "用户在下班高峰期堵车时喜欢听轻松舒缓的音乐来缓解疲劳",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户在特定场景（下班堵车）下的音乐偏好，是对现有音乐偏好记忆的补充，显示用户会根据驾驶情境选择不同风格的音乐",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "9a9012ee-1ada-442f-94db-f6cdeae25cd7",
    "content": "用户已婚，配偶（老婆）存在",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到要去接老婆，这是关于用户婚姻状态的重要个人信息，属于长期稳定的语义记忆",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "f954484d-d00e-4a88-8240-92b9cdcc9bf1",
    "content": "用户在2024年6月19日晚上20:28从当前位置出发前往萧山机场T3航站楼接配偶，航班号MU5432，预计21:30落地，预计行程时间40分钟",
    "retention_type": "episodic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": "2024-06-19T00:00:00",
    "metadata": {
      "reason": "用户已经开始执行接机计划，需要更新记忆内容以反映实际出发时间和导航信息，使情节记忆更完整准确",
      "time_normalized": false
    },
    "invalid_at": "2024-06-19T00:00:00",
    "vector": null
  },
  {
    "id": "66e0d22e-3212-4238-87c1-5588554cd888",
    "content": "用户居住在有地下停车场的小区，地下一层B区有固定车位和临时车位",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": "2024-06-18T00:00:00",
    "metadata": {
      "reason": "补充了小区停车场的具体结构信息，使居住环境描述更完整准确",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "2bac68d1-a541-49cd-8877-2cbdf394e300",
    "content": "用户在小区地下一层B区拥有27号固定车位，配有地锁",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户车位的具体位置信息，属于长期稳定的资产信息，未来停车场景中会频繁使用",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "da654b26-f64d-4329-943f-a080fd906eaa",
    "content": "用户停车时偏好选择临时车位以节省等待地锁升起的时间，只有在临时车位被占时才会停固定车位",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户的停车习惯偏好，显示用户注重便利性和时间效率，属于可复现的行为模式",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "17a2d5a3-8944-47ce-8af4-83b5f7c56306",
    "content": "用户在2024年6月18日晚上回家时，小区临时车位已满，使用了27号固定车位停车",
    "retention_type": "episodic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是一个具体时间点发生的单一停车事件，记录了当天临时车位已满的情况，虽然是日常事件但可以帮助了解小区停车位的使用模式",
      "time_normalized": false
    },
    "invalid_at": "2024-06-19T00:00:00",
    "vector": null
  },
  {
    "id": "b32f1ceb-a116-4b9e-bc09-3e4df2d3c3b7",
    "content": "用户对杭州本地的演唱会活动感兴趣，特别是电音类演出",
    "retention_type": "semantic",
    "created_at": "2024-06-19T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户主动询问'杭州最近有没有什么演唱会'，显示出对本地演出活动的关注，这是一个新的兴趣偏好，值得记录以便未来推荐相关活动",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  }
]
</memories>

---

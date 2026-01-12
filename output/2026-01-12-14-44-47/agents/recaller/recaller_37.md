# Recaller Prompt #37

- **Agent**: recaller
- **ID**: 37
- **Time**: 2026-01-12 15:17:02
- **Session**: 7
- **Turn**: 4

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
2024-06-21 20:45:30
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
    "text": "晚上好！我看到您今晚9点25分预约了去滨江区滨盛路3888号小鹏汽车4S店试驾小鹏G9，现在是8点45分左右，差不多该准备出发了。需要我帮您规划一下路线吗？",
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
    "text": "好的，帮我规划一下路线吧，这个时间点应该不会太堵吧？",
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
    "text": "路线已规划好了!从您家到4S店大约需要25-30分钟,现在出发的话差不多9点15分左右能到,时间很充裕。路上注意安全,祝您试驾愉快!",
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
    "text": "对了，我一直开的是P7，这次想试试G9。你觉得G9和P7比起来，在电动化技术方面有什么明显的提升吗？",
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
    "text": "作为P7的车主，您对小鹏的电动技术应该已经很熟悉了！G9相比P7确实有不少升级：\n\n首先是**800V高压平台**，这是G9最大的亮点，充电速度比P7快很多，理想状态下15分钟就能补能200多公里，出远门会方便不少。\n\n其次是**双腔空气悬架**，这是P7没有的配置,舒适性和通过性都会好很多,特别是走烂路的时候。\n\n还有**XPILOT 4.0辅助驾驶系统**，感知硬件更强，激光雷达加持下，城市NGP的表现会比P7的3.0系统更智能。\n\n另外G9作为中大型SUV，**空间和乘坐舒适度**也是质的飞跃，后排坐起来会宽敞很多。\n\n您一会儿试驾的时候可以重点体验一下悬架的舒适性和加速感受，G9的零百加速也能到4秒左右呢！",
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
    "text": "听起来确实挺有吸引力的。对了，放点音乐吧，这个点路上开着有点沉闷。",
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
听起来确实挺有吸引力的。对了，放点音乐吧，这个点路上开着有点沉闷。
</user_text>

<current_stage>
应用娱乐偏好：检测当前环境自动播放符合用户心情的音乐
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
    "content": "用户拥有一辆小鹏P7电动汽车，对小鹏品牌的电动技术比较熟悉。对小鹏G9感兴趣，想了解G9相比P7在电动化技术方面的提升",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-21T00:00:00",
    "metadata": {
      "reason": "用户明确表示\"我一直开的是P7\"，这是对现有车辆信息的确认。同时用户询问G9与P7的对比，表明用户对小鹏品牌有深入了解且对G9有兴趣，这是对用户车辆偏好和品牌认知的重要补充",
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
    "id": "b32f1ceb-a116-4b9e-bc09-3e4df2d3c3b7",
    "content": "用户对杭州本地的演唱会活动感兴趣，特别是电音类演出。喜欢现场音乐氛围，认为现场的灯光、音效和集体感觉与在车里听完全不同。好久没去现场感受氛围，对夏天晚上的电音节活动特别感兴趣",
    "retention_type": "semantic",
    "created_at": "2024-06-19T00:00:00",
    "updated_at": "2024-06-19T00:00:00",
    "metadata": {
      "reason": "用户表达了'好久没去现场感受那种氛围了'和对现场体验的向往，这补充了用户对演出活动的态度和偏好细节，使这个兴趣记忆更加完整",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "749dd443-d122-4fb8-81f5-1eb90fb7bacc",
    "content": "用户对2024年7月中旬在杭州远洋国际中心举办的电音节感兴趣，该活动有Alan Walker、Marshmello等国际DJ参演。用户计划与配偶商量后决定是否参加",
    "retention_type": "episodic",
    "created_at": "2024-06-19T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是一个具体的未来事件计划，用户明确表示要记下这个电音节信息并与配偶商量，属于情节记忆。虽然还未最终决定是否参加，但用户的兴趣和计划商量的意图值得记录",
      "time_normalized": false
    },
    "invalid_at": "2024-07-31T00:00:00",
    "vector": null
  },
  {
    "id": "f7a25196-73fe-41eb-9850-e709bed04a7b",
    "content": "用户在小区地下一层B区拥有27号固定车位，配有地锁",
    "retention_type": "semantic",
    "created_at": null,
    "updated_at": null,
    "metadata": {
      "reason": "虽然现有记忆中已有27号固定车位的信息，但本次对话再次确认了这个信息的准确性，且涉及地锁状态的实时查询，说明这是用户会反复使用的功能。不过检查发现id为2bac68d1的记忆已经包含了完全相同的信息，因此实际上不需要重复添加",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "bceeab3b-578b-457d-afea-5f6d47a192fd",
    "content": "用户在2024年6月21日晚上9点25分要去杭州市滨江区滨盛路3888号小鹏汽车4S店试驾小鹏G9",
    "retention_type": "episodic",
    "created_at": "2024-06-20T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是一个具体时间点的单一事件，用户明确要求记录并提醒，属于典型的情节记忆",
      "time_normalized": false
    },
    "invalid_at": "2024-06-21T00:00:00",
    "vector": null
  },
  {
    "id": "29ae110e-2389-4e0c-9f38-e6728d61696d",
    "content": "用户的27号固定车位经常被其他车辆占用",
    "retention_type": "semantic",
    "created_at": "2024-06-20T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户说'哎，又被占了'，表明这是一个反复发生的情况，属于用户停车环境的持续性特征，未来可能影响停车建议",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "32cf0bd4-f82f-43da-98a0-49c4fa3fb60a",
    "content": "用户停车时偏好选择地面车位，认为地面车位空气流通、光线好、找车位方便，即使距离远一点也优先选择地面车位。在同类型车位中，偏好选择离电梯近的车位以提高便利性。只有在地面没有车位时才考虑地下车库",
    "retention_type": "semantic",
    "created_at": "2024-06-20T00:00:00",
    "updated_at": "2024-06-20T00:00:00",
    "metadata": {
      "reason": "用户明确表达了对地面车位的强烈偏好（\"我其实不太喜欢停地下车库\"、\"要是有地面车位我肯定优先停地面，就算远点也无所谓\"），这是对现有停车偏好记忆的重要更新和扩展，需要将地面车位优先级提升到最高",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "a82e673c-ddf6-4bcb-9ebe-6f8524c48217",
    "content": "用户的车后备箱里放有健身包、工具箱和其他杂物，空间较满",
    "retention_type": "semantic",
    "created_at": "2024-06-20T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户车辆使用状态的持续性信息，反映了用户的车内物品存储习惯，未来在提供收纳建议或相关服务时可能有用",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "23810968-6394-4bce-aa8f-588304297dd8",
    "content": "用户的配偶（老婆）擅长收纳整理，家里购买了不少收纳盒和分隔板，将衣柜、厨房等区域整理得很整齐。她的收纳理念是\"东西要有固定的位置，用完就放回去\"，认为时间长了就能养成习惯",
    "retention_type": "semantic",
    "created_at": "2024-06-20T00:00:00",
    "updated_at": "2024-06-20T00:00:00",
    "metadata": {
      "reason": "用户转述了配偶的收纳理念和方法论，这是对现有记忆的重要补充，不仅描述了配偶擅长收纳的事实，还包含了具体的收纳方法论，这些信息在未来提供收纳建议时更有参考价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "36a5f01a-5594-4d1e-9e10-1f0d592a002c",
    "content": "用户自己在收纳整理方面比较随意，东西用完经常忘记归位。用户意识到这个问题，计划向配偶学习收纳方法，准备从车里开始练习养成归位习惯，逐步改善车里和家里的整理状况",
    "retention_type": "semantic",
    "created_at": "2024-06-20T00:00:00",
    "updated_at": "2024-06-20T00:00:00",
    "metadata": {
      "reason": "用户表达了改进收纳习惯的意愿和具体计划（\"我得向她取取经，车里家里都好好整理一下\"），这是对用户收纳习惯记忆的重要更新，从单纯描述问题转变为包含改进意愿和行动计划",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "d5212d30-4797-4ec0-88f8-944535b41ba3",
    "content": "用户对后备箱收纳箱感兴趣，询问了品牌推荐，倾向于选择可折叠、带分隔板、防水材质、有固定带的中号收纳箱",
    "retention_type": "semantic",
    "created_at": "2024-06-20T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户对车内收纳产品的偏好和需求，虽然还未购买，但明确表达了选购意向和具体要求，属于用户的消费偏好信息",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "80448c6d-9f8e-47e0-9c31-db7d46627aff",
    "content": "用户习惯通过网购购买商品，网购频率较高",
    "retention_type": "semantic",
    "created_at": "2024-06-20T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到\"网购挺多的，我待会儿就去看看\"，这是用户的一个持续性购物习惯，属于消费行为偏好，未来在推荐商品或服务时可以优先考虑线上渠道",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "90a1129c-4c80-4c4b-828a-996666835bc8",
    "content": "用户关注电动车的充电速度、悬架舒适性、辅助驾驶系统智能化程度、空间和乘坐舒适度等方面的性能表现",
    "retention_type": "semantic",
    "created_at": "2024-06-21T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "从用户询问G9与P7的技术对比可以推断，用户关注的核心要素包括充电技术、驾驶舒适性、智能化水平等，这些是用户选车的重要考量因素，属于持续性的购车偏好",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  }
]
</memories>

---

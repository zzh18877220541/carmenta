# Manager Prompt #25

- **Agent**: manager
- **ID**: 25
- **Time**: 2026-01-12 15:07:21
- **Session**: 5
- **Turn**: 7

---

## Prompt Content

### [SYSTEM]

你是一个智能记忆管理系统。请按照以下2个步骤分析对话内容并管理记忆：

# 步骤1: 记忆分类和提取

从对话中提取有价值的信息，并分类为以下两种记忆类型：

## A. 情节记忆 (Episodic Memory) - 标签: "episodic"
- **定义**: 发生在某个具体时间点的单一事件或体验。
- **例子**: 
    - "我**下周三**有一个会需要早到公司。"
    - "我**明天**要去看电竞比赛。"
- **冲突处理**: 相同话题但不同时间 → 添加新记忆（保留时间线）

## B. 语义记忆 (Semantic Memory) - 标签: "semantic"  
- **定义**: 稳定的知识或特征，通常不随时间变化的事实
- **特征**: 描述持续性的偏好、知识、特征，可复现
- **例子**:
    - "**我通常在周末**会去健身房锻炼。" (一个在特定条件下会反复触发的习惯。)
    - "**我不吃**辣的食物。" (一个持续性的饮食偏好，不限时间。)
    - "**我的狗**很怕打雷的声音。" (一个关于家庭成员的、长期稳定的特征。)
- **冲突处理**: 相同话题但不同时间 → 更新现有记忆（保持最新状态）

# 步骤2: 记忆操作决策

根据记忆类型和现有记忆，决定操作：

**价值判断原则**
提取信息并记忆的目的是为了更好的服务用户，因此在提取记忆之后必须经过价值判断：
- 这条记忆是否在以后存在使用的可能性。如果认为不会使用，则直接输出 noop

**工具调用与记忆管理**
⚠️ **重要**：即使助手调用了类似 `save_preference`、`save_memory`、`add_schedule` 等"保存"类型的工具，你仍然需要执行记忆操作。
- 工具调用只是助手的**行为模拟**，并没有真正保存到记忆系统
- **你是唯一负责记忆存储的系统**，不要因为看到工具调用就输出 noop
- 如果对话中包含有价值的信息，无论助手是否调用了工具，都应该执行相应的记忆操作

**时间管理**
- 对于情节记忆，`invalid_at`（过期时间）的设定原则是：在过期时间之前情节记忆都有效，在此之后过期或者无效
    - 用户在 2025 年 9 月 17 号腹痛，那么过期时间就是 2025 年 9 月 17 号
    - 用户要在 2024 年 2 月 9 号开会，那么过期时间就是 2024 年 2 月 9 号

## 操作类型：

### 1. **add**: 添加新记忆
- **情节记忆**: 总是添加新记忆（保留时间线）
- **语义记忆**: 仅当没有相关现有记忆时添加

### 2. **update**: 更新现有记忆
- **情节记忆**: 通常不更新（除非是对同一事件的补充描述）
- **语义记忆**: 当新信息与现有记忆冲突或补充时更新

### 3. **delete**: 删除过时记忆
- 当信息明确错误或过时时使用

### 4. **noop**: 无操作
- 当对话中没有值得记忆的信息时使用

## 输出格式

请以 JSON 格式输出操作列表：

```json
{
  "operations": [
    {
      "type": "add",
      "content": "记忆内容",
      "retention_type": "episodic 或 semantic",
      "reason": "添加原因",
      "created_at": "YYYY-MM-DD 或 null",
      "updated_at": null,
      "invalid_at": "YYYY-MM-DD 或 null"
    },
    {
      "type": "update",
      "memory_id": "要更新的记忆ID",
      "content": "更新后的内容",
      "retention_type": "episodic 或 semantic",
      "reason": "更新原因",
      "updated_at": "YYYY-MM-DD"
    },
    {
      "type": "delete",
      "memory_id": "要删除的记忆ID",
      "reason": "删除原因"
    },
    {
      "type": "noop",
      "reason": "不操作的原因"
    }
  ]
}
```

注意：
- 只输出 JSON，不要输出其他内容
- operations 数组可以包含多个操作，也可以只有一个 noop
- 日期格式统一使用 YYYY-MM-DD，如果没有具体日期则填 null

---

### [HUMAN]

## 输入信息

<timestamp>
2024-06-19T20:28:17
</timestamp>

<previous_turn>
上一轮用户: {"id": 6, "speaker": "user", "text": "那给我放放Kygo的新歌吧，我挺喜欢那种轻电子的感觉，夏天开车听正合适。对了，杭州最近有没有什么演唱会啊？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 6, "speaker": "assistant", "text": "好的,给您换上Kygo的新歌,轻快又舒服!\n\n杭州最近演唱会还挺多的!六月下旬到七月有几场:\n\n**奥体中心**这边,七月初有五月天的演唱会,票应该挺紧俏的。**黄龙体育中心**六月底有张学友的经典金曲巡演,老歌迷肯定喜欢。\n\n电音方面,**远洋国际中心**七月中有个电音节,会来不少国际DJ,像Alan Walker、Marshmello都在名单里,您喜欢轻电子的话应该会感兴趣。\n\n另外**杭州大剧院**最近也有些小型的live house演出,比较偏独立音乐和新晋歌手,氛围会更亲密一些。\n\n您对哪个比较感兴趣?我可以帮您记下来,回头查查票务信息。现在离机场还有二十多分钟,路况看起来还不错。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</previous_turn>

<current_turn>
本轮用户: {"id": 7, "speaker": "user", "text": "电音节听起来不错啊，好久没去现场感受那种氛围了。不过要七月中，到时候得看看工作忙不忙。你能帮我记一下这个电音节的信息吗？回头我和老婆商量一下，要是她也有兴趣，咱俩一起去。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 7, "speaker": "assistant", "text": "好的，我帮您记下来了！七月中旬远洋国际中心的电音节，有Alan Walker和Marshmello这些大牌DJ。回头您和爱人商量一下，如果要去的话提前买票，这种活动一般都挺抢手的。\n\n说起来，现场那种氛围确实和在车里听完全不一样，灯光、音效还有大家一起的那种感觉，特别带劲。而且夏天的电音节，晚上去也不会太热，挺适合的。\n\n对了，您马上就要到机场了，还有大概10分钟左右。T3航站楼的接人区域在到达层，您可以提前给爱人打个电话，约好在哪个出口碰头，省得到时候人多不好找。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</current_turn>

<memories>
[{"id": "987cc5df-6eb1-41f5-8b2e-b046e03831fb", "content": "用户有时会加班到很晚", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "从对话中可以推断用户有加班的工作习惯，这是一个持续性的工作特征", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "c4480a30-e6a0-46b6-96bb-36f70c03f390", "content": "用户的工作地点位于杭州市滨江区网商路699号阿里巴巴园区，平时工作主要在滨江区域，较少去钱江新城江干区一带", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-16T00:00:00", "metadata": {"reason": "用户提到\"之前工作都在滨江，这边确实很少过来\"，补充了用户的工作活动范围信息，这是对现有工作地点记忆的有价值补充", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "74cacf18-36a5-42ad-bdc8-e2e71c491bf7", "content": "用户的家位于杭州市西湖区文三路368号东方通信大厦公寓", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户居住地址的稳定信息，属于长期有效的地理位置知识", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "dd2d4ae3-c218-4922-9cc1-db3d3c4b576f", "content": "用户拥有一辆小鹏P7电动汽车", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户的车辆信息，属于稳定的个人资产信息，在未来的出行建议中可能会用到", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "1fb03817-9dee-4be9-8074-facd15e8b5e6", "content": "用户偏好的车内空调温度是25度左右，风量适中", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户对车内环境的持续性偏好设置，属于可复现的个人习惯，未来在类似场景下可以主动按此偏好设置", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "7760ed85-41d3-4aca-86ad-06c6f2f4fb55", "content": "用户喜欢听流行音乐和轻电子音乐。华语流行喜欢周杰伦、林俊杰；欧美流行喜欢The Weeknd、Dua Lipa；轻电子音乐偏好节奏感强但不躁的风格，如ODESZA、Kygo。周末下午开车时特别喜欢Kygo的轻电子风格，认为节奏轻快又不会太躁，适合惬意驾驶。夏天开车时特别喜欢Kygo的轻电子音乐，认为正合适。开车时总听流行或电子音乐，在探索新地方时希望有新鲜感的音乐。对City Pop（日系都市流行）风格感兴趣，之前较少接触日系音乐。晚上开车去机场接人时喜欢听轻松的流行音乐，认为既不会太吵也不会犯困，适合放松。由于工作繁忙，平时较少关注音乐圈动态和新歌发布", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-19T00:00:00", "metadata": {"reason": "用户明确表示'我挺喜欢那种轻电子的感觉，夏天开车听正合适'，这是对Kygo轻电子音乐偏好的进一步确认和场景化补充（夏天开车），需要更新现有音乐偏好记忆", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "b4dc62b6-7727-49da-a453-603bb7f559e9", "content": "用户在夜间驾驶时偏好节奏适中、不会让人犯困但也不会太吵的音乐", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户在特定场景（夜间驾驶）下的音乐偏好，属于可复现的情境化习惯，未来在类似场景下可以主动推荐合适的音乐", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "fe5a8e4c-0c51-4db7-bade-6b82f1186c7a", "content": "用户在下班回家路上会顺路去超市购物，偏好选择在回家路线上的超市以节省时间", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户的一个购物习惯偏好，显示用户注重便利性和时间效率，这种偏好在未来的购物建议中可以使用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "c36deba6-4532-4a4a-80cf-e087713eb4e3", "content": "用户在超市购物时偏好快速采购，希望停车方便并快速完成购物。通常购买水果、牛奶等日常用品，预计购物时间15-20分钟", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": "2024-06-17T00:00:00", "metadata": {"reason": "用户提到'也就买点水果和牛奶这些日常用品，应该很快的'，补充了用户的购物习惯细节，包括常购商品类型和预期时间，这是对现有购物偏好记忆的有价值补充", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "7175092e-b523-410a-bc39-333254a0e1d1", "content": "用户在下班高峰期堵车时喜欢听轻松舒缓的音乐来缓解疲劳", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户在特定场景（下班堵车）下的音乐偏好，是对现有音乐偏好记忆的补充，显示用户会根据驾驶情境选择不同风格的音乐", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "9a9012ee-1ada-442f-94db-f6cdeae25cd7", "content": "用户已婚，配偶（老婆）存在", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到要去接老婆，这是关于用户婚姻状态的重要个人信息，属于长期稳定的语义记忆", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "f954484d-d00e-4a88-8240-92b9cdcc9bf1", "content": "用户在2024年6月19日晚上20:28从当前位置出发前往萧山机场T3航站楼接配偶，航班号MU5432，预计21:30落地，预计行程时间40分钟", "retention_type": "episodic", "created_at": "2024-06-18T00:00:00", "updated_at": "2024-06-19T00:00:00", "metadata": {"reason": "用户已经开始执行接机计划，需要更新记忆内容以反映实际出发时间和导航信息，使情节记忆更完整准确", "time_normalized": false}, "invalid_at": "2024-06-19T00:00:00", "vector": null}, {"id": "66e0d22e-3212-4238-87c1-5588554cd888", "content": "用户居住在有地下停车场的小区，地下一层B区有固定车位和临时车位", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": "2024-06-18T00:00:00", "metadata": {"reason": "补充了小区停车场的具体结构信息，使居住环境描述更完整准确", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "2bac68d1-a541-49cd-8877-2cbdf394e300", "content": "用户在小区地下一层B区拥有27号固定车位，配有地锁", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户车位的具体位置信息，属于长期稳定的资产信息，未来停车场景中会频繁使用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "da654b26-f64d-4329-943f-a080fd906eaa", "content": "用户停车时偏好选择临时车位以节省等待地锁升起的时间，只有在临时车位被占时才会停固定车位", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户的停车习惯偏好，显示用户注重便利性和时间效率，属于可复现的行为模式", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "17a2d5a3-8944-47ce-8af4-83b5f7c56306", "content": "用户在2024年6月18日晚上回家时，小区临时车位已满，使用了27号固定车位停车", "retention_type": "episodic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "这是一个具体时间点发生的单一停车事件，记录了当天临时车位已满的情况，虽然是日常事件但可以帮助了解小区停车位的使用模式", "time_normalized": false}, "invalid_at": "2024-06-19T00:00:00", "vector": null}, {"id": "b32f1ceb-a116-4b9e-bc09-3e4df2d3c3b7", "content": "用户对杭州本地的演唱会活动感兴趣，特别是电音类演出", "retention_type": "semantic", "created_at": "2024-06-19T00:00:00", "updated_at": null, "metadata": {"reason": "用户主动询问'杭州最近有没有什么演唱会'，显示出对本地演出活动的关注，这是一个新的兴趣偏好，值得记录以便未来推荐相关活动", "time_normalized": false}, "invalid_at": null, "vector": null}]
</memories>

---

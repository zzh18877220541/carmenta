# Manager Prompt #39

- **Agent**: manager
- **ID**: 39
- **Time**: 2026-01-10 11:33:28
- **Session**: 8
- **Turn**: 6

---

## Prompt Content

### [HUMAN]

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

以下是当前对话时间、上一轮对话（作为上下文）、本轮对话以及当前所有记忆：

<TIME>
2024-06-22T20:12:17
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 5, "speaker": "user", "text": "谢谢提醒！对了，我等他的时候可以在附近转转吗？T3航站楼那边有什么吃的或者能坐下来休息的地方吗？万一他出来慢一点我也不会太无聊。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 5, "speaker": "assistant", "text": "正在为您查询T3航站楼的美食和休息区...已查询到，T3航站楼到达层有星巴克、肯德基和几家中式快餐，价格稍贵但还算方便。如果想坐下来休息，到达层有公共休息区，座位挺多的。另外提醒您一下，现在6月天气有点热，航班落地后旅客取行李一般需要15-20分钟，您可以先在休息区坐坐，看到航班落地提示再去接机口就来得及。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "search_poi", "description": null, "arguments": {"keyword": "萧山机场T3航站楼 餐厅 休息区"}}}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 6, "speaker": "user", "text": "好的，那我现在就出发了。诶对了，这个时间点文三路到机场高速那段路会不会堵？我怕路上有什么突发情况耽误时间。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 6, "speaker": "assistant", "text": "正在为您查询文三路到机场高速段的实时路况...已查询完成，这个时间点文三路车流量不大，很顺畅。不过提醒您一下，教工路口那边还是要注意一下电动车，其他路段都挺好的。我会实时监控路况，如果前方有突发情况会及时提醒您改道，保证准时到达接您爱人。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "get_system_status", "description": null, "arguments": {"status_type": "navigation"}}}
</CURRENT_TURN>

<MEMORIES>
[{"id": "068fcf10-6d1f-4af9-877d-5239897988f5", "content": "用户偏好中石化加油站，认为油品更靠谱", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户的持续性偏好，属于语义记忆，在未来推荐加油站时可以优先推荐中石化", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "4c448dba-8e2a-4851-ac24-422496da3872", "content": "用户在滨江上班", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到去滨江上班，这是一个稳定的工作地点信息，属于语义记忆，未来可用于路线规划、推荐服务等场景", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "619f01bf-6e9b-4cab-ab7f-d04ba9fa4978", "content": "用户上班路上喜欢听轻松舒缓的音乐，偏好纯音乐和轻柔的流行歌，喜欢抒情的慢歌，早高峰开车时需要既不犯困又能保持心情平和的音乐；充电等待时也喜欢听轻松舒缓的音乐；堵车时会感到烦躁，需要舒缓音乐来放松心情", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-18T00:00:00", "metadata": {"reason": "用户在堵车场景下明确表达了因烦躁而需要舒缓音乐的需求，这补充了现有音乐偏好记忆，增加了堵车这一具体使用场景和情绪触发因素", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "91e0e526-2d1d-4f72-89e1-e21c57d95eff", "content": "用户喜欢谭维维演唱的《如果有来生》", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了对特定歌曲和演唱者的喜好，这是一个稳定的音乐偏好，属于语义记忆，未来可用于音乐推荐和歌单定制", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "db4498df-6ddc-4073-933a-15a7f4aa7413", "content": "用户父母家地址：杭州市上城区望江家园东园35幢", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户父母家的地址是稳定的地理信息，属于语义记忆，未来可用于导航、行程规划等场景", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "25c18f36-af93-426e-b83b-c89b6b932f41", "content": "用户需要在出行前确保车辆充好电，曾因电量不足遇到困扰", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户表达了对出行前充电的重视，这是一个持续性的用车习惯偏好，未来可用于出行前的主动提醒", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "fb10b296-b9d9-4d91-b1ae-78b1634d49d0", "content": "用户家庭地址：杭州市西湖区文三路368号华星时代广场", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确提供了家庭地址，这是稳定的地理信息，属于语义记忆，未来可用于导航、行程规划、充电桩推荐等场景", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "4ba605f5-1469-4c66-9369-000203567c03", "content": "用户工作地点在杭州市滨江区网商路附近", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到公司在滨江区网商路附近，这是对现有'用户在滨江上班'记忆的补充，提供了更具体的位置信息，属于语义记忆", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "ae5165ab-143f-4b19-9d23-a9e64aab0238", "content": "用户上班去滨江时经常在复兴大桥段遇到早高峰堵车", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到平时上班经常遇到的堵车问题，这是一个持续性的通勤痛点，属于语义记忆，未来可用于路线规划时主动避开该路段或提供绕行建议", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "d93fc105-3e47-43ad-ab4f-90f19ceba0e7", "content": "用户开车比较谨慎，不喜欢走高架（车速快、变道频繁、压力大）和隧道（尤其是长隧道，光线变化大导致眼睛不适、容易晕眩，且信号不好导航会断、缺乏安全感），也要避开路况复杂的路口（如文一西路和教工路路口，早高峰左转车道特别长且经常有电动车横穿），导航时偏好地面道路，喜欢走地面道路欣赏周围风景，认为这样开车更舒服", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": "2024-06-19T00:00:00", "metadata": {"reason": "用户再次强调了避开高架和隧道、偏好地面道路的导航偏好，并补充了新的原因：喜欢看着周围的风景开车会更舒服。这进一步丰富了现有的驾驶偏好记忆，应该更新以保持完整性", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "60f47d29-735e-4c41-b1fb-d6990be08f4a", "content": "用户从家去公司上班时，江南大道是一条路况不错的通勤路线", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户确认选择江南大道这条路线，助手反馈路况不错，这是一条可复用的通勤路线信息，属于语义记忆，未来可用于路线推荐", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "55647e0b-bb14-42c5-b5d9-7c22c10d6950", "content": "用户配偶2024年6月20日至6月23日在北京出差，停留三天", "retention_type": "episodic", "created_at": "2024-06-20T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到配偶这次去北京要待三天，这是一个具体的时间段事件，属于情节记忆，可用于未来几天的相关服务（如提醒接机时间等）", "time_normalized": false}, "invalid_at": "2024-06-23T00:00:00", "vector": null}, {"id": "ed1f480e-0359-4ec4-9607-0ab21a403509", "content": "用户配偶喜欢吃北京本地菜，特别是烤鸭、炸酱面等地道北京菜", "retention_type": "semantic", "created_at": "2024-06-20T00:00:00", "updated_at": null, "metadata": {"reason": "用户配偶的饮食偏好是稳定的个人特征信息，属于语义记忆，未来在推荐餐厅、安排行程时可以使用。虽然助手调用了save_memory工具，但工具调用只是行为模拟，实际记忆存储需要由记忆管理系统执行", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "87e20243-ac20-44fc-acb3-1ab86d27690e", "content": "用户2024年6月22日晚上21:30需要去萧山机场接配偶，配偶乘坐CA1536航班到达", "retention_type": "episodic", "created_at": "2024-06-21T00:00:00", "updated_at": null, "metadata": {"reason": "这是一个具体时间点的单一事件，属于情节记忆。虽然助手调用了add_schedule工具，但工具调用只是行为模拟，记忆系统需要独立存储此信息以便未来使用", "time_normalized": false}, "invalid_at": "2024-06-22T00:00:00", "vector": null}, {"id": "c25fe358-cffc-4da8-afe8-3cd297427294", "content": "用户的固定车位位置在前方左侧第三个位置", "retention_type": "semantic", "created_at": "2024-06-21T00:00:00", "updated_at": null, "metadata": {"reason": "固定车位是一个稳定的地理位置信息，属于语义记忆，未来可用于泊车辅助和停车导航场景", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "484bf6df-9bb0-412c-9b31-c869c873d4b4", "content": "用户驾驶宝马3系车型", "retention_type": "semantic", "created_at": "2024-06-21T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确提到自己的车是宝马3系，这是稳定的车辆信息，属于语义记忆，未来可用于停车位推荐、车辆相关服务等场景", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "8eeac96a-3ae6-497e-b529-5b86eaadc02a", "content": "用户的宝马3系车身较长，无法停入机械车位，需要寻找地面标准车位，偏好宽敞的车位", "retention_type": "semantic", "created_at": "2024-06-21T00:00:00", "updated_at": "2024-06-21T00:00:00", "metadata": {"reason": "用户再次强调需要宽敞的地面标准车位，补充了对车位宽敞度的具体要求，更新现有停车偏好记忆使其更完整", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "82671718-dfce-4682-b410-c02e201b0d49", "content": "用户夜里停车时会感到紧张，需要舒缓音乐来放松", "retention_type": "semantic", "created_at": "2024-06-21T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了夜间停车场景下的情绪状态（紧张）和应对需求（舒缓音乐放松），这是一个可复现的场景偏好，属于语义记忆，未来在夜间停车场景可主动提供舒缓音乐", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "84c86190-ece4-489f-9509-ac2290991864", "content": "用户偏好避开拥堵路段，导航时希望规避堵车的地方", "retention_type": "semantic", "created_at": "2024-06-22T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了不喜欢走拥堵路段的偏好，这是一个持续性的导航偏好，属于语义记忆，未来在路线规划时应优先选择避开拥堵的路线", "time_normalized": false}, "invalid_at": null, "vector": null}]
</MEMORIES>


---

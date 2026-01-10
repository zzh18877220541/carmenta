# Manager Prompt #26

- **Agent**: manager
- **ID**: 26
- **Time**: 2026-01-09 18:08:58
- **Session**: 6
- **Turn**: 8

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
2024-06-20T08:27:36
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 7, "speaker": "user", "text": "嗯，除味功能开着确实舒服多了，小狗身上那股味儿也散了不少。对了，顺便跟你说一下，明天早上8点29分左右，王磊到成都东站之后，我可能还要带他去我父母家那边坐坐，就是锦江区红星路三段16号那边，你到时候也帮我记一下这个行程。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 7, "speaker": "assistant", "text": "好的，明天早上接到王磊同学之后去您父母家锦江区红星路三段16号这个行程我已经帮您记下了。除味功能确实挺管用的，小狗在车里也更舒服了。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "add_schedule", "description": null, "arguments": {"title": "带王磊去父母家", "location": "锦江区红星路三段16号", "start_time": "2024-06-21T08:30:00", "type": "约会"}}}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 8, "speaker": "user", "text": "面壁同学，现在车里温度感觉怎么样？我看小狗趴在后座上挺安静的，不会太热吧？你帮我看一下现在空调温度还是23度吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 8, "speaker": "assistant", "text": "正在为您查看空调状态...当前温度保持在23度，小狗趴着挺安静的说明温度刚刚好，不会热的，您放心。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "get_system_status", "description": null, "arguments": {"part": "airconditioner"}}}
</CURRENT_TURN>

<MEMORIES>
[{"id": "101b8909-b2f5-4204-81fc-4f849dcb38e8", "content": "用户喜欢川菜，但偏好不要太辣、相对清淡的口味", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户对川菜口味的持续性偏好，属于饮食习惯的语义记忆，未来推荐餐厅时可以参考", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "edb9eb8c-2b93-4d36-963d-fa8345b62e2d", "content": "用户车上配有防滑链", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "这是关于用户车辆配置的长期稳定信息，未来在冰雪天气或类似场景下可能需要参考", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "211b809b-db71-4ad9-b346-b307287b9fc4", "content": "用户有一个女儿", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "这是关于用户家庭成员的长期稳定信息，未来对话中可能需要参考", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "b7c3734e-4be7-4a9f-9992-89d6dd614b94", "content": "用户女儿在2024年6月17日发烧", "retention_type": "episodic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "这是发生在具体时间点的健康事件，短期内可能需要跟进关心", "time_normalized": false}, "invalid_at": "2024-06-24T00:00:00", "vector": null}, {"id": "ae4c5ab8-6a90-494c-8ef7-41cfe626af5f", "content": "用户居住在中海名城", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户的居住地信息，属于长期稳定的地理位置信息，未来推荐周边服务、餐厅、路线规划等场景都可能用到", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "10e5e0a3-ed5b-48c6-8aa7-1e49f2bb4e04", "content": "用户目前开的是宝马5系燃油版", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户当前车辆的长期稳定信息，未来在推荐车辆、维修保养、路线规划等场景可能需要参考", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "7438d477-757e-4249-a9f3-a66fd651254e", "content": "用户正在考虑下一辆车换成新能源车型", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户的购车意向和偏好，属于持续性的消费倾向，未来推荐车辆、充电桩、新能源政策等场景可能需要参考", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "4e29267e-e220-4cfd-9374-09ac4dd2385f", "content": "用户了解二环路南四段有商圈，晚上人流量大容易拥堵", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户对成都本地交通状况的认知，属于地理知识类的语义记忆，未来规划路线时可以参考用户的这一认知", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "c0b213b1-b379-41b3-b4b0-bf6ab990fd85", "content": "用户车辆在2024年6月19日出现右前轮胎压偏低问题（1.8bar，标准值2.3bar）", "retention_type": "episodic", "created_at": "2024-06-19T00:00:00", "updated_at": null, "metadata": {"reason": "这是发生在具体时间点的车辆故障事件，短期内可能需要跟进是否已维修处理，过期时间设定为一周后，届时问题应该已经解决", "time_normalized": false}, "invalid_at": "2024-06-26T00:00:00", "vector": null}, {"id": "e3031ddf-4dcb-4825-b084-8631e34770b7", "content": "用户的公司位于天府三街附近", "retention_type": "semantic", "created_at": "2024-06-19T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到'快到公司了'且当前位置在天府三街，这是关于用户工作地点的长期稳定信息，未来推荐周边服务、路线规划、通勤相关场景都可能用到", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "5ecb3eb0-8ab7-4eb2-9994-33f501e49796", "content": "用户平时开车不多，用车频率较低", "retention_type": "semantic", "created_at": "2024-06-19T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户的用车习惯，属于长期稳定的行为特征，未来在推荐保养周期、车险方案、是否需要换车等场景可能需要参考", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "82690e0d-e129-4421-8e88-ab4768e84a8b", "content": "用户女儿有一只小型犬，是女儿的宝贝，平时在家被宠得很厉害", "retention_type": "semantic", "created_at": "2024-06-20T00:00:00", "updated_at": "2024-06-20T00:00:00", "metadata": {"reason": "补充了宠物的具体类型（小型犬）和家庭地位（女儿的宝贝、被宠爱），这些是关于宠物的长期稳定特征信息", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "a4c2956e-b976-42af-b3eb-0b03b37b4984", "content": "用户需要在2024年6月21日早上8点半去成都东站接大学同学王磊（王磊乘坐D1856次动车从重庆到达），接到后带王磊去用户父母家（锦江区红星路三段16号）", "retention_type": "episodic", "created_at": "2024-06-20T00:00:00", "updated_at": "2024-06-20T00:00:00", "metadata": {"reason": "用户补充了接王磊之后的行程安排（去父母家），这是对同一事件的进一步补充描述", "time_normalized": false}, "invalid_at": "2024-06-21T00:00:00", "vector": null}, {"id": "3f60f986-1b2c-46a3-90ec-d30182058390", "content": "用户偏好的车内温度是23度左右", "retention_type": "semantic", "created_at": "2024-06-20T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了对23度温度的舒适感受，这是长期稳定的体感偏好，未来在车辆温度控制场景中可以参考", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "f8f455c5-05bd-42df-8ada-6d826cf5fcb7", "content": "用户养有一只小狗（宠物狗）", "retention_type": "semantic", "created_at": "2024-06-20T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到'带小狗去宠物乐园'，这是关于用户家庭宠物的直接信息。虽然现有记忆中有'用户女儿有一只小狗'，但该记忆的主体是女儿，而本次对话显示用户本人也会带小狗出行，说明这只小狗也是用户的宠物，值得单独记录用户养宠物这一事实，未来在推荐宠物友好场所、出行规划等场景会用到", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "49b42186-0021-4fd1-8449-438eff4ac3b7", "content": "用户在出行时需要考虑宠物友好性，偏好避开限制宠物进入的场所", "retention_type": "semantic", "created_at": "2024-06-20T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确要求导航时避开不让带宠物进入的公园或景区，这反映了用户的出行偏好和需求特征，属于长期稳定的行为偏好，未来在路线规划、场所推荐等场景中需要参考", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "31e30cc3-7a7e-4eac-81db-eddf2e7cd22d", "content": "用户在2024年6月20日带小狗去天府新区华阳街道南湖路288号的汪星人宠物乐园游玩", "retention_type": "episodic", "created_at": "2024-06-20T00:00:00", "updated_at": null, "metadata": {"reason": "这是发生在具体时间点的出行事件，记录用户的活动轨迹和宠物相关的行为，短期内可能用于跟进或关心游玩体验", "time_normalized": false}, "invalid_at": "2024-06-20T00:00:00", "vector": null}, {"id": "ff06e95e-3e99-4e2f-93c0-f8ce44d3f583", "content": "用户知道天府新区华阳街道南湖路288号有一个汪星人宠物乐园", "retention_type": "semantic", "created_at": "2024-06-20T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户对成都本地宠物友好场所的认知，属于地理知识类的语义记忆，未来推荐宠物活动场所或规划宠物出行时可以参考", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "ba5aabda-f047-491a-821b-4987a710777a", "content": "用户在出行时偏好选择最快路线，不希望绕远路", "retention_type": "semantic", "created_at": "2024-06-20T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了'尽量走好走的路，别绕太远了'的偏好，这是关于路线规划的持续性偏好，未来导航规划时可以参考", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "0c7890ea-4d23-4fad-998d-1162e4bee935", "content": "用户的小狗在车里喜欢往窗户边凑", "retention_type": "semantic", "created_at": "2024-06-20T00:00:00", "updated_at": null, "metadata": {"reason": "这是宠物的行为习惯特征，属于长期稳定的行为模式，未来带宠物出行时需要注意安全问题", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "52c7c8d7-5c03-40f0-b678-ba5aafe198e6", "content": "用户偏好在带小型犬出行时将车内空调温度保持在23度左右", "retention_type": "semantic", "created_at": "2024-06-20T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户在特定场景（带宠物出行）下的温度偏好，与已有的个人温度偏好记忆不同，这个是考虑宠物舒适度的偏好，值得单独记录", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "fec75d9f-ed1a-48eb-9187-e2c8858ffeba", "content": "用户的父母住在锦江区红星路三段16号", "retention_type": "semantic", "created_at": "2024-06-20T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户父母的居住地址，属于长期稳定的家庭成员地理位置信息，未来在路线规划、探亲行程安排等场景中可能需要参考", "time_normalized": false}, "invalid_at": null, "vector": null}]
</MEMORIES>


---

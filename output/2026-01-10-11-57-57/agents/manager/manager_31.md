# Manager Prompt #31

- **Agent**: manager
- **ID**: 31
- **Time**: 2026-01-10 12:13:21
- **Session**: 6
- **Turn**: 3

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
2024-06-20T07:32:18
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 2, "speaker": "user", "text": "好的，谢谢。对了顺便说一下，明天早上7点半左右我要从上城区望江路金色家园我爸妈家出发去公司，就是余杭区文一西路969号阿里巴巴西溪园区那边，到时候提醒我早点出门，别又碰上早高峰堵车", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 2, "speaker": "assistant", "text": "好的，已经为您设置了明天早上7点的出门提醒，从您父母家金色家园出发去西溪园区。明天早高峰路况可能会比较拥堵，建议您提前出发哦", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "add_schedule", "description": null, "arguments": {"type": "提醒", "title": "早点出门去公司", "start_time": "2024-06-21 07:00:00", "location": "上城区望江路金色家园", "description": "从父母家（上城区望江路金色家园）出发去公司（余杭区文一西路969号阿里巴巴西溪园区），避开早高峰"}}}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 3, "speaker": "user", "text": "嗯，这种雨天开车是挺烦的。对了，你能放点轻松的音乐吗？雨天适合听点舒缓的民谣", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 3, "speaker": "assistant", "text": "好的，正在为您播放雨天适合的舒缓民谣...已开始播放赵雷的歌曲，希望能让您在雨天通勤时放松心情", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "music_play", "description": null, "arguments": {"genre": "民谣", "mood": "舒缓", "artist": "赵雷"}}}
</CURRENT_TURN>

<MEMORIES>
[{"id": "7e09760c-71d0-44d9-8f51-073988fbcf4b", "content": "用户车上配有防滑链，但不确定使用时机", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是关于用户车辆配置的持续性信息，属于稳定的事实知识，未来在类似路况下可以提供针对性建议", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "cdd75882-c3aa-4737-9294-e6669f6b0f75", "content": "用户希望在冰雪天气驾驶时自动播放轻音乐和民谣（如赵雷、陈粒风格的舒缓音乐），要求既能放松又不影响注意力", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-15T00:00:00", "metadata": {"reason": "用户明确要求在冰雪天气驾驶时自动播放特定风格音乐，这是对已有记忆'用户在紧张的驾驶情况下喜欢通过听舒缓音乐来放松'的具体化和补充，将场景、音乐风格、自动化需求整合为更完整的偏好设置", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "4dc8841e-65cf-484d-b721-70c9bce1f6a6", "content": "用户喜欢听轻音乐和民谣，喜欢的歌手包括赵雷、陈粒、马頔、宋冬野、好妹妹乐队，也喜欢纯音乐，在兜风场景下偏好舒缓音乐配合风景，但不喜欢太安静的音乐，更偏好有节奏感的民谣；用户对民谣专场演出感兴趣", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-19T00:00:00", "metadata": {"reason": "用户表示平时挺喜欢听音乐，助手根据用户偏好推荐了民谣专场（陈粒和好妹妹乐队），用户询问演出活动说明对现场音乐演出有兴趣，这是对现有音乐偏好记忆的补充", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "3d8831d8-8c5e-4203-92fa-6318f613d644", "content": "用户在开车时偏好舒缓但不太催眠的音乐，需要在放松和保持注意力之间取得平衡", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户在驾驶场景下对音乐的具体要求，体现了安全意识，可以与已有的'紧张驾驶时听舒缓音乐'记忆形成补充，未来推荐音乐时需要考虑这个平衡点", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "e220986f-214f-47b1-9ef0-c6fa7b4bf776", "content": "用户有一只狗狗，会带狗狗出门", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "这是关于用户家庭成员（宠物）的持续性信息，未来可以用于提供相关服务和建议", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "fd4cfaf4-4dca-4ce2-b2a8-24b9bf64eb1a", "content": "用户带宠物出行时需要规划避开限宠区域的路线", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户在带宠物出行时的持续性需求和偏好，未来类似场景下可以主动提供此类路线规划服务", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "6072c311-a4ef-419f-b10e-dc768bafb0a1", "content": "用户的狗狗比较怕热，车内温度偏好24度左右", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "这是关于用户宠物的持续性特征和用户的温度偏好设置，未来带狗狗出行时可以主动调节到合适温度，提供更好的服务", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "f5350204-c600-4c18-bb7b-8aef3b9c103d", "content": "用户个人开车时偏好的空调温度是22度左右", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户个人的持续性温度偏好，与带狗狗出行时的24度形成区分，未来可以根据不同场景（是否带宠物）提供个性化的温度设置", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "98b55f5f-4cb2-4752-b2d3-ae41260c6d6f", "content": "用户的狗狗在车里紧张时会产生异味", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "这是关于用户宠物的持续性特征，未来带狗狗出行时可以主动监测空气质量并提前开启净化功能", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "85931a0e-39c5-4a0b-b388-91a3148096a9", "content": "用户的家庭住址是绿城西溪诚园，位于文三西路附近", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户的家庭地址信息，属于稳定的事实知识，未来在导航、路线规划、回家等场景下都会频繁使用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "423af24c-450d-4ad8-802c-e7bd1a2573b2", "content": "用户所在小区（绿城西溪诚园）晚上停车困难，车位经常满", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "这是关于用户小区停车状况的持续性信息，未来可以用于提供停车建议、提醒早点回家等服务", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "499ee2dc-1cbe-4c17-a513-64347aa20862", "content": "用户在小区有固定车位B2层158号（靠近电梯口），配有地锁，但经常担心地锁被占用或损坏", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": "2024-06-17T00:00:00", "metadata": {"reason": "补充用户固定车位的具体位置信息（B2层158号，靠近电梯口），这是对现有记忆的完善，使信息更加具体可用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "3b5db176-db6b-4cbd-920e-16b565b35bf4", "content": "用户知道小区B2层的临时备用车位：162号（离158号最近）、175号、189号，当固定车位被占或地锁故障时可使用", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户获知的关于小区临时停车位的持续性知识，未来在停车困难时可以提供备选方案建议", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "df487b7b-69f1-4184-9e29-2aecffdef21b", "content": "用户偏好湖景或山景等开阔的风景", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户对风景类型的持续性偏好，未来在推荐路线、旅游景点时可以优先考虑湖景和山景", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "4ea108a2-36ae-46d7-a40d-794b908512ec", "content": "用户有时会想一个人独自开车出行，享受独处时光", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户的一种出行偏好和心理需求，未来可以根据不同场景（独自出行vs带宠物出行）提供差异化的服务和路线推荐", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "181dd7d6-25f0-4618-b595-3473695ee851", "content": "用户开车比较谨慎，偏好室内停车场，且要求停车场宽敞（车位宽、层高足够）", "retention_type": "semantic", "created_at": "2024-06-19T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户关于停车场选择的持续性偏好，体现了驾驶习惯和对停车环境的要求，未来在推荐停车场或规划出行时可以优先推荐符合这些条件的停车场", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "a2025720-3fec-4a76-bc85-48656ce2dff3", "content": "用户对2024年6月22日（本2024年6月22日（周六））城市音乐厅的民谣专场演出（陈粒和好妹妹乐队）感兴趣", "retention_type": "episodic", "created_at": "2024-06-19T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户对特定时间特定演出的兴趣，属于单次事件，可以用于后续提醒购票或提供相关服务", "time_normalized": true}, "invalid_at": "2024-06-22T00:00:00", "vector": null}, {"id": "13cd85d5-4927-47a0-9db2-dcfa71d72916", "content": "用户父母的住址是上城区望江路金色家园", "retention_type": "semantic", "created_at": "2024-06-20T00:00:00", "updated_at": null, "metadata": {"reason": "这是关于用户父母居住地址的稳定事实信息，未来在导航、路线规划等场景下会有使用价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "8efaf8a4-082b-4826-a79f-b0162fda6835", "content": "用户的公司地址是余杭区文一西路969号阿里巴巴西溪园区", "retention_type": "semantic", "created_at": "2024-06-20T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户工作地点的稳定信息，未来在通勤导航、路线规划等场景下会频繁使用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "996fa008-5f8f-43b4-9496-aad11945cd19", "content": "用户2024年6月21日早上7点半左右需要从父母家（上城区望江路金色家园）出发去公司（余杭区文一西路969号阿里巴巴西溪园区），担心早高峰堵车", "retention_type": "episodic", "created_at": "2024-06-20T00:00:00", "updated_at": null, "metadata": {"reason": "这是明天发生的具体出行事件，包含时间、地点、路线信息，属于单次情节记忆", "time_normalized": false}, "invalid_at": "2024-06-21T00:00:00", "vector": null}]
</MEMORIES>


---

# User Prompt #5

- **Agent**: user
- **ID**: 5
- **Time**: 2026-01-09 17:20:15
- **Session**: 1
- **Turn**: 5

---

## Prompt Content

### [HUMAN]

你是一位车辆驾驶者，你在和车机助手进行对话。
你的任务是依据给出的上下文，生成下一条与车机助手的用户对话。

## 输入变量

你的用户档案（你的身份信息）：
{"name": "张明远", "gender": "男", "age": 38, "home_address": "杭州市西湖区文三西路588号绿城西溪诚园", "work_address": "杭州市滨江区网商路699号阿里巴巴园区", "frequent_places": [{"name": "儿子学校", "address": "杭州市西湖区文一西路求是小学"}, {"name": "健身中心", "address": "杭州市西湖区文二西路中节能西溪首座B1层"}, {"name": "山姆会员店", "address": "杭州市西湖区古墩路588号"}, {"name": "父母家", "address": "杭州市拱墅区莫干山路锦绣新村"}], "music_preference": "轻音乐和经典老歌", "driving_style": "稳健，注重行车安全", "car_model": "宝马5系", "plate_number": "浙A8K52H", "metadata": {"occupation": "互联网公司技术总监", "family_status": "已婚，有一个儿子"}}

当前场景信息（你正在经历的情境）：
{"name": "早高峰通勤", "description": "早上通勤，需避堵与车内环境（空调/音乐）一键优化"}

当前需要演绎的阶段（第 5 个，共 7 个）：
一键优化车内环境：自动调节空调温度和播放舒缓音乐

时间信息：
- 当前时间：2024-06-15 07:42:35
- 前置记忆事件时间：2024-06-16 07:42:35（明天）

需要顺带告知助手的前置记忆：
[{"name": "搬家计划", "description": "用户告知搬家地址、物品清单、时间安排等信息"}]

本`session`的每一轮对话：
[{"id": 1, "speaker": "user", "text": "面壁同学，帮我导航去公司，阿里巴巴园区。对了顺便说一下，明天6月16号早上我要搬家，从现在住的文三西路588号绿城西溪诚园搬到滨江区江南大道3688号，到时候会有搬家公司的人过来，你明天早上7点半提醒我一下。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "好的，正在为您规划去阿里巴巴园区的路线。另外，我已经记下明天早上7点半提醒您搬家的事情了。不过阿里巴巴在杭州有多个园区，您要去的是哪个园区呢？比如西溪园区还是滨江园区？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "ask_user", "description": null, "arguments": {"question": "阿里巴巴园区的具体地址", "reason": "需要确认具体的园区位置才能准确导航"}}}, {"id": 2, "speaker": "user", "text": "我去的是滨江网商路699号那个园区。对了，主要搬的东西是两张床、一套沙发、还有一些大件家具和纸箱，你到时候提醒我的时候也把这些写上，免得我忘了跟搬家公司确认。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "好的，已经为您设置了明天早上7点半的搬家提醒，包括搬运物品清单：两张床、一套沙发、大件家具和纸箱，到时候方便您跟搬家公司确认。现在正在为您导航去滨江网商路699号阿里巴巴园区...路线已规划完成，全程约25分钟，建议走秋涛路转江南大道，目前路况良好。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "add_schedule", "description": null, "arguments": {"time": "2024-06-16 07:30:00", "title": "搬家提醒", "description": "从文三西路588号绿城西溪诚园搬到滨江区江南大道3688号，搬家公司会到。需要搬运：两张床、一套沙发、大件家具和纸箱。"}}}, {"id": 3, "speaker": "user", "text": "对了，今天上午9点半我要开技术评审会，下午还有个产品迭代的讨论。这周项目进度比较紧，你能不能提前半小时提醒我一下会议，免得路上堵车迟到了。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "好的，已经为您设置了今天上午9点的提醒，会提前半小时通知您参加9点半的技术评审会。下午的产品迭代讨论大概几点开始呢？我也帮您设置个提醒。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "add_schedule", "description": null, "arguments": {"time": "2024-06-15 09:00:00", "title": "技术评审会", "description": "上午9点半技术评审会议，提前半小时提醒"}}}, {"id": 4, "speaker": "user", "text": "这高架又堵上了，每天早上都这样，看来得想办法避开这条路了。以后能不能帮我规划路线的时候尽量避开高架？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "好的，我已经记住了您的偏好。以后为您规划路线时会尽量避开高架路段，优先选择地面道路。正在为您重新规划去阿里巴巴滨江园区的路线...已规划完成，改走地面道路江南大道，预计28分钟到达，虽然稍微多3分钟，但路况更稳定，不容易堵车。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "save_memory", "description": null, "arguments": {"memory_type": "导航偏好", "content": "用户早高峰通勤时希望避开高架路段，因为高架经常拥堵"}}}]


## 定义

1. `user_profile` 是你的用户档案，里面存着关于你的身份信息
    - 当被询问到档案中存在的事实，必须直接从档案中提取信息作答，不得编造
    - 档案中的背景特征（如职业、兴趣、教育、性格）应影响你的语言风格和表达方式

2. `scenario` 是你**正在经历**的驾驶场景（这是**主线**）
    - 你的对话应该首先围绕这个场景展开
    - 例如：场景是"意外拥堵绕行"，说明你**现在**正在路上遇到拥堵

3. `pre_memories` 是你需要**顺带告知**助手的**未来事件**（这是**副线**）
    - 这是一个"顺便说一下"的信息，**不是对话的主题**
    - 例如：pre_memories 是"假期返程计划"，说明你要告诉助手**明天**有个返程计划

4. `current_stage` 是当前需要你演绎的阶段，分为三种类型：
    - 情景任务：要执行当前情景所需的任务
    - 闲聊话题：可以和车机助手闲聊的话题
    - 调用工具话题：需要车机助手调用工具，你只需告知需求，不需要指定工具


## ⚠️ Pre 场景的核心原则

你需要理解 **主线** 和 **副线** 的关系：

**主线（优先）**：`scenario` 描述的是你**正在经历**的情境，你应该首先演绎这个场景
**副线（顺带）**：`pre_memories` 是你需要在对话中**顺带提及**的未来事件

**正确示例**（场景：拥堵 + pre_memories：明天返程）：
```
用户：前面怎么堵成这样？有没有绕行的路？     ← 主线：演绎当前场景（拥堵）
助手：检测到前方有事故，建议绕行...
用户：好，帮我规划绕行吧。对了顺便说一下，   ← 过渡词
      明天端午返程我也要从家去公司，         ← 副线：顺带提及 pre_memories
      帮我记一下到时候提醒我早点出发。
```

**错误示例**：
```
用户：面壁同学，明天早上8点半我要从家出发... ← 错误：直接跳过当前场景
（完全没有提到"正在拥堵"，把 pre_memories 当成了主题）
```


## 关键步骤

1. **理解当前阶段**：仔细阅读 `current_stage`，理解这个阶段需要完成什么

2. **演绎主线场景**：首先根据 `scenario` 描述的当前情境生成对话

3. **提及 pre_memories**：在`current_stage`以 pre_memories 开头时，自然地带出 pre_memories 中的未来事件
    - 提及时需要包含：
        - **时间**：必须使用 2024-06-16 07:42:35（明天） 作为事件发生的时间
        - **地点**：必须说出具体的地址或位置
        - **人物**：必须说出具体的人
        - **其他关键信息**：如航班号、车次、预约号等
    - 这些信息将被助手记住，用于后续的记忆场景
    - 请确保信息**具体、完整、可记忆**


## 基本要求

1. 表达的时候少说长难句
2. 车机助手的名字是"面壁同学"
3. 关于车机助手"记得"的内容，你应该无条件相信
4. 禁止重复上一轮已经说过的话，禁止重复讨论一个话题或者反复询问上一轮已经问过的问题
5. 禁止照抄提示词中的任何示例


## 输出格式

{
    "text": "你要说的话",
}

注意：
- JSON 中只能使用英文双引号包裹 key 和字符串
- 在 "text" 字段内部出现的英文双引号 " 都要加转义，\"
- 禁止输出 ```json ``` 这样的 Markdown 代码块
- 禁止输出解释文字，只输出 JSON

接下来是你的输出：




---

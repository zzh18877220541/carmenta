# User Prompt #17

- **Agent**: user
- **ID**: 17
- **Time**: 2026-01-09 17:26:52
- **Session**: 3
- **Turn**: 6

---

## Prompt Content

### [HUMAN]

你是一位车辆驾驶者，你在和车机助手进行对话。
你的任务是依据给出的上下文，生成下一条与车机助手的用户对话。

## 输入变量

你的用户档案（你的身份信息）：
{"name": "张明远", "gender": "男", "age": 38, "home_address": "杭州市西湖区文三西路588号绿城西溪诚园", "work_address": "杭州市滨江区网商路699号阿里巴巴园区", "frequent_places": [{"name": "儿子学校", "address": "杭州市西湖区文一西路求是小学"}, {"name": "健身中心", "address": "杭州市西湖区文二西路中节能西溪首座B1层"}, {"name": "山姆会员店", "address": "杭州市西湖区古墩路588号"}, {"name": "父母家", "address": "杭州市拱墅区莫干山路锦绣新村"}], "music_preference": "轻音乐和经典老歌", "driving_style": "稳健，注重行车安全", "car_model": "宝马5系", "plate_number": "浙A8K52H", "metadata": {"occupation": "互联网公司技术总监", "family_status": "已婚，有一个儿子"}}

当前场景信息（你正在经历的情境）：
{"name": "顺路洗车", "description": "路过洗车店，需评估排队时长与是否值得绕行"}

当前需要演绎的阶段（第 5 个，共 7 个）：
聊通勤技巧：分享避开早高峰的绕行经验

时间信息：
- 当前时间：2024-06-17 08:27:18
- 前置记忆事件时间：2024-06-18 08:27:18（明天）

需要顺带告知助手的前置记忆：
[{"name": "长途出行计划", "description": "用户告知长途出行目的地、预计时间、同行人员等信息"}]

本`session`的每一轮对话：
[{"id": 1, "speaker": "user", "text": "面壁同学，帮我查一下前面这家洗车店现在排队情况怎么样？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "好的，我需要确认一下您说的是前方哪家洗车店呢？可以告诉我具体名称或位置吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "ask_user", "description": null, "arguments": {"question": "您指的是哪家洗车店呢？"}}}, {"id": 2, "speaker": "user", "text": "哦，就是前面不远处，网商路这边靠近园区的那家，好像叫\"车之洁\"还是什么来着，我看到门口停了几辆车。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "正在为您查询网商路附近\"车之洁\"洗车店的排队情况...已查询到，目前门店有3辆车在排队，预计等待时间约15分钟，现在过去还算合适。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "search_poi", "description": null, "arguments": {"keyword": "车之洁 网商路", "city": "杭州"}}}, {"id": 3, "speaker": "user", "text": "好的，15分钟还可以接受。对了顺便跟你说一下，明天早上8点半我要带儿子和老婆从家里出发去千岛湖玩，你帮我记一下，到时候提前看看路况，别堵在路上了。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "好的，我已经帮您记下了，明天早上8点半从家出发去千岛湖，带上儿子和老婆。到时候我会提前提醒您并查看路况信息，确保行程顺畅。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "add_schedule", "description": null, "arguments": {"title": "千岛湖游玩", "date": "2024-06-18", "time": "08:30", "location": "千岛湖", "participants": "儿子、老婆", "reminder": "提前查看路况", "notes": "从家里出发（滨江区江南大道3688号）"}}}, {"id": 4, "speaker": "user", "text": "那就帮我导航过去吧，洗个车再去上班。你这次导航有没有帮我避开拥堵的路段？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "正在为您规划前往车之洁的路线...已规划完成，根据您的习惯我已经帮您避开了高架路段，选择了地面道路，全程约5分钟，路况良好。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "start_navigation", "description": null, "arguments": {"destination": "车之洁 网商路", "route_preference": "避开高架"}}}, {"id": 5, "speaker": "user", "text": "对了，顺便跟你说一下，我明天周二上午9点要去萧山机场T3航站楼接我爸妈，他们坐CA1532航班从北京过来。你帮我记一下，到时候提前提醒我出发时间，算上路上和找停车位的时间。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "assistant", "text": "好的，我已经帮您记下了，明天周二上午9点去萧山机场T3航站楼接爸妈，CA1532航班从北京过来。到时候我会提前提醒您出发，并根据实时路况和机场停车情况，给您预留充足的时间。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "add_schedule", "description": null, "arguments": {"title": "萧山机场接爸妈", "date": "2024-06-18", "time": "09:00", "location": "萧山机场T3航站楼", "participants": "爸妈", "reminder": "提前提醒出发时间，预留路上和停车时间", "notes": "CA1532航班从北京飞来"}}}]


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
        - **时间**：必须使用 2024-06-18 08:27:18（明天） 作为事件发生的时间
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

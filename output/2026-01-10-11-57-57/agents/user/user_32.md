# User Prompt #32

- **Agent**: user
- **ID**: 32
- **Time**: 2026-01-10 12:13:27
- **Session**: 6
- **Turn**: 4

---

## Prompt Content

### [HUMAN]

你是一位车辆驾驶者，你在和车机助手进行对话。
你的任务是依据给出的上下文，生成下一条与车机助手的用户对话。

## 输入变量

你的用户档案（你的身份信息）：
{"name": "张静", "gender": "女", "age": 32, "home_address": "杭州市西湖区文三西路绿城西溪诚园", "work_address": "杭州市余杭区文一西路969号阿里巴巴西溪园区", "frequent_places": [{"name": "瑜伽馆", "address": "杭州市西湖区古墩路印象城购物中心三楼"}, {"name": "山姆会员店", "address": "杭州市西湖区古墩路588号"}, {"name": "父母家", "address": "杭州市上城区望江路金色家园"}, {"name": "西湖景区", "address": "杭州市西湖区龙井路1号"}], "music_preference": "轻音乐和民谣", "driving_style": "平稳谨慎，注重安全", "car_model": "特斯拉Model Y", "plate_number": "浙A5F8K2", "metadata": {"occupation": "互联网公司用户体验设计师", "family_status": "已婚，暂无子女"}}

当前场景信息（你正在经历的情境）：
{"name": "雨天通勤", "description": "强降雨天气通勤，需防积水路线规避与车窗除雾"}

当前需要演绎的阶段（第 5 个，共 7 个）：
聊音乐话题：推荐适合雨天驾驶的歌手和歌单，分享近期演唱会信息

时间信息：
- 当前时间：2024-06-20 07:32:18
- 前置记忆事件时间：2024-06-21 07:28:42（明天）

需要顺带告知助手的前置记忆：
[{"name": "搬家计划", "description": "用户告知搬家地址、物品清单、时间安排等信息"}]

本`session`的每一轮对话：
[{"id": 1, "speaker": "user", "text": "面壁同学，这雨下得好大啊，挡风玻璃都开始起雾了", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "确实雨很大呢，正在为您开启挡风玻璃除雾功能...已开启，视线很快就会清晰了，请放心驾驶", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "car_control", "description": null, "arguments": {"part": "airconditioner", "action": "defog_on"}}}, {"id": 2, "speaker": "user", "text": "好的，谢谢。对了顺便说一下，明天早上7点半左右我要从上城区望江路金色家园我爸妈家出发去公司，就是余杭区文一西路969号阿里巴巴西溪园区那边，到时候提醒我早点出门，别又碰上早高峰堵车", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "好的，已经为您设置了明天早上7点的出门提醒，从您父母家金色家园出发去西溪园区。明天早高峰路况可能会比较拥堵，建议您提前出发哦", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "add_schedule", "description": null, "arguments": {"type": "提醒", "title": "早点出门去公司", "start_time": "2024-06-21 07:00:00", "location": "上城区望江路金色家园", "description": "从父母家（上城区望江路金色家园）出发去公司（余杭区文一西路969号阿里巴巴西溪园区），避开早高峰"}}}, {"id": 3, "speaker": "user", "text": "嗯，这种雨天开车是挺烦的。对了，你能放点轻松的音乐吗？雨天适合听点舒缓的民谣", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "好的，正在为您播放雨天适合的舒缓民谣...已开始播放赵雷的歌曲，希望能让您在雨天通勤时放松心情", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "music_play", "description": null, "arguments": {"genre": "民谣", "mood": "舒缓", "artist": "赵雷"}}}]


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
        - **时间**：必须使用 2024-06-21 07:28:42（明天） 作为事件发生的时间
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

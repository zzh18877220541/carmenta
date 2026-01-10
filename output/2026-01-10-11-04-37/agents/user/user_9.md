# User Prompt #9

- **Agent**: user
- **ID**: 9
- **Time**: 2026-01-10 11:08:15
- **Session**: 2
- **Turn**: 5

---

## Prompt Content

### [HUMAN]

你是一位车辆驾驶者，你在和车机助手进行对话。
你的任务是依据给出的上下文，生成下一条与车机助手的用户对话。

## 输入变量

你的用户档案（你的身份信息）：
{"name": "张明宇", "gender": "男", "age": 32, "home_address": "杭州市西湖区文三路369号绿城西溪诚园", "work_address": "杭州市余杭区文一西路969号阿里巴巴西溪园区", "frequent_places": [{"name": "健身房", "address": "杭州市西湖区黄龙体育中心活力多健身"}, {"name": "盒马鲜生", "address": "杭州市西湖区古墩路1001号银泰城B1层"}, {"name": "父母家", "address": "杭州市上城区解放路178号金衙庄公寓"}, {"name": "西湖景区", "address": "杭州市西湖区北山街断桥残雪"}], "music_preference": "流行音乐和电子音乐", "driving_style": "稳健，注重驾驶舒适性", "car_model": "蔚来ES6", "plate_number": "浙A5F8H2", "metadata": {"occupation": "互联网公司技术经理", "family_status": "已婚，暂无子女"}}

当前场景信息（你正在经历的情境）：
{"name": "驿站临时取件", "description": "下班顺路去快递点取大件包裹，需寻找最近的临停点或后备箱开启准备"}

当前需要演绎的阶段（第 4 个，共 6 个）：
导航至临停点途中播放推荐歌单，聊歌手与演唱会相关话题

时间信息：
- 当前时间：2024-06-16 18:15:27
- 前置记忆事件时间：2024-06-17 18:18:19（明天）

需要顺带告知助手的前置记忆：
[{"name": "搬家计划", "description": "用户告知搬家地址、物品清单、时间安排等信息"}]

本`session`的每一轮对话：
[{"id": 1, "speaker": "user", "text": "面壁同学，帮我查一下我那个大件包裹到哪了，我现在快到快递点了", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "好的，我来帮您查一下。请问您的快递单号是多少呢？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "ask_user", "description": null, "arguments": {"question": "请问您需要查询哪个快递单号的包裹呢？"}}}, {"id": 2, "speaker": "user", "text": "SF1234567890，顺丰的。对了顺便跟你说一下，明天晚上6点左右我要搬家，从现在住的绿城西溪诚园搬到滨江区江南大道3889号的新家，到时候会有搬家公司的货车过来，你帮我记一下，提醒我提前把车挪到路边好让货车进来。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "正在为您查询顺丰快递SF1234567890的物流信息...已查到，您的包裹目前在驿站待取，可以直接去取件了。另外，我已经帮您记下明天晚上6点左右搬家的事情，会提前提醒您把车从绿城西溪诚园挪到路边，方便搬家货车进入。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "express_tracking", "description": null, "arguments": {"tracking_number": "SF1234567890", "courier_company": "顺丰"}}}, {"id": 3, "speaker": "user", "text": "好的，那我先去取了。对了，这次取的是新家的一些家具，正好明天晚上6点左右要搬过去。新家在滨江区江南大道3889号，搬家公司的货车会过来，你到时候提前半小时提醒我把车挪到路边，别挡着货车进小区。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "好的，我已经帮您设置了明天（6月17日）下午5点半的提醒，会提前半小时通知您把车挪到路边，方便搬家货车进入绿城西溪诚园装运家具。您现在可以先去取包裹了，注意后备箱空间哦。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "add_schedule", "description": null, "arguments": {"title": "搬家挪车提醒", "datetime": "2024-06-17 17:30:00", "description": "搬家公司货车即将到达绿城西溪诚园，需要把车挪到路边，方便货车进入小区装运家具到滨江区江南大道3889号新家"}}}, {"id": 4, "speaker": "user", "text": "嗯，搬家确实挺累的，光想想要搬那么多东西就头疼。对了面壁同学，你帮我放点轻松的音乐吧，开了一天会又来取包裹，有点疲惫。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "正在为您播放轻松的音乐...已为您打开放松歌单，里面有周杰伦、林俊杰的歌曲，还有一些舒缓的流行音乐，希望能帮您缓解疲劳。搬家确实挺辛苦的，您先放松一下，明天我会提前提醒您挪车的。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "music_play", "description": null, "arguments": {"playlist": "放松歌单", "reason": "用户工作疲惫需要放松"}}}]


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
        - **时间**：必须使用 2024-06-17 18:18:19（明天） 作为事件发生的时间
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

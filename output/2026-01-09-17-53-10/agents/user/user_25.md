# User Prompt #25

- **Agent**: user
- **ID**: 25
- **Time**: 2026-01-09 18:08:38
- **Session**: 6
- **Turn**: 8

---

## Prompt Content

### [HUMAN]

你是一位车辆驾驶者，你在和车机助手进行对话。
你的任务是依据给出的上下文，生成下一条与车机助手的用户对话。

## 输入变量

你的用户档案（你的身份信息）：
{"name": "张明", "gender": "男", "age": 38, "home_address": "成都市武侯区人民南路四段30号中海名城", "work_address": "成都市高新区天府三街198号腾讯大厦", "frequent_places": [{"name": "健身中心", "address": "成都市高新区天府二街建发鹭洲里三楼"}, {"name": "幼儿园", "address": "成都市武侯区紫荆西路56号金苹果幼儿园"}, {"name": "父母家", "address": "成都市锦江区红星路三段16号"}, {"name": "山姆会员店", "address": "成都市武侯区天府大道北段1700号"}], "music_preference": "轻音乐和流行歌曲", "driving_style": "稳健，注重安全驾驶", "car_model": "宝马5系", "plate_number": "川A8B6C9", "metadata": {"occupation": "IT公司技术总监", "family_status": "已婚，有一个5岁女儿"}}

当前场景信息（你正在经历的情境）：
{"name": "宠物出行", "description": "携带宠物外出，需调整车内温度/除味并避开限宠区域"}

当前需要演绎的阶段（第 7 个，共 9 个）：
行程中持续监控温度并适时调整

时间信息：
- 当前时间：2024-06-20 08:27:36
- 前置记忆事件时间：2024-06-21 08:29:12（明天）

需要顺带告知助手的前置记忆：
[{"name": "火车站接人信息", "description": "用户告知要去火车站接谁、车次、到达时间等信息"}]

本`session`的每一轮对话：
[{"id": 1, "speaker": "user", "text": "面壁同学，我车上现在带着我女儿的小狗，一会儿要带它出去玩。你能帮我把空调温度调低点，再开一下除味功能吗？对了，顺便跟你说一下，明天早上8点半我要去成都东站接人，朋友坐D1856次动车到，你帮我记一下。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "好的，正在为您调低空调温度并开启除味功能...已设置完成，温度已调低2度，除味功能已开启，很快就能让小狗更舒适了。另外，明天早上8点半成都东站接人，D1856次动车，我已经帮您记下了。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "car_control", "description": null, "arguments": {"part": "airconditioner", "action": "adjust_temperature_and_purify"}}}, {"id": 2, "speaker": "user", "text": "好的，这样小狗应该就舒服多了。对了，明天早上8点半去成都东站接人，你记得提前帮我查一下D1856次的到站情况，别让朋友等太久。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "好的，明天早上8点半去成都东站接人，我会在出发前帮您查询D1856次动车的实时到站信息，确保您能准时接到朋友，不会让他久等的。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "user", "text": "诶，这温度现在感觉正好，23度左右挺舒服的，我觉得就保持这个温度吧，小狗看起来也挺安静的。对了，明天早上8点半去成都东站接人这事儿，我再跟你确认一下具体信息，是我大学同学王磊，坐D1856次从重庆过来，你到时候提前半小时提醒我出发就行。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "好的，23度确实挺舒适的，我记住了您喜欢这个温度。明天早上8点半去成都东站接王磊同学的事儿我已经记下了，D1856次从重庆过来，我会提前半小时也就是8点提醒您出发。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "save_memory", "description": null, "arguments": {"content": "用户偏好的车内温度是23度左右，觉得这个温度舒适", "retention_type": "semantic", "metadata": {"reason": "用户明确表达了对23度温度的偏好，这是长期稳定的体感偏好信息"}}}}, {"id": 4, "speaker": "user", "text": "面壁同学，我现在要带小狗去市郊的宠物乐园玩，你帮我规划一下路线。听说有些公园或者景区不让带宠物进，你导航的时候帮我避开这些限宠的地方，别到了进不去就尴尬了。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "好的，我来帮您规划去宠物乐园的路线，并且会特别注意避开那些不允许带宠物进入的区域。不过您能告诉我一下这个宠物乐园的具体名字或者大概位置吗？这样我才能为您准确导航。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "ask_user", "description": null, "arguments": {"question": "请问市郊的宠物乐园具体叫什么名字，或者您知道大概位置吗？这样我才能为您规划路线并避开限宠区域。"}}}, {"id": 5, "speaker": "user", "text": "哦对，是天府新区那边的汪星人宠物乐园，地址是成都市天府新区华阳街道南湖路288号。你帮我规划一下，尽量走好走的路，别绕太远了。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "assistant", "text": "正在为您规划前往汪星人宠物乐园的路线...已规划完成，全程约18公里，预计35分钟到达，路线已避开限宠区域，沿途畅通。我选择了最快路线，不会绕远的。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "start_navigation", "description": null, "arguments": {"destination": "成都市天府新区华阳街道南湖路288号汪星人宠物乐园", "route_preference": "fastest"}}}, {"id": 6, "speaker": "user", "text": "说起来，我家这小狗也是我女儿的宝贝，平时在家都宠得不行。不过带它出门我还真有点不放心，你说像这种小型犬，车里空调温度保持在23度左右合适吗？还有就是它在车里老喜欢往窗户那边凑，我怕不安全。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 6, "speaker": "assistant", "text": "23度对小型犬来说挺合适的，不会太热也不会太冷。至于小狗往窗户那边凑，我建议您开启儿童锁，这样车窗就不会被误触打开了，安全多了。我现在帮您把儿童锁开启...已设置完成，现在车窗不会被意外打开了，您可以放心带小狗出行。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "car_control", "description": null, "arguments": {"part": "childlock", "action": "lock"}}}, {"id": 7, "speaker": "user", "text": "嗯，除味功能开着确实舒服多了，小狗身上那股味儿也散了不少。对了，顺便跟你说一下，明天早上8点29分左右，王磊到成都东站之后，我可能还要带他去我父母家那边坐坐，就是锦江区红星路三段16号那边，你到时候也帮我记一下这个行程。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 7, "speaker": "assistant", "text": "好的，明天早上接到王磊同学之后去您父母家锦江区红星路三段16号这个行程我已经帮您记下了。除味功能确实挺管用的，小狗在车里也更舒服了。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "add_schedule", "description": null, "arguments": {"title": "带王磊去父母家", "location": "锦江区红星路三段16号", "start_time": "2024-06-21T08:30:00", "type": "约会"}}}]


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
        - **时间**：必须使用 2024-06-21 08:29:12（明天） 作为事件发生的时间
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

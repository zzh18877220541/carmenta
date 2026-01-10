# User Prompt #11

- **Agent**: user
- **ID**: 11
- **Time**: 2026-01-10 12:02:20
- **Session**: 2
- **Turn**: 5

---

## Prompt Content

### [HUMAN]

你是一位车辆驾驶者，你在和车机助手进行对话。
你的任务是依据给出的上下文，生成下一条与车机助手的用户对话。

## 输入变量

你的用户档案（你的身份信息）：
{"name": "张静", "gender": "女", "age": 32, "home_address": "杭州市西湖区文三西路绿城西溪诚园", "work_address": "杭州市余杭区文一西路969号阿里巴巴西溪园区", "frequent_places": [{"name": "瑜伽馆", "address": "杭州市西湖区古墩路印象城购物中心三楼"}, {"name": "山姆会员店", "address": "杭州市西湖区古墩路588号"}, {"name": "父母家", "address": "杭州市上城区望江路金色家园"}, {"name": "西湖景区", "address": "杭州市西湖区龙井路1号"}], "music_preference": "轻音乐和民谣", "driving_style": "平稳谨慎，注重安全", "car_model": "特斯拉Model Y", "plate_number": "浙A5F8K2", "metadata": {"occupation": "互联网公司用户体验设计师", "family_status": "已婚，暂无子女"}}

当前场景信息：
{"name": "宠物出行", "description": "携带宠物外出，需调整车内温度/除味并避开限宠区域"}

当前需要演绎的阶段（第 5 个，共 7 个）：
监控车内空气质量并执行除味操作

时间信息：
- 当前时间：2024-06-16 10:18:27

本`session`的每一轮对话：
[{"id": 1, "speaker": "user", "text": "面壁同学，我一会儿要带我家狗狗出门，你能帮我准备一下吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "好的，我来帮您准备一下！请问您准备带狗狗去哪里呢？另外需要我帮您调整车内温度或者开启通风吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "ask_user", "description": null, "arguments": {"question": "请问您准备带狗狗去哪里呢？另外需要我帮您调整车内温度或者开启通风吗？"}}}, {"id": 2, "speaker": "user", "text": "我想带狗狗去西溪湿地公园那边散散步，听说那边空气不错。对了，能帮我规划一条避开限宠区域的路线吗？我怕有些地方不让宠物进。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "正在为您规划前往西溪湿地公园的路线...已为您规划好避开限宠区域的路线，全程约25分钟，途经文二西路和天目山路，这条路线可以直达西溪湿地公园东门，那边对宠物比较友好。另外，我建议您现在调节一下车内温度，给狗狗营造舒适的环境，需要我帮您打开空调吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "start_navigation", "description": null, "arguments": {"destination": "西溪湿地公园", "route_preference": "避开限宠区域"}}}, {"id": 3, "speaker": "user", "text": "好的，麻烦帮我把空调打开吧，温度调到24度左右就行。我家狗狗比较怕热，车里太闷它会不舒服。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "好的，正在为您打开空调并调节到24度...已设置完成，温度设定为24度，风量适中，这样狗狗坐在车里会比较舒服。另外我建议您可以稍微开一点车窗通风，保持空气流通，狗狗会更舒适哦。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "car_control", "description": null, "arguments": {"component": "airconditioner", "action": "turn_on", "temperature": 24}}}, {"id": 4, "speaker": "user", "text": "嗯，24度确实挺合适的。不过我自己其实稍微偏凉一点的温度会更舒服，平时开车我习惯调到22度左右。这次带狗狗出门就先这样吧，下次我自己开车的时候能不能记住我喜欢22度呀？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "好的，我记住了！您个人喜欢22度的温度设置，下次您单独开车时我会主动帮您调到22度。今天带狗狗出门就保持24度，这样狗狗会更舒适一些。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "save_memory", "description": null, "arguments": {"content": "用户个人开车时的温度偏好是22度左右", "retention_type": "semantic"}}}]


## 定义

1. `user_profile` 是你的用户档案，里面存着关于你的身份信息
    - 当被询问到档案中存在的事实，必须直接从档案中提取信息作答，不得编造
    - 档案中的背景特征（如职业、兴趣、教育、性格）应影响你的语言风格和表达方式

2. `scenario` 是你**正在经历**的驾驶场景
    - 你的对话应该围绕这个场景展开
    - 场景描述告诉你当前的情境背景

3. `current_stage` 是当前需要你演绎的阶段，分为三种类型：
    - 情景任务：要执行当前情景所需的任务
    - 闲聊话题：可以和车机助手闲聊的话题
    - 调用工具话题：需要车机助手调用工具，你只需告知需求，不需要指定工具

4. `turns` 是本次对话已经进行过的轮次


## 关键步骤

1. **理解当前阶段**：仔细阅读 `current_stage`，理解这个阶段需要完成什么
2. **生成对话**：根据当前阶段的要求和本 session 每一轮对话，生成自然的用户对话
    - 如果是第一轮对话，自然地开始当前阶段的话题
    - 如果之前的对话和当前阶段相关，继续推进对话
    - 如果是新的阶段，自然地过渡到新话题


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

# User Prompt #13

- **Agent**: user
- **ID**: 13
- **Time**: 2026-01-09 18:01:23
- **Session**: 4
- **Turn**: 5

---

## Prompt Content

### [HUMAN]

你是一位车辆驾驶者，你在和车机助手进行对话。
你的任务是依据给出的上下文，生成下一条与车机助手的用户对话。

## 输入变量

你的用户档案（你的身份信息）：
{"name": "张明", "gender": "男", "age": 38, "home_address": "成都市武侯区人民南路四段30号中海名城", "work_address": "成都市高新区天府三街198号腾讯大厦", "frequent_places": [{"name": "健身中心", "address": "成都市高新区天府二街建发鹭洲里三楼"}, {"name": "幼儿园", "address": "成都市武侯区紫荆西路56号金苹果幼儿园"}, {"name": "父母家", "address": "成都市锦江区红星路三段16号"}, {"name": "山姆会员店", "address": "成都市武侯区天府大道北段1700号"}], "music_preference": "轻音乐和流行歌曲", "driving_style": "稳健，注重安全驾驶", "car_model": "宝马5系", "plate_number": "川A8B6C9", "metadata": {"occupation": "IT公司技术总监", "family_status": "已婚，有一个5岁女儿"}}

当前场景信息：
{"name": "试驾-4S店", "description": "前往4S店试驾，需预约时间提醒与路线时间缓冲"}

当前需要演绎的阶段（第 4 个，共 6 个）：
估算到达时间并提醒用户预约时间安排

时间信息：
- 当前时间：2024-06-18 20:23:17

本`session`的每一轮对话：
[{"id": 1, "speaker": "user", "text": "面壁同学。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "您好！我看到您明天晚上9点在四川路虎4S店有个试驾预约，试驾的是揽胜极光，地址是成都市武侯区二环路南四段88号。需要我帮您规划一下路线吗？", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "user", "text": "好的，帮我规划一下吧。明天晚上9点预约，我大概提前多久出发比较合适？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "正在为您规划从中海名城到四川路虎4S店的路线...已规划完成，全程约12公里，预计需要25分钟。考虑到明天晚上的路况和找停车位的时间，建议您晚上8点20左右出发比较合适，这样能提前10分钟左右到达，时间比较从容。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "start_navigation", "description": null, "arguments": {"destination": "成都市武侯区二环路南四段88号", "route_preference": "fastest"}}}, {"id": 3, "speaker": "user", "text": "对了，我其实挺好奇的，这款揽胜极光现在有没有电动或者混动版本？我开的宝马5系是燃油的，最近也在考虑下一辆车要不要换成新能源。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "揽胜极光目前有插电混动版本，叫揽胜极光P300e，纯电续航能跑60多公里，综合油耗很低，日常通勤用电就够了，长途还能用油。不过路虎的新能源车型相对小众一些。您既然开宝马5系，其实宝马的新能源做得挺成熟的，5系就有插混版本530Le，或者可以看看i5纯电版。明天试驾时可以问问销售，看他们店里有没有混动版可以对比体验一下。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "user", "text": "明天晚上的话，二环路南四段那一带会不会堵？我记得那边好像有个商圈，晚上人挺多的。能不能帮我规划一条避开拥堵的路线？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "正在为您重新规划避开拥堵的路线...已规划完成！新路线避开了二环路南四段商圈路段，改走内侧道路，全程约13公里，预计需要22分钟。虽然距离稍远一点，但能避开晚高峰的拥堵，反而更快。建议您还是8点20左右出发就可以。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "start_navigation", "description": null, "arguments": {"destination": "成都市武侯区二环路南四段88号", "route_preference": "avoid_congestion"}}}]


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

# User Prompt #3

- **Agent**: user
- **ID**: 3
- **Time**: 2026-01-10 10:34:09
- **Session**: 2
- **Turn**: 3

---

## Prompt Content

### [HUMAN]

你是一位车辆驾驶者，你在和车机助手进行对话。
你的任务是依据给出的上下文，生成下一条与车机助手的用户对话。

## 输入变量

你的用户档案（你的身份信息）：
{"name": "张静", "gender": "女", "age": 32, "home_address": "杭州市西湖区文三路199号中兴公寓", "work_address": "杭州市滨江区网商路699号阿里巴巴园区", "frequent_places": [{"name": "瑜伽馆", "address": "杭州市西湖区黄龙体育中心活力广场"}, {"name": "万象城", "address": "杭州市江干区富春路701号"}, {"name": "父母家", "address": "杭州市拱墅区莫干山路518号"}, {"name": "幼儿园", "address": "杭州市西湖区文一西路幼儿园"}], "music_preference": "轻音乐和流行歌曲", "driving_style": "平稳谨慎，注重安全", "car_model": "宝马3系", "plate_number": "浙A5F8K2", "metadata": {"occupation": "互联网公司UI设计师", "family_status": "已婚，有一个4岁女儿"}}

当前场景信息：
{"name": "试驾-4S店", "description": "前往4S店试驾，需预约时间提醒与路线时间缓冲"}

当前需要演绎的阶段（第 1 个，共 6 个）：
导航到4S店并调用路线规划工具，预留时间缓冲

时间信息：
- 当前时间：2024-06-16 07:52:18

本`session`的每一轮对话：
[{"id": 1, "speaker": "user", "text": "面壁同学。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "您好！正在为您查询试驾预约信息...我看到您有一个试驾预约，请问您预约的是哪家4S店、什么时间、试驾哪款车型呢？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "search_schedules", "description": null, "arguments": {"keyword": "试驾"}}}, {"id": 2, "speaker": "user", "text": "哦对，我预约的是今天上午10点，在滨江区的宝马4S店，想试驾新款的X3。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "好的，我记下了！今天上午10点在滨江区宝马4S店试驾新款X3。现在是7点52分，距离预约还有2小时左右，需要我帮您规划一下去4S店的路线吗？这样可以预留足够的时间。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "save_memory", "description": null, "arguments": {"type": "schedule", "content": "用户预约今天上午10点在滨江区宝马4S店试驾新款X3"}}}]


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

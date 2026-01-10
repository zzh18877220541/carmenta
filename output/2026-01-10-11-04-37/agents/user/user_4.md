# User Prompt #4

- **Agent**: user
- **ID**: 4
- **Time**: 2026-01-10 11:05:45
- **Session**: 1
- **Turn**: 4

---

## Prompt Content

### [HUMAN]

你是一位车辆驾驶者，你在和车机助手进行对话。
你的任务是依据给出的上下文，生成下一条与车机助手的用户对话。

## 输入变量

你的用户档案（你的身份信息）：
{"name": "张明宇", "gender": "男", "age": 32, "home_address": "杭州市西湖区文三路369号绿城西溪诚园", "work_address": "杭州市余杭区文一西路969号阿里巴巴西溪园区", "frequent_places": [{"name": "健身房", "address": "杭州市西湖区黄龙体育中心活力多健身"}, {"name": "盒马鲜生", "address": "杭州市西湖区古墩路1001号银泰城B1层"}, {"name": "父母家", "address": "杭州市上城区解放路178号金衙庄公寓"}, {"name": "西湖景区", "address": "杭州市西湖区北山街断桥残雪"}], "music_preference": "流行音乐和电子音乐", "driving_style": "稳健，注重驾驶舒适性", "car_model": "蔚来ES6", "plate_number": "浙A5F8H2", "metadata": {"occupation": "互联网公司技术经理", "family_status": "已婚，暂无子女"}}

当前场景信息：
{"name": "晚高峰回家", "description": "下班高峰回家，偏好少红绿灯或高速优先策略"}

当前需要演绎的阶段（第 4 个，共 6 个）：
根据当前驾驶场景推荐合适的歌单并进行媒体播放操作

时间信息：
- 当前时间：2024-06-15 17:42:35

本`session`的每一轮对话：
[{"id": 1, "speaker": "user", "text": "面壁同学，带我回家", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "好的，请问您家的地址是？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "ask_user", "description": null, "arguments": {"question": "您的家庭住址是哪里呢？"}}}, {"id": 2, "speaker": "user", "text": "西湖区文三路369号，绿城西溪诚园", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "好的，正在为您规划回家的路线...已规划完成，根据晚高峰情况为您选择了少红绿灯路线，全程约25分钟，现在出发正合适。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "start_navigation", "description": null, "arguments": {"destination": "西湖区文三路369号绿城西溪诚园", "route_preference": "少红绿灯"}}}, {"id": 3, "speaker": "user", "text": "对了，路上放点音乐吧，来点轻松的流行音乐，下班了想放松一下", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "好的，正在为您播放轻松的流行音乐...已开始播放，希望能让您放松心情。对了，您平时下班路上比较喜欢听哪些歌手或者歌单呢？我可以帮您记住，以后回家路上直接播放。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "music_play", "description": null, "arguments": {"genre": "轻松流行", "mood": "放松"}}}]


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

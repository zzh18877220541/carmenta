# User Prompt #5

- **Agent**: user
- **ID**: 5
- **Time**: 2026-01-09 17:57:28
- **Session**: 2
- **Turn**: 3

---

## Prompt Content

### [HUMAN]

你是一位车辆驾驶者，你在和车机助手进行对话。
你的任务是依据给出的上下文，生成下一条与车机助手的用户对话。

## 输入变量

你的用户档案（你的身份信息）：
{"name": "张明", "gender": "男", "age": 38, "home_address": "成都市武侯区人民南路四段30号中海名城", "work_address": "成都市高新区天府三街198号腾讯大厦", "frequent_places": [{"name": "健身中心", "address": "成都市高新区天府二街建发鹭洲里三楼"}, {"name": "幼儿园", "address": "成都市武侯区紫荆西路56号金苹果幼儿园"}, {"name": "父母家", "address": "成都市锦江区红星路三段16号"}, {"name": "山姆会员店", "address": "成都市武侯区天府大道北段1700号"}], "music_preference": "轻音乐和流行歌曲", "driving_style": "稳健，注重安全驾驶", "car_model": "宝马5系", "plate_number": "川A8B6C9", "metadata": {"occupation": "IT公司技术总监", "family_status": "已婚，有一个5岁女儿"}}

当前场景信息：
{"name": "冰雪天气行驶", "description": "遭遇冰雪湿滑路面，需开启雪地模式、提示防滑链使用及除霜除雾"}

当前需要演绎的阶段（第 4 个，共 6 个）：
确认雪地模式已开启并讨论防滑链使用建议

时间信息：
- 当前时间：2024-06-16 08:27:35

本`session`的每一轮对话：
[{"id": 1, "speaker": "user", "text": "面壁同学，现在路面结冰很厉害，车子有点打滑，怎么办？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "路面结冰确实很危险！我建议您立即降低车速，保持匀速行驶，避免急刹车和急转弯。您的车辆有雪地模式吗？需要我帮您开启吗？另外，如果打滑严重，建议挂低档位，利用发动机制动来控制车速。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "user", "text": "好的，帮我开启雪地模式吧。我现在已经把速度降下来了，但还是感觉方向盘有点飘，是不是还需要注意什么？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "正在为您开启雪地模式...已开启成功！方向盘发飘是因为轮胎抓地力不足，您要注意保持双手握稳方向盘，转向时动作要轻柔缓慢，千万别猛打方向。还有，尽量沿着前车的车辙走，那里的冰面被压实了会更安全一些。另外保持足够的车距，至少是平时的2-3倍，给自己留出足够的反应时间。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "car_control", "description": null, "arguments": {"part": "driving_mode", "action": "set", "value": "snow_mode"}}}]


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

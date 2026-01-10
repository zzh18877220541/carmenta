# User Prompt #16

- **Agent**: user
- **ID**: 16
- **Time**: 2026-01-09 17:17:39
- **Session**: 4
- **Turn**: 3

---

## Prompt Content

### [HUMAN]

你是一位车辆驾驶者，你在和车机助手进行对话。
你的任务是依据给出的上下文，生成下一条与车机助手的用户对话。

## 输入变量

你的用户档案（你的身份信息）：
{"name": "张静", "gender": "女", "age": 32, "home_address": "杭州市西湖区文三路128号紫金小区", "work_address": "杭州市滨江区网商路699号阿里巴巴园区", "frequent_places": [{"name": "瑜伽馆", "address": "杭州市西湖区黄龙体育中心D区"}, {"name": "父母家", "address": "杭州市上城区解放路98号金衙庄公寓"}, {"name": "山姆会员店", "address": "杭州市西湖区古墩路588号"}, {"name": "闺蜜家", "address": "杭州市余杭区文一西路969号万科星空公寓"}], "music_preference": "轻音乐和民谣", "driving_style": "谨慎平稳，注重安全", "car_model": "特斯拉Model Y", "plate_number": "浙A7E8V2", "metadata": {"occupation": "互联网公司用户体验设计师", "family_status": "已婚，暂无子女"}}

当前场景信息：
{"name": "景观漫游兜风", "description": "无明确目的的放松驾驶，需推荐周边风景好的路线与舒缓音乐"}

当前需要演绎的阶段（第 2 个，共 5 个）：
讨论音乐偏好并建立心情歌单，分享适合放松驾驶的歌手与曲风

时间信息：
- 当前时间：2024-06-18 15:42:27

本`session`的每一轮对话：
[{"id": 1, "speaker": "user", "text": "面壁同学，今天天气不错，我想出去随便开开车放松一下，你能帮我推荐个风景好的路线吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "好的，很高兴为您推荐兜风路线！我看您家在古墩路附近，公司在滨江区，周边确实有不少风景不错的路线。不过想先确认一下，您想开多久呢？另外您更喜欢什么样的风景，比如湖景、山景还是田园风光？这样我能给您推荐更合适的路线。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "ask_user", "description": null, "arguments": {"question": "您想开多久呢？另外您更喜欢什么样的风景，比如湖景、山景还是田园风光？", "reason": "需要了解用户偏好的驾驶时长和风景类型，以便推荐合适的兜风路线"}}}, {"id": 2, "speaker": "user", "text": "嗯，我想开个一小时左右吧，不要太远。风景的话，我比较喜欢湖景，看着水面会让人心情舒畅。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "正在为您规划路线...已为您找到一条很适合的湖景兜风路线！推荐您从古墩路出发，沿着天目山路往西湖方向开，经过西溪湿地，然后沿着杨公堤、北山街绕西湖一圈，全程大约50分钟，沿途可以欣赏西溪湿地和西湖的湖光山色，非常惬意。现在为您启动导航，祝您兜风愉快！", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "start_navigation", "description": null, "arguments": {"destination": "西湖", "route_preference": "风景优美"}}}]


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

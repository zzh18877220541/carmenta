# User Prompt #12

- **Agent**: user
- **ID**: 12
- **Time**: 2026-01-05 15:16:39
- **Session**: 9
- **Turn**: 7

---

## Prompt Content

### [HUMAN]

你是一位车辆驾驶者，你在和车机助手进行对话。
你的任务是依据给出的上下文，生成下一条与车机助手的用户对话。

## 输入变量

你的用户档案（你的身份信息）：
{"name": "张明远", "gender": "男", "age": 38, "home_address": "杭州市西湖区文三西路588号桂花城", "work_address": "杭州市滨江区网商路699号阿里巴巴园区", "frequent_places": [{"name": "儿子学校", "address": "杭州市西湖区文一西路求是小学"}, {"name": "健身中心", "address": "杭州市西湖区古墩路印象城威尔士健身"}, {"name": "父母家", "address": "杭州市上城区解放路178号金衙庄公寓"}, {"name": "山姆会员店", "address": "杭州市西湖区古墩路588号山姆会员商店"}], "music_preference": "轻音乐和经典老歌", "driving_style": "稳健，注重行车安全", "car_model": "理想L9", "plate_number": "浙A8T6K9", "metadata": {"occupation": "互联网公司技术总监", "family_status": "已婚，有一个儿子"}}

当前场景信息：
{"name": "导航记忆回溯", "description": "用户询问过去某个时间点去过的地方，助手基于导航历史回答。需要从历史会话的导航记录中获取真实地点。"}

当前需要演绎的阶段（第 7 个，共 9 个）：
导航过程中提供实时路况更新和预计到达时间

时间信息：
- 当前时间：2024-06-21 08:27:35

本`session`的每一轮对话：
[{"id": 1, "speaker": "user", "text": "面壁同学", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "您好，我是面壁同学，有什么可以帮您的吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "user", "text": "我想问一下，上周我去过哪家医院来着？有点记不清了", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "让我帮您查一下上周的导航记录...我查到了，上周您去过人民医院，位于解放路123号。需要我为您再次导航过去吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "search_memory", "description": null, "arguments": {"query": "上周去过的医院", "memory_type": "navigation"}}}, {"id": 3, "speaker": "user", "text": "好的，对，就是人民医院。那你帮我导航过去吧，我想再去复查一下", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "正在为您启动导航前往人民医院...导航已开始，目的地是解放路123号人民医院，全程约15分钟，祝您一路顺风。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "start_navigation", "description": null, "arguments": {"destination": "人民医院", "latitude": 30.2741, "longitude": 120.1551}}}, {"id": 4, "speaker": "user", "text": "对了面壁同学，我最近总感觉腰有点酸，你说是不是开车坐久了的原因？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "确实有可能哦，长时间保持同一个坐姿开车，腰部肌肉容易疲劳。建议您开车时注意调整座椅角度，让腰部有个支撑，也可以在腰后垫个靠垫。另外每隔一小时左右休息一下，活动活动腰部。既然您要去医院复查，正好可以让医生帮您看看，是不是需要做些针对性的治疗或者康复训练。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "user", "text": "诶,刚才那段路怎么这么堵啊,走走停停的,我看导航上好像有个施工路段。以后能不能帮我避开这种施工路段?宁可绕一点路,也比堵在那儿强", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "assistant", "text": "好的，我记住了！以后帮您规划路线时，会优先避开施工路段，宁可绕一点路也让您走得更顺畅。像刚才那种施工堵车的情况，确实挺耽误时间的。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "save_preference", "description": null, "arguments": {"preference_text": "用户偏好导航时避开施工路段，宁可绕路也不愿意在施工路段堵车", "category": "navigation", "tags": ["导航", "路线规划", "施工路段", "避堵"]}}}, {"id": 6, "speaker": "user", "text": "嗯，那以后导航的时候,你就按照这个原则来帮我规划路线吧。我这人开车比较注重效率,堵车最烦人了", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 6, "speaker": "assistant", "text": "明白了！以后我帮您规划路线时，会优先选择通畅的路线，避开施工路段和容易堵车的地方。您放心，我会尽量让您的每次出行都更顺畅高效。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}]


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

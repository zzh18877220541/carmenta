# User Prompt #13

- **Agent**: user
- **ID**: 13
- **Time**: 2026-01-05 12:18:13
- **Session**: 9
- **Turn**: 8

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

当前需要演绎的阶段（第 5 个，共 7 个）：
确认路线已避开用户指定路况类型并继续导航

时间信息：
- 当前时间：2024-06-16 08:23:17

本`session`的每一轮对话：
[{"id": 1, "speaker": "user", "text": "面壁同学", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "您好，我在，请问有什么可以帮您？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "user", "text": "我想问一下，昨天我去公园是导航到哪儿的？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "正在为您查找昨天去公园的导航记录...查询到了，您记错时间了，实际上是前天（6月14日）导航去的翠湖公园，不是昨天哦。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "search_memory", "description": null, "arguments": {"query": "2024-06-15 公园 导航", "top_k": 5}}}, {"id": 3, "speaker": "user", "text": "对对对，是前天，我记岔了。那你再帮我导航一次翠湖公园吧，我想再去一趟。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "正在为您规划前往翠湖公园的路线...已规划完成，全程约12公里，预计25分钟到达，现在为您开始导航。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "start_navigation", "description": null, "arguments": {"destination": "翠湖公园", "latitude": 25.0453, "longitude": 102.7075}}}, {"id": 4, "speaker": "user", "text": "对了，我看最近科技圈挺热闹的，有什么新品发布或者行业动态吗？我平时工作太忙，都没怎么关注。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "最近科技圈确实挺热闹的！苹果刚发布了Vision Pro的国行版本，还有华为的Mate 60系列回归5G引起了不少关注。另外AI领域动作也很大，OpenAI推出了GPT-4的多模态升级，国内像百度、阿里也都在加速大模型的商业化落地。对了，新能源汽车这块，小米SU7最近交付量也在稳步提升。您对哪方面比较感兴趣呢？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "user", "text": "我对AI大模型这块比较关注，毕竟跟我们做技术的关系比较大。你刚说的GPT-4多模态升级，具体有哪些新功能？另外国内这些大模型落地情况怎么样？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "assistant", "text": "GPT-4的多模态升级主要是增强了图像理解能力，现在可以直接分析图片、图表，甚至能看懂复杂的设计图和代码截图，还能生成更精准的图像描述。另外语音交互也更自然了，支持实时对话打断。\n\n国内大模型落地这块进展挺快的，百度的文心一言已经接入了搜索、地图、网盘等产品；阿里的通义千问在电商客服和企业办公场景用得比较多；还有讯飞星火在教育和医疗领域也有不少应用案例。不过说实话，真正大规模商业化还在探索阶段，主要还是toB端为主，toC端的杀手级应用还没完全跑出来。您公司有在考虑接入大模型吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 6, "speaker": "user", "text": "哎呀，这什么路啊，又堵上了！这条路怎么老是有大货车，走得还慢，真烦人。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 6, "speaker": "assistant", "text": "我理解您的感受，大货车确实会影响行车速度。我可以为您设置导航偏好，以后规划路线时尽量避开大货车较多的路段，您看可以吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "save_preference", "description": null, "arguments": {"preference_text": "用户不喜欢有大货车的路段，觉得大货车走得慢很烦人", "category": "driving", "tags": ["导航", "路况偏好", "大货车", "避让"]}}}, {"id": 7, "speaker": "user", "text": "行，那以后就帮我避开这些大货车多的路，每次遇到都得跟着慢慢磨，太耽误时间了。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 7, "speaker": "assistant", "text": "好的，已经为您记住了这个偏好。以后规划路线时，我会优先选择大货车较少的路段，帮您节省时间，避免跟车慢行的困扰。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}]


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

# User Prompt #6

- **Agent**: user
- **ID**: 6
- **Time**: 2026-01-05 16:53:53
- **Session**: 8
- **Turn**: 6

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

当前需要演绎的阶段（第 4 个，共 6 个）：
导航过程中关注路况变化，及时调整路线避开拥堵区域

时间信息：
- 当前时间：2024-06-20 08:35:42

本`session`的每一轮对话：
[{"id": 1, "speaker": "user", "text": "面壁同学,大前天我去过一家宠物店,帮我导航过去", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "好的，正在为您导航到城西宠物乐园...已为您规划好路线，目的地是西溪路288号的城西宠物乐园，全程预计15分钟。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "start_navigation", "description": null, "arguments": {"destination": "城西宠物乐园", "latitude": 30.2794, "longitude": 120.0794}}}, {"id": 2, "speaker": "user", "text": "对了,路线里能不能避开古墩路那一段?上次堵得太厉害了", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "好的，我记得您之前说过古墩路堵车严重，正在为您重新规划避开古墩路的路线...已为您规划好新路线，避开了古墩路，改走天目山路转紫金港路，预计16分钟到达，路况良好。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "path_planning", "description": null, "arguments": {"start_latitude": 30.2747, "start_longitude": 120.1551, "end_latitude": 30.2794, "end_longitude": 120.0794, "avoid_roads": ["古墩路"]}}}, {"id": 3, "speaker": "user", "text": "哈哈,说起来我儿子最近天天缠着我要养只金毛,上次去那家店就是想先了解了解情况。你说这大型犬在城里养会不会太麻烦?", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "金毛确实是很温顺的大型犬，特别适合有孩子的家庭。不过在城里养确实要考虑几个问题：一是活动空间，金毛需要比较大的运动量，每天至少要遛一两个小时；二是掉毛比较厉害，换毛季家里会到处都是毛；三是要办犬证，大型犬管理会严格一些。您家里空间够大吗？平时有时间带它出去运动吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "user", "text": "空间倒是够,我们家130多平,儿子房间也大。主要是时间问题,我平时工作挺忙的,早上送完孩子就得赶去公司,晚上也经常加班。不过我老婆倒是时间比较灵活,她说可以帮忙遛狗。你觉得这样安排行吗?", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "那挺好的，有人帮忙分担就没问题。金毛其实挺好养的，就是要注意几点：一是每天至少要遛一个小时以上，让它有足够的运动量，不然在家会拆家；二是要从小训练好习惯，金毛虽然温顺但力气大，得教会它不扑人、不乱叫；三是定期驱虫和打疫苗，这个很重要。对了，您家小区允许养大型犬吗？有些小区物业管得比较严。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "user", "text": "小区物业倒是没问题,我们桂花城管得不算严,只要办了犬证、打了疫苗就行。我主要是担心掉毛的问题,上次去那家宠物店老板说金毛一年要换两次毛,家里会毛发满天飞。你觉得有什么好办法能减少掉毛吗?", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "assistant", "text": "掉毛确实是个问题，不过有几个办法可以缓解：首先是每天梳毛，换毛季最好早晚各梳一次，能梳掉很多浮毛；其次可以给它吃点美毛的狗粮，补充卵磷脂和鱼油，能减少掉毛；还有就是定期洗澡，一个月两到三次，洗完用吹水机吹干，能带走很多死毛。另外家里可以备个扫地机器人，每天自动清理，会轻松很多。对了，您上次去城西宠物乐园，老板有没有推荐什么好用的梳子或者美毛产品？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}]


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

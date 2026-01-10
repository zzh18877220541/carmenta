# User Prompt #17

- **Agent**: user
- **ID**: 17
- **Time**: 2026-01-05 16:59:33
- **Session**: 10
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
行驶过程中关注路线指引和预计到达时间

时间信息：
- 当前时间：2024-06-22 08:17:32

本`session`的每一轮对话：
[{"id": 1, "speaker": "user", "text": "面壁同学，我昨天去过哪个充电站来着?能帮我导航过去吗?", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "正在为您查询导航记录...根据记录，您说的是昨天，但实际上是上周六（6月15日）去的国家电网充电站，这个是您要去的地方吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "sqlite_read_query_faceid", "description": null, "arguments": {"query": "SELECT l.name, l.latitude, l.longitude, pll.visit_time FROM person_location_links pll JOIN locations l ON pll.poi_id = l.poi_id WHERE pll.person_id = :FACE_ID AND l.category = '充电站' ORDER BY pll.visit_time DESC LIMIT 5"}}}, {"id": 2, "speaker": "user", "text": "对对对，就是那个国家电网充电站！麻烦导航过去吧。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "好的，正在为您启动导航前往国家电网充电站...导航已开启，全程约15公里，预计25分钟到达，路况良好。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "start_navigation", "description": null, "arguments": {"destination": "国家电网充电站", "latitude": 30.2993, "longitude": 120.0553}}}, {"id": 3, "speaker": "user", "text": "这个充电站的快充速度还挺快的，上次充满好像只用了40多分钟。不过周末人多的时候要排队，这次周六去应该会好一些吧？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "是的，这个充电站的120kW快充桩确实挺给力的。不过您说得对，周末人流量会大一些。今天是周六早上8点多，现在去应该还好，避开了高峰期。建议您到了之后如果看到有空位就直接充，别等到中午人多的时候。对了，您现在电量还剩多少？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "user", "text": "还剩30%多一点吧，续航显示还有150公里左右。我一般习惯低于30%就去充电，不太敢让它掉到太低。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "您这个充电习惯挺好的，30%就去充电是比较合理的策略。电池在20%-80%之间充电对电池寿命最好，而且也不用担心续航焦虑。像您这样保持30%以上的电量，既能保护电池，也有足够的应急里程。到了充电站充到80%左右就可以了，既快又省时间。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "user", "text": "大概还有多久能到？我看导航上好像前面有点堵车。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "assistant", "text": "正在查询当前导航状态...根据实时路况，前方文一西路段有轻微拥堵，预计会延迟3-5分钟。不过整体影响不大，预计还需要20分钟左右到达充电站。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "get_system_status", "description": null, "arguments": {"item": "navigation_status"}}}]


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

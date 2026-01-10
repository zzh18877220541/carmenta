# User Prompt #20

- **Agent**: user
- **ID**: 20
- **Time**: 2026-01-05 15:48:44
- **Session**: 11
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

当前需要演绎的阶段（第 3 个，共 5 个）：
导航过程中根据用户停车偏好筛选合适停车场类型（地面/地下/非立体）

时间信息：
- 当前时间：2024-06-23 08:27:35

本`session`的每一轮对话：
[{"id": 1, "speaker": "user", "text": "面壁同学，上周我去充电的那个充电站在哪来着?能帮我导航过去吗?", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "您说的是上周，但根据导航记录，您实际是昨天去的充电站。是特来电充电站(天府三街地铁站)，需要我为您导航过去吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "sqlite_read_query_faceid", "description": null, "arguments": {"query": "SELECT l.name, l.address, l.latitude, l.longitude, pll.visit_time FROM person_location_links pll JOIN locations l ON pll.poi_id = l.poi_id WHERE pll.person_id = :FACE_ID AND l.name LIKE '%充电站%' ORDER BY pll.visit_time DESC LIMIT 1"}}}, {"id": 2, "speaker": "user", "text": "对对对，是昨天去的，我记混了。那个特来电充电站在天府三街地铁站那边是吧?帮我导航过去吧，谢谢。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "正在为您规划前往特来电充电站(天府三街地铁站)的路线...已规划完成，全程约15分钟，路况良好，现在为您启动导航。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "start_navigation", "description": null, "arguments": {"destination": "特来电充电站(天府三街地铁站)", "latitude": 30.5631, "longitude": 104.0668}}}, {"id": 3, "speaker": "user", "text": "说起充电，我最近发现这个特来电站的快充桩还挺不错的，基本上半小时就能充到80%。你知道吗，我之前还试过几个其他品牌的充电站，体验差别还挺大的。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "确实，特来电的快充桩功率比较稳定，半小时充到80%的速度算是不错的了。您说的体验差别大我也深有体会，有些充电站的桩功率虚标，或者设备老化，实际充电速度会慢很多。您平时还常去哪些充电站？我可以帮您记录下来，以后推荐路线时优先选择体验好的。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "save_memory", "description": null, "arguments": {"content": "用户对特来电充电站(天府三街地铁站)的快充桩评价很高，半小时可充到80%，并且试过多个品牌充电站，认为不同品牌体验差别较大", "retention_type": "semantic"}}}, {"id": 4, "speaker": "user", "text": "我现在主要去三个充电站,一个是你刚才说的特来电,还有就是公司楼下的星星充电,另外就是山姆会员店那边的国家电网充电站。我发现国网的桩虽然便宜,但是经常要排队,星星充电倒是方便,就是功率有时候不太稳定。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "好的，我帮您记下了这三个充电站的特点。看来您对充电站的选择还是挺有心得的——特来电充电快、星星充电方便、国网便宜但要排队。以后给您规划路线时，我会根据您当时的时间和电量情况，优先推荐合适的充电站。对了，您一般会在电量剩多少的时候去充电呢？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "save_memory", "description": null, "arguments": {"content": "用户常去三个充电站：1)特来电充电站(天府三街地铁站)-快充桩体验好，半小时充到80%；2)公司楼下的星星充电站-方便但功率不稳定；3)山姆会员店的国家电网充电站-价格便宜但经常排队", "retention_type": "semantic"}}}, {"id": 5, "speaker": "user", "text": "我一般是电量到30%左右就开始找充电站了，不想开太低，万一临时有事需要跑远路就麻烦了。对了，这个充电站有地下停车场吗？我不太喜欢停地下，上次在一个地下充电站充电，信号不好，手机都收不到消息。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "assistant", "text": "我记得您不太喜欢停地下车库，信号不好确实挺不方便的。这个特来电充电站的停车场是地面还是地下的呢？如果是地下的话，我可以帮您看看附近有没有其他地面停车的充电站。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "ask_user", "description": null, "arguments": {"question": "特来电充电站(天府三街地铁站)的停车场是地面还是地下的？"}}}]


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

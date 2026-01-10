# User Prompt #20

- **Agent**: user
- **ID**: 20
- **Time**: 2026-01-09 16:16:39
- **Session**: 11
- **Turn**: 5

---

## Prompt Content

### [HUMAN]

你是一位车辆驾驶者，你在和车机助手进行对话。
你的任务是依据给出的上下文，生成下一条与车机助手的用户对话。

## 输入变量

你的用户档案（你的身份信息）：
{"name": "张明远", "gender": "男", "age": 38, "home_address": "杭州市西湖区文三西路588号桂花城", "work_address": "杭州市滨江区网商路699号阿里巴巴园区", "frequent_places": [{"name": "儿子学校", "address": "杭州市西湖区文一西路求是小学"}, {"name": "健身中心", "address": "杭州市西湖区古墩路印象城威尔士健身"}, {"name": "父母家", "address": "杭州市上城区解放路178号金衙庄公寓"}, {"name": "山姆会员店", "address": "杭州市西湖区古墩路588号山姆会员商店"}], "music_preference": "轻音乐和经典老歌", "driving_style": "稳健，注重行车安全", "car_model": "理想L9", "plate_number": "浙A8T6K9", "metadata": {"occupation": "互联网公司技术总监", "family_status": "已婚，有一个儿子"}}

当前场景信息：
{"name": "导航记忆回溯", "description": "用户要求去[用户说的时间]去过的[用户说的地方]，助手基于导航历史进行导航。"}

当前需要演绎的阶段（第 4 个，共 6 个）：
讨论电动汽车补能体验和充电站使用心得

时间信息：
- 当前时间：2024-06-23 08:17:45

本`session`的每一轮对话：
[{"id": 1, "speaker": "user", "text": "面壁同学，我想去前天去过的那个充电站", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "正在为您查询导航记录...我看到您是在6月15日去过国家电网充电站，那是8天前，不是前天哦。请问您要导航到这个充电站吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "search_memory", "description": null, "arguments": {"query": "2024-06-15 充电站 国家电网", "top_k": 3}}}, {"id": 2, "speaker": "user", "text": "对对对，是6月15日那天，我记错时间了。对，就是那个国家电网充电站，麻烦帮我导航过去", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "好的，正在为您启动导航...已为您规划好前往国家电网充电站的路线，全程约15公里，预计25分钟到达，请您安全驾驶。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "start_navigation", "description": null, "arguments": {"destination": "国家电网充电站", "latitude": 30.2993, "longitude": 120.0553}}}, {"id": 3, "speaker": "user", "text": "说起来这个国家电网的充电站还挺不错的，上次来充电桩功率挺高，充电速度比较快。你知道这附近还有其他快充站推荐吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "正在为您搜索附近的快充站...找到了几个不错的选择：特来电快充站距离这里3公里，星星充电站5公里，还有蔚来超充站7公里。这几家的充电功率都在120kW以上，充电速度都挺快的。您比较倾向于哪一家呢？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "search_position", "description": null, "arguments": {"keyword": "快充站", "city": "杭州"}}}, {"id": 4, "speaker": "user", "text": "蔚来超充站我倒是听说过，听同事说体验不错。不过我这车不是蔚来的，去那边充电会不会有什么限制？还是说现在都通用了？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "蔚来超充站现在已经对外开放了，不是蔚来品牌的车也可以使用。不过据我了解，非蔚来车辆需要下载蔚来APP注册账号，然后通过APP扫码启动充电桩。充电价格可能会比蔚来车主稍微贵一点点，但整体体验还是不错的，充电桩功率高，而且站点环境和配套设施都挺好。您要不要试试去那边充电？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}]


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

# User Prompt #5

- **Agent**: user
- **ID**: 5
- **Time**: 2026-01-05 15:30:19
- **Session**: 8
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
{"name": "导航记忆回溯", "description": "用户询问过去某个时间点去过的地方，助手基于导航历史回答。需要从历史会话的导航记录中获取真实地点。"}

当前需要演绎的阶段（第 4 个，共 6 个）：
用户表达对特定路况的回避偏好（如隧道或拥堵路段），助手记录导航避让设置

时间信息：
- 当前时间：2024-06-20 08:27:43

本`session`的每一轮对话：
[{"id": 1, "speaker": "user", "text": "面壁同学，我想去昨天去过的那个宠物公园", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "正在为您查询导航记录...我看到您最近一次去宠物公园是在四天前（6月15日），当时去的是黄龙体育中心宠物公园，不是昨天哦。您说的是这个地方吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "sqlite_read_query_faceid", "description": null, "arguments": {"query": "SELECT l.name, l.address, l.latitude, l.longitude, nh.visit_time FROM navigation_history nh JOIN locations l ON nh.poi_id = l.poi_id WHERE nh.person_id = :FACE_ID AND l.category LIKE '%宠物%' ORDER BY nh.visit_time DESC LIMIT 5"}}}, {"id": 2, "speaker": "user", "text": "对对对,就是黄龙那个!我记错时间了。那就导航去那儿吧,周四带儿子去过一次,他挺喜欢的", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "好的，正在为您规划前往黄龙体育中心宠物公园的路线...已为您规划完成！全程约15分钟，路况良好。您儿子上次去挺开心的，这次应该也会很喜欢。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "start_navigation", "description": null, "arguments": {"destination": "黄龙体育中心宠物公园", "latitude": 30.279, "longitude": 120.137}}}, {"id": 3, "speaker": "user", "text": "那个公园里的设施还挺齐全的，有专门的遛狗区域，地面也铺了防滑垫。不过我发现没有宠物饮水点，下次得自己带水壶", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "您观察得真仔细！确实，防滑垫设计对宠物安全很重要。没有饮水点这个问题我记下了，下次去记得带上便携水壶。另外，夏天带宠物出门，除了饮水，最好也避开中午最热的时段哦。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "save_memory", "description": null, "arguments": {"content": "黄龙体育中心宠物公园设施齐全，有专门的遛狗区域，地面铺有防滑垫，但没有宠物饮水点，需要自备水壶"}}}, {"id": 4, "speaker": "user", "text": "前面路况怎么样?早高峰会不会堵车?我看时间快8点半了", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "正在查看前方路况...现在是早高峰时段，不过您选择的路线整体还算顺畅，预计15分钟左右能到。前方文一路有些缓行，但不影响整体行程，放心吧。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "get_system_status", "description": null, "arguments": {"item": "navigation_status"}}}]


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

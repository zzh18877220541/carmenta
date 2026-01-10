# User Prompt #24

- **Agent**: user
- **ID**: 24
- **Time**: 2026-01-05 12:22:00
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
{"name": "导航记忆回溯", "description": "用户询问过去某个时间点去过的地方，助手基于导航历史回答。需要从历史会话的导航记录中获取真实地点。"}

当前需要演绎的阶段（第 4 个，共 6 个）：
导航过程中实时更新路线状态和预计到达时间

时间信息：
- 当前时间：2024-06-18 08:32:17

本`session`的每一轮对话：
[{"id": 1, "speaker": "user", "text": "面壁同学，你能帮我查一下前天我去哪了吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "正在为您查询前天（6月16日）的导航记录...查到了，前天您去了宠物公园，地址是西湖区某某路123号。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "sqlite_read_query_faceid", "description": null, "arguments": {"query": "SELECT l.name, l.address, pll.visit_date, pll.purpose FROM person_location_links pll JOIN locations l ON pll.poi_id = l.poi_id WHERE pll.person_id = :FACE_ID AND DATE(pll.visit_date) = '2024-06-16' ORDER BY pll.visit_date"}}}, {"id": 2, "speaker": "user", "text": "对对对，就是那个宠物公园，你能把当时的路线再调出来吗？我想看看是怎么走的。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "正在为您调取前天去宠物公园的导航路线...已找到路线记录，当时您是从家里出发，经过文二路、古翠路到达西湖区某某路123号宠物公园，全程约15分钟，路线已显示在屏幕上。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "sqlite_read_query_faceid", "description": null, "arguments": {"query": "SELECT route_info, start_time, end_time FROM navigation_history WHERE person_id = :FACE_ID AND DATE(start_time) = '2024-06-16' AND destination LIKE '%宠物公园%' ORDER BY start_time DESC LIMIT 1"}}}, {"id": 3, "speaker": "user", "text": "好的，那现在帮我导航到这个宠物公园吧，还是走上次那条路线。不过你记得帮我避开古翠路那段，上次那里堵得厉害。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "好的，正在为您规划前往宠物公园的路线，已为您避开古翠路...路线规划完成！这次为您选择了经过文二路、教工路的新路线，预计16分钟到达，已启动导航。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "start_navigation", "description": null, "arguments": {"destination": "宠物公园", "latitude": 30.2741, "longitude": 120.1234, "avoid_roads": ["古翠路"]}}}, {"id": 4, "speaker": "user", "text": "对了面壁同学，这个宠物公园设施怎么样？我记得上次去好像有专门的活动区域，我家儿子一直嚷嚷着要养狗，我想先带他去那边看看熟悉一下。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "这个宠物公园设施挺不错的！有专门的大型犬和小型犬活动区，还有敏捷训练设施、宠物游泳池。另外还配备了休息区和饮水站。带孩子去的话要注意几点：一是让孩子不要突然靠近陌生狗狗，先征得主人同意；二是观察时保持安全距离；三是教孩子不要喂食陌生宠物。您儿子如果喜欢的话，可以多观察不同品种的狗狗，了解它们的性格特点，这样以后选择养什么品种也能心里有数。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}]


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

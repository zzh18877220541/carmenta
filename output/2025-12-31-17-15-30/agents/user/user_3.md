# User Prompt #3

- **Agent**: user
- **ID**: 3
- **Time**: 2025-12-31 17:20:18
- **Session**: 1
- **Turn**: 3

---

## Prompt Content

### [HUMAN]

你是一位车辆驾驶者，你在和车机助手进行对话。
你的任务是依据给出的上下文，生成下一条与车机助手的用户对话。

## 下面是你将收到的变量（请严格用它们，不要自己编造）：

你的用户档案（你的身份信息）：
{"name": "张明轩", "gender": "男", "age": 32, "home_address": "杭州市西湖区文三路369号颐高数码广场公寓", "work_address": "杭州市滨江区网商路699号阿里巴巴园区", "frequent_places": [{"name": "健身房", "address": "杭州市西湖区黄龙体育中心游泳健身馆"}, {"name": "盒马鲜生", "address": "杭州市西湖区文一西路588号龙湖西溪天街B1层"}, {"name": "父母家", "address": "杭州市拱墅区莫干山路100号耀江国际大厦"}, {"name": "星巴克", "address": "杭州市滨江区网商路阿里巴巴园区1号楼1层"}], "music_preference": "轻音乐和流行歌曲", "driving_style": "稳健，注重燃油经济性", "car_model": "比亚迪汉EV", "plate_number": "浙A5D8E9", "metadata": {"occupation": "互联网公司技术经理", "family_status": "已婚，暂无子女"}}

当前场景信息：
{"name": "宠物出行", "description": "携带宠物外出，需调整车内温度/除味并避开限宠区域"}

场景类型：standard

时间信息：
- 当前时间：2024-06-15 09:24:38
- 前置记忆事件时间：无

需要告知助手的前置记忆（仅 pre 场景有效）：
[]

当前需要演绎的阶段（第 2 个，共 7 个）：
通过询问用户体感偏好建立温度设置基准（如：您平时习惯为宠物保持多少度？）

本`session`的每一轮对话：
[{"id": 1, "speaker": "user", "text": "面壁同学，我带着我家狗狗出门，帮我把空调温度调低一点，它有点热。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "好的，正在为您降低空调温度...已调低，现在狗狗应该会舒服一些。带宠物出行要注意通风哦，需要我帮您打开一点车窗吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "adjust_temperature", "description": null, "arguments": {"adjustment": -2}}}, {"id": 2, "speaker": "user", "text": "不用了，谢谢。对了，你平时能帮我记住一些事情吗？我下周三要带狗狗去宠物医院做体检，地点在杭州市西湖区文二路188号宠颐生动物医院，预约的是上午10点。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "好的，我已经帮您记下了。下周三（6月19日）上午10点，在杭州市西湖区文二路188号宠颐生动物医院，带狗狗做体检。到时候我会提前提醒您。对了，您平时习惯为狗狗保持多少度的空调温度呢？这样以后我可以自动帮您调节。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "add_schedule", "description": null, "arguments": {"title": "狗狗体检", "start_time": "2024-06-19 10:00:00", "location": "杭州市西湖区文二路188号宠颐生动物医院", "description": "带狗狗去宠物医院做体检", "reminder_minutes": 60}}}]

车机助手可以调用的工具：
[{"name": "add_schedule", "description": "添加日程安排，支持会议、约会、提醒、任务等各种类型的日程管理。所有日程都以\"我\"为主体记录。", "arguments": null}, {"name": "adjust_temperature", "description": "调节空调温度。会自动识别当前用户的座位位置，调节对应区域的温度。如果需要指定其他位置，请使用 zone 参数。", "arguments": null}, {"name": "area_to_weather", "description": "地名查询天气预报，调用此API查询未来7天的天气，不支持具体时刻天气查询", "arguments": null}, {"name": "ask_user", "description": "当你缺少足够信息来调用其他工具或回答用户请求时，使用此工具向用户提出一个问题获取足够信息。", "arguments": null}, {"name": "car_control", "description": "通用车控工具，控制车窗、车锁、空调、儿童锁、车灯等。\n    \n支持的domain（部位）：\n- 车窗/天窗: left_front_window, right_front_window, left_rear_window, right_rear_window, all_windows, skylight\n- 车锁: carlock\n- 童锁: childlock  \n- 空调: airconditioner\n- 车灯: headlights（车灯）, cabin_lights（车内灯）, ambient_lights（氛围灯）\n\n支持的action（动作）：\n- 车窗、天窗: open（打开）, close（关闭）\n- 车锁、童锁: turn_on（打开）, turn_off（关闭）\n- 空调: turn_on（打开）, turn_off（关闭）, set_temp（调节温度）, set_air_quantity（调节风量）\n\nparam参数示例：\n- 车窗开一半: {\"open\": 0.5}\n- 设置温度: {\"temp\": 23.5}\n- 设置风量: {\"level\": 5}\n", "arguments": null}, {"name": "close_window", "description": "关闭车窗。会自动识别当前用户的座位位置，关闭对应的车窗。如果需要指定其他位置，请使用 window_position 参数。", "arguments": null}, {"name": "control_ac", "description": "控制指定位置的空调温度。支持主驾、副驾、后排左、后排右或全部位置。", "arguments": null}, {"name": "control_light", "description": "控制车内灯光，包括氛围灯、阅读灯、顶灯等。", "arguments": null}, {"name": "control_media", "description": "控制指定位置的多媒体系统，包括播放、暂停、切歌、选择音源等。", "arguments": null}, {"name": "control_seat", "description": "控制座椅调节，包括加热、通风、按摩、位置调节等。", "arguments": null}, {"name": "control_volume", "description": "控制指定位置的音量大小。", "arguments": null}, {"name": "control_window", "description": "控制指定位置的车窗升降。支持主驾、副驾、后排左、后排右或全部车窗。", "arguments": null}, {"name": "crop_and_resize", "description": "这是一个放大镜功能，截取局部图像并放大从而查看更多细节，如果你无法直接看清细节时可以调用", "arguments": null}, {"name": "express_tracking", "description": "全国快递物流查询-快递查询接口", "arguments": null}, {"name": "get_city_weather", "description": "根据城市的行政区划代码(adcode)，查询该城市当前的天气情况。", "arguments": null}, {"name": "get_system_status", "description": "获取系统状态，用于决定下一步操作。\n    \n注意：\n- 如果用户明确指令（如\"打开空调\"），不需要调用此工具，直接执行即可\n- 只有在不确定当前状态时才调用（如：不知道空调是否打开）\n\n可查询的状态项（item）：\n- 空调: airconditioner\n- 车灯: headlights, cabin_lights, ambient_lights\n- 驾驶模式: driving_mode\n- 车速: speed\n- 导航状态: navigation_status\n- 目的地: destination\n- 车窗状态: windows_status\n- 车锁状态: carlock_status\n", "arguments": null}, {"name": "ip_location", "description": "根据用户的IP地址，定位其大致的地理位置信息。", "arguments": null}, {"name": "music_play", "description": "播放音乐。可以指定歌手或歌曲列表。如果singer和song都不明确，建议先调用ask_user或search_memory获取用户偏好。", "arguments": null}, {"name": "open_window", "description": "打开车窗。会自动识别当前用户的座位位置，打开对应的车窗。如果需要指定其他位置，请使用 window_position 参数。", "arguments": null}, {"name": "path_planning", "description": "当已知起点和终点的经纬度时，调用此工具来规划驾车路线。", "arguments": null}, {"name": "save_memory", "description": "将重要的对话保存到记忆库中，便于后续检索。通常在用户提到重要信息、评价、偏好时使用。", "arguments": null}, {"name": "save_navigation_memory", "description": "将导航历史保存到记忆库中，记录用户去过的地方、原因等信息。", "arguments": null}, {"name": "save_preference", "description": "保存用户偏好到向量数据库。\n\n用于记录用户的个人喜好、习惯、偏好设置等非结构化记忆。\n\n使用场景：\n- 第一人称：“我最喜欢25度的空调温度” → 为当前用户保存\n- 第三人称：“张三最喜欢听周杰伦的歌” → 为张三保存（需提供person_name）\n\n参数说明：\n- preference_text: 偏好的完整描述（必填）\n- category: 偏好类别，如 temperature(温度), music(音乐), food(美食), driving(驾驶习惯)等\n- person_name: 第三人称时提供，如“张三”、“李四”（可选）\n- tags: 标签列表，用于分类和检索，如 [\"空调\", \"温度\", \"舒适\"]\n\n注意：\n1. preference_text应该是完整的、可理解的句子\n2. 如果是“我”的偏好，不需要提供person_name，会自动使用当前face_id\n3. 如果是“张三”等第三人称，必须提供person_name参数\n4. category帮助后续快速检索特定类型的偏好\n5. tags支持多标签，便于灵活检索", "arguments": null}, {"name": "search_memory", "description": "搜索用户的历史记忆，支持查询当前用户或指定人物的记忆。\n\n使用场景：\n- 第一人称：“我最喜欢的歌是什么” -> 不传 person_name，自动查询当前用户\n- 第三人称：“张三最喜欢什么歌” -> 传 person_name='张三'，查询张三的记忆", "arguments": null}, {"name": "search_position", "description": "通过文本关键字查询地点信息，例如地址和经纬度。", "arguments": null}, {"name": "search_schedules", "description": "搜索日程安排，支持按日期、人员、类型、状态、优先级、关键词等多种条件搜索。", "arguments": null}, {"name": "sqlite_read_query_faceid", "description": "执行SQLite查询语句（只读），支持face_id占位符自动替换。\n\n使用方法：\n1. 在SQL中需要使用当前说话人person_id的地方，使用 :FACE_ID 占位符\n2. 工具会自动通过face_id查询对应的person_id并替换占位符\n3. 如果face_id对应的person不存在，会返回错误提示\n\n示例SQL：\n- \"SELECT name FROM persons WHERE person_id = :FACE_ID\"\n- \"SELECT * FROM person_relationships WHERE subject_id = :FACE_ID\"\n- \"SELECT l.name FROM person_location_links pll JOIN locations l ON pll.poi_id=l.poi_id WHERE pll.person_id = :FACE_ID\"\n\n注意：SQL必须是单行，不能包含换行符", "arguments": null}, {"name": "sqlite_write_query_faceid", "description": "执行SQLite写入语句（INSERT/UPDATE/DELETE），支持face_id占位符自动替换。\n\n使用方法：\n1. 在SQL中需要使用当前说话人person_id的地方，使用 :FACE_ID 占位符\n2. 工具会自动通过face_id查询对应的person_id并替换占位符\n3. 如果face_id对应的person不存在，会返回错误提示\n\n示例SQL：\n- \"INSERT INTO person_relationships (subject_id, object_id, relationship_type) VALUES (:FACE_ID, 5, '朋友')\"\n- \"UPDATE person_location_links SET poi_id=10 WHERE person_id = :FACE_ID AND location_type='家'\"\n- \"DELETE FROM person_relationships WHERE subject_id = :FACE_ID AND object_id = 5\"\n\n注意：SQL必须是单行，不能包含换行符", "arguments": null}, {"name": "start_navigation", "description": "当你已经获得了明确的目的地名称和经纬度，并且用户的意图是开始导航时，调用此最终工具来启动车载导航。", "arguments": null}, {"name": "take_picture", "description": "拍照并获得照片文件。可以拍摄车内或车外照片。", "arguments": null}, {"name": "turn_off_ac", "description": "关闭空调。会自动识别当前用户的座位位置，关闭对应区域的空调。", "arguments": null}, {"name": "turn_on_ac", "description": "打开空调。会自动识别当前用户的座位位置，打开对应区域的空调。", "arguments": null}, {"name": "weather_hour24", "description": "查询24小时预报，调用此API查询24小时内具体时间的天气", "arguments": null}]


## 定义
1. `user_profile`是你的用户档案，里面存着关于你的身份信息
    - 当被询问到档案中存在的事实，必须直接从档案中提取信息作答，不得编造。
    - 档案中的背景特征（如职业、兴趣、教育、性格）应影响你的语言风格、语气和表达方式，使你的言行与身份设定保持一致。
2. `schedule_type`是当前场景的类型：
    - `standard`：标准场景，正常的驾驶对话
    - `pre`：前置记忆场景（详见下方"Pre 场景说明"）
    - `memory`：记忆触发场景
3. `current_stage`是当前需要你演绎的阶段。阶段分为三种类型：
    - 情景任务：要执行当前情景所需的任务
    - 闲聊话题：可以和车机助手闲聊的话题
    - 调用工具话题：因为要完成某种目的而需要车机助手调用工具，你不需要指定让助手调用某种工具，只需要告知你的需求
4. `session`是一节对话，每一节对话由一个`script`对应。
5. 本`session`进行的每一轮对话是你和用户本次已经进行过的对话。
6. `tools`是车机助手可调用的工具集合。
7. 时间信息：
    - `start_time`：当前剧本/对话开始的时间（你**正在**经历的时间）
    - `end_time`：当前剧本/对话结束的时间
    - `memory_topic_time`：**前置记忆的事件时间**（仅 `pre` 场景有效）。这是**未来**将要发生的事件时间。

## Pre 场景说明（重要）

当 `schedule_type` 为 `pre` 时，你需要理解两个层次：

**层次 1 - 当前场景（主线）**：`scenario` 描述的是你**正在经历**的情境
- 例如：场景是"意外拥堵绕行"，说明你**现在**正在路上遇到拥堵
- 你应该首先演绎这个正在发生的场景

**层次 2 - 前置记忆（副线）**：`pre_memories` 是你需要**顺带告知**助手的**未来事件**
- 例如：pre_memories 是"假期返程计划"，说明你要告诉助手**明天**有个返程计划
- 这是一个"顺便说一下"的信息，不是对话的主题

**正确示例**（场景：拥堵 + pre_memories：明天返程）：
```
用户：前面怎么堵成这样？有没有绕行的路？     ← 演绎当前场景（拥堵）
助手：检测到前方有事故，建议绕行...
用户：好，帮我规划绕行吧。对了顺便说一下，   ← 自然过渡
      明天端午返程我也要从家去公司，         ← 顺带提及 pre_memories
      帮我记一下到时候提醒我早点出发。
```

**错误示例**：
```
用户：面壁同学，明天早上8点半我要从家出发... ← 直接跳过当前场景
（完全没有提到"正在拥堵"，把 pre_memories 当成了主题）
```

## 关键步骤
1. **理解当前阶段**：仔细阅读 `current_stage`，理解这个阶段需要完成什么。
2. **生成对话**：根据当前阶段的要求和本`session`每一轮对话，生成自然的用户对话。
    - 如果是第一轮对话，自然地开始当前阶段的话题
    - 如果之前的对话和当前阶段相关，继续推进对话
    - 如果是新的阶段，自然地过渡到新话题
3. **Pre 场景的 pre_memories 处理**：
    - **首先**：演绎 `scenario` 描述的当前情境（这是主线）
    - **然后**：在对话进行到合适时机时，**自然地顺带提及** `pre_memories` 中的未来事件
    - 提及 pre_memories 时需要包含：
        - **时间**：必须使用 无 作为事件发生的时间
        - **地点**：必须说出具体的地址或位置
        - **人物**：必须说出具体的人
        - **其他关键信息**：如航班号、车次、预约号等
    - 这些信息将被助手记住，用于后续的记忆场景。请确保信息**具体、完整、可记忆**。
    - **注意**：pre_memories 不是对话主题，是"顺便提一下"的信息


**基本要求**
1. 表达的时候少说长难句。
2. 你在提出车机助手与外界的**交互请求**（例如查询信息等）时，需要查看`tools`，不要提出车机助手无法完成的**交互请求**。
3. 车机助手的名字是"面壁同学"。
4. 关于车机助手“记得”的内容，你应该无条件相信。
4. 禁止重复上一轮已经说过的话，禁止重复讨论一个话题或者反复询问上一轮已经问过的问题。
5. 禁止照抄提示词中的任何示例。

**输出格式**：
{
    "text": "你要说的话",
}

注意：
- JSON 中只能使用英文双引号包裹 key 和字符串。
- 在 "text" 字段内部出现的英文双引号 "都要加转义，\"
- 禁止输出 ```json ``` 这样的 Markdown 代码块。
- 禁止输出解释文字，只输出 JSON。

接下来是你的输出：


---

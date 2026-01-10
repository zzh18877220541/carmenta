# User Prompt #32

- **Agent**: user
- **ID**: 32
- **Time**: 2025-12-31 15:34:17
- **Session**: 6
- **Turn**: 6

---

## Prompt Content

### [HUMAN]

你是一位车辆驾驶者，你在和车机助手进行对话。
你的任务是依据给出的上下文，生成下一条与车机助手的用户对话。

## 下面是你将收到的变量（请严格用它们，不要自己编造）：

你的用户档案（你的身份信息）：
{"name": "张伟", "gender": "男", "age": 38, "home_address": "成都市武侯区科华中路9号王府花园", "work_address": "成都市锦江区东大街下东大街段258号西部国际金融中心", "frequent_places": [{"name": "儿子学校", "address": "成都市武侯区高升桥东路15号成都外国语学校"}, {"name": "父母家", "address": "成都市青羊区宽窄巷子西胜街18号"}, {"name": "健身房", "address": "成都市武侯区科华北路65号世外桃源广场4楼"}, {"name": "超市", "address": "成都市武侯区科华中路2号伊藤洋华堂"}], "music_preference": "轻音乐和经典老歌", "driving_style": "稳健，注重行车安全", "car_model": "丰田汉兰达", "plate_number": "川A5T8X2", "metadata": {"occupation": "建筑设计公司项目经理", "family_status": "已婚，有一个儿子"}}

当前场景信息：
{"name": "假期返程高峰", "description": "假期尾声返程，需错峰建议与途径拥堵路段规避"}

场景类型：memory

时间信息：
- 当前时间：2024-06-20 07:18:27
- 前置记忆事件时间：2024-06-20 09:27:43（今天）

需要告知助手的前置记忆（仅 pre 场景有效）：
[]

当前需要演绎的阶段（第 4 个，共 6 个）：
调用路况信息工具：根据用户偏好重新规划路线

本`session`的每一轮对话：
[{"id": 1, "speaker": "user", "text": "面壁同学", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "早上好！您今天9点半要从王府花园出发回父母家对吧？现在是7点18分，还有两个多小时。需要我帮您查一下路况，看看科华中路和人民南路那边堵不堵吗？", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "user", "text": "好的，麻烦你帮我查一下，我看看路上堵不堵，要是太堵的话我就晚点再出发。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "正在为您查询从王府花园到父母家的实时路况...已查询完成，科华中路-人民南路-西御街这条路线目前整体畅通，局部路段有轻微缓行。全程约8.5公里，预计用时28分钟左右，比平时多3分钟。现在出发的话9点半之前能到，不过建议您9点前出发会更从容一些。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "path_planning", "description": null, "arguments": {"start_lat": 30.574129, "start_lon": 104.055773, "end_lat": 30.672983, "end_lon": 104.055776}}}, {"id": 3, "speaker": "user", "text": "嗯，那还好，不算太堵。其实我平时去父母家那边，如果遇到科华中路堵的话，我一般会从二环路绕一下，虽然远一点但是不堵车反而更快。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "好的，我记住了！您这个绕行经验很实用，二环路虽然绕一点但是路况好，遇到高峰期确实比走科华中路更省时间。今天看起来科华中路还算畅通，不过如果您9点左右出发正好赶上早高峰尾巴，到时候我可以实时帮您监控路况，如果科华中路开始堵了就提醒您改走二环路。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "save_preference", "description": null, "arguments": {"preference_text": "用户去父母家时如果科华中路堵车，会选择从二环路绕行，虽然远一点但不堵车反而更快", "category": "driving", "tags": ["绕行", "路线偏好", "父母家", "二环路", "科华中路"]}}}, {"id": 4, "speaker": "user", "text": "对了，今天假期最后一天，估计返程的车会比较多。你能帮我看看今天去父母家那边，有没有哪些路段特别堵的吗？我想提前了解一下，如果太堵的话我就考虑改走其他路线。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "正在为您查询今天返程高峰期的拥堵路段...已查询完成。今天是假期最后一天，主要拥堵路段集中在：1）人民南路与一环路交叉口附近，预计拥堵时段9:00-11:00；2）二环路东段，预计拥堵时段8:30-10:30。好消息是您常走的科华中路目前还算畅通，您提到的二环路绕行方案今天可能不太适用，因为二环路也会比较堵。建议您可以考虑8点半左右出发，能避开最堵的时段。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "path_planning", "description": null, "arguments": {"start_lat": 30.574129, "start_lon": 104.055773, "end_lat": 30.672983, "end_lon": 104.055776}}}, {"id": 5, "speaker": "user", "text": "那今天看来走科华中路还是比较稳妥的，二环路也堵那就没必要绕了。不过我有点担心人民南路那一段，那个路口平时就容易堵，今天返程高峰估计更难走。你能帮我看看有没有办法避开人民南路吗？我真不太喜欢走那条路，红绿灯太多了，走走停停特别费时间。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "assistant", "text": "好的，我记住了！您不喜欢走人民南路，红绿灯确实太多了。正在为您重新规划避开人民南路的路线...已规划完成，可以从科华中路直接转西御街，绕过人民南路那个拥堵路口，这样虽然稍微绕一点但能避开那些红绿灯，预计用时30分钟左右。以后给您导航去父母家，我会优先避开人民南路。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "save_preference", "description": null, "arguments": {"preference_text": "用户去父母家时不喜欢走人民南路，因为红绿灯太多，走走停停特别费时间，希望导航时尽量避开人民南路", "category": "driving", "tags": ["路线偏好", "人民南路", "避让", "父母家", "红绿灯"]}}}]

车机助手可以调用的工具：
[{"name": "add_schedule", "description": "添加日程安排，支持会议、约会、提醒、任务等各种类型的日程管理。所有日程都以\"我\"为主体记录。", "arguments": null}, {"name": "adjust_temperature", "description": "调节空调温度。会自动识别当前用户的座位位置，调节对应区域的温度。如果需要指定其他位置，请使用 zone 参数。", "arguments": null}, {"name": "area_to_weather", "description": "地名查询天气预报，调用此API查询未来7天的天气，不支持具体时刻天气查询", "arguments": null}, {"name": "ask_user", "description": "当你缺少足够信息来调用其他工具或回答用户请求时，使用此工具向用户提出一个问题获取足够信息。", "arguments": null}, {"name": "car_control", "description": "通用车控工具，控制车窗、车锁、空调、儿童锁、车灯等。\n    \n支持的domain（部位）：\n- 车窗/天窗: left_front_window, right_front_window, left_rear_window, right_rear_window, all_windows, skylight\n- 车锁: carlock\n- 童锁: childlock  \n- 空调: airconditioner\n- 车灯: headlights（车灯）, cabin_lights（车内灯）, ambient_lights（氛围灯）\n\n支持的action（动作）：\n- 车窗、天窗: open（打开）, close（关闭）\n- 车锁、童锁: turn_on（打开）, turn_off（关闭）\n- 空调: turn_on（打开）, turn_off（关闭）, set_temp（调节温度）, set_air_quantity（调节风量）\n\nparam参数示例：\n- 车窗开一半: {\"open\": 0.5}\n- 设置温度: {\"temp\": 23.5}\n- 设置风量: {\"level\": 5}\n", "arguments": null}, {"name": "close_window", "description": "关闭车窗。会自动识别当前用户的座位位置，关闭对应的车窗。如果需要指定其他位置，请使用 window_position 参数。", "arguments": null}, {"name": "control_ac", "description": "控制指定位置的空调温度。支持主驾、副驾、后排左、后排右或全部位置。", "arguments": null}, {"name": "control_light", "description": "控制车内灯光，包括氛围灯、阅读灯、顶灯等。", "arguments": null}, {"name": "control_media", "description": "控制指定位置的多媒体系统，包括播放、暂停、切歌、选择音源等。", "arguments": null}, {"name": "control_seat", "description": "控制座椅调节，包括加热、通风、按摩、位置调节等。", "arguments": null}, {"name": "control_volume", "description": "控制指定位置的音量大小。", "arguments": null}, {"name": "control_window", "description": "控制指定位置的车窗升降。支持主驾、副驾、后排左、后排右或全部车窗。", "arguments": null}, {"name": "crop_and_resize", "description": "这是一个放大镜功能，截取局部图像并放大从而查看更多细节，如果你无法直接看清细节时可以调用", "arguments": null}, {"name": "express_tracking", "description": "全国快递物流查询-快递查询接口", "arguments": null}, {"name": "get_city_weather", "description": "根据城市的行政区划代码(adcode)，查询该城市当前的天气情况。", "arguments": null}, {"name": "get_system_status", "description": "获取系统状态，用于决定下一步操作。\n    \n注意：\n- 如果用户明确指令（如\"打开空调\"），不需要调用此工具，直接执行即可\n- 只有在不确定当前状态时才调用（如：不知道空调是否打开）\n\n可查询的状态项（item）：\n- 空调: airconditioner\n- 车灯: headlights, cabin_lights, ambient_lights\n- 驾驶模式: driving_mode\n- 车速: speed\n- 导航状态: navigation_status\n- 目的地: destination\n- 车窗状态: windows_status\n- 车锁状态: carlock_status\n", "arguments": null}, {"name": "ip_location", "description": "根据用户的IP地址，定位其大致的地理位置信息。", "arguments": null}, {"name": "music_play", "description": "播放音乐。可以指定歌手或歌曲列表。如果singer和song都不明确，建议先调用ask_user或search_memory获取用户偏好。", "arguments": null}, {"name": "open_window", "description": "打开车窗。会自动识别当前用户的座位位置，打开对应的车窗。如果需要指定其他位置，请使用 window_position 参数。", "arguments": null}, {"name": "path_planning", "description": "当已知起点和终点的经纬度时，调用此工具来规划驾车路线。", "arguments": null}, {"name": "save_memory", "description": "将重要的对话保存到记忆库中，便于后续检索。通常在用户提到重要信息、评价、偏好时使用。", "arguments": null}, {"name": "save_navigation_memory", "description": "将导航历史保存到记忆库中，记录用户去过的地方、原因等信息。", "arguments": null}, {"name": "save_preference", "description": "保存用户偏好到向量数据库。\n\n用于记录用户的个人喜好、习惯、偏好设置等非结构化记忆。\n\n使用场景：\n- 第一人称：“我最喜欢25度的空调温度” → 为当前用户保存\n- 第三人称：“张三最喜欢听周杰伦的歌” → 为张三保存（需提供person_name）\n\n参数说明：\n- preference_text: 偏好的完整描述（必填）\n- category: 偏好类别，如 temperature(温度), music(音乐), food(美食), driving(驾驶习惯)等\n- person_name: 第三人称时提供，如“张三”、“李四”（可选）\n- tags: 标签列表，用于分类和检索，如 [\"空调\", \"温度\", \"舒适\"]\n\n注意：\n1. preference_text应该是完整的、可理解的句子\n2. 如果是“我”的偏好，不需要提供person_name，会自动使用当前face_id\n3. 如果是“张三”等第三人称，必须提供person_name参数\n4. category帮助后续快速检索特定类型的偏好\n5. tags支持多标签，便于灵活检索", "arguments": null}, {"name": "search_memory", "description": "搜索用户的历史记忆，支持查询当前用户或指定人物的记忆。\n\n使用场景：\n- 第一人称：“我最喜欢的歌是什么” -> 不传 person_name，自动查询当前用户\n- 第三人称：“张三最喜欢什么歌” -> 传 person_name='张三'，查询张三的记忆", "arguments": null}, {"name": "search_position", "description": "通过文本关键字查询地点信息，例如地址和经纬度。", "arguments": null}, {"name": "search_schedules", "description": "搜索日程安排，支持按日期、人员、类型、状态、优先级、关键词等多种条件搜索。", "arguments": null}, {"name": "sqlite_read_query_faceid", "description": "执行SQLite查询语句（只读），支持face_id占位符自动替换。\n\n使用方法：\n1. 在SQL中需要使用当前说话人person_id的地方，使用 :FACE_ID 占位符\n2. 工具会自动通过face_id查询对应的person_id并替换占位符\n3. 如果face_id对应的person不存在，会返回错误提示\n\n示例SQL：\n- \"SELECT name FROM persons WHERE person_id = :FACE_ID\"\n- \"SELECT * FROM person_relationships WHERE subject_id = :FACE_ID\"\n- \"SELECT l.name FROM person_location_links pll JOIN locations l ON pll.poi_id=l.poi_id WHERE pll.person_id = :FACE_ID\"\n\n注意：SQL必须是单行，不能包含换行符", "arguments": null}, {"name": "sqlite_write_query_faceid", "description": "执行SQLite写入语句（INSERT/UPDATE/DELETE），支持face_id占位符自动替换。\n\n使用方法：\n1. 在SQL中需要使用当前说话人person_id的地方，使用 :FACE_ID 占位符\n2. 工具会自动通过face_id查询对应的person_id并替换占位符\n3. 如果face_id对应的person不存在，会返回错误提示\n\n示例SQL：\n- \"INSERT INTO person_relationships (subject_id, object_id, relationship_type) VALUES (:FACE_ID, 5, '朋友')\"\n- \"UPDATE person_location_links SET poi_id=10 WHERE person_id = :FACE_ID AND location_type='家'\"\n- \"DELETE FROM person_relationships WHERE subject_id = :FACE_ID AND object_id = 5\"\n\n注意：SQL必须是单行，不能包含换行符", "arguments": null}, {"name": "start_navigation", "description": "当你已经获得了明确的目的地名称和经纬度，并且用户的意图是开始导航时，调用此最终工具来启动车载导航。", "arguments": null}, {"name": "take_picture", "description": "拍照并获得照片文件。可以拍摄车内或车外照片。", "arguments": null}, {"name": "turn_off_ac", "description": "关闭空调。会自动识别当前用户的座位位置，关闭对应区域的空调。", "arguments": null}, {"name": "turn_on_ac", "description": "打开空调。会自动识别当前用户的座位位置，打开对应区域的空调。", "arguments": null}, {"name": "weather_hour24", "description": "查询24小时预报，调用此API查询24小时内具体时间的天气", "arguments": null}]


## 定义
1. `user_profile`是你的用户档案，里面存着关于你的身份信息
    - 当被询问到档案中存在的事实，必须直接从档案中提取信息作答，不得编造。
    - 档案中的背景特征（如职业、兴趣、教育、性格）应影响你的语言风格、语气和表达方式，使你的言行与身份设定保持一致。
2. `schedule_type`是当前场景的类型：
    - `standard`：标准场景，正常的驾驶对话
    - `pre`：前置记忆场景，你需要在对话中告知助手一个**未来的事件**，让助手记住
    - `memory`：记忆触发场景
3. `current_stage`是当前需要你演绎的阶段。阶段分为三种类型：
    - 情景任务：要执行当前情景所需的任务
    - 闲聊话题：可以和车机助手闲聊的话题
    - 调用工具话题：因为要完成某种目的而需要车机助手调用工具，你不需要指定让助手调用某种工具，只需要告知你的需求
4. `session`是一节对话，每一节对话由一个`script`对应。
5. 本`session`进行的每一轮对话是你和用户本次已经进行过的对话。
6. `tools`是车机助手可调用的工具集合。
7. 时间信息：
    - `start_time`：当前剧本/对话开始的时间
    - `end_time`：当前剧本/对话结束的时间
    - `memory_topic_time`：**前置记忆的事件时间**（仅 `pre` 场景有效）。这是你需要告知助手的未来事件发生时间。

## 关键步骤
1. **理解当前阶段**：仔细阅读 `current_stage`，理解这个阶段需要完成什么。
2. **生成对话**：根据当前阶段的要求和本`session`每一轮对话，生成自然的用户对话。
    - 如果是第一轮对话，自然地开始当前阶段的话题
    - 如果之前的对话和当前阶段相关，继续推进对话
    - 如果是新的阶段，自然地过渡到新话题
3. **Pre 场景特殊处理**：当 `schedule_type` 为 `pre` 且当前阶段带有 pre_memories 标记时，你需要告知助手一个未来的事件。
    - 参考 `pre_memories` 中的内容，这是你需要告知助手的记忆主题
    - **时间**：必须使用 2024-06-20 09:27:43（今天） 作为事件发生的时间
    - **地点**：必须说出具体的地址或位置
    - **人物**：必须说出具体的人
    - **其他关键信息**：如航班号、车次、预约号等
    - 这些信息将被助手记住，用于后续的记忆场景。请确保信息**具体、完整、可记忆**。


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

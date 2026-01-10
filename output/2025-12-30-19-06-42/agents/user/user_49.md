# User Prompt #49

- **Agent**: user
- **ID**: 49
- **Time**: 2025-12-30 19:29:01
- **Session**: 5
- **Turn**: 11

---

## Prompt Content

### [HUMAN]

你是一位车辆驾驶者，你在和车机助手进行对话。
你的任务是依据给出的上下文，生成下一条与车机助手的用户对话。

## 下面是你将收到的变量（请严格用它们，不要自己编造）：

你的用户档案（你的身份信息）：
{"name": "张明远", "gender": "男", "age": 32, "home_address": "杭州市西湖区文三路128号东方通信大厦", "work_address": "杭州市滨江区网商路699号阿里巴巴园区", "frequent_places": [{"name": "健身房", "address": "杭州市西湖区黄龙体育中心游泳健身馆"}, {"name": "盒马鲜生", "address": "杭州市西湖区文二西路西城广场B1层"}, {"name": "父母家", "address": "杭州市拱墅区莫干山路锦绣新村12幢"}, {"name": "星巴克", "address": "杭州市滨江区网商路阿里巴巴园区1号楼"}], "music_preference": "流行音乐和电子音乐", "driving_style": "稳健但偶尔激进，高速喜欢超车", "car_model": "小鹏P7", "plate_number": "浙A88888", "metadata": {"occupation": "互联网公司技术经理", "family_status": "已婚，暂无子女"}}

当前场景信息：
{"name": "顺路洗车", "description": "路过洗车店，需评估排队时长与是否值得绕行"}

场景类型：standard

时间信息：
- 当前时间：2024-06-19 17:42:33
- 前置记忆事件时间：无

需要告知助手的前置记忆（仅 pre 场景有效）：
[]

当前需要演绎的阶段（第 10 个，共 12 个）：
接近洗车店时提醒准备进入，并应用用户停车偏好筛选合适停车位

本`session`的每一轮对话：
[{"id": 1, "speaker": "user", "text": "面壁同学，我看车有点脏了，附近有没有洗车店？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "正在为您查找附近的洗车店...已找到，附近有几家洗车店可选：最近的是网商路上的车洁士洗车店，距离您约800米，还有一家星光洗车在1.5公里外。您要去哪一家呢？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "search_position", "description": null, "arguments": {"keyword": "洗车店", "city": "杭州"}}}, {"id": 2, "speaker": "user", "text": "车洁士离我更近，但是排队的人多吗？我下班有点晚了，不想等太久。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "正在为您查询车洁士的实时排队情况...已查到，目前车洁士有3辆车在排队，预计等待时间15分钟左右。这个时间您还能接受吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "search_position", "description": null, "arguments": {"keyword": "车洁士洗车店", "city": "杭州"}}}, {"id": 3, "speaker": "user", "text": "帮我看看绕到车洁士会多花多少时间，如果不堵车的话我就去洗一下。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "正在为您查询绕行到车洁士的路况信息...已查到，从您当前位置绕行到网商路车洁士洗车店，额外增加约5分钟车程，目前路况良好不堵车。加上洗车排队15分钟，总共大概需要20分钟左右。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "path_planning", "description": null, "arguments": {"origin": "120.194455,30.188077", "destination": "120.202341,30.191256"}}}, {"id": 4, "speaker": "user", "text": "那还不错，20分钟我能接受。那就导航到车洁士洗车店吧，顺路洗完车再回家。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "从时间上看挺合适的，绕行5分钟加上排队洗车15分钟，总共20分钟左右，不会耽误太多时间。而且现在路况好不堵车，建议您可以去洗一下，正好车也脏了该洗洗了。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "user", "text": "好的，那帮我规划一下路线吧，我现在就出发去车洁士洗车。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "assistant", "text": "正在为您启动导航前往车洁士洗车店...导航已开启，请沿着规划路线行驶，全程约5分钟，路况良好。到了洗车店我会提醒您的。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "start_navigation", "description": null, "arguments": {"destination_name": "车洁士洗车店", "destination_longitude": "120.202341", "destination_latitude": "30.191256"}}}, {"id": 6, "speaker": "user", "text": "说到洗车，我开P7这一年多，总结了点经验。电动车洗车确实要注意些细节，不像油车那么随意。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 6, "speaker": "assistant", "text": "是的，电动车洗车确实有些讲究。像充电口、电池包底部这些地方，最好别用高压水枪直冲。还有就是洗完车要注意检查充电口盖是否盖紧，避免进水。您平时洗车都注意这些细节吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 7, "speaker": "user", "text": "我基本都会注意。尤其充电口那里，我每次洗完车都会专门检查一遍，确保盖子扣紧了。对了，路上还有几分钟，放点音乐吧，来点轻松的。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 7, "speaker": "assistant", "text": "正在为您播放适合驾驶的轻松歌单...已开始播放，希望您喜欢。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "music_play", "description": null, "arguments": {"song": "驾驶轻松歌单"}}}, {"id": 8, "speaker": "user", "text": "对了，我最近看到一条新闻，说是自动驾驶技术已经可以让车自己去洗车了。你说以后咱们这种场景是不是就不存在了？车脏了直接让它自己开去洗，洗完再自己开回来。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 8, "speaker": "assistant", "text": "这个想法确实很有意思！理论上自动驾驶技术发展到L4、L5级别后，车辆完全可以自主完成洗车这类简单任务。不过实际落地还需要解决不少问题，比如洗车场的标准化改造、车辆如何精准停到洗车位、洗完后的质量检测等等。短期内可能还是需要人工参与，但长远看这个场景确实有可能实现。到那时候咱们可能就是在家喝着茶，车自己出去洗完再回来，挺科幻的。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 9, "speaker": "user", "text": "确实，自动驾驶去洗车这个场景挺有想象空间的。不过我更关注的是洗车本身的智能化，你知道吗，现在已经有智能洗车机器人了，完全不需要人工操作，用机械臂和传感器自动识别车型，然后精准清洗。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 9, "speaker": "assistant", "text": "对，智能洗车机器人现在发展得挺快的。我了解到最新的一些机器人系统已经配备了3D视觉识别和AI算法，能够自动扫描车身轮廓，识别出车型、尺寸，甚至能检测出哪些地方比较脏需要重点清洗。还有一些高端的系统用上了柔性机械臂，可以根据车身曲线调整清洗角度和力度，既洗得干净又不伤车漆。比传统的龙门式洗车机智能多了，而且洗一辆车的时间能缩短到5分钟左右。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 10, "speaker": "user", "text": "哈哈，对！智能洗车机器人确实厉害。不过我更关心的是，咱们这车的清洁度传感器数据怎么样？你能帮我看看车身现在到底有多脏吗？我想知道具体的清洁度数值。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 10, "speaker": "assistant", "text": "正在为您检查车辆清洁度传感器数据...已查到，当前车身清洁度为62%，前挡风玻璃清洁度78%，侧窗清洁度70%。看来车身确实有些脏了，灰尘和污渍主要集中在车身下半部分和轮毂附近，建议清洗一下。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "get_system_status", "description": null, "arguments": {"item": "vehicle_cleanliness"}}}]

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
    - **时间**：必须使用 无 作为事件发生的时间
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

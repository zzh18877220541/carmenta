# User Prompt #59

- **Agent**: user
- **ID**: 59
- **Time**: 2025-12-30 19:34:11
- **Session**: 6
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
{"name": "试驾-4S店", "description": "前往4S店试驾，需预约时间提醒与路线时间缓冲"}

场景类型：memory

时间信息：
- 当前时间：2024-06-20 06:41:22
- 前置记忆事件时间：2024-06-20 07:28:34（今天）

需要告知助手的前置记忆（仅 pre 场景有效）：
[]

当前需要演绎的阶段（第 10 个，共 12 个）：
应用驾驶偏好-停车习惯：到达4S店后优先推荐符合用户偏好的停车区域

本`session`的每一轮对话：
[{"id": 1, "speaker": "user", "text": "面壁同学", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "早上好！提醒您今天早上7点半有试驾小鹏G9的预约，地点在杭州市滨江区江南大道3888号小鹏汽车4S店。现在是6点41分，还有不到50分钟，需要我帮您规划一下路线吗？", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "user", "text": "好的，麻烦帮我设置一个提醒，7点15分提醒我准备出发去试驾，这样时间应该来得及。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "好的，已为您设置7点15分的出发提醒。这样您有15分钟准备时间，应该来得及。需要我现在帮您规划一下去4S店的路线吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "add_schedule", "description": null, "arguments": {"title": "准备出发去试驾", "start_time": "2024-06-20 07:15:00", "end_time": "2024-06-20 07:30:00", "description": "提醒出发前往杭州市滨江区江南大道3888号小鹏汽车4S店试驾小鹏G9", "reminder_minutes": 0}}}, {"id": 3, "speaker": "user", "text": "好的，麻烦你帮我规划一下路线，看看现在路况怎么样，大概需要多久能到。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "好的，我来帮您规划路线。请问您现在在哪里呢？是在家里还是在公司？我需要知道出发地点才能为您规划最佳路线和预估时间。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "ask_user", "description": null, "arguments": {"question": "请问您现在在哪里？我需要知道您的出发地点才能为您规划最佳路线。"}}}, {"id": 4, "speaker": "user", "text": "我现在在家里，西湖区文三路这边。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "正在为您规划从西湖区文三路到滨江区江南大道3888号小鹏汽车4S店的路线...已规划完成！推荐路线全程约15公里，目前路况良好，预计行驶时间25分钟左右。建议您7点05分左右出发比较合适，这样可以提前到达，有充足的时间办理试驾手续。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "path_planning", "description": null, "arguments": {"start_lat": 30.2797, "start_lon": 120.1306, "end_lat": 30.2098, "end_lon": 120.2107}}}, {"id": 5, "speaker": "user", "text": "说起来，我这次主要是想看看G9的智能驾驶表现怎么样。我现在开的是P7，XPILOT已经用得挺顺手了，不知道G9上的新系统会有什么提升？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "assistant", "text": "您用P7的XPILOT体验应该很不错！G9搭载的是XNGP智能辅助驾驶系统，相比P7有不少升级。首先硬件上用了双激光雷达，感知能力更强了，尤其是在复杂路况下的识别更准确。软件层面XNGP支持高速和城市NGP，可以自动变道、上下匝道，城区里也能自动过红绿灯、避让行人。您今天试驾正好可以重点体验一下，看看和P7的XPILOT比起来，在流畅度和智能决策上有什么不同的感受。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 6, "speaker": "user", "text": "对了，在去4S店的路上，帮我放点音乐吧，来点节奏感强一点的，提提神。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 6, "speaker": "assistant", "text": "好的，正在为您播放适合驾驶的节奏感强劲音乐...已开始播放！给您准备了周杰伦、林俊杰和一些电子音乐的歌单，提神醒脑，路上听着正合适。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "music_play", "description": null, "arguments": {"singer": "周杰伦,林俊杰,Marshmello,Alan Walker", "song": ""}}}, {"id": 7, "speaker": "user", "text": "双激光雷达确实是个不小的升级，感知精度应该会好很多。不过我有点好奇，现在各家车企都在推自己的智能驾驶系统，像特斯拉的纯视觉方案、华为的ADS，你觉得小鹏这套激光雷达加视觉融合的路线，在技术发展趋势上算是主流方向吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 7, "speaker": "assistant", "text": "这是个很好的问题！从技术发展趋势来看，激光雷达加视觉融合确实是目前比较主流的路线。特斯拉的纯视觉方案虽然成本低，但在恶劣天气和复杂光照条件下容易出现识别问题。激光雷达的优势在于能提供精准的3D距离信息，不受光线影响，和视觉融合后能互补短板，冗余度更高，安全性也更有保障。华为、小鹏、蔚来现在都在走这条路线。不过长远来看，纯视觉如果算法足够强大，理论上也能达到很高的水平，关键还是看算力和数据积累。您今天试驾的时候可以重点体验一下激光雷达在识别静止障碍物、加塞车辆这些场景下的表现，会比较直观。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 8, "speaker": "user", "text": "说到这个，我前几天看到新闻说苹果发布了Vision Pro的国行版本，6月28号就开售了。你觉得这种空间计算设备未来会不会也应用到车机系统里？比如AR导航投影到挡风玻璃上，或者用手势控制车机什么的。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 8, "speaker": "assistant", "text": "您这个想法很前瞻！AR-HUD抬头显示其实已经在逐步应用了，像奔驰的S级、小鹏G9都配备了AR导航，能把转向箭头直接投射到路面上，比传统导航直观多了。至于Vision Pro这类空间计算设备，手势控制和眼球追踪技术确实很有潜力。不过车载场景和日常使用还是有区别的，驾驶时需要保证安全性，手势操作不能太复杂，眼球追踪倒是可以用来检测疲劳驾驶。我觉得未来5年内，AR导航会成为中高端车的标配，手势控制可能会先在副驾娱乐系统上普及，等技术更成熟了再应用到主驾。您今天试驾G9的时候可以体验一下它的AR-HUD，看看实际效果怎么样。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 9, "speaker": "user", "text": "对了，车里有点热，帮我把空调温度调低一点，调到23度吧，舒服一些。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 9, "speaker": "assistant", "text": "好的，正在为您调节空调温度...已调至23度，这个温度应该会比较舒适。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "adjust_temperature", "description": null, "arguments": {"temperature": 23}}}, {"id": 10, "speaker": "user", "text": "哈哈，说到这个，我想起一个冷笑话。你知道为什么程序员总是分不清万圣节和圣诞节吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 10, "speaker": "assistant", "text": "哈哈，因为 Oct 31 == Dec 25！八进制的31等于十进制的25嘛。这个梗确实很程序员，看来您也是技术圈的。说到这个，我也想起一个：为什么自动驾驶工程师不喜欢开手动挡的车？因为他们总想着「这个应该可以自动化「！", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}]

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
    - **时间**：必须使用 2024-06-20 07:28:34（今天） 作为事件发生的时间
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

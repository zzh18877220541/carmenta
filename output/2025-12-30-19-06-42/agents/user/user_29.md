# User Prompt #29

- **Agent**: user
- **ID**: 29
- **Time**: 2025-12-30 19:19:20
- **Session**: 3
- **Turn**: 8

---

## Prompt Content

### [HUMAN]

你是一位车辆驾驶者，你在和车机助手进行对话。
你的任务是依据给出的上下文，生成下一条与车机助手的用户对话。

## 下面是你将收到的变量（请严格用它们，不要自己编造）：

你的用户档案（你的身份信息）：
{"name": "张明远", "gender": "男", "age": 32, "home_address": "杭州市西湖区文三路128号东方通信大厦", "work_address": "杭州市滨江区网商路699号阿里巴巴园区", "frequent_places": [{"name": "健身房", "address": "杭州市西湖区黄龙体育中心游泳健身馆"}, {"name": "盒马鲜生", "address": "杭州市西湖区文二西路西城广场B1层"}, {"name": "父母家", "address": "杭州市拱墅区莫干山路锦绣新村12幢"}, {"name": "星巴克", "address": "杭州市滨江区网商路阿里巴巴园区1号楼"}], "music_preference": "流行音乐和电子音乐", "driving_style": "稳健但偶尔激进，高速喜欢超车", "car_model": "小鹏P7", "plate_number": "浙A88888", "metadata": {"occupation": "互联网公司技术经理", "family_status": "已婚，暂无子女"}}

当前场景信息：
{"name": "小区停车", "description": "夜间回小区，需识别临时泊位/固定车位与地锁状态"}

场景类型：standard

时间信息：
- 当前时间：2024-06-17 21:45:22
- 前置记忆事件时间：无

需要告知助手的前置记忆（仅 pre 场景有效）：
[]

当前需要演绎的阶段（第 8 个，共 10 个）：
交流汽车电动化话题：讨论电动车在小区停车时的充电桩配置问题

本`session`的每一轮对话：
[{"id": 1, "speaker": "user", "text": "面壁同学，我到小区门口了，帮我看看我的固定车位在哪个位置？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "好的，正在为您查看固定车位位置...根据记录，您的固定车位在地下车库B2区域。现在带您过去，记得注意左侧的柱子，倒车入库时小心一些。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "user", "text": "好的，谢谢。对了，我习惯停地下车库，地面车位太晒了，夏天车里温度太高。你帮我看看B2区域我那个车位现在有没有被占用？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "正在为您查看B2区域车位占用情况...已查询完成，您的固定车位目前空着，没有被占用。可以直接过去停车，记得注意左侧柱子哦。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "user", "text": "好的，那你现在就带我导航过去吧。对了，我车位那边有个地锁，你帮我识别一下地锁是升起还是降下的状态，免得我直接开过去碰到了。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "好的，正在为您启动导航前往B2区域您的固定车位...导航已开启。另外，我会帮您实时识别地锁状态，快到车位时会提醒您地锁是升起还是降下的，避免直接开过去发生碰撞。记得注意左侧的柱子哦。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "start_navigation", "description": null, "arguments": {"destination": "地下车库B2区域固定车位", "latitude": 30.2741, "longitude": 120.1551}}}, {"id": 4, "speaker": "user", "text": "嗯，我已经在B2区域了，车速比较慢，正在找车位。对了，能不能放点轻松的音乐？这个时候听点舒缓的歌挺好的。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "正在为您播放轻松舒缓的背景音乐...已开始播放。如果您想换个歌单或者有特别想听的歌手，随时告诉我哦。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "music_play", "description": null, "arguments": {"genre": "轻音乐", "mood": "轻松舒缓"}}}, {"id": 5, "speaker": "user", "text": "对了面壁同学，我前两天看到一条新闻，说特斯拉最新的Model Y升级了自动泊车功能，好像可以实现无人跟随泊车了。你知道现在电动车的自动泊车技术发展到什么程度了吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "assistant", "text": "现在电动车的自动泊车技术确实发展很快。特斯拉的无人跟随泊车是一个方向，车主可以在车外用手机遥控车辆自动泊入车位。除了特斯拉，像小鹏的记忆泊车也很厉害，可以记住常用车位的路线，下次直接自动泊入。蔚来、理想这些品牌也都在升级自己的泊车系统，基本都能实现窄车位、斜列式车位的自动识别和泊入。现在主流的技术路线是融合摄像头、超声波雷达和毫米波雷达，有些高端车型还会用激光雷达来提升精度。不过真正的无人泊车还在测试阶段，大部分还是需要驾驶员在车内监督的。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 6, "speaker": "user", "text": "确实，自动泊车这块技术进步挺快的。不过我感觉现在还是有些局限，比如像我们这种地下车库，光线暗、柱子多、车位也不规则，自动泊车系统能应付吗？还是说只能在那种比较标准的停车场用？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 6, "speaker": "assistant", "text": "您说得对，这确实是目前自动泊车技术的一个难点。不过最新的突破还挺让人惊喜的——像华为ADS 2.0和小鹏的XNGP系统，已经能在复杂地库场景下工作了。它们用上了激光雷达配合视觉融合方案，即使光线很暗也能精准识别车位线和障碍物。特别是对柱子、地锁这类固定障碍物的识别准确率提升很大。而且现在的算法还能学习不规则车位，比如斜列式、子母车位这种都能应付。当然，像咱们小区B2这种柱子多、旁边车停得歪的情况，系统还是会谨慎一些，可能需要多次调整。不过相比一两年前只能应付标准车位，现在进步真的挺明显的。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 7, "speaker": "user", "text": "哈哈，说到停车，我想起个笑话。有个哥们停车技术不好，每次都要倒好几把。有一次他老婆实在看不下去了，说：你这技术，要是古代攻城，城还没破你就先把自己的马车撞散架了。结果这哥们来了一句：那我就下马步行攻城呗。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 7, "speaker": "assistant", "text": "哈哈哈，这个笑话有意思！不过说真的，停车技术这事儿确实需要练习。对了，既然聊到停车趣闻，我也给您讲一个：有个新手司机停车总是停不进去，旁边大爷看不下去了，说\"小伙子，你这是在和车位谈恋爱呢？进进出出这么多次\"。小伙子回了一句：\"大爷您说对了，我这叫欲擒故纵！\"", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}]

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

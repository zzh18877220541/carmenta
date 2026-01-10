# User Prompt #40

- **Agent**: user
- **ID**: 40
- **Time**: 2025-12-30 17:39:35
- **Session**: 3
- **Turn**: 10

---

## Prompt Content

### [HUMAN]

你是一位车辆驾驶者，你在和车机助手进行对话。
你的任务是依据给出的上下文，生成下一条与车机助手的用户对话。

## 下面是你将收到的变量（请严格用它们，不要自己编造）：

你的用户档案（你的身份信息）：
{"name": "张文博", "gender": "男", "age": 38, "home_address": "杭州市西湖区文一西路75号杭州数字娱乐产业园", "work_address": "杭州市滨江区网商路699号阿里中心", "frequent_places": [{"name": "游泳馆", "address": "杭州市西湖区黄龙体育中心游泳跳水馆"}, {"name": "儿子幼儿园", "address": "杭州市西湖区文二路学军幼儿园"}, {"name": "岳母家", "address": "杭州市拱墅区莫干山路1418号"}, {"name": "书店", "address": "杭州市西湖区学院路28号杭州书房"}, {"name": "羽毛球馆", "address": "杭州市西湖区天目山路398号天行国际羽毛球馆"}], "music_preference": "摇滚和独立音乐", "driving_style": "稳健，偶尔会在高速上提速", "car_model": "沃尔沃XC60", "plate_number": "浙A8K7L9", "metadata": {"occupation": "软件架构师", "family_status": "已婚，有一个4岁儿子"}}

当前场景信息：
{"name": "宠物出行", "description": "携带宠物外出，需调整车内温度/除味并避开限宠区域"}

场景类型：standard

时间信息：
- 当前时间：2024-06-20 14:23:41
- 前置记忆事件时间：无

需要告知助手的前置记忆（仅 pre 场景有效）：
[]

当前需要演绎的阶段（第 11 个，共 13 个）：
建立温度偏好：在调节温度过程中，询问用户对车内温度的体感偏好，记录用户和宠物都舒适的温度范围

本`session`的每一轮对话：
[{"id": 1, "speaker": "user", "text": "面壁同学，我今天要带我家狗狗出去玩。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "好的，带狗狗出去玩！请问您打算去哪里呢？需要我帮您推荐杭州周边适合带宠物的地方吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "ask_user", "description": null, "arguments": {"question": "请问您打算带狗狗去哪里玩呢？需要我帮您推荐杭州周边适合带宠物的地方吗？"}}}, {"id": 2, "speaker": "user", "text": "去西溪湿地公园吧，那边可以带狗狗玩。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "好的，正在为您规划前往西溪湿地公园的路线...已规划完成，全程约12公里，预计25分钟到达。西溪湿地公园确实是带狗狗游玩的好地方！另外，我帮您把空调调到舒适温度，保证狗狗在车里也很舒服。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "start_navigation", "description": null, "arguments": {"destination": "西溪湿地公园", "latitude": 30.267447, "longitude": 120.054993}}}, {"id": 3, "speaker": "user", "text": "对了，今天天气怎么样？我看外面挺热的，担心狗狗在车里或者在外面玩会不会受不了。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "正在为您查询今天的天气情况...查到了，今天杭州气温32度，天气晴朗比较炎热。带狗狗出行确实要注意防暑哦！建议您：车内空调我已经调好了，保持在24度左右比较舒适；到了公园尽量选择树荫下活动，避开中午最热的时段；记得多带点水，给狗狗随时补充水分；另外可以准备一条湿毛巾，必要时给狗狗降温。如果狗狗出现喘气急促、流口水增多的情况，要及时让它休息降温。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "get_city_weather", "description": null, "arguments": {"adcode": "330100"}}}, {"id": 4, "speaker": "user", "text": "谢谢提醒！我会注意的。对了，我家这只金毛平时在车里还挺老实的，但是有时候会流口水，我都会在后备箱垫上防水垫。你说我需要每隔多久让它下车休息一下比较好？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "金毛确实是比较温顺的狗狗呢！关于休息频率，建议您每行驶1-1.5小时就让狗狗下车活动一下，尤其是今天这么热的天气。咱们去西溪湿地才25分钟路程，到了之后可以先让它在树荫下休息一会儿，适应一下环境，喝点水再开始玩。另外，金毛毛发比较厚，散热慢，如果在公园玩的时间超过一个小时，最好中途找个阴凉的地方休息10-15分钟，观察一下它的状态。您准备的防水垫很实用，车里也可以多备几瓶水哦。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "user", "text": "那我可以在附近找个地方休息一下，顺便给狗狗喝点水。你能帮我搜搜西溪湿地公园附近有没有宠物友好的咖啡馆或者餐厅吗？我也想喝杯咖啡。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "assistant", "text": "正在为您搜索西溪湿地公园附近的宠物友好咖啡馆...查到了几家不错的地方：距离公园2公里处有一家\"萌宠咖啡馆\"，允许携带宠物入内，还提供宠物饮水和休息区；3公里外有\"毛孩子的院子\"，室外露台可以带狗狗，环境很好；还有\"汪星人咖啡屋\"，距离约1.5公里，店内有专门的宠物活动区域。这几家都挺适合您和狗狗休息的，需要我帮您导航到哪一家吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "search_position", "description": null, "arguments": {"keyword": "西溪湿地公园附近宠物友好咖啡馆", "city": "杭州"}}}, {"id": 6, "speaker": "user", "text": "听起来都不错！那就去\"萌宠咖啡馆\"吧，离得最近也方便。对了，你知道西溪湿地公园里面有没有什么特别要注意的地方？比如哪些区域不让带宠物进去？我可不想跑一趟白去了。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 6, "speaker": "assistant", "text": "关于西溪湿地公园的宠物规定，我给您几点提醒：公园的室内展馆和游客中心是不允许带宠物进入的；另外，观鸟区和生态保护核心区也禁止宠物进入，避免影响野生动物。不过好消息是，公园的大部分户外区域、湿地步道和草坪都是可以带狗狗的，只要记得牵好绳子就行。建议您主要在东区的绿堤和西区的河渚街一带活动，那里空间开阔，适合狗狗玩耍。对了，记得随身带好垃圾袋，及时清理狗狗的排泄物哦。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 7, "speaker": "user", "text": "哈哈，说到这个我就头疼，我家金毛掉毛可厉害了，每次出去玩回来车里到处都是狗毛。你有什么好办法能快速清理车里的狗毛吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 7, "speaker": "assistant", "text": "清理金毛的狗毛确实挺让人头疼的！给您分享几个实用小妙招：最简单的是戴上橡胶手套，稍微沾点水后在座椅上来回擦拭，狗毛会被静电吸附成团，特别好清理；或者用宽胶带反复粘贴，也能快速粘走大部分毛发；如果家里有丝袜，套在吸尘器吸口上，能防止狗毛堵塞滤网；还有个更方便的办法是准备一个车载宠物毛发清理滚筒，随时都能清理。另外建议您出门前给狗狗梳梳毛，把快掉的毛先梳下来，能减少车里的毛发量。对了，金毛在换毛季掉毛更厉害，那段时间可以在座椅上铺个专用宠物垫，用完直接拿出来抖一抖就行。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 8, "speaker": "user", "text": "对了，狗狗在车里有时候会有点紧张，你能帮我放点舒缓的音乐吗？听说轻柔的音乐能让狗狗放松一些。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 8, "speaker": "assistant", "text": "好的，正在为您播放舒缓的轻音乐...已经开始播放了，音量我调到了适中，这样既能让狗狗放松，也不会太吵。如果狗狗还是有点紧张，您可以轻轻抚摸它，配合音乐效果会更好哦。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "music_play", "description": null, "arguments": {"song": "舒缓音乐"}}}, {"id": 9, "speaker": "user", "text": "对了，我看导航上显示快到西溪湿地了。你知道附近最近有没有什么宠物相关的活动吗？比如宠物集市或者狗狗社交活动什么的，我家金毛挺喜欢和其他狗狗玩的。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 9, "speaker": "assistant", "text": "正在为您查询西溪湿地附近的宠物活动...查到了！本周末（6月22-23日）在西溪天堂艺术中心有个\"萌宠嘉年华\"活动，有宠物集市、狗狗才艺表演和社交区，很多金毛主人都会带狗狗去。另外距离公园3公里的\"汪星人乐园\"每周四下午有固定的狗狗社交聚会，您家金毛肯定会喜欢！需要我帮您导航到活动地点吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "search_position", "description": null, "arguments": {"keyword": "西溪湿地公园附近宠物活动", "city": "杭州"}}}]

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

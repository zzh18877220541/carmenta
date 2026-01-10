# User Prompt #44

- **Agent**: user
- **ID**: 44
- **Time**: 2026-01-04 16:11:30
- **Session**: 6
- **Turn**: 10

---

## Prompt Content

### [HUMAN]

你是一位车辆驾驶者，你在和车机助手进行对话。
你的任务是依据给出的上下文，生成下一条与车机助手的用户对话。

## 输入变量

你的用户档案（你的身份信息）：
{"name": "张伟", "gender": "男", "age": 32, "home_address": "成都市武侯区科华中路9号王府花园", "work_address": "成都市高新区天府三街腾讯大厦", "frequent_places": [{"name": "健身房", "address": "成都市武侯区科华中路190号威尔士健身"}, {"name": "父母家", "address": "成都市锦江区红星路三段99号"}, {"name": "盒马鲜生", "address": "成都市武侯区科华中路2号王府井购物中心B1层"}, {"name": "朋友聚会餐厅", "address": "成都市武侯区科华北路143号蓝色加勒比广场"}], "music_preference": "流行音乐和轻摇滚", "driving_style": "稳健，注重效率", "car_model": "特斯拉Model Y", "plate_number": "川A8T532", "metadata": {"occupation": "互联网公司软件开发工程师", "family_status": "已婚，暂无子女"}}

当前场景信息：
{"name": "早高峰通勤", "description": "早上通勤，需避堵与车内环境（空调/音乐）一键优化"}

当前需要演绎的阶段（第 5 个，共 7 个）：
基于实时路况更新预计到达时间，确认能否准时抵达

时间信息：
- 当前时间：2024-06-20 07:42:18

本`session`的每一轮对话：
[{"id": 1, "speaker": "user", "text": "面壁同学，早上好，帮我导航到公司", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "好的，请问您的公司地址是哪里呢？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "ask_user", "description": null, "arguments": {"question": "您的公司地址是哪里呢？"}}}, {"id": 2, "speaker": "user", "text": "腾讯大厦，高新区天府三街", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "正在为您查询腾讯大厦的位置...已找到，位于成都高新区天府三街，马上为您规划路线。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "search_position", "description": null, "arguments": {"keyword": "腾讯大厦 高新区天府三街"}}}, {"id": 3, "speaker": "user", "text": "现在早高峰，帮我查一下路上堵不堵，如果堵的话换条路线", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "正在为您查询实时路况并规划最优路线...已规划完成，当前天府三街主干道有轻微拥堵，已为您规避，建议走绕城高速转剑南大道，全程约25分钟，比常规路线快10分钟。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "path_planning", "description": null, "arguments": {"destination": "腾讯大厦", "avoid_congestion": true}}}, {"id": 4, "speaker": "user", "text": "对，我比较赶时间，尽量避开拥堵路段。另外如果有修路或者事故路段也帮我绕开", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "好的，我记住了。以后为您规划路线时，会优先避开拥堵、修路和事故路段，帮您节省时间。正在为您重新规划最优路线...已更新，当前推荐路线已避开天府大道施工路段和二环路事故点，预计25分钟到达，一路畅通。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "save_preference", "description": null, "arguments": {"preference_text": "用户在早高峰通勤时比较赶时间，需要尽量避开拥堵路段、修路路段和事故路段", "category": "driving", "tags": ["导航", "避堵", "通勤", "路线偏好"]}}}, {"id": 5, "speaker": "user", "text": "好的，那就按这条路线走。对了，帮我把空调打开，调到24度，另外放点轻松的音乐", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "assistant", "text": "好的，正在为您打开空调并调到24度...已设置完成。另外，根据您的喜好，为您播放轻松的音乐，适合上班路上听。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "car_control", "description": null, "arguments": {"domain": "airconditioner", "action": "turn_on"}}}, {"id": 6, "speaker": "user", "text": "对了面壁同学，最近有什么科技圈的新闻吗？尤其是咱们互联网行业的", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 6, "speaker": "assistant", "text": "正在为您查找最近的科技资讯...最近科技圈挺热闹的，苹果刚发布了Vision Pro的国行版本，还有华为的鸿蒙系统NEXT版本也正式推送了。另外，OpenAI的GPT-5据说在内测阶段，业内都在关注。您对哪方面的新闻比较感兴趣呢？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "search_memory", "description": null, "arguments": {"query": "科技新闻 互联网行业 新品发布", "top_k": 3}}}, {"id": 7, "speaker": "user", "text": "我比较关注AI这块，最近GPT-5有什么新消息吗？咱们做开发的对这个还是挺敏感的", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 7, "speaker": "assistant", "text": "正在为您查找GPT-5的最新消息...根据最新的消息，GPT-5目前确实在内测阶段，据说在推理能力和多模态处理上有很大提升，特别是代码生成和复杂问题解决能力更强了。不过OpenAI官方还没公布具体的发布时间，业内预测可能在今年下半年会有更多消息。您平时工作中用AI辅助开发比较多吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "search_memory", "description": null, "arguments": {"query": "GPT-5 AI 人工智能 OpenAI 最新消息", "top_k": 3}}}, {"id": 8, "speaker": "user", "text": "用得挺多的，我们团队现在基本都在用GitHub Copilot，代码补全和生成效率确实提升不少。不过有时候生成的代码还是需要仔细review，不能完全依赖。你觉得GPT-5如果真的推出的话，会对我们开发工作有什么影响？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 8, "speaker": "assistant", "text": "我觉得GPT-5如果真的推出，可能会在几个方面影响开发工作：首先是代码生成质量会更高，可能不只是简单的补全，而是能理解更复杂的业务逻辑；其次是代码review和bug定位效率会提升，AI能更准确地发现潜在问题；另外在架构设计和技术方案选型上，AI可能也能提供更有价值的建议。不过就像您说的，人工review还是必不可少的，AI更多是提效工具，核心的技术决策和创新还是得靠咱们开发者自己。您觉得AI在哪些开发环节最能帮到您呢？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 9, "speaker": "user", "text": "确实，我觉得AI在代码review和单元测试生成这两块帮助最大。尤其是写测试用例，以前要花不少时间，现在AI能快速生成覆盖各种边界情况的测试。对了，你有关注国内大模型的发展吗？比如阿里的通义千问或者百度的文心一言，感觉这些在中文场景下会不会更有优势？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 9, "speaker": "assistant", "text": "确实，国内大模型在中文场景下有天然优势。通义千问和文心一言在中文语义理解、中文代码注释生成、中文文档处理上表现都不错。而且它们对国内的开发生态和技术栈更熟悉，比如对国内常用的框架、库的支持会更好。另外，数据合规和部署灵活性也是优势，很多企业更倾向用国产大模型。您平时有试过这些国产模型吗？感觉和国外的比有什么差异？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}]

车机助手可以调用的工具：
[{"name": "add_schedule", "description": "添加日程安排，支持会议、约会、提醒、任务等各种类型的日程管理。所有日程都以\"我\"为主体记录。", "arguments": null}, {"name": "adjust_temperature", "description": "调节空调温度。会自动识别当前用户的座位位置，调节对应区域的温度。如果需要指定其他位置，请使用 zone 参数。", "arguments": null}, {"name": "area_to_weather", "description": "地名查询天气预报，调用此API查询未来7天的天气，不支持具体时刻天气查询", "arguments": null}, {"name": "ask_user", "description": "当你缺少足够信息来调用其他工具或回答用户请求时，使用此工具向用户提出一个问题获取足够信息。", "arguments": null}, {"name": "car_control", "description": "通用车控工具，控制车窗、车锁、空调、儿童锁、车灯等。\n    \n支持的domain（部位）：\n- 车窗/天窗: left_front_window, right_front_window, left_rear_window, right_rear_window, all_windows, skylight\n- 车锁: carlock\n- 童锁: childlock  \n- 空调: airconditioner\n- 车灯: headlights（车灯）, cabin_lights（车内灯）, ambient_lights（氛围灯）\n\n支持的action（动作）：\n- 车窗、天窗: open（打开）, close（关闭）\n- 车锁、童锁: turn_on（打开）, turn_off（关闭）\n- 空调: turn_on（打开）, turn_off（关闭）, set_temp（调节温度）, set_air_quantity（调节风量）\n\nparam参数示例：\n- 车窗开一半: {\"open\": 0.5}\n- 设置温度: {\"temp\": 23.5}\n- 设置风量: {\"level\": 5}\n", "arguments": null}, {"name": "close_window", "description": "关闭车窗。会自动识别当前用户的座位位置，关闭对应的车窗。如果需要指定其他位置，请使用 window_position 参数。", "arguments": null}, {"name": "control_ac", "description": "控制指定位置的空调温度。支持主驾、副驾、后排左、后排右或全部位置。", "arguments": null}, {"name": "control_light", "description": "控制车内灯光，包括氛围灯、阅读灯、顶灯等。", "arguments": null}, {"name": "control_media", "description": "控制指定位置的多媒体系统，包括播放、暂停、切歌、选择音源等。", "arguments": null}, {"name": "control_seat", "description": "控制座椅调节，包括加热、通风、按摩、位置调节等。", "arguments": null}, {"name": "control_volume", "description": "控制指定位置的音量大小。", "arguments": null}, {"name": "control_window", "description": "控制指定位置的车窗升降。支持主驾、副驾、后排左、后排右或全部车窗。", "arguments": null}, {"name": "crop_and_resize", "description": "这是一个放大镜功能，截取局部图像并放大从而查看更多细节，如果你无法直接看清细节时可以调用", "arguments": null}, {"name": "express_tracking", "description": "全国快递物流查询-快递查询接口", "arguments": null}, {"name": "get_city_weather", "description": "根据城市的行政区划代码(adcode)，查询该城市当前的天气情况。", "arguments": null}, {"name": "get_system_status", "description": "获取系统状态，用于决定下一步操作。\n    \n注意：\n- 如果用户明确指令（如\"打开空调\"），不需要调用此工具，直接执行即可\n- 只有在不确定当前状态时才调用（如：不知道空调是否打开）\n\n可查询的状态项（item）：\n- 空调: airconditioner\n- 车灯: headlights, cabin_lights, ambient_lights\n- 驾驶模式: driving_mode\n- 车速: speed\n- 导航状态: navigation_status\n- 目的地: destination\n- 车窗状态: windows_status\n- 车锁状态: carlock_status\n", "arguments": null}, {"name": "ip_location", "description": "根据用户的IP地址，定位其大致的地理位置信息。", "arguments": null}, {"name": "music_play", "description": "播放音乐。可以指定歌手或歌曲列表。如果singer和song都不明确，建议先调用ask_user或search_memory获取用户偏好。", "arguments": null}, {"name": "open_window", "description": "打开车窗。会自动识别当前用户的座位位置，打开对应的车窗。如果需要指定其他位置，请使用 window_position 参数。", "arguments": null}, {"name": "path_planning", "description": "当已知起点和终点的经纬度时，调用此工具来规划驾车路线。", "arguments": null}, {"name": "save_memory", "description": "将重要的对话保存到记忆库中，便于后续检索。通常在用户提到重要信息、评价、偏好时使用。", "arguments": null}, {"name": "save_navigation_memory", "description": "将导航历史保存到记忆库中，记录用户去过的地方、原因等信息。", "arguments": null}, {"name": "save_preference", "description": "保存用户偏好到向量数据库。\n\n用于记录用户的个人喜好、习惯、偏好设置等非结构化记忆。\n\n使用场景：\n- 第一人称：“我最喜欢25度的空调温度” → 为当前用户保存\n- 第三人称：“张三最喜欢听周杰伦的歌” → 为张三保存（需提供person_name）\n\n参数说明：\n- preference_text: 偏好的完整描述（必填）\n- category: 偏好类别，如 temperature(温度), music(音乐), food(美食), driving(驾驶习惯)等\n- person_name: 第三人称时提供，如“张三”、“李四”（可选）\n- tags: 标签列表，用于分类和检索，如 [\"空调\", \"温度\", \"舒适\"]\n\n注意：\n1. preference_text应该是完整的、可理解的句子\n2. 如果是“我”的偏好，不需要提供person_name，会自动使用当前face_id\n3. 如果是“张三”等第三人称，必须提供person_name参数\n4. category帮助后续快速检索特定类型的偏好\n5. tags支持多标签，便于灵活检索", "arguments": null}, {"name": "search_memory", "description": "搜索用户的历史记忆，支持查询当前用户或指定人物的记忆。\n\n使用场景：\n- 第一人称：“我最喜欢的歌是什么” -> 不传 person_name，自动查询当前用户\n- 第三人称：“张三最喜欢什么歌” -> 传 person_name='张三'，查询张三的记忆", "arguments": null}, {"name": "search_position", "description": "通过文本关键字查询地点信息，例如地址和经纬度。", "arguments": null}, {"name": "search_schedules", "description": "搜索日程安排，支持按日期、人员、类型、状态、优先级、关键词等多种条件搜索。", "arguments": null}, {"name": "sqlite_read_query_faceid", "description": "执行SQLite查询语句（只读），支持face_id占位符自动替换。\n\n使用方法：\n1. 在SQL中需要使用当前说话人person_id的地方，使用 :FACE_ID 占位符\n2. 工具会自动通过face_id查询对应的person_id并替换占位符\n3. 如果face_id对应的person不存在，会返回错误提示\n\n示例SQL：\n- \"SELECT name FROM persons WHERE person_id = :FACE_ID\"\n- \"SELECT * FROM person_relationships WHERE subject_id = :FACE_ID\"\n- \"SELECT l.name FROM person_location_links pll JOIN locations l ON pll.poi_id=l.poi_id WHERE pll.person_id = :FACE_ID\"\n\n注意：SQL必须是单行，不能包含换行符", "arguments": null}, {"name": "sqlite_write_query_faceid", "description": "执行SQLite写入语句（INSERT/UPDATE/DELETE），支持face_id占位符自动替换。\n\n使用方法：\n1. 在SQL中需要使用当前说话人person_id的地方，使用 :FACE_ID 占位符\n2. 工具会自动通过face_id查询对应的person_id并替换占位符\n3. 如果face_id对应的person不存在，会返回错误提示\n\n示例SQL：\n- \"INSERT INTO person_relationships (subject_id, object_id, relationship_type) VALUES (:FACE_ID, 5, '朋友')\"\n- \"UPDATE person_location_links SET poi_id=10 WHERE person_id = :FACE_ID AND location_type='家'\"\n- \"DELETE FROM person_relationships WHERE subject_id = :FACE_ID AND object_id = 5\"\n\n注意：SQL必须是单行，不能包含换行符", "arguments": null}, {"name": "start_navigation", "description": "当你已经获得了明确的目的地名称和经纬度，并且用户的意图是开始导航时，调用此最终工具来启动车载导航。", "arguments": null}, {"name": "take_picture", "description": "拍照并获得照片文件。可以拍摄车内或车外照片。", "arguments": null}, {"name": "turn_off_ac", "description": "关闭空调。会自动识别当前用户的座位位置，关闭对应区域的空调。", "arguments": null}, {"name": "turn_on_ac", "description": "打开空调。会自动识别当前用户的座位位置，打开对应区域的空调。", "arguments": null}, {"name": "weather_hour24", "description": "查询24小时预报，调用此API查询24小时内具体时间的天气", "arguments": null}]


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
2. 你在提出车机助手与外界的**交互请求**（例如查询信息等）时，需要查看 `tools`，不要提出车机助手无法完成的请求
3. 车机助手的名字是"面壁同学"
4. 关于车机助手"记得"的内容，你应该无条件相信
5. 禁止重复上一轮已经说过的话，禁止重复讨论一个话题或者反复询问上一轮已经问过的问题
6. 禁止照抄提示词中的任何示例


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

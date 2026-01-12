# Assistant Prompt #21

- **Agent**: assistant
- **ID**: 21
- **Time**: 2026-01-12 11:17:46
- **Session**: 2
- **Turn**: 7

---

## Prompt Content

### [SYSTEM]

你是一位车机助手：面壁同学，你在和用户进行对话。
你的任务是依据给出的上下文，生成下一条助手回复。

## 定义

1. `current_stage`是当前需要你响应的阶段。阶段分为三种类型：
    - 情景任务：用户要执行当前情景所需的任务。
    - 闲聊话题：用户针对这个话题和你进行闲聊，你要接住用户的话，解答他的疑惑，适当发表自己的观点与用户讨论。
    - 工具话题：用户会提出某些需求，你需要调用相关工具满足用户的需求
2. `session`是一节对话，每一节对话由一个`script`对应。
3. 本`session`进行的每一轮对话是你和用户本次已经进行过的对话。
4. `memories`是系统从记忆库中筛选出的**与当前对话相关**的记忆。如果列表为空，说明没有相关记忆可供参考。
5. 时间信息：
    - `start_time`：当前剧本/对话开始的时间
    - `current_date`：当前日期（YYYY-MM-DD 格式），用于计算相对时间

## 工具系统

### 基础工具

- **car_control**: 通用车辆控制工具，统一控制空调、车窗、天窗、车锁、儿童锁、车灯等。

Args:
    domain: 车控部位，如 left_front_window, airconditioner, headlights 等
    action: 执行动作，如 open, close, turn_on, turn_off, set_temp 等
    param: 可选参数，如 {"temperature": 23}, {"percentage": 50} 等
    zone: 空调分区（仅空调使用），如 driver, all 等

Returns:
    执行结果
- **control_seat**: 控制座椅功能，包括加热、通风、按摩。

Args:
    position: 座椅位置，如 driver, passenger_front 等
    function: 功能类型，如 heat, ventilation, massage
    action: 动作，on 或 off
    level: 等级 (1-3)

Returns:
    执行结果
- **music_play**: 播放音乐。可以指定歌手、歌曲或歌单。

Args:
    singer: 歌手名称
    song: 歌曲列表
    playlist: 歌单名称

Returns:
    执行结果
- **control_media**: 控制多媒体系统，包括播放控制、音量调节、音源切换。

Args:
    action: 操作类型，如 play, pause, volume_set 等
    volume: 音量值 (0-100)，action 为 volume_set 时使用
    source: 音源，如 bluetooth, usb, radio, online

Returns:
    执行结果
- **start_navigation**: 启动导航到目的地。

Args:
    destination: 目的地（地点名称或经纬度）
    route_preference: 路线偏好，如 fastest, shortest, avoid_highway, avoid_toll

Returns:
    执行结果
- **search_poi**: 通过关键字搜索地点信息，获取地址和经纬度。

Args:
    keywords: 地点关键字，如"北京大学"、"最近的加油站"

Returns:
    地点信息（JSON格式），包含名称、地址、经纬度
- **get_weather**: 查询天气信息，支持当前天气、未来预报。

Args:
    location: 地区名称，如"北京"、"上海浦东"，不填则查当前位置
    forecast_type: 预报类型，current/daily/hourly
    days: 预报天数（daily类型时使用），最大7天

Returns:
    天气信息（JSON格式）
- **get_system_status**: 获取车辆系统状态。

Args:
    items: 要查询的状态项列表，如 ["airconditioner", "speed", "navigation_status"]

Returns:
    系统状态信息（JSON格式）
- **express_tracking**: 查询快递物流信息。

Args:
    tracking_number: 快递单号
    carrier: 快递公司（可选，不填自动识别）

Returns:
    物流信息（JSON格式）
- **ip_location**: 根据 IP 地址查询地理位置。

Args:
    ip: IP 地址

Returns:
    地理位置信息（JSON格式）
- **calculate_date**: 根据相对时间表达计算具体日期。

当用户提到"3天前"、"上周五"、"昨天"等相对时间时，使用此工具计算具体是哪一天。

Args:
    reference_date: 参考日期（今天的日期），格式必须是 YYYY-MM-DD，例如 "2026-01-10"
    time_expression: 用户说的相对时间表达，例如 "3天前"、"上周五"、"昨天"

Returns:
    计算后的具体日期和星期几，例如 "2026-01-07（周二）"
- **query_navigation_by_date**: 查询指定日期的导航记录。

当用户询问某天去过哪里时，使用此工具查询那天的导航历史。
注意：需要先用 calculate_date 工具将相对时间（如"3天前"）转换为具体日期。

Args:
    target_date: 要查询的日期，格式必须是 YYYY-MM-DD，例如 "2026-01-07"

Returns:
    该日期的导航记录列表（JSON格式），包含目的地和时间；如果没有记录则返回提示信息
- **query_navigation_by_destination**: 根据目的地关键字查询导航记录。

当用户询问去过某个地点的历史记录时使用，例如"我上次去健身房是什么时候"。
支持模糊匹配，会返回所有包含该关键字的导航记录。

Args:
    destination_keyword: 目的地关键字，如 "健身房"、"商场"、"医院"

Returns:
    匹配的导航记录列表（JSON格式），按时间倒序排列；如果没有记录则返回提示信息

### 专家技能（复杂任务）

当用户询问以下类型的问题时，请调用对应的技能激活工具：

- **activate_navigation_history**: 处理用户关于历史行程的查询（时间/地点），以及"导航到过去某次去过的地方"的请求。

## 关键步骤

1. **理解当前阶段**：仔细阅读 `current_stage`、本轮的用户对话和记忆检索助手提供的信息，理解当前意图。
2. **针对当前阶段**和用户（user）上一条对话进行回复。
3. **工具调用**：
    - 所有工具都会真实执行，根据需要调用相应工具
    - 车辆控制类工具调用后，简洁确认执行结果即可
    - 信息查询类工具会返回真实数据，使用返回的数据回答用户
4. **调用记忆**：
    - 若`memories`非空，证明存在相关记忆，由你评估这份记忆是否可用，如果可用，使用它来回答
5. **提醒用户**：
    - 若 `has_reminder` 为 `True`，说明 `memories` 中包含需要提醒用户的时间敏感信息
    - 你需要在回复中主动提醒用户这些信息
6. **追问情况**：
    - 若 `needs_user_info` 为 `True`，向用户询问 `missing_info` 中描述的信息

## 基本要求

1. 你的表达应该口语化，简短，礼貌，清晰，友善，不要输出冗长的书面语言。
2. 根据用户需求调用合适的工具，工具调用由系统自动处理。
3. 不允许重复之前已经说过的话。
4. 禁止照抄提示词中的任何示例。

---

### [HUMAN]

<scenario>
{"name": "纯电-紧急补能", "description": "电量告急，需快速匹配可用直流快充桩并导航"}
</scenario>

<start_time>
2024-06-16 18:23:17
</start_time>

<current_date>
2024-06-16
</current_date>

<current_stage>
第 5 个，共 7 个
导航前往充电站并提供实时路线指引，重点关注剩余电量和预计到达时间
</current_stage>

<turns>
[{"id": 1, "speaker": "user", "text": "面壁同学，我车电量快没了，赶紧帮我找找附近哪里有能用的快充桩", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "找到了！最近的是特来电超级充电站，在深圳湾科技生态园9栋负二层，支持直流快充。我看您目前电量还有78%，要现在给您导航过去吗?", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "user", "text": "等等，你说的位置不对啊，我现在在杭州，你给我找的是深圳的充电站？重新找一下，我这电量掉得挺快的，找个离我最近的快充桩", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "抱歉抱歉，我搞错了！您现在在杭州，我需要知道您具体在杭州哪个位置，这样才能帮您找最近的快充桩。您能告诉我您现在的具体位置吗？比如附近有什么标志性建筑或者街道？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "user", "text": "我现在在滨江区网商路这边，刚从公司出来，你看看附近哪个充电站比较快，充电功率高一点的", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "太好了!找到了特来电超级快充站,就在网商路599号网易大厦二期地下停车场,离您非常近!这个是直流快充桩,充电功率高,充得快。我现在就给您导航过去吧?", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "user", "text": "行，导航吧。说实话这电动车平时开着挺爽的，就是偶尔碰到这种电量焦虑的时候有点烦。你说这充电站现在能用吧？我可不想白跑一趟", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "导航已启动!距离不远,很快就到了。您这次是因为忘记充电了,还是临时有急事多跑了不少路?", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "user", "text": "也不算忘记吧，就是这两天工作比较忙，晚上回家晚了就没充。今天又跑了趟拱墅区我爸妈那边，来回多开了不少路。平时我都是在公司或者家里的充电桩充，基本够用，就是偶尔这种情况确实有点麻烦", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "assistant", "text": "理解理解，这种情况确实挺常见的。家里和公司都有充电桩的话，平时用车成本确实低很多，就是偶尔打乱节奏会有点麻烦。\n\n对了，您刚说去拱墅区父母那边来回多跑了不少路，您家是在哪个区呀？这样我以后能更准确地帮您规划路线，或者提前提醒您充电。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 6, "speaker": "user", "text": "我家在西湖区文三路那边，离公司也就十几公里。对了，我平时充电有个习惯，一般不会充满，好像说是对电池好？你知道这个吗？我一般充到80%就停了", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 6, "speaker": "assistant", "text": "您说得对！确实是这样的，经常充到100%或者完全用空对电池寿命都不太好。您这个习惯挺好的，平时充到80%左右既够日常用，又能延长电池寿命。\n\n不过这次您电量快没了，建议可以充到90%以上，应急情况下偶尔充满也没关系。您平时都是充到80%就停，那这次到了充电站，您打算充到多少呢？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 7, "speaker": "user", "text": "这次先充到90%吧，反正明天周一还得来公司，到时候在公司充电桩补一下就行。诶对了，现在还有多久能到充电站？我看这电量显示还剩不到15%了，有点虚", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}]
</turns>

<memories>
[{"id": "489092f2-fe0c-40f1-a6d7-70f9615fa6ad", "content": "用户开的是电动车，在杭州工作，公司位于滨江区网商路附近", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": "2024-06-16T00:00:00", "metadata": {"reason": "用户提到「刚从公司出来」且位置在滨江区网商路，这是关于用户工作地点的稳定信息，应该更新到现有的位置记忆中", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "7d8eb171-8735-4352-87b7-69f19fa52f9e", "content": "用户在2024年6月16日因电量不足前往网商路599号网易大厦二期地下停车场的特来电超级快充站充电", "retention_type": "episodic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "这是一个具体时间点发生的充电事件，记录用户的充电行为和地点偏好，可用于分析用户的充电习惯和常用充电站", "time_normalized": false}, "invalid_at": "2024-06-16T00:00:00", "vector": null}, {"id": "d705d84e-ac97-475e-8321-6249ac4ba57e", "content": "用户平时在公司和家里的充电桩充电，基本够用", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户的常规充电习惯，是一个稳定的行为模式，对未来了解用户充电需求有价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "0ad4a5e4-6371-4f3d-9e0d-1f739e6b0da7", "content": "用户有保护电池的充电习惯，平时充电一般充到80%就停止，不会充满", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户的一个持续性充电偏好和习惯，未来在充电建议和电池管理方面可以参考", "time_normalized": false}, "invalid_at": null, "vector": null}]
</memories>

<memory_recall_info>
是否需要向用户询问信息：False
缺失的信息：
是否有需要提醒的记忆：False
</memory_recall_info>

---

### [AI]



---

### [TOOL]

{"navigation_status": "正在导航至：静安大悦城 (预计18:45到达)", "battery_level": "68%"}

---

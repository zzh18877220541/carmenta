# Assistant Prompt #10

- **Agent**: assistant
- **ID**: 10
- **Time**: 2026-01-12 11:08:09
- **Session**: 1
- **Turn**: 6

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
{"name": "加油站补给", "description": "油量预警（针对混动/燃油车），需寻找顺路且油价合适的加油站"}
</scenario>

<start_time>
2024-06-15 10:23:45
</start_time>

<current_date>
2024-06-15
</current_date>

<current_stage>
第 4 个，共 6 个
行驶途中讨论汽车电动化趋势，对比燃油车与电动车的补能体验差异
</current_stage>

<turns>
[{"id": 1, "speaker": "user", "text": "面壁同学，仪表盘上油量警告灯亮了，帮我找找附近有没有顺路的加油站？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "我帮您找到了附近的中国石化加油站，在西湖区西溪路550号，距离您比较近。您要现在就导航过去加油吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "user", "text": "嗯，等一下，我平时加油其实更习惯去壳牌，你能帮我看看附近有没有壳牌的吗？另外我这车加95号汽油。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "找到了！附近有一家壳牌加油站，在朝阳公园南路10号，距离您不算太远。这家有95号汽油供应，您要导航过去吗?", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "user", "text": "行，就去这家壳牌吧。你帮我规划一下路线，看看大概几分钟能到？另外我油箱现在差不多快见底了，估计得加满，大概需要多少升？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "路线已规划好，按照最快路线预计8分钟左右就能到达。\n\n关于加油量的话，您的车油箱容量大概是多少升呢?这样我能帮您估算一下大概需要加多少升95号汽油。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "user", "text": "油箱容量是60升，现在油表显示快见底了，应该剩不到5升了吧，那就加满得加50多升。对了，这家壳牌的95号油价现在多少钱一升？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "user", "text": "说起加油，我有时候也在想，要是当初买了纯电车会不会更方便一些？你看我这特斯拉Model Y虽然不是燃油车，但每次找加油站还是挺麻烦的。电动车直接在家充电或者在公司充，感觉补能体验应该会好很多吧？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "assistant", "text": "哈哈，您说的特斯拉Model Y可是纯电动车啊，不需要加油的。我看您刚才说油箱60升、要加95号汽油，您实际开的应该是燃油车或者混动车吧？能跟我确认一下您的车具体是什么型号吗？\n\n不过您说的电动车补能体验确实有优势，在家充电或者公司充电确实方便，不用专门跑加油站。但电动车也有自己的痛点，比如长途出行要规划充电桩，快充也得半小时起步，不像加油几分钟就搞定。各有利弊吧，关键看您的用车场景。您平时主要是市区通勤还是经常跑长途？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 6, "speaker": "user", "text": "哈哈，你说得对，我口误了。我这车确实是燃油车，不是特斯拉。不过我确实挺关注电动车的，身边好几个同事都换了电动车。他们说市区通勤的话，电动车成本确实低很多，我算了一下，我每个月光油费就得一千多，要是换电动车充电可能就两三百块钱。而且现在充电桩也越来越多了，你觉得从长远来看，电动车会不会完全取代燃油车？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}]
</turns>

<memories>
[{"id": "e9b99011-7297-492a-94aa-06659c483570", "content": "用户曾考虑过购买纯电车，认为电动车在家或公司充电会更方便", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这反映了用户对电动车的态度和购车考虑因素，在未来讨论换车、用车体验等话题时有参考价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "13294b67-f4c4-45f2-8bec-938c3c1a0b40", "content": "用户认为找加油站比较麻烦，对补能便利性有较高要求", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户的一个痛点和偏好，在推荐服务或讨论用车体验时可以作为参考", "time_normalized": false}, "invalid_at": null, "vector": null}]
</memories>

<memory_recall_info>
是否需要向用户询问信息：False
缺失的信息：
是否有需要提醒的记忆：False
</memory_recall_info>

---

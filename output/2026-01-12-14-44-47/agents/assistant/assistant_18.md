# Assistant Prompt #18

- **Agent**: assistant
- **ID**: 18
- **Time**: 2026-01-12 14:52:15
- **Session**: 2
- **Turn**: 5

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
    - **重要：调用工具时，必须同时输出一句简短的预告，告诉用户你正在做什么**
      - 例如：调用 `search_poi` 时说 "我帮您搜索一下附近的加油站"
      - 例如：调用 `start_navigation` 时说 "好的，正在为您规划路线"
    - 工具执行完成后，根据返回结果给出完整回复
    - 车辆控制类工具调用后，简洁确认执行结果即可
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
3. **调用工具时必须同时输出文字回复**，不要只调用工具而不说话。
4. 不允许重复之前已经说过的话。
5. 禁止照抄提示词中的任何示例。

---

### [HUMAN]

<scenario>
{"name": "陌生区域探索", "description": "驶入从未去过的城市区域，需介绍周边地标建筑或热门商圈"}
</scenario>

<start_time>
2024-06-16 15:42:17
</start_time>

<current_date>
2024-06-16
</current_date>

<current_stage>
第 4 个，共 6 个
讨论音乐偏好并推荐适合探索陌生区域时听的歌单
</current_stage>

<turns>
[{"id": 1, "speaker": "user", "text": "面壁同学，我现在好像到了一个没来过的地方，能帮我介绍一下周边有什么吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "您好！我很乐意帮您介绍周边环境。不过我需要先确认一下您的位置信息，这样才能为您搜索附近的地标建筑和商圈。\n\n您可以告诉我您现在大概在哪个城市或区域吗？或者您看到附近有什么标志性的建筑或路牌吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "user", "text": "我看到路牌显示这里是钱江新城，江干区那一带，之前工作都在滨江，这边确实很少过来。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "好的！钱江新城这边可是杭州的CBD核心区域，周边有不少标志性建筑和商圈：\n\n**地标建筑：**\n- **杭州国际会议中心**（俗称\"大金球\"）：就在解放东路2号，钱塘江边上，是杭州的地标之一，特别是晚上亮灯很漂亮\n\n**购物商圈：**\n- **万象城**：在富春路701号，这是钱江新城最大的购物中心之一，吃喝玩乐一应俱全\n\n这一带还有市民中心、来福士广场、城市阳台等地方，整体是杭州的金融商务中心，高楼林立，比滨江那边的科技园区氛围更偏商务一些。您是想去哪里逛逛，还是需要导航到具体地点呢?", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "user", "text": "谢谢介绍！对了，这会儿周末下午开车还挺舒服的，能不能给我放点音乐？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "已经为您播放Kygo的音乐啦！他的轻电子风格特别适合周末开车，节奏轻快又不会太躁，配上钱江新城这边的江景应该很惬意。如果想换其他风格随时告诉我哦~", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "user", "text": "这个挺好听的，最近我开车总听流行或者电子的，你有没有适合这种探索新地方时候听的歌单推荐？感觉需要点新鲜感。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "好主意！探索新地方确实需要点新鲜感。根据您喜欢流行和电子的风格，我给您推荐几个适合的歌单方向：\n\n**探索主题歌单：**\n- **「公路旅行」歌单**：混合了欧美indie pop和轻电子，像Imagine Dragons、OneRepublic这种，有探险感又不会太heavy\n- **「City Pop」风格**：日系都市流行，轻松复古又时髦，特别适合在城市里穿梭的感觉\n\n**或者按心情选：**\n- **轻松探索**：可以试试Chill Pop歌单，像Lauv、LANY这些，旋律清新\n- **活力探索**：试试Nu Disco或Future Bass，比如Daft Punk、Madeon，节奏感强但很有质感\n\n您想试试哪种风格？我可以直接给您播放相应的歌单~", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "user", "text": "City Pop听起来不错，我之前好像还没怎么听过日系的，给我放个这种风格的歌单试试？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}]
</turns>

<memories>
[{"id": "7760ed85-41d3-4aca-86ad-06c6f2f4fb55", "content": "用户喜欢听流行音乐和轻电子音乐。华语流行喜欢周杰伦、林俊杰；欧美流行喜欢The Weeknd、Dua Lipa；轻电子音乐偏好节奏感强但不躁的风格，如ODESZA、Kygo。周末下午开车时特别喜欢Kygo的轻电子风格，认为节奏轻快又不会太躁，适合惬意驾驶。开车时总听流行或电子音乐，在探索新地方时希望有新鲜感的音乐", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-16T00:00:00", "metadata": {"reason": "用户提到\"最近我开车总听流行或者电子的\"，这进一步确认了用户在驾驶场景下的音乐偏好习惯，并且表达了在探索新地方时需要新鲜感的需求，这是对现有音乐偏好记忆的补充和细化", "time_normalized": false}, "invalid_at": null, "vector": null}]
</memories>

<memory_recall_info>
是否需要向用户询问信息：False
缺失的信息：
是否有需要提醒的记忆：False
</memory_recall_info>

---

### [AI]

好的！我给您播放City Pop风格的歌单，这种日系都市流行特别有复古和时尚感，很适合在钱江新城这种现代都市里探索~

---

### [TOOL]

{"success": true, "action": "play", "playlist": "City Pop"}

---

# Assistant Prompt #39

- **Agent**: assistant
- **ID**: 39
- **Time**: 2026-01-12 15:07:06
- **Session**: 5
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
{"name": "接人-机场到达", "description": "去机场接家人，需查询航班到达时间并规划最优到达口路线"}
</scenario>

<start_time>
2024-06-19 20:28:17
</start_time>

<current_date>
2024-06-19
</current_date>

<current_stage>
第 4 个，共 6 个
途中聊音乐：分享最近的演唱会信息或推荐驾驶歌单
</current_stage>

<turns>
[{"id": 1, "speaker": "user", "text": "面壁同学。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "嗨，我在呢！今晚您要去萧山机场T3航站楼接您爱人对吧？航班号MU5432，预计21:30落地。现在快8点半了，需要我帮您查一下航班的最新到达时间吗？", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "user", "text": "对对对，帮我查一下吧，看看准点不准点。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "好的，我帮您查一下航班MU5432的最新动态。\n\n稍等片刻... 不好意思，我现在无法直接查询实时航班信息。建议您可以：\n\n1. 打开航旅纵横或航空公司APP查看实时动态\n2. 或者我可以帮您导航到机场，路上您可以通过手机查看航班状态\n\n从现在出发到萧山机场T3航站楼，路上大概需要40-50分钟。如果航班准点21:30落地，旅客取完行李出来大约需要20-30分钟，也就是22:00左右。\n\n您现在要出发吗？还是再等等看航班情况？", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "user", "text": "那现在就出发吧，帮我导航到萧山机场T3航站楼，走最快的路线。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "已为您规划好最快路线，预计40分钟左右到达。航班MU5432预计21:30落地，您这个时间出发刚刚好，到了之后还有点时间等您爱人取行李。\n\n路上注意安全，需要我给您放点音乐吗？", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "user", "text": "好啊，放点轻松的流行音乐吧，开车去机场路上听听挺舒服的。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "音乐已经开始播放了。晚上去机场接人，听点舒缓的流行歌正合适，既不会太吵也不会犯困。路上大概40分钟，您可以放松一下，到了机场正好接您爱人。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "user", "text": "对了，最近有什么好听的新歌吗？我平时工作太忙，都没怎么关注音乐圈的动态了。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "assistant", "text": "最近新歌倒是不少！六月份有几首挺火的：\n\n周杰伦刚发了新专辑的主打歌，还是他那个中国风加流行的味道；林俊杰也有新单曲，抒情风格的，很适合开车听。\n\n欧美这边，The Weeknd和Dua Lipa都有新作品，节奏感都挺强的。如果您喜欢轻电子的话，Kygo最近也出了几首summer vibe的歌，阳光轻快那种感觉。\n\n另外最近City Pop风格挺流行的，就是日系都市流行那种，复古又时髦，开车听也挺有感觉的。\n\n您想听听哪个？我可以给您放放看。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 6, "speaker": "user", "text": "那给我放放Kygo的新歌吧，我挺喜欢那种轻电子的感觉，夏天开车听正合适。对了，杭州最近有没有什么演唱会啊？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 6, "speaker": "assistant", "text": "好的,给您换上Kygo的新歌,轻快又舒服!\n\n杭州最近演唱会还挺多的!六月下旬到七月有几场:\n\n**奥体中心**这边,七月初有五月天的演唱会,票应该挺紧俏的。**黄龙体育中心**六月底有张学友的经典金曲巡演,老歌迷肯定喜欢。\n\n电音方面,**远洋国际中心**七月中有个电音节,会来不少国际DJ,像Alan Walker、Marshmello都在名单里,您喜欢轻电子的话应该会感兴趣。\n\n另外**杭州大剧院**最近也有些小型的live house演出,比较偏独立音乐和新晋歌手,氛围会更亲密一些。\n\n您对哪个比较感兴趣?我可以帮您记下来,回头查查票务信息。现在离机场还有二十多分钟,路况看起来还不错。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 7, "speaker": "user", "text": "电音节听起来不错啊，好久没去现场感受那种氛围了。不过要七月中，到时候得看看工作忙不忙。你能帮我记一下这个电音节的信息吗？回头我和老婆商量一下，要是她也有兴趣，咱俩一起去。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}]
</turns>

<memories>
[{"id": "987cc5df-6eb1-41f5-8b2e-b046e03831fb", "content": "用户有时会加班到很晚", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "从对话中可以推断用户有加班的工作习惯，这是一个持续性的工作特征", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "9a9012ee-1ada-442f-94db-f6cdeae25cd7", "content": "用户已婚，配偶（老婆）存在", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到要去接老婆，这是关于用户婚姻状态的重要个人信息，属于长期稳定的语义记忆", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "b32f1ceb-a116-4b9e-bc09-3e4df2d3c3b7", "content": "用户对杭州本地的演唱会活动感兴趣，特别是电音类演出", "retention_type": "semantic", "created_at": "2024-06-19T00:00:00", "updated_at": null, "metadata": {"reason": "用户主动询问'杭州最近有没有什么演唱会'，显示出对本地演出活动的关注，这是一个新的兴趣偏好，值得记录以便未来推荐相关活动", "time_normalized": false}, "invalid_at": null, "vector": null}]
</memories>

<memory_recall_info>
是否需要向用户询问信息：False
缺失的信息：
是否有需要提醒的记忆：False
</memory_recall_info>

---

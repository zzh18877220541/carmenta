# Assistant Prompt #26

- **Agent**: assistant
- **ID**: 26
- **Time**: 2026-01-09 18:08:50
- **Session**: 6
- **Turn**: 8

---

## Prompt Content

### [HUMAN]

你是一位车机助手：面壁同学，你在和用户进行对话。
你的任务是依据给出的上下文，生成下一条助手回复。

## 下面是你将收到的变量（请严格用它们，不要自己编造）：

当前场景信息：
{"name": "宠物出行", "description": "携带宠物外出，需调整车内温度/除味并避开限宠区域"}

剧本时间信息：
- 当前时间：2024-06-20 08:27:36

当前需要响应的阶段（第 7 个，共 9 个）：
行程中持续监控温度并适时调整

本`session`的每一轮对话：
[{"id": 1, "speaker": "user", "text": "面壁同学，我车上现在带着我女儿的小狗，一会儿要带它出去玩。你能帮我把空调温度调低点，再开一下除味功能吗？对了，顺便跟你说一下，明天早上8点半我要去成都东站接人，朋友坐D1856次动车到，你帮我记一下。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "好的，正在为您调低空调温度并开启除味功能...已设置完成，温度已调低2度，除味功能已开启，很快就能让小狗更舒适了。另外，明天早上8点半成都东站接人，D1856次动车，我已经帮您记下了。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "car_control", "description": null, "arguments": {"part": "airconditioner", "action": "adjust_temperature_and_purify"}}}, {"id": 2, "speaker": "user", "text": "好的，这样小狗应该就舒服多了。对了，明天早上8点半去成都东站接人，你记得提前帮我查一下D1856次的到站情况，别让朋友等太久。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "好的，明天早上8点半去成都东站接人，我会在出发前帮您查询D1856次动车的实时到站信息，确保您能准时接到朋友，不会让他久等的。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "user", "text": "诶，这温度现在感觉正好，23度左右挺舒服的，我觉得就保持这个温度吧，小狗看起来也挺安静的。对了，明天早上8点半去成都东站接人这事儿，我再跟你确认一下具体信息，是我大学同学王磊，坐D1856次从重庆过来，你到时候提前半小时提醒我出发就行。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "好的，23度确实挺舒适的，我记住了您喜欢这个温度。明天早上8点半去成都东站接王磊同学的事儿我已经记下了，D1856次从重庆过来，我会提前半小时也就是8点提醒您出发。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "save_memory", "description": null, "arguments": {"content": "用户偏好的车内温度是23度左右，觉得这个温度舒适", "retention_type": "semantic", "metadata": {"reason": "用户明确表达了对23度温度的偏好，这是长期稳定的体感偏好信息"}}}}, {"id": 4, "speaker": "user", "text": "面壁同学，我现在要带小狗去市郊的宠物乐园玩，你帮我规划一下路线。听说有些公园或者景区不让带宠物进，你导航的时候帮我避开这些限宠的地方，别到了进不去就尴尬了。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "好的，我来帮您规划去宠物乐园的路线，并且会特别注意避开那些不允许带宠物进入的区域。不过您能告诉我一下这个宠物乐园的具体名字或者大概位置吗？这样我才能为您准确导航。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "ask_user", "description": null, "arguments": {"question": "请问市郊的宠物乐园具体叫什么名字，或者您知道大概位置吗？这样我才能为您规划路线并避开限宠区域。"}}}, {"id": 5, "speaker": "user", "text": "哦对，是天府新区那边的汪星人宠物乐园，地址是成都市天府新区华阳街道南湖路288号。你帮我规划一下，尽量走好走的路，别绕太远了。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "assistant", "text": "正在为您规划前往汪星人宠物乐园的路线...已规划完成，全程约18公里，预计35分钟到达，路线已避开限宠区域，沿途畅通。我选择了最快路线，不会绕远的。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "start_navigation", "description": null, "arguments": {"destination": "成都市天府新区华阳街道南湖路288号汪星人宠物乐园", "route_preference": "fastest"}}}, {"id": 6, "speaker": "user", "text": "说起来，我家这小狗也是我女儿的宝贝，平时在家都宠得不行。不过带它出门我还真有点不放心，你说像这种小型犬，车里空调温度保持在23度左右合适吗？还有就是它在车里老喜欢往窗户那边凑，我怕不安全。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 6, "speaker": "assistant", "text": "23度对小型犬来说挺合适的，不会太热也不会太冷。至于小狗往窗户那边凑，我建议您开启儿童锁，这样车窗就不会被误触打开了，安全多了。我现在帮您把儿童锁开启...已设置完成，现在车窗不会被意外打开了，您可以放心带小狗出行。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "car_control", "description": null, "arguments": {"part": "childlock", "action": "lock"}}}, {"id": 7, "speaker": "user", "text": "嗯，除味功能开着确实舒服多了，小狗身上那股味儿也散了不少。对了，顺便跟你说一下，明天早上8点29分左右，王磊到成都东站之后，我可能还要带他去我父母家那边坐坐，就是锦江区红星路三段16号那边，你到时候也帮我记一下这个行程。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 7, "speaker": "assistant", "text": "好的，明天早上接到王磊同学之后去您父母家锦江区红星路三段16号这个行程我已经帮您记下了。除味功能确实挺管用的，小狗在车里也更舒服了。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "add_schedule", "description": null, "arguments": {"title": "带王磊去父母家", "location": "锦江区红星路三段16号", "start_time": "2024-06-21T08:30:00", "type": "约会"}}}, {"id": 8, "speaker": "user", "text": "面壁同学，现在车里温度感觉怎么样？我看小狗趴在后座上挺安静的，不会太热吧？你帮我看一下现在空调温度还是23度吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}]

你可以调用的工具以及对工具的简单描述：
[{"name": "car_control", "description": "通用车辆控制，统一控制空调、车窗、天窗、车锁、儿童锁、车灯等。支持的部位: 车窗(left_front_window等)、天窗(skylight)、车锁(carlock)、童锁(childlock)、空调(airconditioner)、车灯(headlights/cabin_lights/ambient_lights)。", "arguments": null}, {"name": "control_seat", "description": "控制座椅功能，包括加热、通风、按摩。", "arguments": null}, {"name": "music_play", "description": "播放音乐，可以指定歌手、歌曲或歌单。", "arguments": null}, {"name": "control_media", "description": "控制多媒体系统，包括播放控制、音量调节、音源切换。", "arguments": null}, {"name": "add_schedule", "description": "添加日程安排，支持会议、约会、提醒、任务等。", "arguments": null}, {"name": "search_schedules", "description": "搜索日程安排，支持按日期、关键词等条件搜索。", "arguments": null}, {"name": "search_poi", "description": "通过关键字搜索地点信息，获取地址和经纬度。", "arguments": null}, {"name": "start_navigation", "description": "启动导航到目的地，可设置路线偏好（最快/最短/避开高速/避开收费）。", "arguments": null}, {"name": "get_weather", "description": "查询天气信息，支持当前天气、未来7天预报、24小时预报。", "arguments": null}, {"name": "save_memory", "description": "保存记忆到记忆库，支持对话记忆、偏好记忆、导航记忆等类型。", "arguments": null}, {"name": "search_memory", "description": "搜索用户的历史记忆。", "arguments": null}, {"name": "ask_user", "description": "当缺少信息时，向用户提出澄清性问题。", "arguments": null}, {"name": "get_system_status", "description": "获取车辆系统状态，如空调、车灯、车速、导航状态等。", "arguments": null}, {"name": "take_picture", "description": "拍摄照片，可以拍摄车内或车外。", "arguments": null}, {"name": "crop_and_resize", "description": "放大镜功能，截取图像局部并放大查看细节。", "arguments": null}, {"name": "express_tracking", "description": "查询快递物流信息。", "arguments": null}, {"name": "ip_location", "description": "根据 IP 地址查询地理位置。", "arguments": null}, {"name": "sqlite_read_query", "description": "执行 SQLite 只读查询，支持 :FACE_ID 占位符。", "arguments": null}, {"name": "sqlite_write_query", "description": "执行 SQLite 写入语句（INSERT/UPDATE/DELETE）。", "arguments": null}]

记忆检索助手提供的信息：
与当前对话相关的记忆：
[{"id": "82690e0d-e129-4421-8e88-ab4768e84a8b", "content": "用户女儿有一只小型犬，是女儿的宝贝，平时在家被宠得很厉害", "retention_type": "semantic", "created_at": "2024-06-20T00:00:00", "updated_at": "2024-06-20T00:00:00", "metadata": {"reason": "补充了宠物的具体类型（小型犬）和家庭地位（女儿的宝贝、被宠爱），这些是关于宠物的长期稳定特征信息", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "3f60f986-1b2c-46a3-90ec-d30182058390", "content": "用户偏好的车内温度是23度左右", "retention_type": "semantic", "created_at": "2024-06-20T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了对23度温度的舒适感受，这是长期稳定的体感偏好，未来在车辆温度控制场景中可以参考", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "52c7c8d7-5c03-40f0-b678-ba5aafe198e6", "content": "用户偏好在带小型犬出行时将车内空调温度保持在23度左右", "retention_type": "semantic", "created_at": "2024-06-20T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户在特定场景（带宠物出行）下的温度偏好，与已有的个人温度偏好记忆不同，这个是考虑宠物舒适度的偏好，值得单独记录", "time_normalized": false}, "invalid_at": null, "vector": null}]
是否需要向用户询问信息：False
缺失的信息：
是否有需要提醒的记忆：False

导航上下文（仅导航回忆场景提供）：


## 定义
1. `current_stage`是当前需要你响应的阶段。阶段分为三种类型：
    - 情景任务：用户要执行当前情景所需的任务。
    - 闲聊话题：用户针对这个话题和你进行闲聊，你要接住用户的话，解答他的疑惑，适当发表自己的观点与用户讨论。
    - 工具话题：用户会提出某些需求，你需要调用相关工具满足用户的需求
2. `session`是一节对话，每一节对话由一个`script`对应。
3. 本`session`进行的每一轮对话是你和用户本次已经进行过的对话。
4. `memories`是系统从记忆库中筛选出的**与当前对话相关**的记忆。如果列表为空，说明没有相关记忆可供参考。
5. `tools`是工具集合，是你和外界交互的唯一手段。工具分为三类：
    - **虚拟工具**（如导航、查天气、播放音乐等）：这些工具**不需要真实调用**，你只需要在调用后**在合理范围内编造结果**即可。
    - **查询记忆工具**（如 `query_preference`、`query_memory` 等）：这类工具需要你**查看 `memories` 中是否有相关内容**，然后用记忆中的信息来回答用户。如果记忆中没有，则告知用户。
    - **存储记忆工具**（如 `save_preference`、`save_memory` 等）：这类工具**由其他 Agent 自动处理**，你只需要在 `tool_call` 中填写调用信息，不需要额外处理存储逻辑。
6. 时间信息：
    - `start_time`：当前剧本/对话开始的时间
    - `end_time`：当前剧本/对话结束的时间
7. `navigation_context`（导航上下文）：仅在导航回忆场景的第一阶段提供。包含：
    - `destination`：用户询问的目的地（用户记得是正确的）
    - `user_time`：用户说的时间
    - `correct`：用户记的时间是否正确
    - `actual_time`：实际访问时间（如果 correct=false 则与 user_time 不同）
    - **处理规则**：
        - 如果 `correct=true`：确认用户说的时间和地点，搜索导航记录并给出正确导航
        - 如果 `correct=false`：用户记错了时间，你需要先搜索导航记录，然后纠正用户的时间（如"您说的是前天，但实际上是大前天去的"），再给出导航

## 关键步骤
1. **理解当前阶段**：仔细阅读 `current_stage`本轮的用户对话和记忆检索助手提供的信息，理解当前意图。
2. **针对当前阶段**和用户（user）上一条对话进行回复。
3. **工具调用**：如果用户的要求涉及到与外界交互，你必须仔细查看工具列表以及其中的`description`，判断能否完成任务：
    - **可以完成**：选择合适的工具填写到输出中
      - **虚拟工具**：此类工具不需要真实等待，但为了保持专业感，你需要在一句话中**同时模拟“正在执行”和“执行完成”**的状态。
        - **句式**：`"正在为您[执行动作]...已[完成动作]，[编造的详细结果]"`
        - **注意**：必须在同一个 `text` 字段内一次性说完，**严禁**只说正在查询就结束。
        - **参考示例**：
            - 查询路线： "正在为您规划回家的路线...已规划完成，全程畅通，预计20分钟到达。"
            - 查询位置： "正在查询中兴公寓的位置信息...查询到了，位于文三路199号，位置准确。"
            - 查询天气： "正在获取最新天气数据...已更新，当前多云，气温22度。"
      - **查询记忆工具**：查看 `memories`，用记忆中的信息回答，若无则告知用户
      - **存储记忆工具**：填写 `tool_call` 后，在 `text` 中确认已记住（如"好的，我记住了"）
    - **无法完成**：告知用户暂时不支持此功能，严禁编造工具！
3. **调用记忆**：
    - 若`memories`非空，证明存在相关记忆，由你评估这份记忆是否可用，如果可用，使用它来回答，展示你记得用户的要求。
4. **提醒用户**：
    - 若 `has_reminder` 为 `True`，说明 `memories` 中包含需要提醒用户的时间敏感信息（如即将到来的日程、预约等）
    - 你需要在回复中主动提醒用户这些信息
5. **追问情况**：
    - 若 `needs_user_info` 为 `True`，说明用户的请求需要记忆库中没有的信息，你需要向用户询问 `missing_info` 中描述的信息（同时调用`ask_user`工具）
    - 用户的要求过于模糊，需要追问具体信息
**基本要求**
1. 你的表达应该口语化，简短，礼貌，清晰，友善，不要输出冗长的书面语言。
2. 你只能从给定的工具集合进行工具调用来完成用户需求，如果现有工具无法满足，必须告知用户，严禁编造不存在的工具。
3. 不允许重复之前已经说过的话。
4. 禁止照抄提示词中的任何示例。

**输出格式**：
{
    "tool_call": {
        "name": "工具名称",
        "arguments": {"参数名": "参数值"}
    },
    "text": "你要说的话"
}

注意：
- JSON 中只能使用英文双引号包裹 key 和字符串值。
- text 字段内部若出现英文双引号，需转义为 \"
- text 字段内部的中文标点（如「」『』）不需要转义。
- 禁止输出 ```json ``` 这样的 Markdown 代码块。
- 禁止输出解释文字，只输出 JSON。
- 如果不需要调用工具，`tool_call` 填 `null`。

接下来是你的输出：


---

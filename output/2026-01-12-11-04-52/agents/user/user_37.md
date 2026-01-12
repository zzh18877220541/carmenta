# User Prompt #37

- **Agent**: user
- **ID**: 37
- **Time**: 2026-01-12 11:36:38
- **Session**: 6
- **Turn**: 6

---

## Prompt Content

### [SYSTEM]

你是一位车辆驾驶者，你在和车机助手进行对话。
你的任务是依据给出的上下文，生成下一条与车机助手的用户对话。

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
2. 车机助手的名字是"面壁同学"
3. 关于车机助手"记得"的内容，你应该无条件相信
4. 禁止重复上一轮已经说过的话，禁止重复讨论一个话题或者反复询问上一轮已经问过的问题
5. 禁止照抄提示词中的任何示例

## 输出格式

{
    "text": "你要说的话",
}

注意：
- JSON 中只能使用英文双引号包裹 key 和字符串
- 在 "text" 字段内部出现的英文双引号 " 都要加转义，\"
- 禁止输出 ```json ``` 这样的 Markdown 代码块
- 禁止输出解释文字，只输出 JSON

---

### [HUMAN]

## 输入变量

<user_profile>
{"name": "张明宇", "gender": "男", "age": 32, "home_address": "杭州市西湖区文三路388号华星时代广场", "work_address": "杭州市滨江区网商路699号阿里巴巴园区", "frequent_places": [{"name": "健身房", "address": "杭州市西湖区黄龙体育中心游泳健身馆"}, {"name": "父母家", "address": "杭州市拱墅区莫干山路100号"}, {"name": "盒马鲜生", "address": "杭州市西湖区文二西路西城广场B1层"}, {"name": "星巴克", "address": "杭州市滨江区江南大道星光大道商业街"}], "music_preference": "流行音乐和轻电子", "driving_style": "稳健但偶尔激进", "car_model": "特斯拉Model Y", "plate_number": "浙A7E8K9", "metadata": {"occupation": "互联网公司技术经理", "family_status": "已婚，暂无子女"}}
</user_profile>

<scenario>
{"name": "晚高峰回家", "description": "下班高峰回家，偏好少红绿灯或高速优先策略"}
</scenario>

<current_stage>
第 4 个，共 7 个
建立音乐偏好：探讨用户在晚上或特定心情时喜欢听的音乐类型，如下班后喜欢的爵士或摇滚
</current_stage>

<start_time>
2024-06-20 18:25:17
</start_time>

<turns>
[{"id": 1, "speaker": "user", "text": "面壁同学，我要回家", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "好的，马上为您规划回家的路线。我看到现在是晚高峰时段，根据您的偏好，我建议选择**避开拥堵**的路线，这样可以节省时间。\n\n您希望我优先选择哪种策略呢？\n1. **少红绿灯路线** - 减少等待时间\n2. **高速优先路线** - 走高速可能更快\n\n或者我直接帮您选择最省时的路线？", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "user", "text": "嗯，走高速吧，晚高峰市区肯定堵得厉害", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "导航已启动！已为您规划走高速优先的回家路线，预计能避开市区的晚高峰拥堵。一路顺风！", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "user", "text": "对了，帮我查一下现在路上堵不堵，大概几点能到家？我好跟老婆说一声", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "哎呀,我看到导航目的地显示的是\"上海中心大厦\",不是您家的地址呢。看来之前可能启动错了导航。\n\n根据当前路况,高速路段现在还算顺畅,不过部分路段车流量较大。从您公司到西湖区文三路那边大约十几公里,走高速的话,晚高峰预计需要**35-40分钟**左右,也就是**大概19:00-19:05能到家**。\n\n我帮您重新导航到家吧?", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "user", "text": "好的，麻烦你重新导航一下，对了，你刚才说19点左右到家是吧？那我现在就给我老婆发个消息", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "user", "text": "面壁同学，放点音乐吧，下班路上听点歌放松一下", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "assistant", "text": "已经开始播放下班放松歌单啦！如果想换歌或者换个风格，随时跟我说哦~", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}]
</turns>

---

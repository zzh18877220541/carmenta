# User Prompt #20

- **Agent**: user
- **ID**: 20
- **Time**: 2026-01-12 11:24:31
- **Session**: 3
- **Turn**: 7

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
{"name": "影院周边停车", "description": "临时起意去看电影，需寻找电影院附近步行距离最近的停车场"}
</scenario>

<current_stage>
第 4 个，共 6 个
前往停车场途中讨论电影：交流近期上映新片口碑和观影选择建议
</current_stage>

<start_time>
2024-06-17 20:15:28
</start_time>

<turns>
[{"id": 1, "speaker": "user", "text": "面壁同学，帮我查一下附近有什么电影院，顺便看看哪里有停车场", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "找到了！附近有个万达影城CBD店，就在建国路93号万达广场B座3层。而且楼下就有万达广场地下停车场，非常方便，下车走几步就到电影院了。\n\n您是打算现在过去看电影吗？需要我帮您导航到那边吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "user", "text": "对，导航过去吧，看看现在过去大概多久能到", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "已经帮您规划好了！根据当前路况，大概需要15分钟左右就能到达万达影城。导航已经启动，我会为您实时播报路况的。\n\n记得到了之后直接去万达广场地下停车场就行，停好车上楼就是电影院了，很方便！", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "user", "text": "对了，你知道那个停车场是地下的还是地面的？我个人比较喜欢地下停车场，夏天不晒也凉快", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "您运气不错！万达广场这个就是地下停车场，正好符合您的喜好。地下停车场确实舒服，夏天不用担心车被晒得烫手，而且停车环境也更好。\n\n不过我想确认一下，您对停车位还有其他要求吗？比如希望离电梯近一点，或者对车位大小有什么特别需求？这样我以后帮您找停车场的时候就能更精准了。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "user", "text": "离电梯近点肯定更好啊，不然拎着爆米花和可乐走太远也挺累的。车位大小倒是无所谓，我这Model Y也不算特别大，一般的车位都够用", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "好嘞，记住了！您偏好地下停车场，而且希望离电梯近一点方便拿东西。这个万达广场地下停车场规模挺大的，到了之后您可以找找电梯口附近的车位，应该不难找。\n\n对了，现在是晚上8点多，正好是看电影的黄金时段，停车场可能会有点满。如果电梯口附近的位置被占了，也别着急，整个地下停车场都挺方便的。\n\n您有想好要看什么电影了吗？还是到了再看看有什么场次？", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "user", "text": "还没定呢，最近好像有几部新片上映，你知道有什么口碑比较好的吗？我看电影比较看重剧情，不太喜欢那种纯特效堆砌的", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "assistant", "text": "最近确实有几部不错的！如果您喜欢剧情片，我推荐您关注一下：\n\n《默杀》口碑挺好的，是部悬疑犯罪片，剧情紧凑，反转也多，很烧脑。还有《走走停停》，这是部文艺片，讲都市人回乡找寻自我的故事，剧情细腻，挺有共鸣的。\n\n另外《抓娃娃》也挺火的，沈腾主演的喜剧，但不是那种纯搞笑，有一定的社会思考在里面，剧情还算有深度。\n\n您比较倾向哪种类型？悬疑烧脑的、文艺治愈的，还是轻松一点的喜剧？我可以帮您参考一下具体场次和时长。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 6, "speaker": "user", "text": "《默杀》听起来不错，我挺喜欢看悬疑片的。不过你说的这个《走走停停》我也有点兴趣，最近工作压力挺大的，看点文艺片放松一下也挺好。你觉得哪个更值得看？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 6, "speaker": "assistant", "text": "这个要看您现在的心情和状态了！\n\n如果您想放松一下，缓解工作压力，我更推荐《走走停停》。这片子节奏舒缓，看完心里会暖暖的，适合下班后放空自己。而且片长也不算长，看完不会太累。\n\n但如果您想要刺激一点，让大脑活跃起来，那《默杀》更合适。悬疑片那种层层推进的紧张感，能让您完全沉浸进去，暂时忘掉工作的烦恼。不过看完可能会想讨论剧情，精神会比较亢奋。\n\n您现在是想彻底放松，还是想换个方式转移注意力？我觉得这是关键。对了，咱们还有10分钟左右就到了,到了可以看看具体场次时间再决定!", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}]
</turns>

---

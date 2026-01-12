# User Prompt #13

- **Agent**: user
- **ID**: 13
- **Time**: 2026-01-12 11:17:24
- **Session**: 2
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
{"name": "纯电-紧急补能", "description": "电量告急，需快速匹配可用直流快充桩并导航"}
</scenario>

<current_stage>
第 5 个，共 7 个
导航前往充电站并提供实时路线指引，重点关注剩余电量和预计到达时间
</current_stage>

<start_time>
2024-06-16 18:23:17
</start_time>

<turns>
[{"id": 1, "speaker": "user", "text": "面壁同学，我车电量快没了，赶紧帮我找找附近哪里有能用的快充桩", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "找到了！最近的是特来电超级充电站，在深圳湾科技生态园9栋负二层，支持直流快充。我看您目前电量还有78%，要现在给您导航过去吗?", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "user", "text": "等等，你说的位置不对啊，我现在在杭州，你给我找的是深圳的充电站？重新找一下，我这电量掉得挺快的，找个离我最近的快充桩", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "抱歉抱歉，我搞错了！您现在在杭州，我需要知道您具体在杭州哪个位置，这样才能帮您找最近的快充桩。您能告诉我您现在的具体位置吗？比如附近有什么标志性建筑或者街道？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "user", "text": "我现在在滨江区网商路这边，刚从公司出来，你看看附近哪个充电站比较快，充电功率高一点的", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "太好了!找到了特来电超级快充站,就在网商路599号网易大厦二期地下停车场,离您非常近!这个是直流快充桩,充电功率高,充得快。我现在就给您导航过去吧?", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "user", "text": "行，导航吧。说实话这电动车平时开着挺爽的，就是偶尔碰到这种电量焦虑的时候有点烦。你说这充电站现在能用吧？我可不想白跑一趟", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "导航已启动!距离不远,很快就到了。您这次是因为忘记充电了,还是临时有急事多跑了不少路?", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "user", "text": "也不算忘记吧，就是这两天工作比较忙，晚上回家晚了就没充。今天又跑了趟拱墅区我爸妈那边，来回多开了不少路。平时我都是在公司或者家里的充电桩充，基本够用，就是偶尔这种情况确实有点麻烦", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "assistant", "text": "理解理解，这种情况确实挺常见的。家里和公司都有充电桩的话，平时用车成本确实低很多，就是偶尔打乱节奏会有点麻烦。\n\n对了，您刚说去拱墅区父母那边来回多跑了不少路，您家是在哪个区呀？这样我以后能更准确地帮您规划路线，或者提前提醒您充电。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 6, "speaker": "user", "text": "我家在西湖区文三路那边，离公司也就十几公里。对了，我平时充电有个习惯，一般不会充满，好像说是对电池好？你知道这个吗？我一般充到80%就停了", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 6, "speaker": "assistant", "text": "您说得对！确实是这样的，经常充到100%或者完全用空对电池寿命都不太好。您这个习惯挺好的，平时充到80%左右既够日常用，又能延长电池寿命。\n\n不过这次您电量快没了，建议可以充到90%以上，应急情况下偶尔充满也没关系。您平时都是充到80%就停，那这次到了充电站，您打算充到多少呢？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}]
</turns>

---

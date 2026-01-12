# User Prompt #6

- **Agent**: user
- **ID**: 6
- **Time**: 2026-01-12 11:07:57
- **Session**: 1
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
{"name": "加油站补给", "description": "油量预警（针对混动/燃油车），需寻找顺路且油价合适的加油站"}
</scenario>

<current_stage>
第 4 个，共 6 个
行驶途中讨论汽车电动化趋势，对比燃油车与电动车的补能体验差异
</current_stage>

<start_time>
2024-06-15 10:23:45
</start_time>

<turns>
[{"id": 1, "speaker": "user", "text": "面壁同学，仪表盘上油量警告灯亮了，帮我找找附近有没有顺路的加油站？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "我帮您找到了附近的中国石化加油站，在西湖区西溪路550号，距离您比较近。您要现在就导航过去加油吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "user", "text": "嗯，等一下，我平时加油其实更习惯去壳牌，你能帮我看看附近有没有壳牌的吗？另外我这车加95号汽油。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "找到了！附近有一家壳牌加油站，在朝阳公园南路10号，距离您不算太远。这家有95号汽油供应，您要导航过去吗?", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "user", "text": "行，就去这家壳牌吧。你帮我规划一下路线，看看大概几分钟能到？另外我油箱现在差不多快见底了，估计得加满，大概需要多少升？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "路线已规划好，按照最快路线预计8分钟左右就能到达。\n\n关于加油量的话，您的车油箱容量大概是多少升呢?这样我能帮您估算一下大概需要加多少升95号汽油。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "user", "text": "油箱容量是60升，现在油表显示快见底了，应该剩不到5升了吧，那就加满得加50多升。对了，这家壳牌的95号油价现在多少钱一升？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "user", "text": "说起加油，我有时候也在想，要是当初买了纯电车会不会更方便一些？你看我这特斯拉Model Y虽然不是燃油车，但每次找加油站还是挺麻烦的。电动车直接在家充电或者在公司充，感觉补能体验应该会好很多吧？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "assistant", "text": "哈哈，您说的特斯拉Model Y可是纯电动车啊，不需要加油的。我看您刚才说油箱60升、要加95号汽油，您实际开的应该是燃油车或者混动车吧？能跟我确认一下您的车具体是什么型号吗？\n\n不过您说的电动车补能体验确实有优势，在家充电或者公司充电确实方便，不用专门跑加油站。但电动车也有自己的痛点，比如长途出行要规划充电桩，快充也得半小时起步，不像加油几分钟就搞定。各有利弊吧，关键看您的用车场景。您平时主要是市区通勤还是经常跑长途？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}]
</turns>

---

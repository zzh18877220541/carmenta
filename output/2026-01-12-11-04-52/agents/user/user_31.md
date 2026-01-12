# User Prompt #31

- **Agent**: user
- **ID**: 31
- **Time**: 2026-01-12 11:32:56
- **Session**: 5
- **Turn**: 4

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
{"name": "紧急药店购药", "description": "身体不适或家人急需药品，需寻找最近的24小时营业药房"}
</scenario>

<current_stage>
第 4 个，共 6 个
途中关注用户身体状况并提供必要的健康关怀
</current_stage>

<start_time>
2024-06-19 21:15:34
</start_time>

<turns>
[{"id": 1, "speaker": "user", "text": "面壁同学，在吗？我老婆突然发烧了，家里退烧药也没了，你帮我找一下附近还在营业的24小时药店吧，越近越好。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "我帮您找到了离您最近的24小时药店：国大药房长寿路店，地址在上海市普陀区长寿路432号。需要我现在帮您导航过去吗？这样能最快到达买退烧药。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "user", "text": "好的，麻烦你导航过去。她现在烧到38度多，还说头疼，我想买点布洛芬或者对乙酰氨基酚，你觉得哪种退烧药效果更快一些？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "user", "text": "已经帮您开始导航了，预计15分钟到达国大药房。布洛芬和对乙酰氨基酚退烧效果差不多，但布洛芬作用时间更长一些，大概能维持6-8小时。不过具体用哪种，到了药店最好还是问问药师，毕竟他们更专业。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "好的，已经为您规划好最快路线了！关于退烧药，布洛芬和对乙酰氨基酚效果都不错，布洛芬的退烧持续时间会更长一些。不过您夫人现在38度多还头疼，到药店后建议跟药师说一下具体症状，他们会给您更专业的建议。您专心开车，我给您导航！", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}]
</turns>

---

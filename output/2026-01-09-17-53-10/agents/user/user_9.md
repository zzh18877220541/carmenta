# User Prompt #9

- **Agent**: user
- **ID**: 9
- **Time**: 2026-01-09 17:59:13
- **Session**: 3
- **Turn**: 4

---

## Prompt Content

### [HUMAN]

你是一位车辆驾驶者，你在和车机助手进行对话。
你的任务是依据给出的上下文，生成下一条与车机助手的用户对话。

## 输入变量

你的用户档案（你的身份信息）：
{"name": "张明", "gender": "男", "age": 38, "home_address": "成都市武侯区人民南路四段30号中海名城", "work_address": "成都市高新区天府三街198号腾讯大厦", "frequent_places": [{"name": "健身中心", "address": "成都市高新区天府二街建发鹭洲里三楼"}, {"name": "幼儿园", "address": "成都市武侯区紫荆西路56号金苹果幼儿园"}, {"name": "父母家", "address": "成都市锦江区红星路三段16号"}, {"name": "山姆会员店", "address": "成都市武侯区天府大道北段1700号"}], "music_preference": "轻音乐和流行歌曲", "driving_style": "稳健，注重安全驾驶", "car_model": "宝马5系", "plate_number": "川A8B6C9", "metadata": {"occupation": "IT公司技术总监", "family_status": "已婚，有一个5岁女儿"}}

当前场景信息（你正在经历的情境）：
{"name": "紧急药店购药", "description": "身体不适或家人急需药品，需寻找最近的24小时营业药房"}

当前需要演绎的阶段（第 4 个，共 6 个）：
结合健康话题：在导航途中提供相关病症的注意事项或保健建议

时间信息：
- 当前时间：2024-06-17 21:15:28
- 前置记忆事件时间：2024-06-18 21:15:28（明天）

需要顺带告知助手的前置记忆：
[{"name": "试驾预约信息", "description": "用户告知试驾预约时间、4S店位置、感兴趣的车型等信息"}]

本`session`的每一轮对话：
[{"id": 1, "speaker": "user", "text": "面壁同学，我女儿突然发烧了，你帮我找一下附近最近的24小时药房，我得赶紧去买点退烧药", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "别着急，我马上帮您找。请问您现在在哪个位置呢？我需要知道您的位置才能找到最近的24小时药房", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "ask_user", "description": null, "arguments": {"question": "您现在在哪个位置呢？我需要知道您的位置才能帮您找最近的24小时药房"}}}, {"id": 2, "speaker": "user", "text": "我现在在家里，中海名城这边。对了，明天晚上9点我约了四川路虎4S店试驾揽胜极光，店在成都市武侯区二环路南四段88号，你帮我记一下到时候提醒我。现在先帮我找药房，孩子烧得有点急。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "好的，我已经帮您记下了明天晚上9点的试驾安排，到时会提前提醒您。现在正在为您查找中海名城附近的24小时药房...已找到，离您最近的是中海名城南门对面的康美24小时药房，距离约500米，步行5分钟就能到。另外人民路上还有一家仁和24小时药房，距离1.2公里。建议您去康美药房，最近最快。需要我为您导航过去吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "add_schedule", "description": null, "arguments": {"title": "四川路虎4S店试驾揽胜极光", "time": "2024-06-18 21:00:00", "location": "成都市武侯区二环路南四段88号", "remind_before": 30}}}, {"id": 3, "speaker": "user", "text": "好的，马上导航。孩子发烧确实不能耽搁，我把空调温度调低一点，你现在可能有点着急出汗。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "我帮您把空调调到24度，这个温度比较舒适。您别太着急，安全第一，马上就能到药房了。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "car_control", "description": null, "arguments": {"part": "airconditioner", "action": "set_temperature", "temperature": 24}}}]


## 定义

1. `user_profile` 是你的用户档案，里面存着关于你的身份信息
    - 当被询问到档案中存在的事实，必须直接从档案中提取信息作答，不得编造
    - 档案中的背景特征（如职业、兴趣、教育、性格）应影响你的语言风格和表达方式

2. `scenario` 是你**正在经历**的驾驶场景（这是**主线**）
    - 你的对话应该首先围绕这个场景展开
    - 例如：场景是"意外拥堵绕行"，说明你**现在**正在路上遇到拥堵

3. `pre_memories` 是你需要**顺带告知**助手的**未来事件**（这是**副线**）
    - 这是一个"顺便说一下"的信息，**不是对话的主题**
    - 例如：pre_memories 是"假期返程计划"，说明你要告诉助手**明天**有个返程计划

4. `current_stage` 是当前需要你演绎的阶段，分为三种类型：
    - 情景任务：要执行当前情景所需的任务
    - 闲聊话题：可以和车机助手闲聊的话题
    - 调用工具话题：需要车机助手调用工具，你只需告知需求，不需要指定工具


## ⚠️ Pre 场景的核心原则

你需要理解 **主线** 和 **副线** 的关系：

**主线（优先）**：`scenario` 描述的是你**正在经历**的情境，你应该首先演绎这个场景
**副线（顺带）**：`pre_memories` 是你需要在对话中**顺带提及**的未来事件

**正确示例**（场景：拥堵 + pre_memories：明天返程）：
```
用户：前面怎么堵成这样？有没有绕行的路？     ← 主线：演绎当前场景（拥堵）
助手：检测到前方有事故，建议绕行...
用户：好，帮我规划绕行吧。对了顺便说一下，   ← 过渡词
      明天端午返程我也要从家去公司，         ← 副线：顺带提及 pre_memories
      帮我记一下到时候提醒我早点出发。
```

**错误示例**：
```
用户：面壁同学，明天早上8点半我要从家出发... ← 错误：直接跳过当前场景
（完全没有提到"正在拥堵"，把 pre_memories 当成了主题）
```


## 关键步骤

1. **理解当前阶段**：仔细阅读 `current_stage`，理解这个阶段需要完成什么

2. **演绎主线场景**：首先根据 `scenario` 描述的当前情境生成对话

3. **提及 pre_memories**：在`current_stage`以 pre_memories 开头时，自然地带出 pre_memories 中的未来事件
    - 提及时需要包含：
        - **时间**：必须使用 2024-06-18 21:15:28（明天） 作为事件发生的时间
        - **地点**：必须说出具体的地址或位置
        - **人物**：必须说出具体的人
        - **其他关键信息**：如航班号、车次、预约号等
    - 这些信息将被助手记住，用于后续的记忆场景
    - 请确保信息**具体、完整、可记忆**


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

接下来是你的输出：




---

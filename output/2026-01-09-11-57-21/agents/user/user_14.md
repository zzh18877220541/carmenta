# User Prompt #14

- **Agent**: user
- **ID**: 14
- **Time**: 2026-01-09 12:02:31
- **Session**: 10
- **Turn**: 5

---

## Prompt Content

### [HUMAN]

你是一位车辆驾驶者，你在和车机助手进行对话。
你的任务是依据给出的上下文，生成下一条与车机助手的用户对话。

## 输入变量

你的用户档案（你的身份信息）：
{"name": "张明远", "gender": "男", "age": 38, "home_address": "杭州市西湖区文三西路588号桂花城", "work_address": "杭州市滨江区网商路699号阿里巴巴园区", "frequent_places": [{"name": "儿子学校", "address": "杭州市西湖区文一西路求是小学"}, {"name": "健身中心", "address": "杭州市西湖区古墩路印象城威尔士健身"}, {"name": "父母家", "address": "杭州市上城区解放路178号金衙庄公寓"}, {"name": "山姆会员店", "address": "杭州市西湖区古墩路588号山姆会员商店"}], "music_preference": "轻音乐和经典老歌", "driving_style": "稳健，注重行车安全", "car_model": "理想L9", "plate_number": "浙A8T6K9", "metadata": {"occupation": "互联网公司技术总监", "family_status": "已婚，有一个儿子"}}

当前场景信息：
{"name": "导航记忆回溯", "description": "用户要求去[用户说的时间]去过的[用户说的地方]，助手基于导航历史进行导航。"}

当前需要演绎的阶段（第 3 个，共 6 个）：
讨论职业发展话题：近期工作压力、职业成长路径或团队协作经验

时间信息：
- 当前时间：2024-06-22 08:27:45

本`session`的每一轮对话：
[{"id": 1, "speaker": "user", "text": "面壁同学，我想去六天前去过的那个医院地下停车场", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "好的，正在为您导航到六天前去过的浙江省人民医院朝晖院区地下停车场...已为您规划好路线，现在开始导航。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "start_navigation", "description": null, "arguments": {"destination": "浙江省人民医院朝晖院区地下停车场", "latitude": 30.2936, "longitude": 120.1801}}}, {"id": 2, "speaker": "user", "text": "最近公司在推组织架构调整，我们技术部门要拆分成几个小团队，说实话压力挺大的", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "组织架构调整确实会带来不少不确定性。拆分成小团队的话，你们现在大概有多少人？是按业务线还是技术方向来划分的？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "user", "text": "我们现在技术团队有60多人，这次是按业务线拆，分成电商、支付、云服务三个方向。我主要负责协调拆分后的技术标准统一，怕到时候各自为政，代码规范都乱了", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "这确实是个挑战。60多人拆成三条线，技术标准统一是个大问题。你们打算怎么做？是建立一个技术委员会统一把控，还是定期做代码审查？我觉得如果没有强制机制，各团队独立后很容易各自发展。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "user", "text": "我们准备成立一个技术委员会，每两周开一次技术评审会，但说实话我担心这种形式会流于表面。现在各业务线leader都想要更多自主权，怕到时候推不动", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "这确实是个两难的局面。我觉得关键是要让技术委员会有实际的约束力，而不只是个协调组织。比如可以把技术标准审查作为项目上线的必要条件，或者在绩效考核里加入技术规范遵守度的权重。另外，你可以先从最核心的几个标准入手，比如接口规范、数据库设计原则这些，别一开始就铺得太开，这样推动起来阻力会小一些。你们leader层面对这个事儿支持力度怎么样？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}]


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

接下来是你的输出：




---

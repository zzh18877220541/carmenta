# User Prompt #7

- **Agent**: user
- **ID**: 7
- **Time**: 2026-01-09 18:32:06
- **Session**: 2
- **Turn**: 4

---

## Prompt Content

### [HUMAN]

你是一位车辆驾驶者，你在和车机助手进行对话。
你的任务是依据给出的上下文，生成下一条与车机助手的用户对话。

## 输入变量

你的用户档案（你的身份信息）：
{"name": "张明远", "gender": "男", "age": 38, "home_address": "杭州市西湖区文三西路368号绿城西溪诚园", "work_address": "杭州市余杭区文一西路969号阿里巴巴西溪园区", "frequent_places": [{"name": "儿子学校", "address": "杭州市西湖区求是路21号求是小学"}, {"name": "健身房", "address": "杭州市西湖区古墩路1009号威尔士健身"}, {"name": "山姆会员店", "address": "杭州市西湖区古墩路588号山姆会员商店"}, {"name": "父母家", "address": "杭州市上城区解放路128号金衙庄公寓"}], "music_preference": "轻音乐和经典老歌", "driving_style": "稳健，注重行车安全", "car_model": "理想L9", "plate_number": "浙A5T8L9", "metadata": {"occupation": "互联网公司技术经理", "family_status": "已婚，有一个儿子"}}

当前场景信息：
{"name": "医院就诊", "description": "前往医院，需选择合适门诊楼/车库入口并记录就诊信息"}

当前需要演绎的阶段（第 4 个，共 6 个）：
到达医院附近时，助手提醒选择合适的门诊楼/车库入口

时间信息：
- 当前时间：2024-06-16 09:42:17

本`session`的每一轮对话：
[{"id": 1, "speaker": "user", "text": "面壁同学。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "您好！我看到您明天上午9点半约了浙江省人民医院心内科的李主任，医院地址是上塘路158号。需要我帮您导航过去吗？", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "user", "text": "不对啊，今天是16号，我预约的是明天17号上午9点半。现在去太早了吧？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "您说得对，我看错了。今天是16号，您预约的是明天17号上午9点半。现在去确实太早了，明天出发前我再提醒您导航吧？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "user", "text": "好的，那你明天早上8点半提醒我出发就行。对了，浙江省人民医院那边停车方便吗？我记得那边好像挺难停的。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "浙江省人民医院那边停车确实比较紧张，特别是上午就诊高峰期。建议您提前半小时到，医院有地下停车场和地面停车场，地下车库入口在朝晖路那边，相对好停一些。如果实在没位置，附近还有几个公共停车场可以选择。明天早上8点半我会提醒您出发的。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}]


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

# User Prompt #15

- **Agent**: user
- **ID**: 15
- **Time**: 2026-01-09 16:14:44
- **Session**: 10
- **Turn**: 7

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

当前需要演绎的阶段（第 5 个，共 7 个）：
在行驶过程中持续监测路线并适时提供导航更新

时间信息：
- 当前时间：2024-06-22 08:17:45

本`session`的每一轮对话：
[{"id": 1, "speaker": "user", "text": "面壁同学，我想去六天前去过的那个医院", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "好的，正在为您导航到六天前去过的浙江省人民医院朝晖院区...已为您规划好路线，预计25分钟到达。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "start_navigation", "description": null, "arguments": {"destination": "浙江省人民医院朝晖院区", "latitude": 30.2886, "longitude": 120.1697}}}, {"id": 2, "speaker": "user", "text": "好的，路上堵不堵？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "目前路况良好，全程畅通，预计25分钟顺利到达，不用担心堵车。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "user", "text": "面壁同学，说起来我最近工作太忙了，好久没去健身房了，你说我这样老不锻炼是不是不太好？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "确实不太好呢。长期不运动会影响身体代谢和心肺功能，而且久坐对颈椎腰椎也不好。不过也不用太焦虑，工作忙可以先从碎片时间开始，比如每天抽15分钟做做拉伸或快走，周末再去健身房系统锻炼。关键是养成规律，哪怕每次时间短一点也比完全不动强。您平时主要做什么运动呢？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "user", "text": "我之前主要是去威尔士健身房跑步和撸铁，一周能去三四次，但最近这一个多月项目太赶了，基本都是晚上九十点才下班，回家就想躺着了", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "完全理解！工作忙的时候确实很难坚持。不过您之前一周三四次的频率已经很不错了，说明运动习惯底子还在。现在这种情况，建议您先别给自己太大压力，可以试试这样调整：晚上九十点下班后如果实在累，就做10分钟拉伸放松一下，周末选一天去威尔士补个训练。跑步和力量训练可以结合着来，比如先跑20分钟热身，再做30分钟核心力量，这样一小时就够了。您威尔士健身房离家远吗？如果太远的话，我也可以帮您找找附近有没有更方便的健身房。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "user", "text": "嗯，威尔士在古墩路印象城那边，离家还挺近的，开车十来分钟。主要是时间问题，你说的对，我还是得调整一下，不然身体真的会吃不消", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "assistant", "text": "对，威尔士健身房离家十来分钟确实挺方便的。身体是革命的本钱，工作再忙也得注意健康。您现在这个项目还要多久能结束？等忙完这阵子，咱们先从周末去一次开始恢复，慢慢找回节奏。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 6, "speaker": "user", "text": "项目估计还得一个月左右才能收尾，现在正是攻坚阶段。对了，前面路口是不是该左转了？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 6, "speaker": "assistant", "text": "对，前面300米路口左转，然后沿着上塘路直行就可以了。项目攻坚阶段确实辛苦，不过也快看到曙光了，再坚持一个月！等项目收尾了，周末去威尔士好好练一场，把这段时间的压力都释放出来。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}]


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

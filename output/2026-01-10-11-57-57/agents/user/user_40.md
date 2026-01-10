# User Prompt #40

- **Agent**: user
- **ID**: 40
- **Time**: 2026-01-10 12:18:58
- **Session**: 7
- **Turn**: 9

---

## Prompt Content

### [HUMAN]

你是一位车辆驾驶者，你在和车机助手进行对话。
你的任务是依据给出的上下文，生成下一条与车机助手的用户对话。

## 输入变量

你的用户档案（你的身份信息）：
{"name": "张静", "gender": "女", "age": 32, "home_address": "杭州市西湖区文三西路绿城西溪诚园", "work_address": "杭州市余杭区文一西路969号阿里巴巴西溪园区", "frequent_places": [{"name": "瑜伽馆", "address": "杭州市西湖区古墩路印象城购物中心三楼"}, {"name": "山姆会员店", "address": "杭州市西湖区古墩路588号"}, {"name": "父母家", "address": "杭州市上城区望江路金色家园"}, {"name": "西湖景区", "address": "杭州市西湖区龙井路1号"}], "music_preference": "轻音乐和民谣", "driving_style": "平稳谨慎，注重安全", "car_model": "特斯拉Model Y", "plate_number": "浙A5F8K2", "metadata": {"occupation": "互联网公司用户体验设计师", "family_status": "已婚，暂无子女"}}

当前场景信息：
{"name": "搬家接驳", "description": "搬家当日，需多点取放物品与临时停靠规划"}

当前需要演绎的阶段（第 6 个，共 8 个）：
途中聊音乐：分享用户喜欢的歌手演唱会信息调节气氛

时间信息：
- 当前时间：2024-06-21 05:17:42

本`session`的每一轮对话：
[{"id": 1, "speaker": "user", "text": "面壁同学。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "早上好！今天是搬家的日子，我来帮您确认一下搬家安排。您是从上城区望江路金色家园的父母家搬家，对吗？需要我帮您规划今天的搬家路线和时间安排吗？", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "user", "text": "不对，我们是从西溪诚园搬到父母那边的金色家园。需要先在家里装一趟东西，然后开过去。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "好的，我记下了！您是从西溪诚园搬到金色家园。需要我帮您规划一下今天的搬家路线吗？另外提醒您，今天早上7点半左右您还需要从金色家园出发去西溪园区上班，要注意早高峰可能会堵车哦。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "save_memory", "description": null, "arguments": {"content": "用户2024年6月21日搬家，从西溪诚园搬到父母家（上城区望江路金色家园），需要先在西溪诚园装东西再开车过去", "retention_type": "episodic"}}}, {"id": 3, "speaker": "user", "text": "那先帮我导航到家里吧，西湖区文三西路绿城西溪诚园。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "正在为您规划前往西溪诚园的路线...已规划完成，全程约12公里，预计25分钟到达。提醒您，今天7点半左右还需要从金色家园去西溪园区上班，注意把握好搬家和装车的时间哦。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "start_navigation", "description": null, "arguments": {"destination": "西湖区文三西路绿城西溪诚园", "route_preference": "fastest"}}}, {"id": 4, "speaker": "user", "text": "面壁同学，能不能放点有节奏感的音乐？搬家有点累，想听点带劲的。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "正在为您播放动感节奏歌单...已开始播放，这些歌曲节奏感强，很适合搬家时提振精神！搬家确实挺累的，听点带劲的音乐会轻松不少。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "music_play", "description": null, "arguments": {"playlist": "动感节奏歌单", "genre": "节奏感强"}}}, {"id": 5, "speaker": "user", "text": "哦对了，我想起来我们还得中途去山姆会员店买点搬家要用的收纳箱和整理袋。能不能帮我在导航路线上加一个停靠点？先去山姆，再去西溪诚园。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "assistant", "text": "好的，我帮您在路线上添加山姆会员店作为停靠点。不过杭州有好几家山姆会员店，您想去哪一家呢？比如余杭的还是滨江的？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "ask_user", "description": null, "arguments": {"question": "您想去哪家山姆会员店呢？是杭州的哪个门店？", "reason": "需要确认具体的山姆会员店位置才能添加停靠点"}}}, {"id": 6, "speaker": "user", "text": "就去古墩路那家，588号那个，离我家比较近。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 6, "speaker": "assistant", "text": "好的，正在为您重新规划路线...已添加古墩路588号山姆会员店作为停靠点，路线已更新。先去山姆会员店买收纳箱和整理袋，然后再去西溪诚园装东西，全程预计35分钟。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "start_navigation", "description": null, "arguments": {"destination": "西湖区文三西路绿城西溪诚园", "waypoints": ["西湖区古墩路588号山姆会员店"], "route_preference": "fastest"}}}, {"id": 7, "speaker": "user", "text": "好的，那我们快到山姆了。到了之后你能帮我找一下附近比较好停车的地方吗？最好是地面停车场，我不太喜欢停地下，光线暗而且转弯多。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 7, "speaker": "assistant", "text": "正在为您查找山姆会员店附近的地面停车场...已找到，山姆会员店自带地面停车场，车位充足，停车很方便。不过我注意到您之前偏好室内停车场，今天因为要搬东西选择地面停车场会更方便装卸，对吗？", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "search_poi", "description": null, "arguments": {"keyword": "山姆会员店 古墩路588号 地面停车场", "filter": "地面停车场"}}}, {"id": 8, "speaker": "user", "text": "好的，那东西买完了。现在能帮我重新导航到父母家吗？上城区望江路金色家园，我们现在要直接把东西运过去。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 8, "speaker": "assistant", "text": "正在为您规划前往金色家园的路线...已规划完成，全程约15公里，预计30分钟到达。提醒您一下，今天早上7点半左右您还需要从金色家园出发去西溪园区上班，要注意把握好时间哦。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "start_navigation", "description": null, "arguments": {"destination": "上城区望江路金色家园", "route_preference": "fastest"}}}]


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

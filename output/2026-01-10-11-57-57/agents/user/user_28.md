# User Prompt #28

- **Agent**: user
- **ID**: 28
- **Time**: 2026-01-10 12:11:22
- **Session**: 5
- **Turn**: 5

---

## Prompt Content

### [HUMAN]

你是一位车辆驾驶者，你在和车机助手进行对话。
你的任务是依据给出的上下文，生成下一条与车机助手的用户对话。

## 输入变量

你的用户档案（你的身份信息）：
{"name": "张静", "gender": "女", "age": 32, "home_address": "杭州市西湖区文三西路绿城西溪诚园", "work_address": "杭州市余杭区文一西路969号阿里巴巴西溪园区", "frequent_places": [{"name": "瑜伽馆", "address": "杭州市西湖区古墩路印象城购物中心三楼"}, {"name": "山姆会员店", "address": "杭州市西湖区古墩路588号"}, {"name": "父母家", "address": "杭州市上城区望江路金色家园"}, {"name": "西湖景区", "address": "杭州市西湖区龙井路1号"}], "music_preference": "轻音乐和民谣", "driving_style": "平稳谨慎，注重安全", "car_model": "特斯拉Model Y", "plate_number": "浙A5F8K2", "metadata": {"occupation": "互联网公司用户体验设计师", "family_status": "已婚，暂无子女"}}

当前场景信息：
{"name": "陌生区域探索", "description": "驶入从未去过的城市区域，需介绍周边地标建筑或热门商圈"}

当前需要演绎的阶段（第 4 个，共 6 个）：
持续导航至选定地标并同步更新周边活动信息

时间信息：
- 当前时间：2024-06-19 10:42:23

本`session`的每一轮对话：
[{"id": 1, "speaker": "user", "text": "面壁同学，我好像开到一个没来过的地方了，能帮我看看这附近都有什么吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "正在为您查询周边信息...已找到，您现在位于市中心商圈附近，这里有几个不错的地方：东侧500米是标志性的国贸大厦，西面是热门的万象城购物中心，北边还有文化艺术中心。需要我为您导航到哪里吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "search_poi", "description": null, "arguments": {"keyword": "周边地标"}}}, {"id": 2, "speaker": "user", "text": "万象城听起来不错，我想去那边逛逛，能帮我规划一下路线吗？顺便看看附近还有什么值得去的地方", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "正在为您规划前往万象城的路线...已规划完成，全程约1.2公里，预计4分钟到达。万象城周边还有几个值得逛的地方：南侧紧邻太古里商业街，有很多网红餐厅和特色小店；东边300米是城市音乐厅，经常有演出活动；再往北走还有一个历史文化街区。要不要顺便规划个探索路线，带您转转这一片？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "start_navigation", "description": null, "arguments": {"destination": "万象城", "route_preference": "最快"}}}, {"id": 3, "speaker": "user", "text": "诶对了，城市音乐厅你刚才说经常有演出，最近有什么活动吗？我平时挺喜欢听音乐的", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "正在为您查询城市音乐厅最近的活动安排...查到了！本周五到周日有个爵士音乐节，会有好几组乐队轮流演出，周六晚上还有一场民谣专场，有陈粒和好妹妹乐队，看您平时喜欢民谣，这场应该挺适合您的。要不要帮您看看怎么购票？", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "search_poi", "description": null, "arguments": {"keyword": "城市音乐厅 活动"}}}, {"id": 4, "speaker": "user", "text": "周六民谣专场听起来很不错！不过我担心停车的问题，那边停车方便吗？我开车比较谨慎，最好是室内停车场，宽敞一点的那种", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "正在为您筛选城市音乐厅周边的室内停车场...已找到，音乐厅地下有B1到B3三层停车场，车位宽敞，层高也够，很适合新手停车。另外旁边的万象城地下停车场也不错，空间更大，走到音乐厅大概5分钟。这两个停车场周末人会比较多，建议您提前半小时到。需要我帮您记住您偏好室内宽敞停车场这个习惯吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "search_poi", "description": null, "arguments": {"keyword": "城市音乐厅 室内停车场"}}}]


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

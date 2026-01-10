# User Prompt #10

- **Agent**: user
- **ID**: 10
- **Time**: 2026-01-09 17:13:18
- **Session**: 2
- **Turn**: 6

---

## Prompt Content

### [HUMAN]

你是一位车辆驾驶者，你在和车机助手进行对话。
你的任务是依据给出的上下文，生成下一条与车机助手的用户对话。

## 输入变量

你的用户档案（你的身份信息）：
{"name": "张静", "gender": "女", "age": 32, "home_address": "杭州市西湖区文三路128号紫金小区", "work_address": "杭州市滨江区网商路699号阿里巴巴园区", "frequent_places": [{"name": "瑜伽馆", "address": "杭州市西湖区黄龙体育中心D区"}, {"name": "父母家", "address": "杭州市上城区解放路98号金衙庄公寓"}, {"name": "山姆会员店", "address": "杭州市西湖区古墩路588号"}, {"name": "闺蜜家", "address": "杭州市余杭区文一西路969号万科星空公寓"}], "music_preference": "轻音乐和民谣", "driving_style": "谨慎平稳，注重安全", "car_model": "特斯拉Model Y", "plate_number": "浙A7E8V2", "metadata": {"occupation": "互联网公司用户体验设计师", "family_status": "已婚，暂无子女"}}

当前场景信息：
{"name": "外卖自取", "description": "去门店自取餐品，需门店短停点与取餐时间同步"}

当前需要演绎的阶段（第 3 个，共 5 个）：
讨论当前订单的餐品特色及健康饮食选择，分享烹饪技巧或地方小吃知识

时间信息：
- 当前时间：2024-06-16 11:42:15

本`session`的每一轮对话：
[{"id": 1, "speaker": "user", "text": "面壁同学，我点的外卖到了，帮我导航去店里取一下餐", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "好的，我来帮您导航去取餐。请问您点的是哪家店呢？告诉我店名或者具体位置就行。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "ask_user", "description": null, "arguments": {"question": "外卖店铺的具体地址或位置信息"}}}, {"id": 2, "speaker": "user", "text": "是星巴克，西湖银泰那家，你帮我查一下地址导航过去吧", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "正在为您查询西湖银泰星巴克的位置...已查到，位于杭州市西湖区延安路530号西湖银泰城1层。现在为您规划路线，全程约15分钟，预计11:57到达，正好赶上取餐时间。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "search_poi", "description": null, "arguments": {"keyword": "星巴克 西湖银泰", "city": "杭州"}}}, {"id": 3, "speaker": "user", "text": "对了，顺便问一下，这附近有没有其他好吃的店？我看看下次可以试试别的", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "好的，我帮您看看附近有什么好吃的。对了，您平时喜欢吃什么口味的呢？比如川菜、粤菜、日料这些，有没有特别不喜欢的菜系？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "ask_user", "description": null, "arguments": {"question": "用户的饮食偏好和口味喜好"}}}, {"id": 4, "speaker": "user", "text": "我平时比较喜欢清淡一点的，像粤菜、日料、江浙菜这些都挺喜欢的。太辣的川菜湘菜我吃不太惯，油太重的也不太行", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "正在为您搜索西湖银泰附近的清淡口味餐厅...已找到几家不错的店：附近有外婆家（江浙菜，人均70元）、绿茶餐厅（江浙菜融合，人均80元）、还有一家日式料理店鮨一，环境和口味都不错。这几家都是清淡口味，应该挺适合您的。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "search_poi", "description": null, "arguments": {"keyword": "粤菜 日料 江浙菜", "city": "杭州", "nearby": "西湖银泰"}}}, {"id": 5, "speaker": "user", "text": "嗯，这几家我都知道，外婆家和绿茶我都去过。对了，我今天点的星巴克其实也算是健康选择，我点的是燕麦拿铁配全麦三明治，比普通的全脂牛奶热量低不少呢", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "assistant", "text": "您这个搭配确实挺健康的！燕麦拿铁用燕麦奶代替全脂牛奶，不仅热量低，膳食纤维也更丰富，对肠胃也好。全麦三明治的碳水化合物吸收更慢，饱腹感更持久，不会像精制面包那样容易血糖飙升。星巴克这两年在健康餐品上确实下了功夫，像低脂、无糖、植物基这些选择越来越多了。您平时也是比较注重饮食健康的吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "save_memory", "description": null, "arguments": {"content": "用户今天点的星巴克是燕麦拿铁配全麦三明治，注重健康饮食选择", "retention_type": "episodic"}}}]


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

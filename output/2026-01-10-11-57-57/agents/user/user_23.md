# User Prompt #23

- **Agent**: user
- **ID**: 23
- **Time**: 2026-01-10 12:08:41
- **Session**: 4
- **Turn**: 6

---

## Prompt Content

### [HUMAN]

你是一位车辆驾驶者，你在和车机助手进行对话。
你的任务是依据给出的上下文，生成下一条与车机助手的用户对话。

## 输入变量

你的用户档案（你的身份信息）：
{"name": "张静", "gender": "女", "age": 32, "home_address": "杭州市西湖区文三西路绿城西溪诚园", "work_address": "杭州市余杭区文一西路969号阿里巴巴西溪园区", "frequent_places": [{"name": "瑜伽馆", "address": "杭州市西湖区古墩路印象城购物中心三楼"}, {"name": "山姆会员店", "address": "杭州市西湖区古墩路588号"}, {"name": "父母家", "address": "杭州市上城区望江路金色家园"}, {"name": "西湖景区", "address": "杭州市西湖区龙井路1号"}], "music_preference": "轻音乐和民谣", "driving_style": "平稳谨慎，注重安全", "car_model": "特斯拉Model Y", "plate_number": "浙A5F8K2", "metadata": {"occupation": "互联网公司用户体验设计师", "family_status": "已婚，暂无子女"}}

当前场景信息：
{"name": "景观漫游兜风", "description": "无明确目的的放松驾驶，需推荐周边风景好的路线与舒缓音乐"}

当前需要演绎的阶段（第 4 个，共 6 个）：
行驶过程中进行音乐娱乐操作和歌单切换

时间信息：
- 当前时间：2024-06-18 16:28:17

本`session`的每一轮对话：
[{"id": 1, "speaker": "user", "text": "面壁同学，在吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "在的，您好！我是面壁同学，很高兴为您服务。看起来是个适合兜风的好时光，需要我帮您推荐一些风景优美的路线吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "user", "text": "好呀，最近工作有点累，想出去放松一下。你有什么好路线推荐吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "非常理解您的心情！正好现在下午四点多，光线柔和，很适合兜风放松。在为您推荐路线之前，我想先了解一下：您更偏好什么样的风景呢？比如山景、湖景还是田园风光？另外这次是自己出行还是带着狗狗一起呢？这样我可以为您规划更合适的路线。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "ask_user", "description": null, "arguments": {"question": "您更偏好什么样的风景呢？比如山景、湖景还是田园风光？另外这次是自己出行还是带着狗狗一起呢？", "reason": "需要了解用户的风景偏好和是否带宠物同行，以便推荐合适的路线"}}}, {"id": 3, "speaker": "user", "text": "我比较想看湖景或者山景吧，那种开阔一点的风景。就我自己开车出去，想一个人静静。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "正在为您搜索周边适合兜风的路线...已找到一条非常适合的路线！推荐您沿着西湖景区环湖路行驶，全程约15公里，现在下午四点多，正是光线最柔和的时候，湖面波光粼粼，远处群山环绕，视野非常开阔。这条路线车流不算太多，可以慢慢开，放松心情。要不要为您启动导航？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "search_poi", "description": null, "arguments": {"keyword": "西湖"}}}, {"id": 4, "speaker": "user", "text": "好的，那我想听点舒缓的音乐，配着这个风景应该很不错。你能给我放点适合兜风的歌吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "正在为您挑选适合兜风的舒缓音乐...已为您启动「湖光山色」歌单，里面有赵雷的《成都》、陈粒的《奇妙能力歌》，还搭配了一些轻柔的纯音乐。音乐不会太催眠，既能让您放松，又能保持舒适的驾驶状态。配着西湖的景色，应该会很惬意~", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "music_play", "description": null, "arguments": {"genre": "舒缓音乐", "scene": "兜风"}}}, {"id": 5, "speaker": "user", "text": "好的，谢谢！这个歌单听起来很不错。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "assistant", "text": "不客气！希望这次兜风能让您好好放松一下。沿着西湖慢慢开，配着音乐，享受这个惬意的下午吧~如果路上还需要什么帮助，随时叫我！", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}]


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

# User Prompt #63

- **Agent**: user
- **ID**: 63
- **Time**: 2026-01-10 12:33:29
- **Session**: 12
- **Turn**: 8

---

## Prompt Content

### [HUMAN]

你是一位车辆驾驶者，你在和车机助手进行对话。
你的任务是依据给出的上下文，生成下一条与车机助手的用户对话。

## 输入变量

你的用户档案（你的身份信息）：
{"name": "张静", "gender": "女", "age": 32, "home_address": "杭州市西湖区文三西路绿城西溪诚园", "work_address": "杭州市余杭区文一西路969号阿里巴巴西溪园区", "frequent_places": [{"name": "瑜伽馆", "address": "杭州市西湖区古墩路印象城购物中心三楼"}, {"name": "山姆会员店", "address": "杭州市西湖区古墩路588号"}, {"name": "父母家", "address": "杭州市上城区望江路金色家园"}, {"name": "西湖景区", "address": "杭州市西湖区龙井路1号"}], "music_preference": "轻音乐和民谣", "driving_style": "平稳谨慎，注重安全", "car_model": "特斯拉Model Y", "plate_number": "浙A5F8K2", "metadata": {"occupation": "互联网公司用户体验设计师", "family_status": "已婚，暂无子女"}}

当前场景信息：
{"name": "导航记忆回溯", "description": "用户要求去大前天（上周日，2024年06月23日）去过的华润万象城，助手基于导航历史进行导航。"}

当前需要演绎的阶段（第 5 个，共 7 个）：
导航过程中保持音乐播放并适时切换歌曲或歌单

时间信息：
- 当前时间：2024-06-26 08:17:34

本`session`的每一轮对话：
[{"id": 1, "speaker": "user", "text": "面壁同学，我想去大前天去过的那个华润万象城", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "正在为您查询大前天的导航记录...查到了，您6月23日去过杭州拱墅区的华润万象城，现在为您导航过去吗？", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "search_memory", "description": null, "arguments": {"query": "2024-06-23 华润万象城 导航", "memory_type": "navigation"}}}, {"id": 2, "speaker": "user", "text": "对对对，就是那个，帮我导航过去吧", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "正在为您规划前往杭州拱墅区华润万象城的路线...路线已规划完成，全程约12公里，预计25分钟到达，现在开始导航。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "start_navigation", "description": null, "arguments": {"destination": "华润万象城", "address": "杭州拱墅区华润万象城", "route_preference": "fastest"}}}, {"id": 3, "speaker": "user", "text": "面壁同学，路上放点音乐吧，来点轻松的民谣怎么样？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "好的，正在为您播放轻松的民谣歌单...已开始播放，为您精选了赵雷、陈粒、马頔、陈鸿宇等歌手的民谣作品，适合路上听，既轻松又有节奏感。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "music_play", "description": null, "arguments": {"genre": "民谣", "mood": "轻松", "artist": "赵雷,陈粒,马頔,陈鸿宇"}}}, {"id": 4, "speaker": "user", "text": "这首歌不错，换一首节奏再欢快一点的吧", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "好的，正在为您切换到节奏更欢快的民谣...已切换，这首歌节奏更明快，很适合路上听，既轻松又有活力。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "music_play", "description": null, "arguments": {"genre": "民谣", "mood": "欢快", "tempo": "fast"}}}, {"id": 5, "speaker": "user", "text": "嗯，这首好听多了，挺有活力的", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "assistant", "text": "嗯嗯，这种节奏开车时听最合适了，既轻松又不会太沉闷。您现在已经上高架了，路况不错，预计还有18分钟就能到华润万象城。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 6, "speaker": "user", "text": "对了，前面路口是不是要往左边走啊？我记得上次来好像走错过", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 6, "speaker": "assistant", "text": "没错，前面500米左转进入石祥路，您记性真好！上次就是在这个路口走错了，这次我会提前提醒您的。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 7, "speaker": "user", "text": "面壁同学，这首歌叫什么名字啊？我想收藏一下", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 7, "speaker": "assistant", "text": "正在为您查询当前播放的歌曲信息...这首歌是《成都》，赵雷演唱的，很经典的一首民谣，要为您收藏吗？", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "get_system_status", "description": null, "arguments": {"status_type": "media", "detail": "current_song"}}}]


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

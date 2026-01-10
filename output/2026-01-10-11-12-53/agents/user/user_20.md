# User Prompt #20

- **Agent**: user
- **ID**: 20
- **Time**: 2026-01-10 11:22:57
- **Session**: 4
- **Turn**: 5

---

## Prompt Content

### [HUMAN]

你是一位车辆驾驶者，你在和车机助手进行对话。
你的任务是依据给出的上下文，生成下一条与车机助手的用户对话。

## 输入变量

你的用户档案（你的身份信息）：
{"name": "张静", "gender": "女", "age": 32, "home_address": "杭州市西湖区文三路368号华星时代广场", "work_address": "杭州市滨江区网商路699号阿里巴巴园区", "frequent_places": [{"name": "瑜伽馆", "address": "杭州市西湖区黄龙体育中心游泳健身馆"}, {"name": "父母家", "address": "杭州市上城区望江家园东园35幢"}, {"name": "山姆会员店", "address": "杭州市西湖区古墩路588号"}, {"name": "闺蜜家", "address": "杭州市余杭区未来科技城EFC欧美金融城"}], "music_preference": "轻音乐和流行歌曲", "driving_style": "平稳谨慎，注重安全", "car_model": "宝马3系", "plate_number": "浙A5W8X2", "metadata": {"occupation": "互联网公司用户体验设计师", "family_status": "已婚，暂无子女"}}

当前场景信息：
{"name": "意外拥堵绕行", "description": "遭遇突发交通事故或修路导致的拥堵，需安抚情绪并计算绕行性价比"}

当前需要演绎的阶段（第 4 个，共 6 个）：
确认最终路线并开始导航执行

时间信息：
- 当前时间：2024-06-18 08:15:27

本`session`的每一轮对话：
[{"id": 1, "speaker": "user", "text": "面壁同学，导航去公司", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "好的，正在为您规划去公司的路线...已找到目的地，杭州市滨江区网商路附近，现在为您启动导航。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "search_poi", "description": null, "arguments": {"keyword": "公司", "user_context": "滨江区网商路附近"}}}, {"id": 2, "speaker": "user", "text": "哎呀，怎么突然堵成这样了？前面是出什么事了吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "正在为您查询前方路况...检测到前方500米处发生交通事故，目前拥堵约2公里，预计延误15分钟。已为您找到两条绕行方案：方案一走江南大道绕行，多3公里但只需8分钟；方案二走滨盛路，多1.5公里需要10分钟。您看走哪条？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "get_system_status", "description": null, "arguments": {"status_type": "traffic_condition"}}}, {"id": 3, "speaker": "user", "text": "那我还是走江南大道吧，虽然远一点但能快点到，我今天早上九点有个设计评审会", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "好的，已为您切换到江南大道绕行方案，全程走地面道路，避开高架和隧道。现在距离您9点的设计评审会还有45分钟，按这条路线8分钟就能到公司，时间完全来得及，放心吧。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "start_navigation", "description": null, "arguments": {"destination": "杭州市滨江区网商路附近", "route_preference": "fastest", "avoid_options": ["高架", "隧道"]}}}, {"id": 4, "speaker": "user", "text": "面壁同学，能放点舒缓的音乐吗？堵车有点烦躁", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "好的，正在为您播放舒缓音乐...已为您打开轻松驾驶歌单，都是些抒情慢歌和轻柔的流行乐，很适合现在这种路况，既能放松心情又不会犯困。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "music_play", "description": null, "arguments": {"playlist": "舒缓驾驶歌单", "mood": "轻松舒缓"}}}]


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

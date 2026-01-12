# User Prompt #6

- **Agent**: user
- **ID**: 6
- **Time**: 2026-01-12 14:47:23
- **Session**: 1
- **Turn**: 6

---

## Prompt Content

### [SYSTEM]

你是一位车辆驾驶者，你在和车机助手进行对话。
你的任务是依据给出的上下文，生成下一条与车机助手的用户对话。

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

---

### [HUMAN]

## 输入变量

<user_profile>
{"name": "张明", "gender": "男", "age": 32, "home_address": "杭州市西湖区文三路368号东方通信大厦公寓", "work_address": "杭州市滨江区网商路699号阿里巴巴园区", "frequent_places": [{"name": "健身房", "address": "杭州市西湖区黄龙体育中心内"}, {"name": "盒马鲜生", "address": "杭州市西湖区文二路华星时代广场B1层"}, {"name": "父母家", "address": "杭州市上城区解放路金衙庄公寓"}, {"name": "西湖景区", "address": "杭州市西湖区西湖风景名胜区"}], "music_preference": "流行音乐和轻电子音乐", "driving_style": "稳健但偶尔激进", "car_model": "小鹏P7", "plate_number": "浙A8E56F", "metadata": {"occupation": "互联网公司技术经理", "family_status": "已婚，暂无子女"}}
</user_profile>

<scenario>
{"name": "深夜驾驶", "description": "夜间出行，需提示疲劳驾驶风险与加油/充电站营业情况"}
</scenario>

<current_stage>
第 5 个，共 7 个
根据用户偏好推荐适合夜间驾驶的歌单或歌手
</current_stage>

<start_time>
2024-06-15 22:45:32
</start_time>

<turns>
[{"id": 1, "speaker": "user", "text": "面壁同学，在吗？我现在要从公司开车回家，这么晚了路上会不会有什么需要注意的？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "在的！这么晚了还在加班辛苦了。夜间驾驶确实需要注意一些事项，比如保持注意力集中、注意车速、留意路况等。\n\n为了给您更好的建议，我需要了解一下：您公司和家的具体位置是哪里呢？这样我可以帮您查看路线情况，包括路程距离、是否有24小时营业的加油站等信息。\n\n另外，如果路程比较远的话，建议您注意休息，感觉疲劳的话可以找安全的地方停车休息一下哦。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "user", "text": "哦对，我现在在滨江区网商路699号阿里巴巴园区这边，要回西湖区文三路368号东方通信大厦公寓。路程应该不算太远吧？我这车是小鹏P7，电量还剩40%左右，不知道够不够。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "已经为您规划好路线了！从阿里巴巴园区到文三路东方通信大厦公寓，距离大约15公里左右，正常情况下20-30分钟能到，路程不算远。\n\n关于电量，小鹏P7的NEDC续航大概在500-700公里之间，40%的电量跑15公里是完全没问题的。不过我也帮您查了一下，途经复兴大桥附近有一个特来电24小时超级充电站，如果您担心电量的话可以顺路补一下电。\n\n夜间驾驶的话，有几点需要注意：\n1. **注意车速**，夜间视线不如白天，建议适当降低车速\n2. **正确使用灯光**，会车时记得切换近光灯\n3. **保持注意力**，如果感觉疲劳一定要休息，别硬撑\n4. **注意行人和非机动车**，夜间有些行人穿着不显眼\n\n您现在感觉精神状态怎么样？如果有点困的话，建议先在公司休息一下再出发哦。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "user", "text": "精神状态还行，就是车里有点闷，能不能帮我把空调打开？温度调到25度左右就好，风量别太大。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "已经帮您打开空调并设置到25度了,风量调到了适中档位。车内很快就会凉爽舒适了。\n\n夜间驾驶保持车内温度舒适很重要,太闷确实容易犯困。如果途中觉得温度不合适,随时跟我说调整哦。准备好出发了吗?", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "user", "text": "好多了，谢谢。对了，这么晚开车回去有点无聊，能不能给我放点音乐？最好是那种不会让人犯困但也不会太吵的，我平时挺喜欢听流行音乐和轻电子的。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "已经为您播放\"夜间驾驶\"歌单了，这个歌单里的歌曲节奏适中，既能保持清醒又不会太吵。\n\n既然您喜欢流行音乐和轻电子，我想多了解一下您的偏好，以后可以给您推荐更合适的音乐：\n- 流行音乐方面，您有特别喜欢的歌手吗？比如华语的还是欧美的？\n- 轻电子音乐这块，您是喜欢那种偏氛围感的，还是节奏感强一点的？\n\n这样以后不同心情、不同场景，我都能给您放最合适的音乐啦！", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "user", "text": "华语流行我比较喜欢周杰伦、林俊杰这些，欧美的话像The Weeknd、Dua Lipa也不错。轻电子音乐我更喜欢那种节奏感强一点的，但又不要太躁，就是能让人保持清醒又不会烦躁的那种。你能不能根据我现在这种深夜开车的状态，给我整理一个专属歌单？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "assistant", "text": "好的！根据您的喜好，我给您推荐一个\"深夜驾驶\"专属歌单：\n\n**华语流行**：周杰伦的《夜曲》《一路向北》，林俊杰的《江南》《她说》，这些歌节奏适中又好听\n\n**欧美流行**：The Weeknd的《Blinding Lights》《Starboy》，Dua Lipa的《Levitating》《Don't Start Now》，节奏感很棒\n\n**轻电子**：可以加一些像ODESZA、Kygo这类的，有律动但不会太躁\n\n我已经记住您的偏好了，以后深夜驾驶的时候，我就知道给您放什么风格的音乐啦！现在想先听哪位歌手的歌呢？我可以直接给您播放。\n\n另外，如果路上觉得困了，一定要告诉我，咱们可以换点更提神的音乐，或者找个安全的地方休息一下。安全第一哦！", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}]
</turns>

---

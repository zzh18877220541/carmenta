# User Prompt #24

- **Agent**: user
- **ID**: 24
- **Time**: 2026-01-12 15:06:49
- **Session**: 5
- **Turn**: 7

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
{"name": "接人-机场到达", "description": "去机场接家人，需查询航班到达时间并规划最优到达口路线"}
</scenario>

<current_stage>
第 4 个，共 6 个
途中聊音乐：分享最近的演唱会信息或推荐驾驶歌单
</current_stage>

<start_time>
2024-06-19 20:28:17
</start_time>

<turns>
[{"id": 1, "speaker": "user", "text": "面壁同学。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "嗨，我在呢！今晚您要去萧山机场T3航站楼接您爱人对吧？航班号MU5432，预计21:30落地。现在快8点半了，需要我帮您查一下航班的最新到达时间吗？", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "user", "text": "对对对，帮我查一下吧，看看准点不准点。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "好的，我帮您查一下航班MU5432的最新动态。\n\n稍等片刻... 不好意思，我现在无法直接查询实时航班信息。建议您可以：\n\n1. 打开航旅纵横或航空公司APP查看实时动态\n2. 或者我可以帮您导航到机场，路上您可以通过手机查看航班状态\n\n从现在出发到萧山机场T3航站楼，路上大概需要40-50分钟。如果航班准点21:30落地，旅客取完行李出来大约需要20-30分钟，也就是22:00左右。\n\n您现在要出发吗？还是再等等看航班情况？", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "user", "text": "那现在就出发吧，帮我导航到萧山机场T3航站楼，走最快的路线。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "已为您规划好最快路线，预计40分钟左右到达。航班MU5432预计21:30落地，您这个时间出发刚刚好，到了之后还有点时间等您爱人取行李。\n\n路上注意安全，需要我给您放点音乐吗？", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "user", "text": "好啊，放点轻松的流行音乐吧，开车去机场路上听听挺舒服的。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "音乐已经开始播放了。晚上去机场接人，听点舒缓的流行歌正合适，既不会太吵也不会犯困。路上大概40分钟，您可以放松一下，到了机场正好接您爱人。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "user", "text": "对了，最近有什么好听的新歌吗？我平时工作太忙，都没怎么关注音乐圈的动态了。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "assistant", "text": "最近新歌倒是不少！六月份有几首挺火的：\n\n周杰伦刚发了新专辑的主打歌，还是他那个中国风加流行的味道；林俊杰也有新单曲，抒情风格的，很适合开车听。\n\n欧美这边，The Weeknd和Dua Lipa都有新作品，节奏感都挺强的。如果您喜欢轻电子的话，Kygo最近也出了几首summer vibe的歌，阳光轻快那种感觉。\n\n另外最近City Pop风格挺流行的，就是日系都市流行那种，复古又时髦，开车听也挺有感觉的。\n\n您想听听哪个？我可以给您放放看。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 6, "speaker": "user", "text": "那给我放放Kygo的新歌吧，我挺喜欢那种轻电子的感觉，夏天开车听正合适。对了，杭州最近有没有什么演唱会啊？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 6, "speaker": "assistant", "text": "好的,给您换上Kygo的新歌,轻快又舒服!\n\n杭州最近演唱会还挺多的!六月下旬到七月有几场:\n\n**奥体中心**这边,七月初有五月天的演唱会,票应该挺紧俏的。**黄龙体育中心**六月底有张学友的经典金曲巡演,老歌迷肯定喜欢。\n\n电音方面,**远洋国际中心**七月中有个电音节,会来不少国际DJ,像Alan Walker、Marshmello都在名单里,您喜欢轻电子的话应该会感兴趣。\n\n另外**杭州大剧院**最近也有些小型的live house演出,比较偏独立音乐和新晋歌手,氛围会更亲密一些。\n\n您对哪个比较感兴趣?我可以帮您记下来,回头查查票务信息。现在离机场还有二十多分钟,路况看起来还不错。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}]
</turns>

---

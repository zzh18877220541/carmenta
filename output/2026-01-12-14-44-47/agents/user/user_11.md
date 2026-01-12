# User Prompt #11

- **Agent**: user
- **ID**: 11
- **Time**: 2026-01-12 14:51:47
- **Session**: 2
- **Turn**: 5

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
{"name": "陌生区域探索", "description": "驶入从未去过的城市区域，需介绍周边地标建筑或热门商圈"}
</scenario>

<current_stage>
第 4 个，共 6 个
讨论音乐偏好并推荐适合探索陌生区域时听的歌单
</current_stage>

<start_time>
2024-06-16 15:42:17
</start_time>

<turns>
[{"id": 1, "speaker": "user", "text": "面壁同学，我现在好像到了一个没来过的地方，能帮我介绍一下周边有什么吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "您好！我很乐意帮您介绍周边环境。不过我需要先确认一下您的位置信息，这样才能为您搜索附近的地标建筑和商圈。\n\n您可以告诉我您现在大概在哪个城市或区域吗？或者您看到附近有什么标志性的建筑或路牌吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "user", "text": "我看到路牌显示这里是钱江新城，江干区那一带，之前工作都在滨江，这边确实很少过来。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "好的！钱江新城这边可是杭州的CBD核心区域，周边有不少标志性建筑和商圈：\n\n**地标建筑：**\n- **杭州国际会议中心**（俗称\"大金球\"）：就在解放东路2号，钱塘江边上，是杭州的地标之一，特别是晚上亮灯很漂亮\n\n**购物商圈：**\n- **万象城**：在富春路701号，这是钱江新城最大的购物中心之一，吃喝玩乐一应俱全\n\n这一带还有市民中心、来福士广场、城市阳台等地方，整体是杭州的金融商务中心，高楼林立，比滨江那边的科技园区氛围更偏商务一些。您是想去哪里逛逛，还是需要导航到具体地点呢?", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "user", "text": "谢谢介绍！对了，这会儿周末下午开车还挺舒服的，能不能给我放点音乐？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "已经为您播放Kygo的音乐啦！他的轻电子风格特别适合周末开车，节奏轻快又不会太躁，配上钱江新城这边的江景应该很惬意。如果想换其他风格随时告诉我哦~", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "user", "text": "这个挺好听的，最近我开车总听流行或者电子的，你有没有适合这种探索新地方时候听的歌单推荐？感觉需要点新鲜感。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "好主意！探索新地方确实需要点新鲜感。根据您喜欢流行和电子的风格，我给您推荐几个适合的歌单方向：\n\n**探索主题歌单：**\n- **「公路旅行」歌单**：混合了欧美indie pop和轻电子，像Imagine Dragons、OneRepublic这种，有探险感又不会太heavy\n- **「City Pop」风格**：日系都市流行，轻松复古又时髦，特别适合在城市里穿梭的感觉\n\n**或者按心情选：**\n- **轻松探索**：可以试试Chill Pop歌单，像Lauv、LANY这些，旋律清新\n- **活力探索**：试试Nu Disco或Future Bass，比如Daft Punk、Madeon，节奏感强但很有质感\n\n您想试试哪种风格？我可以直接给您播放相应的歌单~", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}]
</turns>

---

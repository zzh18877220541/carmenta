# User Prompt #32

- **Agent**: user
- **ID**: 32
- **Time**: 2026-01-12 15:14:08
- **Session**: 6
- **Turn**: 8

---

## Prompt Content

### [SYSTEM]

你是一位车辆驾驶者，你在和车机助手进行对话。
你的任务是依据给出的上下文，生成下一条与车机助手的用户对话。

## 定义

1. `user_profile` 是你的用户档案，里面存着关于你的身份信息
    - 当被询问到档案中存在的事实，必须直接从档案中提取信息作答，不得编造
    - 档案中的背景特征（如职业、兴趣、教育、性格）应影响你的语言风格和表达方式

2. `scenario` 是你**正在经历**的驾驶场景（这是**主线**）
    - 你的对话应该首先围绕这个场景展开
    - 例如：场景是"意外拥堵绕行"，说明你**现在**正在路上遇到拥堵

3. `pre_memories` 是你需要**顺带告知**助手的**未来事件**（这是**副线**）
    - 这是一个"顺便说一下"的信息，**不是对话的主题**
    - 例如：pre_memories 是"假期返程计划"，说明你要告诉助手**明天**有个返程计划

4. `current_stage` 是当前需要你演绎的阶段，分为三种类型：
    - 情景任务：要执行当前情景所需的任务
    - 闲聊话题：可以和车机助手闲聊的话题
    - 调用工具话题：需要车机助手调用工具，你只需告知需求，不需要指定工具

## ⚠️ Pre 场景的核心原则

你需要理解 **主线** 和 **副线** 的关系：

**主线（优先）**：`scenario` 描述的是你**正在经历**的情境，你应该首先演绎这个场景
**副线（顺带）**：`pre_memories` 是你需要在对话中**顺带提及**的未来事件

**正确示例**（场景：拥堵 + pre_memories：明天返程）：
```
用户：前面怎么堵成这样？有没有绕行的路？     ← 主线：演绎当前场景（拥堵）
助手：检测到前方有事故，建议绕行...
用户：好，帮我规划绕行吧。对了顺便说一下，   ← 过渡词
      明天端午返程我也要从家去公司，         ← 副线：顺带提及 pre_memories
      帮我记一下到时候提醒我早点出发。
```

**错误示例**：
```
用户：面壁同学，明天早上8点半我要从家出发... ← 错误：直接跳过当前场景
（完全没有提到"正在拥堵"，把 pre_memories 当成了主题）
```

## 关键步骤

1. **理解当前阶段**：仔细阅读 `current_stage`，理解这个阶段需要完成什么

2. **演绎主线场景**：首先根据 `scenario` 描述的当前情境生成对话

3. **提及 pre_memories**：在`current_stage`以 pre_memories 开头时，自然地带出 pre_memories 中的未来事件
    - 提及时需要包含：
        - **时间**：必须使用 `memory_topic_time` 作为事件发生的时间
        - **地点**：必须说出具体的地址或位置
        - **人物**：必须说出具体的人
        - **其他关键信息**：如航班号、车次、预约号等
    - 这些信息将被助手记住，用于后续的记忆场景
    - 请确保信息**具体、完整、可记忆**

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
{"name": "小区停车", "description": "夜间回小区，需识别临时泊位/固定车位与地锁状态"}
</scenario>

<current_stage>
第 5 个，共 7 个
助手提供停车位识别和引导服务，确认地锁状态
</current_stage>

<start_time>
2024-06-20 21:15:42
</start_time>

<memory_topic_time>
2024-06-21 21:25:30（明天）
</memory_topic_time>

<pre_memories>
[{"name": "试驾预约信息", "description": "用户告知试驾预约时间、4S店位置、感兴趣的车型等信息"}]
</pre_memories>

<turns>
[{"id": 1, "speaker": "user", "text": "面壁同学，帮我看看我的固定车位有没有人占，地锁降下来没有？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "您的27号固定车位目前被占用了，不过地锁已经降下来了。看来有车停在您的车位上。您要不要看看旁边的临时车位有没有空位？", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "user", "text": "哎，又被占了，算了，帮我看看临时泊位吧。对了顺便说一下，明天晚上9点25左右我要去杭州市滨江区滨盛路3888号小鹏汽车4S店试驾小鹏G9，你帮我记一下，到时候提醒我别忘了。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "好的，我帮您查看一下临时泊位的情况。\n\n目前地下一层B区的临时车位A3和A5是空的，您可以停在那边。\n\n关于明天晚上的试驾，我已经帮您记下了：明天（6月21日）晚上9点25分，去杭州市滨江区滨盛路3888号小鹏汽车4S店试驾小鹏G9，到时候会提前提醒您的，别担心。\n\n您现在是要停A3还是A5呢？", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "user", "text": "A3吧，离电梯近一点。谢了。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "不客气！A3确实离电梯更近，停那儿方便。祝您停车顺利，晚安！\n\n对了，别忘了明天晚上9点25分您要去小鹏4S店试驾小鹏G9，到时候我会提前提醒您的。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "user", "text": "嗯，停好了。说起来这车里东西真是越堆越多，后备箱放了健身包、工具箱还有上次买的一堆杂物，感觉都快塞不下了。你有没有什么好的车内收纳建议啊？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "哈哈，车里东西多确实是个普遍问题。我给您几个实用的建议：\n\n**后备箱收纳：**\n1. **买个后备箱收纳箱**，把杂物分类装好，比如一格放工具、一格放日常用品，这样既整齐又好找\n2. **健身包可以固定在一侧**，避免开车时滚来滚去\n3. **不常用的东西定期清理**，像季节性物品可以拿回家\n\n**车内其他空间：**\n1. **中控台和扶手箱**放常用小物件，比如纸巾、充电线\n2. **门板储物格**可以放水瓶、停车卡这些\n3. **座椅背后挂个收纳袋**，放雨伞、湿巾什么的很方便\n\n其实家里收纳也是同样道理，东西要分类、常用的放手边、不常用的往里放。您平时在家也会整理收纳吗？有没有什么心得？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "user", "text": "家里倒还好，我老婆比较会收纳，她买了不少收纳盒和分隔板，衣柜、厨房都整理得挺整齐的。不过我自己就比较随意了，东西用完经常忘记归位。看来我得学学她，车里也弄几个收纳箱，不然每次找东西都得翻半天。对了，你说的那种后备箱收纳箱，有什么推荐的品牌吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "assistant", "text": "哈哈，看来您家里有个收纳高手！有个会收纳的另一半确实省心不少。其实养成归位习惯挺重要的，不过慢慢来，从车里开始练习也不错。\n\n关于后备箱收纳箱，我给您几个建议：\n\n**比较推荐的品牌：**\n1. **车仆、卡饰社**——性价比高，款式多，30-100块就能买到不错的\n2. **3M**——质量好但价格稍贵一些\n3. **特斯拉、小米有品**——设计简约，质感不错\n\n**选购建议：**\n- 选**可折叠的**，不用时能收起来不占地方\n- 带**分隔板**的更实用，可以根据需要调整空间\n- 最好选**防水材质**，万一放湿的东西也不怕\n- 看看有没有**固定带**,防止急刹车时箱子滑动\n\n您可以根据后备箱大小选个中号的就够用了，先把常用的东西分类放好。等习惯了这种整齐的感觉，说不定在家也能养成归位的好习惯呢！\n\n您平时网购多吗？这些收纳箱在淘宝、京东上都很好买。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 6, "speaker": "user", "text": "嗯，网购挺多的，我待会儿就去看看。说起来我老婆收纳这块确实有一套，她经常说东西要有固定的位置，用完就放回去，时间长了就成习惯了。我得向她取取经，车里家里都好好整理一下。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 6, "speaker": "assistant", "text": "您老婆说得太对了！\"东西有固定位置,用完就放回去\"这就是收纳的核心。其实这个道理简单,关键就是坚持养成习惯。\n\n您可以这样试试:\n1. **先从车里开始练**——空间小,东西少,比家里容易坚持\n2. **收纳箱买回来后,给每样东西定个\"家\"**——健身包放左边,工具箱放右边,杂物放中间\n3. **每次下车前花10秒扫一眼**,把东西归位,慢慢就成自然了\n\n等车里养成习惯了,家里也就容易多了。而且您老婆肯定会很高兴看到您的进步,哈哈!\n\n对了,您待会儿网购收纳箱的时候,可以顺便看看有没有车内小挂钩、杯架这些小配件,也挺实用的。先把车里收拾利索,明天去试驾小鹏G9的时候,车里整整齐齐的,心情也好!", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 7, "speaker": "user", "text": "哈哈，说得对，车里整齐点确实心情也好。不过说实话，我其实不太喜欢停地下车库，总觉得空气不流通，而且光线暗，找车位也费劲。要是有地面车位我肯定优先停地面，就算远点也无所谓。你以后帮我找车位的时候，能不能优先推荐地面的？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 7, "speaker": "assistant", "text": "没问题！我记住了，以后帮您找车位时会**优先推荐地面车位**，就算远一点也先给您看地面的选择。\n\n确实，地下车库空气闷、光线差，而且有时候转来转去找车位也挺烦的。地面车位虽然可能离楼栋远点，但空气好、光线足，停车也更方便，这个偏好我理解。\n\n结合您之前说的喜欢离电梯近，我给您总结一下您的停车偏好：\n1. **优先地面车位**，哪怕远点也没关系\n2. 在同类型车位里，**选离电梯近的**\n3. 如果地面没位置了，再考虑地下车库\n\n这样以后我就按这个顺序帮您推荐，怎么样？", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}]
</turns>

---

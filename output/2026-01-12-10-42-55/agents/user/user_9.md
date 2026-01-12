# User Prompt #9

- **Agent**: user
- **ID**: 9
- **Time**: 2026-01-12 10:48:52
- **Session**: 2
- **Turn**: 4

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
{"name": "张静", "gender": "女", "age": 32, "home_address": "成都市武侯区科华中路9号王府花园", "work_address": "成都市锦江区东大街下东大街段258号西部国际金融中心", "frequent_places": [{"name": "父母家", "address": "成都市青羊区金沙遗址路8号金沙云庭"}, {"name": "健身房", "address": "成都市武侯区科华中路2号王府井购物中心4楼"}, {"name": "超市", "address": "成都市武侯区科华中路1号伊藤洋华堂"}, {"name": "闺蜜家", "address": "成都市高新区天府大道北段1700号环球中心"}], "music_preference": "流行音乐和轻音乐", "driving_style": "稳健谨慎，注重安全", "car_model": "宝马3系", "plate_number": "川A5TY78", "metadata": {"occupation": "外资银行高级客户经理", "family_status": "已婚，暂无子女"}}
</user_profile>

<scenario>
{"name": "紧急药店购药", "description": "身体不适或家人急需药品，需寻找最近的24小时营业药房"}
</scenario>

<current_stage>
第 4 个，共 6 个
确认预计到达时间并提醒药房营业状态
</current_stage>

<start_time>
2024-06-16 21:15:28
</start_time>

<turns>
[{"id": 1, "speaker": "user", "text": "面壁同学，在吗？我现在有点着急，头疼得厉害，家里的止痛药也吃完了，你能帮我找一下附近还在营业的药店吗？最好是24小时的那种。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "我在呢！别着急，我马上帮你找附近24小时营业的药店。\n\n不过我需要先确认一下，你现在在哪个位置呢？或者你想找离家近的还是离你现在所在位置近的药店？这样我才能帮你找到最近的。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "user", "text": "我现在在家呢，就在武侯区科华中路这边。帮我找离家最近的吧，谢谢你！", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "好了，导航已经启动！泉源堂大药房科华中路店就在科华中路139号，我已经帮你规划了最快路线。头疼的话开车要注意安全，慢点开，一会儿就到了！", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "user", "text": "好的，谢谢你！对了，车里有点冷，能帮我把空调温度调高一点吗？我现在头疼，有点怕冷。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "好了，已经帮你把温度从23度调到26度了，一会儿就会暖和起来。你头疼又怕冷的话要多注意保暖，到了药店可以问问药师，看看除了止痛药还需不需要配点别的药。安全第一，慢慢开！", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}]
</turns>

---

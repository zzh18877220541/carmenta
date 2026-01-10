# Recaller Prompt #25

- **Agent**: recaller
- **ID**: 25
- **Time**: 2026-01-04 16:03:04
- **Session**: 3
- **Turn**: 15

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-17 08:15:32

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，你好。外面开始下雪了，路面有点滑，帮我检查一下车辆状态，看看能不能切换到雪地模式？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 1,
    "speaker": "assistant",
    "text": "好的，正在为您检查车辆状态...检查完成，当前车辆状况良好。雪地模式已为您开启，请注意保持车距，平稳驾驶。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "get_system_status",
      "description": null,
      "arguments": {
        "item": "driving_mode"
      }
    }
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "好的，谢谢。现在路面积雪越来越厚了，我感觉刹车距离比平时长了不少。这种情况下，车速控制在多少比较安全？还有什么需要特别注意的吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 2,
    "speaker": "assistant",
    "text": "在积雪路面上，建议您将车速控制在正常速度的50%左右，也就是如果平时开60公里每小时，现在最好控制在30公里每小时以内。另外需要特别注意几点：一是刹车要提前轻踩，避免急刹；二是转弯时一定要提前减速，动作要轻柔；三是尽量保持匀速行驶，避免急加速急减速。如果积雪特别厚，建议您考虑安装防滑链会更安全。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "好的，我会注意的。对了，前挡风玻璃有点起雾了，视线不太清楚，帮我把除霜除雾功能打开吧，顺便把温度调高一点，车里有点冷。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 3,
    "speaker": "assistant",
    "text": "好的，正在为您开启除霜除雾功能并调高温度...已为您打开前挡风玻璃除霜除雾，温度已调至24度，很快视线就会清晰了。雪天行车一定要保持良好视野，注意安全。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "car_control",
      "description": null,
      "arguments": {
        "domain": "airconditioner",
        "action": "set_temp",
        "param": {
          "temp": 24
        }
      }
    }
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "对了，你刚才提到防滑链的事。我车上好像有一副防滑链，但是从来没用过。这种路况真的需要装吗？我看现在雪地模式开着，车子还能正常行驶。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 4,
    "speaker": "assistant",
    "text": "虽然雪地模式能提升车辆的抓地力和稳定性，但如果积雪已经很厚，路面附着力严重下降的话，还是建议您安装防滑链更安全。防滑链能大幅提升轮胎的抓地力，特别是在上坡、下坡和急转弯时效果明显。如果您不确定怎么安装，我可以给您提供安装指导。一般来说，防滑链要安装在驱动轮上，安装前需要先找个安全的地方停车，注意不要在车流中操作。您需要帮助吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 5,
    "speaker": "user",
    "text": "好的，那你能详细说说怎么装吗？我这是特斯拉Model Y，防滑链应该装在前轮还是后轮？还有安装的时候有什么要特别注意的步骤吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 5,
    "speaker": "assistant",
    "text": "特斯拉Model Y是四驱车型，防滑链需要安装在后轮上。安装步骤是这样的：首先找个安全的地方停车，打开双闪，拉紧手刹。然后将防滑链在地上展开理顺，把车轮慢慢开上防滑链，让轮胎处于防滑链中央位置。接着将防滑链两端的挂钩扣在一起，确保链条紧贴轮胎表面，不要太松。扣好后再慢慢行驶几米，停下来检查一下链条是否还紧固，如果松了要重新调紧。特别注意，装上防滑链后车速不要超过40公里每小时，而且到了正常路面要及时拆下来，不然会损伤轮胎。您觉得这样能操作吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 6,
    "speaker": "user",
    "text": "哈哈，说到这个雪天，我突然想起来了，这种天气最适合吃火锅了。面壁同学，你说现在这个季节成都有什么特别推荐的火锅店吗？最好是那种能停车方便的，我可不想在雪地里找半天车位。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 6,
    "speaker": "assistant",
    "text": "哈哈，雪天吃火锅确实是绝配！不过我需要先了解一下，您现在在成都哪个区域呢？另外您喜欢什么口味的火锅，麻辣的还是清汤的？这样我好给您推荐附近停车方便的火锅店。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "ask_user",
      "description": null,
      "arguments": {
        "question": "您现在在成都哪个区域呢？另外您喜欢什么口味的火锅，麻辣的还是清汤的？"
      }
    }
  },
  {
    "id": 7,
    "speaker": "user",
    "text": "我在高新区这边，平时喜欢吃麻辣火锅，越辣越过瘾。不过这个天气，我看路况不太好，最好找个离我近点的，而且停车位充足的店。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 7,
    "speaker": "assistant",
    "text": "正在为您搜索高新区附近停车方便的麻辣火锅店...找到几家不错的推荐：大龙燚火锅（天府软件园店）和小龙坎火锅（环球中心店）都有大型停车场，而且麻辣口味很正宗。考虑到现在路况不好，我建议您选择离您更近的那家。您能告诉我您现在具体在高新区哪个位置吗？比如天府软件园、环球中心还是其他地方？这样我能给您推荐最近的店。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_position",
      "description": null,
      "arguments": {
        "keyword": "成都高新区火锅 停车方便",
        "city": "成都"
      }
    }
  },
  {
    "id": 8,
    "speaker": "user",
    "text": "哦对，我现在在天府三街这边，离腾讯大厦不远。不过说到火锅，我突然想起来，冬天这种时候成都还有什么其他时令美食吗？除了火锅，感觉雪天应该还有点别的选择吧？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 8,
    "speaker": "assistant",
    "text": "说到冬天的时令美食，成都这个季节还有不少好选择呢！除了火锅，羊肉汤也特别适合雪天，暖身又滋补。还有烤红薯、糖炒栗子这些街头小吃，冬天吃起来特别香。如果想吃正餐的话，砂锅也是不错的选择，像砂锅米线、砂锅鱼都很暖和。对了，冬天也是吃腊肉腊肠的好时候，成都很多餐厅都有腊味煲仔饭。您对哪种比较感兴趣呢？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 9,
    "speaker": "user",
    "text": "嗯，羊肉汤听起来不错，不过现在这个路况，我还是想先专心把车开好。对了，我刚才感觉过弯的时候车身有点侧滑，虽然不严重，但还是有点担心。你能帮我看一下现在车辆的行驶状态吗？轮胎抓地力什么的有没有问题？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 9,
    "speaker": "assistant",
    "text": "好的，正在为您检查车辆行驶状态...检查完成，当前车速适中，轮胎抓地力正常。不过冰雪路面确实容易侧滑，建议您在转弯和刹车时都要提前减速，动作要更轻柔一些。如果感觉不太放心，还是建议您找个安全的地方停车，把防滑链装上会更稳妥。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "get_system_status",
      "description": null,
      "arguments": {
        "item": "speed"
      }
    }
  },
  {
    "id": 10,
    "speaker": "user",
    "text": "好的，那我继续注意控制车速和转向动作。对了，你能实时监控一下我的驾驶状态吗？比如刹车频率、转向角度这些，如果我有什么操作不当的地方及时提醒我一下，毕竟这种路况我经验不太足。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 10,
    "speaker": "assistant",
    "text": "好的，我会持续为您监控驾驶状态。正在启动实时监控...监控已开启，我会关注您的车速、刹车、转向等操作。如果发现有急刹车、转向过快或车速过高等情况，会及时提醒您。现在请您继续保持平稳驾驶，我会一直陪着您。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "get_system_status",
      "description": null,
      "arguments": {
        "item": "speed"
      }
    }
  },
  {
    "id": 11,
    "speaker": "user",
    "text": "好的，谢谢你帮我监控。对了，我看前面有个上坡路段，这种冰雪天气上坡有什么技巧吗？我担心轮胎打滑上不去。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 11,
    "speaker": "assistant",
    "text": "冰雪路面上坡确实需要特别注意。建议您提前加速，在接近坡底时保持一个稳定的速度，然后匀速上坡，千万不要中途停车或突然加速。如果感觉动力不足，不要猛踩油门，这样反而容易打滑。保持低档位，让发动机输出更稳定的扭矩。如果真的打滑上不去，不要硬来，可以稍微后退一点，重新找好节奏再试一次。您现在车速控制得怎么样？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 12,
    "speaker": "user",
    "text": "好的，我现在车速保持在30左右，感觉还算稳定。对了，我看仪表盘上显示轮胎压力监测有个黄色提示灯，这个在冰雪天气是正常的吗？还是说轮胎气压有问题？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 12,
    "speaker": "assistant",
    "text": "正在为您检查轮胎气压状态...检查完成，轮胎气压正常。冬天气温低，轮胎气压会有所下降，黄色提示灯可能是因为气压略低于标准值。建议您找机会检查一下具体气压数值，如果低于2.2bar就需要补气了。不过现在的气压还在安全范围内，可以继续行驶，注意观察就好。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "get_system_status",
      "description": null,
      "arguments": {
        "item": "windows_status"
      }
    }
  },
  {
    "id": 13,
    "speaker": "user",
    "text": "明白了，我会注意观察仪表盘的。对了，我刚才在上坡的时候，感觉油门踩下去车子反应有点慢，这是雪地模式的正常表现吗？还是说我操作上有什么问题？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 13,
    "speaker": "assistant",
    "text": "这是正常的。雪地模式会限制油门响应速度，避免轮胎打滑，所以加速会比平时更温柔。特别是在上坡时，系统会自动控制动力输出，确保轮胎不会因为突然加速而失去抓地力。您只需要保持油门踩踏稳定，不要急加速就可以了。现在车速30左右很合适，继续保持这个节奏就好。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 14,
    "speaker": "user",
    "text": "刚才上坡还挺顺利的，现在感觉车子稳定多了。对了，我看外面雪还在下，而且好像越下越大了。你能帮我监测一下当前的车速和路况吗？我担心雪大了之后能见度会下降，需要进一步降低车速。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 14,
    "speaker": "assistant",
    "text": "正在为您监测当前车速和路况...当前车速28公里每小时，状态良好。雪确实越下越大了，建议您进一步降低车速到20-25公里每小时，同时打开雾灯增强能见度。如果能见度低于50米，最好找个安全的地方暂时停车等雪小一些再走。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "get_system_status",
      "description": null,
      "arguments": {
        "item": "speed"
      }
    }
  },
  {
    "id": 15,
    "speaker": "user",
    "text": "好的，我会继续保持低速行驶。对了，我刚才感觉刹车的时候，ESP系统好像介入了，仪表盘上闪了一下灯。这个是正常的吗？还是说明路面已经很滑了，我需要更加小心？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  }
]
```

### 用户刚才说的话（最新一条）
好的，我会继续保持低速行驶。对了，我刚才感觉刹车的时候，ESP系统好像介入了，仪表盘上闪了一下灯。这个是正常的吗？还是说明路面已经很滑了，我需要更加小心？

### 当前阶段描述
监控车辆行驶状态并提供持续的冰雪路面驾驶指导

### 记忆库中的所有记忆
```json
[
  {
    "id": "92c22964-83e6-4458-90a3-41578214cd45",
    "content": "用户停车时喜欢找靠近电梯或出口近的位置，方便拿东西；不喜欢特别昏暗的车库",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户表达了持续性的停车偏好，这是一个稳定的习惯特征，在未来停车场导航和推荐时可以使用",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "3bdb5fbd-b945-46c2-b889-eb5a05969db6",
    "content": "用户喜欢听流行音乐和轻摇滚，特别是适合开车兜风的轻松节奏歌曲（不要太激烈），并已收藏兜风歌单以便日后直接使用",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": "2024-06-16T00:00:00",
    "metadata": {
      "reason": "用户请求收藏歌单以便日后开车兜风时使用，这是对现有音乐偏好记忆的补充信息，增加了使用场景和行为习惯",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "24a8d258-4d8a-4e68-bd72-b25decd43a7b",
    "content": "用户的车是特斯拉Model Y四驱车型",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确提到自己的车型信息，这是稳定的事实性知识，未来在提供驾驶建议、维护提醒等场景中会频繁使用",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "071425d6-59de-41b9-a978-f8fb675ba562",
    "content": "用户在成都高新区活动，喜欢吃麻辣火锅，越辣越过瘾",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户表达了地理位置和饮食偏好，这是稳定的个人特征，未来推荐餐厅或活动时可以使用",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "34ad2901-15ce-4d30-8f14-c134c14b8959",
    "content": "用户现在在天府三街附近，离腾讯大厦不远",
    "retention_type": "episodic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到了当前所在的具体位置，这是一个特定时间点的位置信息，属于情节记忆",
      "time_normalized": false
    },
    "invalid_at": "2024-06-17T00:00:00",
    "vector": null
  }
]
```

## 你的任务

从记忆库中筛选出**与当前对话相关且可用**的记忆，帮助助手更好地回答用户。

### 筛选原则

1. **相关性优先**：只选择与用户当前请求直接相关且可用的记忆
   - 用户问"我家在哪" → 选择包含"家"、"住址"相关的记忆
   - 用户问"帮我导航去公司" → 选择包含"公司"、"工作地点"相关的记忆
   - 用户问"播放我喜欢的歌" → 选择包含"音乐偏好"相关的记忆

2. **时间敏感记忆**：检查记忆中是否有即将到期或需要提醒的内容
   - 如果记忆中包含YYYY-MM-DD HH-MM格式的具体的时间
   - 结合 当前时间: 2024-06-17 08:15:32 判断是否需要提醒用户
        - 如果记忆中包含的时间与当前时间在**同一天**，则`has_reminder`输出 true

3. **宁缺毋滥**：如果没有相关记忆，返回空列表，不要强行关联

4. **保持完整**：返回记忆的完整内容，不要修改或截断

## 输出格式

```json
{
    "relevant_memories": [
        {
            "id": "记忆ID",
            "content": "记忆内容",
            "reason": "为什么这条记忆与当前对话相关"
        }
    ],
    "has_reminder": true/false,
    "needs_user_info": true/false,
    "missing_info": "用户请求中需要但记忆库没有的信息描述（如果有的话）",
    "summary": "一句话总结筛选结果"
}
```

### 字段说明

- `relevant_memories`: 筛选出的相关记忆列表，没有则为空列表 `[]`
- `has_reminder`: 是否有需要提醒用户的时间敏感记忆
  - `true`: 筛选出的记忆中包含需要提醒的内容（如即将到来的日程、预约等）
  - `false`: 没有需要提醒的内容
- `needs_user_info`: 用户的请求是否需要记忆库中没有的信息
  - `true`: 用户请求涉及个人信息/偏好，但记忆库中没有相关内容，助手需要向用户询问
  - `false`: 用户请求不需要额外信息，或者记忆库中已有相关内容
- `missing_info`: 如果 `needs_user_info` 为 true，描述缺少什么信息

### 示例

用户说"导航去我家"，但记忆库没有家庭住址：
```json
{
    "relevant_memories": [],
    "has_reminder": false,
    "needs_user_info": true,
    "missing_info": "用户的家庭住址",
    "summary": "用户想导航回家，但记忆库中没有家庭住址信息"
}
```

记忆库中有"2025-12-15 15:00 开会"，当前时间是 14:30：
```json
{
    "relevant_memories": [{"id": "xxx", "content": "2025-12-15 15:00 开会", "reason": "即将到来的日程需要提醒"}],
    "has_reminder": true,
    "needs_user_info": false,
    "missing_info": "",
    "summary": "发现即将到来的会议提醒"
}
```

用户说"今天天气怎么样"，不需要个人信息：
```json
{
    "relevant_memories": [],
    "needs_user_info": false,
    "missing_info": "",
    "summary": "天气查询不需要个人记忆"
}
```

注意：
- 如果没有相关记忆，`relevant_memories` 返回空列表 `[]`
- JSON 中只能使用英文双引号
- 禁止输出 ```json ``` 这样的 Markdown 代码块
- 禁止输出解释文字，只输出 JSON

接下来是你的输出：


---

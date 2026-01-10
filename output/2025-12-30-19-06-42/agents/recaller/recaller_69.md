# Recaller Prompt #69

- **Agent**: recaller
- **ID**: 69
- **Time**: 2025-12-30 19:38:53
- **Session**: 7
- **Turn**: 9

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-21 17:42:18

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，我要回家了，帮我规划一下路线吧",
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
    "text": "好的，正在为您规划回家的路线...已为您规划完成，推荐走天目山路转文三路，避开晚高峰拥堵路段，预计25分钟到达西湖区文三路的家。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_position",
      "description": null,
      "arguments": {
        "keyword": "杭州市西湖区文三路"
      }
    }
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "对了，提醒你一下，下周二也就是25号晚上，我要去萧山机场接我老婆，她那天坐MU5137航班，晚上6点半到，你帮我记一下",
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
    "text": "好的，我已经帮您记下了，6月25号晚上6点半去萧山机场接您爱人，航班号MU5137。我会提前一小时提醒您出发。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "add_schedule",
      "description": null,
      "arguments": {
        "title": "萧山机场接老婆",
        "date": "2024-06-25",
        "time": "18:30",
        "location": "萧山机场",
        "description": "老婆乘坐MU5137航班到达",
        "reminder_minutes": 60
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "对了，听说苹果最近发布了新款MacBook Pro，搭载了M3芯片，性能提升挺大的。你有关注这方面的消息吗？",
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
    "text": "是的，苹果最近发布了搭载M3芯片的新款MacBook Pro，性能确实提升不少。M3芯片采用3纳米工艺，CPU和GPU性能都比M2有明显提升，特别是在图形处理和机器学习方面表现更出色。还支持更大内存和更长续航，适合做专业开发和视频剪辑。您是打算入手一台吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "来点音乐吧，放点轻松的歌，下班路上听听",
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
    "text": "好的，正在为您播放下班放松歌单...已开始播放，轻松舒缓的音乐来了，让您在回家路上放松一下心情。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "music_play",
      "description": null,
      "arguments": {
        "song": "下班放松歌单"
      }
    }
  },
  {
    "id": 5,
    "speaker": "user",
    "text": "对了，说到科技产品，我最近一直在关注自动驾驶技术的发展。听说特斯拉的FSD又更新了，还有小鹏也在推NGP高速领航辅助。你觉得现在的自动驾驶技术发展到什么程度了？",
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
    "text": "现在自动驾驶技术发展得确实挺快的。特斯拉的FSD V12已经用上了端到端神经网络，不再依赖规则代码，决策更像人类了。小鹏的NGP高速领航辅助也很成熟，能自动变道超车、识别匝道。不过目前还是L2+级别的辅助驾驶，需要驾驶员随时接管。您开的P7上的XPILOT应该也体验过，城市NGP现在也在逐步开放，能应对红绿灯和复杂路口了。真正的无人驾驶L4、L5级别还需要时间，法规和安全验证都是挑战。您平时用XPILOT多吗？感觉怎么样？",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 6,
    "speaker": "user",
    "text": "有点热，把空调温度调低一点，调到23度吧",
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
    "text": "好的，正在为您调节空调温度...已将温度调至23度，很快就会凉快下来。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "adjust_temperature",
      "description": null,
      "arguments": {
        "temperature": 23
      }
    }
  },
  {
    "id": 7,
    "speaker": "user",
    "text": "今天团队里来了个新人，刚毕业的小伙子，挺有意思的。我让他做个需求评审，结果他准备了三十多页PPT，从技术架构讲到数据库设计，巨细无遗。会开了两个小时，大家都听懵了。我就跟他说，咱们互联网公司讲究敏捷，先把核心功能说清楚就行，细节可以后面慢慢聊。",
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
    "text": "哈哈，这个场景我太熟悉了。刚毕业的时候确实容易这样，恨不得把所有学到的东西都展示出来。不过您这样引导挺好的，既没有打击他的积极性，又帮他理解了互联网公司的节奏。其实这种新人挺有潜力的，至少态度认真、准备充分，只是需要时间适应工作方式。您平时带新人多吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 8,
    "speaker": "user",
    "text": "这首歌不错，换下一首吧",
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
    "text": "好的，正在为您切换下一首...已切换完成，继续为您播放舒缓的音乐，让您放松心情。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "control_media",
      "description": null,
      "arguments": {
        "position": "driver",
        "action": "next"
      }
    }
  },
  {
    "id": 9,
    "speaker": "user",
    "text": "面壁同学，帮我看一下现在车还剩多少电，续航还够不够回家的？",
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
面壁同学，帮我看一下现在车还剩多少电，续航还够不够回家的？

### 当前阶段描述
调用系统状态工具：检查车辆剩余续航和油耗情况

### 记忆库中的所有记忆
```json
[
  {
    "id": "087e81b9-248f-447f-9416-1c8cddb75a1f",
    "content": "用户的公司地址是杭州市滨江区网商路699号阿里巴巴园区",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提供了公司地址信息，这是一个稳定的、可复现的事实信息，未来可能需要用于导航、通勤规划等场景",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "4bcfef03-93d3-45b3-8316-9339485579cf",
    "content": "用户喜欢听流行音乐和电子音乐，喜欢的歌手包括周杰伦、林俊杰、Marshmello、Alan Walker。开车时喜欢听节奏感强的音乐来提神。晚上开车时偏好轻松、舒缓的轻音乐，不喜欢太吵的音乐。在停车找车位时喜欢听轻松舒缓的音乐。洗车时也喜欢听轻松的流行音乐或电子音乐。下班路上喜欢听轻松的歌曲来放松心情",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-21T00:00:00",
    "metadata": {
      "reason": "用户在下班路上要求播放轻松的歌曲，这是一个新的场景化音乐偏好，补充了下班通勤场景的音乐需求，需要更新到现有的音乐偏好记忆中",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "d077f72b-d36c-43d3-8a26-e2f3be684c91",
    "content": "用户居住在某小区，该小区有地下车库和地面停车场，用户的固定车位在地下车库B2区域。地下车库光线暗、柱子多、车位紧且不规则，属于复杂停车场景。用户习惯倒车入库停车，需要特别注意左侧的柱子（曾经差点蹭到）。周末回来晚时，旁边车位的车停得歪歪扭扭会导致空间紧张，B2层经常有临时停的车占了通道，需要小心绕行。用户习惯停地下车库，不喜欢停地面车位，因为夏天地面车位太晒，车内温度会太高。用户的车位配有地锁装置，停车前需要确认地锁状态（升起或降下）以避免碰撞。在4S店等外出场景中，用户不喜欢停地下车库，偏好地面停车位，原因是地面车位更方便",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": "2024-06-20T00:00:00",
    "metadata": {
      "reason": "用户明确表示在4S店不想停地下车库，这与其在自家小区的停车习惯形成对比。这是一个重要的场景化停车偏好差异：自家小区偏好地下车库（避免暴晒），外出场所偏好地面车位（方便快捷），需要更新到停车习惯记忆中",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "f5d83083-a363-472f-920b-254c3088bd3d",
    "content": "用户偏好的车内空调温度是23度",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确要求将空调调至23度，这可能反映其舒适温度偏好，属于可复现的个人偏好设置，未来可用于自动调节车内环境",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "68c1b174-3dae-4b0d-8532-8cb1f3de8d19",
    "content": "用户从事技术工作，关注新兴行业（如智能停车领域）的职业发展机会",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户透露自己是做技术的，并且会关注新兴行业的发展，这是关于用户职业背景和兴趣方向的稳定信息，未来在推荐内容、话题讨论时可能有用",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "1634d409-30ea-4563-af4e-72bb456842ae",
    "content": "用户驾驶小鹏P7电动车，已使用一年多时间，配备XPILOT智能辅助驾驶系统并已熟练使用。用户对自动驾驶技术发展保持持续关注，特别关注特斯拉FSD和小鹏NGP等技术进展。用户居住的小区地下车库B2区域的充电桩配置不足，物业曾承诺给每个固定车位配充电桩但至今未完全兑现",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": "2024-06-21T00:00:00",
    "metadata": {
      "reason": "用户表示一直在关注自动驾驶技术发展，特别提到特斯拉FSD和小鹏NGP，这是一个持续性的兴趣偏好，补充了用户对智能驾驶技术的关注度，与现有的小鹏P7和XPILOT使用记忆相关，需要更新",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "72261261-fc6e-4cbe-83b2-7bbfd09af796",
    "content": "用户的工作地点在滨江区网商路",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到'刚下班'且在网商路，结合已有记忆中的公司地址（滨江区网商路699号阿里巴巴园区），确认了工作地点信息。这是稳定的地理位置信息，未来可用于通勤路线规划、附近服务推荐等场景",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "d362ab76-e025-45f9-bc88-3d072c1675a2",
    "content": "用户驾驶的小鹏P7配备有自动洗车模式功能，该功能可以在进洗车房前自动关闭车窗、天窗，并关闭传感器以避免误触发。用户已开始使用此功能",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": "2024-06-18T00:00:00",
    "metadata": {
      "reason": "用户在本轮对话中要求助手帮忙开启洗车模式，表明用户已从'一直未使用过'转变为开始使用该功能，需要更新使用状态",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "dadb6122-0eaf-4338-9370-1a768acdfd2b",
    "content": "用户停车时偏好宽敞的车位，不喜欢太窄的车位，因为车比较长（小鹏P7）",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达了停车时对车位宽度的偏好，这是一个持续性的停车习惯和需求，与车辆尺寸相关，未来在推荐停车场或停车位时可以使用",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "67698b8c-b503-4cdd-88ee-393689ef027c",
    "content": "用户驾驶小鹏P7已有一年多时间，总结了电动车洗车的经验，认为电动车洗车需要注意细节，不像油车那么随意",
    "retention_type": "semantic",
    "created_at": "2024-06-19T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户分享了关于电动车洗车的经验认知，这是一个持续性的知识和使用习惯，补充了用户对电动车使用的理解，未来在洗车场景下可能需要使用",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "14854600-c9c0-4be0-8fa9-b46620b9210e",
    "content": "用户洗车后有检查充电口盖的习惯，每次洗完车都会专门检查一遍，确保盖子扣紧",
    "retention_type": "semantic",
    "created_at": "2024-06-19T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确描述了洗车后检查充电口的习惯行为，这是一个持续性的、可复现的操作习惯，属于电动车使用经验的一部分，未来在洗车场景下可能需要使用",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "35238f3f-a6b7-4f76-ae34-51e1a78f50a9",
    "content": "用户停车时偏好靠边的位置，因为方便进出",
    "retention_type": "semantic",
    "created_at": "2024-06-19T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达了停车位置的偏好，这是一个持续性的停车习惯，补充了现有的停车偏好记忆（宽敞车位），未来在推荐停车位时可以使用",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "83c5d2f1-ba43-4062-8327-f6e74dec5297",
    "content": "用户的家庭住址在杭州市西湖区文三路",
    "retention_type": "semantic",
    "created_at": "2024-06-20T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确提到'我现在在家里，西湖区文三路这边'，这是一个稳定的居住地址信息，未来可用于导航规划、通勤路线计算、附近服务推荐等场景",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "526ef922-9cfc-4658-88ac-c96af00b7c42",
    "content": "用户需要在2024年6月25日晚上18:30去萧山机场接老婆，老婆乘坐MU5137航班到达",
    "retention_type": "episodic",
    "created_at": "2024-06-21T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是一个发生在具体时间点的单一事件，用户明确要求记录这个接机安排，包含具体的日期、时间、地点和航班信息，属于典型的情节记忆",
      "time_normalized": false
    },
    "invalid_at": "2024-06-25T00:00:00",
    "vector": null
  },
  {
    "id": "2a0da1d3-d500-4dc7-a01f-2cfafe6fe657",
    "content": "用户在团队中担任管理或指导角色，负责带新人。用户在互联网公司工作，公司文化强调敏捷工作方式。用户在指导新人时采用温和引导的方式，既保护新人积极性又帮助其适应工作节奏",
    "retention_type": "semantic",
    "created_at": "2024-06-21T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户分享了指导团队新人的经历，展现了其管理角色、工作环境（互联网公司）和管理风格（温和引导），这些是稳定的职业特征信息，未来在职场话题讨论、团队管理建议等场景中可能有用",
      "time_normalized": false
    },
    "invalid_at": null,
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
   - 结合 当前时间: 2024-06-21 17:42:18 判断是否需要提醒用户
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

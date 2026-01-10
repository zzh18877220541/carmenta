# Recaller Prompt #97

- **Agent**: recaller
- **ID**: 97
- **Time**: 2025-12-30 19:53:51
- **Session**: 10
- **Turn**: 10

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-24 07:38:22

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，早上好！帮我导航去公司",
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
    "text": "早上好！正在为您导航到公司...导航已启动，目的地是滨江区网商路699号阿里巴巴园区，预计25分钟到达，路况良好。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "start_navigation",
      "description": null,
      "arguments": {
        "destination": "杭州市滨江区网商路699号阿里巴巴园区",
        "latitude": 30.186115,
        "longitude": 120.21389
      }
    }
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "对了，车里有点闷，帮我看一下现在空调温度多少？",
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
    "text": "正在为您查看空调状态...当前空调温度设置为26度，有点偏高了。需要我帮您调到23度吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "get_system_status",
      "description": null,
      "arguments": {
        "item": "airconditioner"
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "那就调到23度吧，顺便把风量也开大一点",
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
    "text": "好的，正在为您调节空调...已将温度调至23度，同时为您加大了风量，很快就会凉快下来。",
    "query": false,
    "answer": true,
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
          "temp": 23
        }
      }
    }
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "对了，帮我放点音乐吧，早上开车有点困",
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
    "text": "好的，正在为您播放适合早晨驾驶的提神音乐...已为您播放节奏感强的歌曲，包括周杰伦、林俊杰和电子音乐，让您精神饱满地开始新的一天！",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "music_play",
      "description": null,
      "arguments": {
        "singer": "周杰伦,林俊杰,Marshmello,Alan Walker"
      }
    }
  },
  {
    "id": 5,
    "speaker": "user",
    "text": "对了面壁同学，你关注AI领域的新闻吗？最近OpenAI又有什么新动作吗？",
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
    "text": "当然关注！OpenAI最近动作不少。他们刚推出了更强大的GPT-4 Turbo模型，推理能力和上下文处理都有提升。另外，他们的视频生成模型Sora也引起了不小的轰动，虽然还没正式开放，但展示的效果确实惊艳。还有就是他们在多模态方面持续发力，ChatGPT现在能更好地理解图片和语音了。您是对哪方面特别感兴趣呢？",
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
    "text": "我觉得Sora确实挺震撼的，但你觉得这种AI生成视频技术对我们互联网行业会有什么影响吗？比如对内容创作这块",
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
    "text": "影响会很大的。首先对内容创作者来说，这既是机遇也是挑战。从好的方面看，它能大幅降低视频制作门槛和成本，让创意想法快速落地，特别适合做原型验证或者批量生成素材。但另一方面，也会让市场上出现大量AI生成的内容，竞争会更激烈。我觉得未来真正有价值的会是两类人：一类是能驾驭AI工具、懂得如何用提示词精准表达创意的人；另一类是能提供独特视角和深度内容的创作者，因为AI再强也很难复制人的独特经历和情感。对互联网平台来说，内容审核压力会变大，怎么区分AI生成和真实内容也是个问题。您在阿里工作，应该对这块也有观察吧？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 7,
    "speaker": "user",
    "text": "确实，我们公司内部也在讨论这个。我觉得对技术团队来说，挑战更大的是怎么把这些AI能力真正落地到产品里，而不是只停留在demo阶段。对了，你有关注机器人领域吗？我看最近人形机器人好像也挺火的，特斯拉的Optimus、Figure AI这些，感觉离商用越来越近了",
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
    "text": "确实关注！人形机器人这块进展很快。特斯拉的Optimus二代在灵活性和成本控制上都有明显提升，马斯克说目标是把成本降到2万美元以内。Figure AI拿到了OpenAI的投资，他们的Figure 01已经能在宝马工厂做一些简单的装配工作了。还有波士顿动力的Atlas，虽然还是主要用于研发展示，但那个运动能力确实让人印象深刻。我觉得有意思的是，现在人形机器人和大模型开始结合了，比如Figure就接入了OpenAI的多模态模型，让机器人能理解自然语言指令和环境。不过商用确实还有挑战，主要是成本、可靠性和实际应用场景的匹配。您觉得人形机器人最有可能先在哪些场景落地？",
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
    "text": "我觉得最有可能的是工厂和仓储物流这块，因为这些场景相对标准化，而且对成本降低的需求很迫切。对了，前面路况怎么样？我看时间快8点了，这个点文三路那边经常堵",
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
    "text": "正在为您查询前方路况...前方路况良好，文三路那边目前还比较畅通，预计8分钟后到达网商路699号。不过您说得对，这个时间点文三路确实容易堵，建议您保持当前路线，应该能赶在早高峰最堵的时段之前通过。对了，刚才聊到的人形机器人在工厂和仓储的应用，我也很认同，像亚马逊的仓库已经在用各种机器人了，人形机器人如果成本降下来，确实会有很大市场。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "get_system_status",
      "description": null,
      "arguments": {
        "item": "navigation_status"
      }
    }
  },
  {
    "id": 9,
    "speaker": "user",
    "text": "这个音乐不错啊，节奏挺带劲的。对了面壁同学，你能不能推荐一些适合开车时听的歌单？我平时比较喜欢流行和电子音乐",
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
    "text": "当然可以！根据您的喜好，我给您推荐几个适合开车的歌单：\n\n1. **提神醒脑系列**：周杰伦的《稻香》《龙拳》，林俊杰的《江南》《曹操》，节奏感强，适合早高峰开车\n\n2. **电子音乐系列**：Marshmello的《Alone》《Happier》，Alan Walker的《Faded》《Darkside》，律动感很棒\n\n3. **驾驶专属歌单**：可以试试《See You Again》《Sugar》这类欧美流行，或者国内的《夜空中最亮的星》《平凡之路》\n\n您平时开车是喜欢一直听节奏强的歌提神，还是也会想换换轻松一点的风格？我可以根据不同驾驶场景给您更精准的推荐。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 10,
    "speaker": "user",
    "text": "早上这个点听歌容易犯困，我更想听点有内容的东西。你能推荐一些适合通勤时听的播客或者音频节目吗？最好是那种20分钟左右能听完一期的，太长了到公司还没听完",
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
早上这个点听歌容易犯困，我更想听点有内容的东西。你能推荐一些适合通勤时听的播客或者音频节目吗？最好是那种20分钟左右能听完一期的，太长了到公司还没听完

### 当前阶段描述
穿插播客话题：推荐适合通勤时段收听的短节目及主播特色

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
    "content": "用户喜欢听流行音乐和电子音乐，喜欢的歌手包括周杰伦、林俊杰、Marshmello、Alan Walker。开车时喜欢听节奏感强的音乐来提神，特别喜欢周杰伦的《稻香》《龙拳》、林俊杰的《江南》《曹操》、Marshmello的《Alone》《Happier》、Alan Walker的《Faded》《Darkside》等歌曲。晚上开车时偏好轻松、舒缓的轻音乐，不喜欢太吵的音乐。在停车找车位时喜欢听轻松舒缓的音乐。洗车时也喜欢听轻松的流行音乐或电子音乐。下班路上喜欢听轻松的歌曲来放松心情。雨天开车时喜欢听舒缓的音乐，对陈奕迅、孙燕姿、李荣浩、毛不易等民谣风格歌手以及Ólafur Arnalds、Nils Frahm等环境电子音乐感兴趣",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-24T00:00:00",
    "metadata": {
      "reason": "用户明确表达了平时喜欢流行和电子音乐，并对助手推荐的具体歌曲表示认可（'这个音乐不错啊，节奏挺带劲的'），这是对现有音乐偏好记忆的补充和细化，增加了具体喜欢的歌曲列表",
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
    "content": "用户从事技术工作，关注新兴行业（如智能停车领域、机器人技术、自动驾驶与机器人技术融合）的职业发展机会。用户对技术迁移应用有深入理解，能够识别不同技术领域的底层共通性（如环境感知、路径规划、决策控制算法）",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": "2024-06-23T00:00:00",
    "metadata": {
      "reason": "用户展现了对机器人技术与自动驾驶技术融合的深入观察和理解，这补充了其技术背景和关注领域的信息，从单纯关注智能停车扩展到更广泛的技术融合应用领域",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "1634d409-30ea-4563-af4e-72bb456842ae",
    "content": "用户驾驶小鹏P7电动车，已使用一年多时间，配备XPILOT智能辅助驾驶系统（L2级别）并已熟练使用。用户对自动驾驶技术发展保持持续关注，特别关注AI自动驾驶进展、特斯拉FSD和小鹏NGP等技术，了解L2到L5级别自动驾驶的技术差异。用户在高速上使用XPILOT辅助驾驶，认为自动跟车、变道功能表现稳定，能应付大部分场景，但在遇到加塞或复杂路口时会主动接管，安全意识较强。用户居住的小区地下车库B2区域的充电桩配置不足，物业曾承诺给每个固定车位配充电桩但至今未完全兑现。用户积累了丰富的雨天驾驶经验，知道避开易积水路段（如文一路地下通道），采取宁可绕路也不涉水的策略，了解涉水对电动车电池的危害",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": "2024-06-23T00:00:00",
    "metadata": {
      "reason": "用户分享了雨天驾驶的经验和策略，包括避开文一路地下通道等积水路段、绕路避免涉水、了解涉水对电动车的危害等，这是对车辆使用习惯和驾驶经验的重要补充",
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
  },
  {
    "id": "8f904e59-e47a-42ab-b2c9-8219e3f69637",
    "content": "用户常去网商路阿里巴巴园区1号楼的星巴克",
    "retention_type": "semantic",
    "created_at": "2024-06-22T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确提到'我常去的那家'，表明这是一个持续性的、可复现的行为习惯，未来在推荐咖啡店或导航时可以使用",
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
   - 结合 当前时间: 2024-06-24 07:38:22 判断是否需要提醒用户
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

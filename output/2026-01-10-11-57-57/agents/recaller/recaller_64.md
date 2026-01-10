# Recaller Prompt #64

- **Agent**: recaller
- **ID**: 64
- **Time**: 2026-01-10 12:33:32
- **Session**: 12
- **Turn**: 8

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-26 08:17:34

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，我想去大前天去过的那个华润万象城",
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
    "text": "正在为您查询大前天的导航记录...查到了，您6月23日去过杭州拱墅区的华润万象城，现在为您导航过去吗？",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_memory",
      "description": null,
      "arguments": {
        "query": "2024-06-23 华润万象城 导航",
        "memory_type": "navigation"
      }
    }
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "对对对，就是那个，帮我导航过去吧",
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
    "text": "正在为您规划前往杭州拱墅区华润万象城的路线...路线已规划完成，全程约12公里，预计25分钟到达，现在开始导航。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "start_navigation",
      "description": null,
      "arguments": {
        "destination": "华润万象城",
        "address": "杭州拱墅区华润万象城",
        "route_preference": "fastest"
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "面壁同学，路上放点音乐吧，来点轻松的民谣怎么样？",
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
    "text": "好的，正在为您播放轻松的民谣歌单...已开始播放，为您精选了赵雷、陈粒、马頔、陈鸿宇等歌手的民谣作品，适合路上听，既轻松又有节奏感。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "music_play",
      "description": null,
      "arguments": {
        "genre": "民谣",
        "mood": "轻松",
        "artist": "赵雷,陈粒,马頔,陈鸿宇"
      }
    }
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "这首歌不错，换一首节奏再欢快一点的吧",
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
    "text": "好的，正在为您切换到节奏更欢快的民谣...已切换，这首歌节奏更明快，很适合路上听，既轻松又有活力。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "music_play",
      "description": null,
      "arguments": {
        "genre": "民谣",
        "mood": "欢快",
        "tempo": "fast"
      }
    }
  },
  {
    "id": 5,
    "speaker": "user",
    "text": "嗯，这首好听多了，挺有活力的",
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
    "text": "嗯嗯，这种节奏开车时听最合适了，既轻松又不会太沉闷。您现在已经上高架了，路况不错，预计还有18分钟就能到华润万象城。",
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
    "text": "对了，前面路口是不是要往左边走啊？我记得上次来好像走错过",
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
    "text": "没错，前面500米左转进入石祥路，您记性真好！上次就是在这个路口走错了，这次我会提前提醒您的。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 7,
    "speaker": "user",
    "text": "面壁同学，这首歌叫什么名字啊？我想收藏一下",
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
    "text": "正在为您查询当前播放的歌曲信息...这首歌是《成都》，赵雷演唱的，很经典的一首民谣，要为您收藏吗？",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "get_system_status",
      "description": null,
      "arguments": {
        "status_type": "media",
        "detail": "current_song"
      }
    }
  },
  {
    "id": 8,
    "speaker": "user",
    "text": "好的，帮我收藏一下吧",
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
好的，帮我收藏一下吧

### 当前阶段描述
导航过程中保持音乐播放并适时切换歌曲或歌单

### 记忆库中的所有记忆
```json
[
  {
    "id": "7e09760c-71d0-44d9-8f51-073988fbcf4b",
    "content": "用户车上配有防滑链，但不确定使用时机",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是关于用户车辆配置的持续性信息，属于稳定的事实知识，未来在类似路况下可以提供针对性建议",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "cdd75882-c3aa-4737-9294-e6669f6b0f75",
    "content": "用户希望在冰雪天气驾驶时自动播放轻音乐和民谣（如赵雷、陈粒风格的舒缓音乐），要求既能放松又不影响注意力",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-15T00:00:00",
    "metadata": {
      "reason": "用户明确要求在冰雪天气驾驶时自动播放特定风格音乐，这是对已有记忆'用户在紧张的驾驶情况下喜欢通过听舒缓音乐来放松'的具体化和补充，将场景、音乐风格、自动化需求整合为更完整的偏好设置",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "4dc8841e-65cf-484d-b721-70c9bce1f6a6",
    "content": "用户喜欢听轻音乐和民谣，喜欢的歌手包括赵雷、陈粒、马頔、宋冬野、好妹妹乐队、陈鸿宇、邓紫棋，也喜欢纯音乐，在兜风场景下偏好舒缓音乐配合风景，但不喜欢太安静的音乐，更偏好有节奏感的民谣；用户对民谣专场演出感兴趣；在雨天场景下偏好舒缓的民谣音乐，特别喜欢陈鸿宇的歌曲（如《理想三旬》《途中》等）；用户平时听民谣比较多，但也喜欢动感的歌曲（如邓紫棋的《光年之外》）；在堵车场景下喜欢听陈鸿宇的民谣歌单来缓解烦躁心情；在驾车路上喜欢听轻松的民谣音乐（如赵雷、陈粒、马頔、陈鸿宇等歌手的作品），偏好节奏欢快、有活力的民谣；用户喜欢赵雷的《成都》这首歌，并主动收藏",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-26T00:00:00",
    "metadata": {
      "reason": "用户在听到《成都》后表示想要收藏，这表明用户对赵雷的这首歌有明确的喜好，是对现有音乐偏好记忆的补充和细化",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "3d8831d8-8c5e-4203-92fa-6318f613d644",
    "content": "用户在开车时偏好舒缓但不太催眠的音乐，需要在放松和保持注意力之间取得平衡",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户在驾驶场景下对音乐的具体要求，体现了安全意识，可以与已有的'紧张驾驶时听舒缓音乐'记忆形成补充，未来推荐音乐时需要考虑这个平衡点",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "e220986f-214f-47b1-9ef0-c6fa7b4bf776",
    "content": "用户有一只狗狗，会带狗狗出门",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是关于用户家庭成员（宠物）的持续性信息，未来可以用于提供相关服务和建议",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "fd4cfaf4-4dca-4ce2-b2a8-24b9bf64eb1a",
    "content": "用户带宠物出行时需要规划避开限宠区域的路线",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户在带宠物出行时的持续性需求和偏好，未来类似场景下可以主动提供此类路线规划服务",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "6072c311-a4ef-419f-b10e-dc768bafb0a1",
    "content": "用户的狗狗比较怕热，车内温度偏好24度左右",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是关于用户宠物的持续性特征和用户的温度偏好设置，未来带狗狗出行时可以主动调节到合适温度，提供更好的服务",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "f5350204-c600-4c18-bb7b-8aef3b9c103d",
    "content": "用户个人开车时偏好的空调温度是22度左右",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户个人的持续性温度偏好，与带狗狗出行时的24度形成区分，未来可以根据不同场景（是否带宠物）提供个性化的温度设置",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "98b55f5f-4cb2-4752-b2d3-ae41260c6d6f",
    "content": "用户的狗狗在车里紧张时会产生异味",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是关于用户宠物的持续性特征，未来带狗狗出行时可以主动监测空气质量并提前开启净化功能",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "85931a0e-39c5-4a0b-b388-91a3148096a9",
    "content": "用户的家庭住址曾是绿城西溪诚园（位于文三西路附近），2024年6月21日搬家后新住址是上城区望江路金色家园（父母家）",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": "2024-06-21T00:00:00",
    "metadata": {
      "reason": "用户搬家导致家庭住址发生变化，需要更新现有的家庭地址记忆，保留搬家前后的信息以便理解地址变更历史",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "df487b7b-69f1-4184-9e29-2aecffdef21b",
    "content": "用户偏好湖景或山景等开阔的风景",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户对风景类型的持续性偏好，未来在推荐路线、旅游景点时可以优先考虑湖景和山景",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "4ea108a2-36ae-46d7-a40d-794b908512ec",
    "content": "用户有时会想一个人独自开车出行，享受独处时光",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户的一种出行偏好和心理需求，未来可以根据不同场景（独自出行vs带宠物出行）提供差异化的服务和路线推荐",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "181dd7d6-25f0-4618-b595-3473695ee851",
    "content": "用户开车比较谨慎，通常偏好室内停车场，且要求停车场宽敞（车位宽、层高足够）；但不喜欢停地下停车场，因为光线暗且转弯多，更偏好地面停车场",
    "retention_type": "semantic",
    "created_at": "2024-06-19T00:00:00",
    "updated_at": "2024-06-21T00:00:00",
    "metadata": {
      "reason": "用户明确表示不喜欢停地下停车场（光线暗、转弯多），更偏好地面停车场，这与现有记忆中的'偏好室内停车场'存在冲突。根据新信息，用户实际上更偏好地面停车场而非地下停车场，需要更新现有记忆以反映用户真实的停车偏好",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "13cd85d5-4927-47a0-9db2-dcfa71d72916",
    "content": "用户父母的住址是上城区望江路金色家园",
    "retention_type": "semantic",
    "created_at": "2024-06-20T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是关于用户父母居住地址的稳定事实信息，未来在导航、路线规划等场景下会有使用价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "8efaf8a4-082b-4826-a79f-b0162fda6835",
    "content": "用户的公司地址是余杭区文一西路969号阿里巴巴西溪园区",
    "retention_type": "semantic",
    "created_at": "2024-06-20T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户工作地点的稳定信息，未来在通勤导航、路线规划等场景下会频繁使用",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "03d6c13c-0a50-4a3d-8c9c-efecb2dcad8f",
    "content": "用户的家庭住址（西溪诚园）具体位置是西湖区文三西路绿城西溪诚园",
    "retention_type": "semantic",
    "created_at": "2024-06-21T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提供了西溪诚园的完整地址信息，这是对现有记忆id:85931a0e中'绿城西溪诚园（位于文三西路附近）'的精确补充，完整地址信息在未来导航和路线规划中有重要价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "1622f507-84e8-4bd1-acc0-99dd24431dca",
    "content": "用户在搬家等体力劳动场景下喜欢听有节奏感、带劲的音乐来提振精神",
    "retention_type": "semantic",
    "created_at": "2024-06-21T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户在特定场景（搬家/体力劳动）下的音乐偏好，属于可复现的持续性偏好，与现有记忆中的其他场景音乐偏好（如雨天听舒缓民谣、兜风听舒缓音乐）形成补充，未来在类似场景下可以主动提供此类音乐",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "86177054-fee4-4ca1-87c0-2efc5fe949b7",
    "content": "用户常去的山姆会员店是古墩路588号那家，因为离家比较近",
    "retention_type": "semantic",
    "created_at": "2024-06-21T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户对购物地点的持续性偏好，用户明确表示这家山姆会员店离家近，未来在推荐购物地点或规划路线时可以优先考虑这个位置",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "37f69a0c-c706-41da-a332-c8b3331bda29",
    "content": "用户对冰雪天气驾驶缺乏经验，第一次在路面湿滑的路况下开车时感到紧张和害怕，认为这种天气不适合开车出门",
    "retention_type": "semantic",
    "created_at": "2024-06-22T00:00:00",
    "updated_at": "2024-06-22T00:00:00",
    "metadata": {
      "reason": "用户在本轮对话中表达了'心里还是有点怕'和'这种天气真不适合开车出门'，这是对现有记忆的重要补充，不仅记录了首次经历，还记录了用户对冰雪天气驾驶的心理状态和态度，这种持续性的心理特征在未来类似场景下有重要参考价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "ce1bce5c-a83a-46f7-9c41-abc08e373ff4",
    "content": "用户对西溪湿地公园的绿堤区域感兴趣，认为绿堤的原生态湿地景观更好，计划前往游览",
    "retention_type": "semantic",
    "created_at": "2024-06-24T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户对西溪湿地公园不同区域的偏好和认知，属于持续性的游览偏好，未来推荐类似景点或规划游览路线时可以参考",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "fbe20eac-f97d-4fe0-bed4-53dbe09f36ea",
    "content": "用户不喜欢停车场离入口太远，偏好停车后步行距离短的停车场，因为走路太久会感到疲累；偏好室内停车场，要求离商场入口近",
    "retention_type": "semantic",
    "created_at": "2024-06-24T00:00:00",
    "updated_at": "2024-06-25T00:00:00",
    "metadata": {
      "reason": "用户再次强调了停车场要离商场入口近的需求，这是对现有停车偏好记忆的强化和补充，需要将'室内停车场'和'离入口近'这两个偏好整合到一起",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "668489ab-ac66-4e71-93b2-742b7c51121d",
    "content": "用户2024年6月23日去过杭州拱墅区的华润万象城",
    "retention_type": "episodic",
    "created_at": "2024-06-23T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户在特定日期去过特定地点的单次事件记录，属于情节记忆。虽然助手调用了search_memory工具查询导航记录，但该工具调用只是行为模拟，实际的记忆存储需要由记忆管理系统完成。这条记忆在未来用户提及'上次去的商场'、'之前去过的地方'等场景时有使用价值",
      "time_normalized": false
    },
    "invalid_at": "2024-06-23T00:00:00",
    "vector": null
  },
  {
    "id": "b3d05946-5461-468a-b130-9958d0d6107a",
    "content": "用户2024年6月26日再次前往杭州拱墅区华润万象城",
    "retention_type": "episodic",
    "created_at": "2024-06-26T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户在特定日期前往特定地点的单次事件记录，属于情节记忆。虽然助手调用了start_navigation工具，但工具调用只是行为模拟，实际的记忆存储需要由记忆管理系统完成。这条记忆记录了用户再次访问该地点的行为，与6月23日的访问记录形成时间线，未来可以分析用户的地点访问频率和偏好",
      "time_normalized": false
    },
    "invalid_at": "2024-06-26T00:00:00",
    "vector": null
  },
  {
    "id": "d285f6f2-107f-4e29-8c6f-1f72e1c1a19b",
    "content": "用户在前往华润万象城的路线中，曾在石祥路路口（距离目的地约500米处）走错过路线，正确路线应该是左转进入石祥路",
    "retention_type": "episodic",
    "created_at": "2024-06-23T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户在特定地点发生的具体事件（走错路），属于情节记忆。虽然没有明确时间，但从上下文推断应该是2024年6月23日那次前往华润万象城时发生的。这条记忆在未来用户再次前往该地点时有提醒价值，可以帮助避免重复犯错",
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
   - 结合 当前时间: 2024-06-26 08:17:34 判断是否需要提醒用户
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

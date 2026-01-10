# Recaller Prompt #28

- **Agent**: recaller
- **ID**: 28
- **Time**: 2026-01-10 12:11:25
- **Session**: 5
- **Turn**: 5

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-19 10:42:23

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，我好像开到一个没来过的地方了，能帮我看看这附近都有什么吗？",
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
    "text": "正在为您查询周边信息...已找到，您现在位于市中心商圈附近，这里有几个不错的地方：东侧500米是标志性的国贸大厦，西面是热门的万象城购物中心，北边还有文化艺术中心。需要我为您导航到哪里吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_poi",
      "description": null,
      "arguments": {
        "keyword": "周边地标"
      }
    }
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "万象城听起来不错，我想去那边逛逛，能帮我规划一下路线吗？顺便看看附近还有什么值得去的地方",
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
    "text": "正在为您规划前往万象城的路线...已规划完成，全程约1.2公里，预计4分钟到达。万象城周边还有几个值得逛的地方：南侧紧邻太古里商业街，有很多网红餐厅和特色小店；东边300米是城市音乐厅，经常有演出活动；再往北走还有一个历史文化街区。要不要顺便规划个探索路线，带您转转这一片？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "start_navigation",
      "description": null,
      "arguments": {
        "destination": "万象城",
        "route_preference": "最快"
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "诶对了，城市音乐厅你刚才说经常有演出，最近有什么活动吗？我平时挺喜欢听音乐的",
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
    "text": "正在为您查询城市音乐厅最近的活动安排...查到了！本周五到周日有个爵士音乐节，会有好几组乐队轮流演出，周六晚上还有一场民谣专场，有陈粒和好妹妹乐队，看您平时喜欢民谣，这场应该挺适合您的。要不要帮您看看怎么购票？",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_poi",
      "description": null,
      "arguments": {
        "keyword": "城市音乐厅 活动"
      }
    }
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "周六民谣专场听起来很不错！不过我担心停车的问题，那边停车方便吗？我开车比较谨慎，最好是室内停车场，宽敞一点的那种",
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
    "text": "正在为您筛选城市音乐厅周边的室内停车场...已找到，音乐厅地下有B1到B3三层停车场，车位宽敞，层高也够，很适合新手停车。另外旁边的万象城地下停车场也不错，空间更大，走到音乐厅大概5分钟。这两个停车场周末人会比较多，建议您提前半小时到。需要我帮您记住您偏好室内宽敞停车场这个习惯吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_poi",
      "description": null,
      "arguments": {
        "keyword": "城市音乐厅 室内停车场"
      }
    }
  },
  {
    "id": 5,
    "speaker": "user",
    "text": "好的，那就帮我记住吧。对了，现在导航显示还有多久到万象城？我想着先去那边逛一圈，看看有什么好吃的，中午可以直接在那边解决午饭",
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
好的，那就帮我记住吧。对了，现在导航显示还有多久到万象城？我想着先去那边逛一圈，看看有什么好吃的，中午可以直接在那边解决午饭

### 当前阶段描述
持续导航至选定地标并同步更新周边活动信息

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
    "content": "用户喜欢听轻音乐和民谣，喜欢的歌手包括赵雷、陈粒、马頔、宋冬野、好妹妹乐队，也喜欢纯音乐，在兜风场景下偏好舒缓音乐配合风景，但不喜欢太安静的音乐，更偏好有节奏感的民谣；用户对民谣专场演出感兴趣",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-19T00:00:00",
    "metadata": {
      "reason": "用户表示平时挺喜欢听音乐，助手根据用户偏好推荐了民谣专场（陈粒和好妹妹乐队），用户询问演出活动说明对现场音乐演出有兴趣，这是对现有音乐偏好记忆的补充",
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
    "content": "用户的家庭住址是绿城西溪诚园，位于文三西路附近",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户的家庭地址信息，属于稳定的事实知识，未来在导航、路线规划、回家等场景下都会频繁使用",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "423af24c-450d-4ad8-802c-e7bd1a2573b2",
    "content": "用户所在小区（绿城西溪诚园）晚上停车困难，车位经常满",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是关于用户小区停车状况的持续性信息，未来可以用于提供停车建议、提醒早点回家等服务",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "499ee2dc-1cbe-4c17-a513-64347aa20862",
    "content": "用户在小区有固定车位B2层158号（靠近电梯口），配有地锁，但经常担心地锁被占用或损坏",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": "2024-06-17T00:00:00",
    "metadata": {
      "reason": "补充用户固定车位的具体位置信息（B2层158号，靠近电梯口），这是对现有记忆的完善，使信息更加具体可用",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "3b5db176-db6b-4cbd-920e-16b565b35bf4",
    "content": "用户知道小区B2层的临时备用车位：162号（离158号最近）、175号、189号，当固定车位被占或地锁故障时可使用",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户获知的关于小区临时停车位的持续性知识，未来在停车困难时可以提供备选方案建议",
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
    "content": "用户开车比较谨慎，偏好室内停车场，且要求停车场宽敞（车位宽、层高足够）",
    "retention_type": "semantic",
    "created_at": "2024-06-19T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户关于停车场选择的持续性偏好，体现了驾驶习惯和对停车环境的要求，未来在推荐停车场或规划出行时可以优先推荐符合这些条件的停车场",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "a2025720-3fec-4a76-bc85-48656ce2dff3",
    "content": "用户对2024年6月22日（本2024年6月22日（周六））城市音乐厅的民谣专场演出（陈粒和好妹妹乐队）感兴趣",
    "retention_type": "episodic",
    "created_at": "2024-06-19T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户对特定时间特定演出的兴趣，属于单次事件，可以用于后续提醒购票或提供相关服务",
      "time_normalized": true
    },
    "invalid_at": "2024-06-22T00:00:00",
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
   - 结合 当前时间: 2024-06-19 10:42:23 判断是否需要提醒用户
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

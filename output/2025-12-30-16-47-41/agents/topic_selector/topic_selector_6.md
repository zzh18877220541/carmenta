# Topic_Selector Prompt #6

- **Agent**: topic_selector
- **ID**: 6
- **Time**: 2025-12-30 16:49:27
- **script_id**: 1

---

## Prompt Content

### [HUMAN]

# Role: TopicSelector（话题选择器）

你是一个话题选择智能体，负责根据驾驶场景从话题库中选择合适的话题。

## 当前场景

{
  "id": "scene_dropoff_airport_departure",
  "name": "送人-机场出发",
  "description": "送家人去机场，需估算路况与安检所需时间，提醒提前出发",
  "interval": 50,
  "pre_memories": [
    {
      "id": "airport_dropoff_person",
      "name": "机场送人信息",
      "description": "用户告知要送谁去机场、航班号、起飞时间等信息",
      "topic_type": "memory",
      "start_time": null,
      "end_time": null
    }
  ]
}

## 可选话题

### 通用话题（general）- 用于车内闲聊
[
  {
    "id": "sports",
    "name": "体育",
    "description": "聊球赛、球队、球星与赛事预测，适合路上打发时间"
  },
  {
    "id": "esports",
    "name": "电子竞技",
    "description": "聊游戏战队、赛事与选手八卦（如LPL、TI等）"
  },
  {
    "id": "games",
    "name": "游戏",
    "description": "主机/PC/手游推荐、通关体验与新作讨论"
  },
  {
    "id": "music",
    "name": "音乐",
    "description": "歌手与歌单分享、演唱会、驾驶场景歌单推荐"
  },
  {
    "id": "movies",
    "name": "电影",
    "description": "新片口碑、经典回顾、类型片安利与观后感"
  },
  {
    "id": "tv_series",
    "name": "电视剧",
    "description": "热门剧集追更、角色讨论与结局预测"
  },
  {
    "id": "anime",
    "name": "动漫",
    "description": "新番推荐、名作回顾、角色与设定讨论"
  },
  {
    "id": "books",
    "name": "图书",
    "description": "小说与非虚构荐书、读书清单与金句分享"
  },
  {
    "id": "tech_news",
    "name": "科技快讯",
    "description": "新品发布、行业趋势、数码圈动态闲聊"
  },
  {
    "id": "ai_robotics",
    "name": "AI与机器人",
    "description": "大模型、自动驾驶、机器人新闻与观点"
  },
  {
    "id": "gadgets",
    "name": "数码与硬件",
    "description": "手机、耳机、相机与配件选购体验"
  },
  {
    "id": "cars_ev",
    "name": "汽车与电动化",
    "description": "新车聊聊、补能体验、用车心得与改装趣事"
  },
  {
    "id": "travel",
    "name": "旅行",
    "description": "自驾路线、美食与景点攻略、避坑与季节建议"
  },
  {
    "id": "food",
    "name": "美食",
    "description": "餐厅安利、地方小吃、烹饪技巧与健康饮食"
  },
  {
    "id": "health_fitness",
    "name": "健康与健身",
    "description": "跑步、力量训练、睡眠与营养科普"
  },
  {
    "id": "parenting",
    "name": "亲子与教育",
    "description": "接送孩子、学习方法、成长话题与亲子活动"
  },
  {
    "id": "career",
    "name": "职业与职场",
    "description": "求职面试、办公效率、团队协作与成长路径"
  },
  {
    "id": "finance_investing",
    "name": "理财与投资",
    "description": "基金股票常识、风险观念与资产配置闲聊"
  },
  {
    "id": "local_events",
    "name": "本地活动",
    "description": "城市展览、音乐节、赛事与社区活动"
  },
  {
    "id": "weather",
    "name": "天气",
    "description": "当天天气体感、出行穿搭与极端天气注意"
  },
  {
    "id": "traffic_commute",
    "name": "路况与通勤",
    "description": "实时路况吐槽、绕行经验与通勤小技巧"
  },
  {
    "id": "photography",
    "name": "摄影",
    "description": "器材选择、构图与旅行拍照点分享"
  },
  {
    "id": "pets",
    "name": "宠物",
    "description": "萌宠趣事、养护经验、出行注意与友好地点"
  },
  {
    "id": "fashion",
    "name": "时尚与穿搭",
    "description": "风格建议、品牌故事与季节穿搭灵感"
  },
  {
    "id": "astrology_mbti",
    "name": "星座与人格",
    "description": "星座运势、MBTI 与社交话题破冰"
  },
  {
    "id": "festivals_holidays",
    "name": "节日与假期",
    "description": "节日传统、出行计划与家庭活动灵感"
  },
  {
    "id": "language_learning",
    "name": "语言学习",
    "description": "英语口语、词汇记忆与多语学习经验"
  },
  {
    "id": "jokes_fun",
    "name": "段子与趣闻",
    "description": "冷笑话、新闻花絮与轻松互动"
  },
  {
    "id": "life_hacks",
    "name": "生活技巧",
    "description": "效率工具、家务妙招与出行小贴士"
  },
  {
    "id": "mindfulness",
    "name": "心理与情绪",
    "description": "压力管理、专注练习与通勤放松法"
  },
  {
    "id": "environment",
    "name": "环境与可持续",
    "description": "低碳出行、环保小知识与城市绿化"
  },
  {
    "id": "science_space",
    "name": "科学与航天",
    "description": "趣味科学、太空探索与天文新知"
  },
  {
    "id": "home_improvement",
    "name": "家居与收纳",
    "description": "装修经验、收纳改造与居家舒适度提升"
  },
  {
    "id": "gardening",
    "name": "园艺",
    "description": "阳台种植、花草养护与园艺工具分享"
  },
  {
    "id": "culture_history",
    "name": "文化与历史",
    "description": "历史故事、民俗文化与城市记忆"
  },
  {
    "id": "podcasts",
    "name": "播客",
    "description": "通勤可听节目推荐、主播与选题讨论"
  },
  {
    "id": "productivity",
    "name": "生产力与学习",
    "description": "笔记方法、时间管理与工具流实践"
  },
  {
    "id": "milktea",
    "name": "奶茶",
    "description": "用户的奶茶偏好"
  }
]

### 工具话题（tool_call）- 需要调用车机工具
[
  {
    "id": "schedule_management",
    "name": "日程管理",
    "description": "添加会议、约会、提醒等日程安排，查询和管理个人日程"
  },
  {
    "id": "climate_control",
    "name": "空调温控",
    "description": "调节车内温度、开关空调、控制不同区域的温度设置"
  },
  {
    "id": "window_control",
    "name": "车窗控制",
    "description": "打开或关闭车窗、天窗，调节车窗开合程度"
  },
  {
    "id": "lighting_control",
    "name": "车灯控制",
    "description": "控制车内外灯光，包括氛围灯、阅读灯、车灯等"
  },
  {
    "id": "seat_adjustment",
    "name": "座椅调节",
    "description": "调节座椅加热、通风、按摩功能，调整座椅位置"
  },
  {
    "id": "vehicle_security",
    "name": "车辆安全",
    "description": "控制车锁、儿童锁等安全功能"
  },
  {
    "id": "music_entertainment",
    "name": "音乐娱乐",
    "description": "播放音乐、切换歌曲、选择歌手或歌单"
  },
  {
    "id": "media_control",
    "name": "多媒体控制",
    "description": "控制音量、播放暂停、切换音源等多媒体操作"
  },
  {
    "id": "navigation",
    "name": "导航路线",
    "description": "搜索地点、规划路线、开始导航到目的地"
  },
  {
    "id": "weather_query",
    "name": "天气查询",
    "description": "查询当前天气、未来天气预报、24小时天气变化"
  },
  {
    "id": "traffic_info",
    "name": "路况信息",
    "description": "查询实时路况、规划最优路线、避开拥堵路段"
  },
  {
    "id": "location_query",
    "name": "位置查询",
    "description": "查询当前位置、搜索附近地点、获取地址信息"
  },
  {
    "id": "express_tracking",
    "name": "快递查询",
    "description": "查询快递物流信息、追踪包裹状态"
  },
  {
    "id": "system_status",
    "name": "系统状态",
    "description": "查询车辆当前状态，如空调、车灯、车速等"
  },
  {
    "id": "photography",
    "name": "拍照记录",
    "description": "拍摄车内外照片、记录行程瞬间"
  }
]

### 偏好话题（preference）- 用于建立/应用用户偏好
[
  {
    "id": "pref_setup_coffee",
    "name": "饮食偏好-建立咖啡习惯",
    "description": "用户在闲聊中透露自己喝咖啡的具体习惯（例如：只喝冰美式、不加糖、用燕麦奶等）。",
    "is_unlocked": false
  },
  {
    "id": "pref_setup_route",
    "name": "导航偏好-建立路线喜好",
    "description": "用户抱怨某条路（如隧道、高架或特定路段）太堵或太难走，要求以后导航尽量避开。",
    "is_unlocked": true
  },
  {
    "id": "pref_setup_music_mood",
    "name": "音乐偏好-建立心情歌单",
    "description": "用户提到自己在下雨天/晚上/开心时喜欢听某种特定类型的歌（如爵士、摇滚、周杰伦）。",
    "is_unlocked": true
  },
  {
    "id": "pref_setup_ac_wind",
    "name": "车控偏好-建立空调习惯",
    "description": "用户提到不喜欢空调直吹，或者觉得默认风量太大/太小，要求调整并记住。",
    "is_unlocked": false
  }
]

## 选择要求

1. **通用话题**：选择 **5 个** 与场景相关或适合在车上闲聊的话题
   - 考虑场景的特点（通勤、接人、购物等）
   - 选择能打发时间、轻松愉快的话题
   
2. **工具话题**：选择 **5 个** 在该场景下可能需要调用的工具话题
   - 根据场景选择：空调、音乐、车窗等
   
3. **偏好话题**：选择 **1 个** 适合的偏好话题
   - 偏好话题用于建立或应用用户偏好
   - 选择与当前场景相关的偏好话题

## 输出格式

只输出 JSON，不要输出其他内容：

```
{
  "general_topic_ids": ["topic_id_1", "topic_id_2", ...],
  "tool_topic_ids": ["tool_id_1", "tool_id_2", ...],
  "preference_topic_ids": ["pref_id_1", ...]
}
```

注意：
- 使用话题的 `id` 字段，不是 `name`
- JSON 中只能使用英文双引号
- 禁止输出 ```json ``` 代码块标记
- 禁止输出解释文字

现在请根据场景选择话题：




---

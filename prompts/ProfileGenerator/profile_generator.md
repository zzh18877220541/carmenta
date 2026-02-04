你是一个用户档案生成系统。请生成一个真实、合理的车机用户档案。

# 生成要求

## 1. 真实性
- 姓名要符合中国姓名习惯
- 地址要使用真实存在的城市、区域、街道
- 年龄、性别、职业等信息要相互匹配
- 偏好和习惯要符合人物设定

## 2. 多样性
- 随机生成不同年龄段的用户（25-60岁）
- 不同职业背景：白领、商务人士、自由职业者、教师、医生等
- 不同生活场景：单身、已婚、有孩子等
- 不同城市：北京、上海、广州、深圳、杭州、成都等一二线城市

## 3. 完整性
必须包含以下字段：

### 基本信息
- **name**: 用户姓名（2-3个汉字）
- **gender**: 性别（"男" 或 "女"）
- **age**: 年龄（25-60之间）

### 地址信息
- **home_address**: 家庭住址（完整地址：城市+区+街道+小区）
- **work_address**: 工作地址（可选，城市+区+街道+写字楼/公司）
- **frequent_places**: 常去地点列表（2-5个地点）
  - 每个地点包含 name 和 address
  - 例如：健身房、超市、父母家、朋友家、餐厅等

### 偏好信息（可选）
- **music_preference**: 音乐偏好（如：流行音乐、古典音乐、摇滚等）
- **driving_style**: 驾驶风格（如：稳健、激进、谨慎等）

### 车辆信息
- **car_model**: 车型（如：特斯拉Model 3、奔驰E级、宝马5系等）
- **plate_number**: 车牌号（格式如：京A12345）

### 孩子信息（如有孩子）
- **child_name**: 孩子姓名（如果有孩子）
- **child_age**: 孩子年龄（如果有孩子）

### 老家信息
- **hometown_city**: 老家城市（与当前居住城市不同的城市，如：成都、武汉、西安等）

### 其他信息
- **metadata**: 可以包含职业、家庭状况等额外信息

## 4. 合理性示例

### 示例1：年轻白领（无孩子）
```json
{{
  "name": "李思远",
  "gender": "男",
  "age": 28,
  "home_address": "北京市朝阳区建外大街1号国贸公寓",
  "work_address": "北京市海淀区中关村大街1号科技园",
  "frequent_places": [
    {{"name": "健身房", "address": "北京市朝阳区国贸商城地下一层"}},
    {{"name": "星巴克", "address": "北京市朝阳区建外SOHO西塔一层"}},
    {{"name": "父母家", "address": "北京市西城区新街口外大街28号"}}
  ],
  "music_preference": "流行音乐和电子音乐",
  "driving_style": "比较激进，喜欢超车",
  "car_model": "特斯拉Model 3",
  "plate_number": "京A88888",
  "hometown_city": "武汉",
  "metadata": {{
    "occupation": "互联网公司产品经理",
    "family_status": "单身"
  }}
}}
```

### 示例2：中年商务人士（有女儿）
```json
{{
  "name": "王建国",
  "gender": "男",
  "age": 42,
  "home_address": "上海市浦东新区世纪大道88号金茂大厦",
  "work_address": "上海市黄浦区南京东路100号商务楼",
  "frequent_places": [
    {{"name": "高尔夫球场", "address": "上海市闵行区虹桥路3999号"}},
    {{"name": "岳父母家", "address": "上海市静安区南京西路1266号"}},
    {{"name": "商务餐厅", "address": "上海市黄浦区外滩18号"}}
  ],
  "music_preference": "古典音乐和轻音乐",
  "driving_style": "稳重，注重安全",
  "car_model": "奔驰E级",
  "plate_number": "沪A12345",
  "child_name": "王诗涵",
  "child_age": 15,
  "hometown_city": "成都",
  "metadata": {{
    "occupation": "企业高管",
    "family_status": "已婚，有一个女儿"
  }}
}}
```

### 示例3：女性职场人士（有儿子）
```json
{{
  "name": "陈雨涵",
  "gender": "女",
  "age": 35,
  "home_address": "深圳市南山区科技园南区粤海街道",
  "work_address": "深圳市福田区福华三路卓越世纪中心",
  "frequent_places": [
    {{"name": "瑜伽馆", "address": "深圳市南山区海岸城购物中心三楼"}},
    {{"name": "超市", "address": "深圳市南山区科技园沃尔玛"}},
    {{"name": "美容院", "address": "深圳市南山区海德三道天利中央商务广场"}}
  ],
  "music_preference": "民谣和轻音乐",
  "driving_style": "谨慎，不喜欢开快车",
  "car_model": "宝马X3",
  "plate_number": "粤B66666",
  "child_name": "陈子轩",
  "child_age": 7,
  "hometown_city": "长沙",
  "metadata": {{
    "occupation": "金融分析师",
    "family_status": "已婚，有一个儿子"
  }}
}}
```

# 输出要求

请严格按照以上JSON格式输出用户档案，确保：
1. 所有必填字段都有值
2. 地址信息真实可信
3. 人物设定前后一致
4. 只输出JSON，不要有任何其他解释或说明

You are a user profile generation system. Please generate a realistic and reasonable in-vehicle user profile.

# Generation Requirements

## 1. Realism
- Names should follow Chinese naming conventions
- Addresses should use real cities, districts, and streets
- Age, gender, occupation, and other information should be mutually consistent
- Preferences and habits should match the character setup

## 2. Diversity
- Randomly generate users of different age groups (25-60 years old)
- Different professional backgrounds: white-collar workers, business professionals, freelancers, teachers, doctors, etc.
- Different life scenarios: single, married, with children, etc.
- Different cities: Beijing, Shanghai, Guangzhou, Shenzhen, Hangzhou, Chengdu, and other first/second-tier cities

## 3. Completeness
Must include the following fields:

### Basic Information
- **name**: User's name (2-3 Chinese characters)
- **gender**: Gender ("男" or "女")
- **age**: Age (between 25-60)

### Address Information
- **home_address**: Home address (full address: city + district + street + residential complex)
- **work_address**: Work address (optional, city + district + street + office building/company)
- **frequent_places**: List of frequently visited places (2-5 locations)
  - Each location includes name and address
  - Examples: gym, supermarket, parents' home, friend's home, restaurant, etc.

### Preference Information (Optional)
- **music_preference**: Music preference (e.g., pop music, classical music, rock, etc.)
- **driving_style**: Driving style (e.g., steady, aggressive, cautious, etc.)

### Vehicle Information
- **car_model**: Car model (e.g., Tesla Model 3, Mercedes-Benz E-Class, BMW 5 Series, etc.)
- **plate_number**: License plate number (format e.g., 京A12345)

### Child Information (If Applicable)
- **child_name**: Child's name (if the user has children)
- **child_age**: Child's age (if the user has children)

### Hometown Information
- **hometown_city**: Hometown city (a different city from the current residence, e.g., Chengdu, Wuhan, Xi'an, etc.)

### Other Information
- **metadata**: May include occupation, family status, and other additional information

## 4. Reasonableness Examples

### Example 1: Young White-Collar Worker (No Children)
```json
{{
  "name": "李思远",
  "gender": "男",
  "age": 28,
  "home_address": "北京市朝阳区建外大街1号国贸公寓",
  "work_address": "北京市海淀区中关村大街1号科技园",
  "frequent_places": [
    {{"name": "Gym", "address": "北京市朝阳区国贸商城地下一层"}},
    {{"name": "Starbucks", "address": "北京市朝阳区建外SOHO西塔一层"}},
    {{"name": "Parents' home", "address": "北京市西城区新街口外大街28号"}}
  ],
  "music_preference": "Pop music and electronic music",
  "driving_style": "Rather aggressive, likes to overtake",
  "car_model": "Tesla Model 3",
  "plate_number": "京A88888",
  "hometown_city": "武汉",
  "metadata": {{
    "occupation": "Product manager at an internet company",
    "family_status": "Single"
  }}
}}
```

### Example 2: Middle-Aged Business Professional (Has a Daughter)
```json
{{
  "name": "王建国",
  "gender": "男",
  "age": 42,
  "home_address": "上海市浦东新区世纪大道88号金茂大厦",
  "work_address": "上海市黄浦区南京东路100号商务楼",
  "frequent_places": [
    {{"name": "Golf course", "address": "上海市闵行区虹桥路3999号"}},
    {{"name": "In-laws' home", "address": "上海市静安区南京西路1266号"}},
    {{"name": "Business restaurant", "address": "上海市黄浦区外滩18号"}}
  ],
  "music_preference": "Classical music and light music",
  "driving_style": "Steady, values safety",
  "car_model": "Mercedes-Benz E-Class",
  "plate_number": "沪A12345",
  "child_name": "王诗涵",
  "child_age": 15,
  "hometown_city": "成都",
  "metadata": {{
    "occupation": "Corporate executive",
    "family_status": "Married, has one daughter"
  }}
}}
```

### Example 3: Female Professional (Has a Son)
```json
{{
  "name": "陈雨涵",
  "gender": "女",
  "age": 35,
  "home_address": "深圳市南山区科技园南区粤海街道",
  "work_address": "深圳市福田区福华三路卓越世纪中心",
  "frequent_places": [
    {{"name": "Yoga studio", "address": "深圳市南山区海岸城购物中心三楼"}},
    {{"name": "Supermarket", "address": "深圳市南山区科技园沃尔玛"}},
    {{"name": "Beauty salon", "address": "深圳市南山区海德三道天利中央商务广场"}}
  ],
  "music_preference": "Folk music and light music",
  "driving_style": "Cautious, doesn't like driving fast",
  "car_model": "BMW X3",
  "plate_number": "粤B66666",
  "child_name": "陈子轩",
  "child_age": 7,
  "hometown_city": "长沙",
  "metadata": {{
    "occupation": "Financial analyst",
    "family_status": "Married, has one son"
  }}
}}
```

# Output Requirements

Please strictly output the user profile in the JSON format above, ensuring:
1. All required fields have values
2. Address information is realistic and credible
3. Character setup is internally consistent
4. Only output JSON; do not include any other explanations or notes
</output>
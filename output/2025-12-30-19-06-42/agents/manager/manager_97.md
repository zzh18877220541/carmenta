# Manager Prompt #97

- **Agent**: manager
- **ID**: 97
- **Time**: 2025-12-30 19:54:26
- **Session**: 10
- **Turn**: 10

---

## Prompt Content

### [HUMAN]

你是一个智能记忆管理系统。请按照以下2个步骤分析对话内容并管理记忆：

# 步骤1: 记忆分类和提取

从对话中提取有价值的信息，并分类为以下两种记忆类型：

## A. 情节记忆 (Episodic Memory) - 标签: "episodic"
- **定义**: 发生在某个具体时间点的单一事件或体验。
- **例子**: 
    - "我**下周三**有一个会需要早到公司。"
    - "我**明天**要去看电竞比赛。"
- **冲突处理**: 相同话题但不同时间 → 添加新记忆（保留时间线）

## B. 语义记忆 (Semantic Memory) - 标签: "semantic"  
- **定义**: 稳定的知识或特征，通常不随时间变化的事实
- **特征**: 描述持续性的偏好、知识、特征，可复现
- **例子**:
    - "**我通常在周末**会去健身房锻炼。" (一个在特定条件下会反复触发的习惯。)
    - "**我不吃**辣的食物。" (一个持续性的饮食偏好，不限时间。)
    - "**我的狗**很怕打雷的声音。" (一个关于家庭成员的、长期稳定的特征。)
- **冲突处理**: 相同话题但不同时间 → 更新现有记忆（保持最新状态）

# 步骤2: 记忆操作决策

根据记忆类型和现有记忆，决定操作：

**价值判断原则**
提取信息并记忆的目的是为了更好的服务用户，因此在提取记忆之后必须经过价值判断：
- 这条记忆是否在以后存在使用的可能性。如果认为不会使用，则直接输出NoOp

**工具调用与记忆管理**
⚠️ **重要**：即使助手调用了类似 `save_preference`、`save_memory`、`add_schedule` 等"保存"类型的工具，你仍然需要执行记忆操作。
- 工具调用只是助手的**行为模拟**，并没有真正保存到记忆系统
- **你是唯一负责记忆存储的系统**，不要因为看到工具调用就输出 NoOp
- 如果对话中包含有价值的信息，无论助手是否调用了工具，都应该执行相应的记忆操作

## 操作类型：

### 1. **AddMemory**: 添加新记忆
- **情节记忆**: 总是添加新记忆（保留时间线）
    - 情节记忆格式: AddMemory(content="内容", retention_type="episodic", reason="添加原因", create_at="YYYY-MM-DD", update_at=None, invalid_at=“YYYY-MM-DD")
- **语义记忆**: 仅当没有相关现有记忆时添加
    - 语义记忆格式: AddMemory(content="内容", retention_type="episodic", reason="添加原因", create_at="YYYY-MM-DD", update_at=None, invalid_at=None)

### 2. **UpdateMemory**: 更新现有记忆
- **情节记忆**: 通常不更新（除非是对同一事件的补充描述）
- **语义记忆**: 当新信息与现有记忆冲突或补充时更新
- 格式: UpdateMemory(memory_id="现有记忆ID", content="更新后内容", retention_type="semantic", reason="更新原因", update_at="YYYY-MM-DD")

### 3. **DeleteMemory**: 删除过时记忆
- 当信息明确错误或过时时使用
- 格式: DeleteMemory(memory_id="记忆ID", reason="删除原因")

### 4. **NoOp**: 无操作
- 当对话中没有值得记忆的信息时使用
- 格式: NoOp(reason="不操作原因")


请按照以上2步骤仔细分析，先通过可复现性测试分类记忆类型，只允许返回操作指令，不要返回任何其他内容，包括解释或评论。确保每个操作都符合记忆管理原则。
以下是当前对话时间、上一轮对话（作为上下文）、本轮对话以及当前所有记忆：

<TIME>
2024-06-24T07:38:22
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 9, "speaker": "user", "text": "这个音乐不错啊，节奏挺带劲的。对了面壁同学，你能不能推荐一些适合开车时听的歌单？我平时比较喜欢流行和电子音乐", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 9, "speaker": "assistant", "text": "当然可以！根据您的喜好，我给您推荐几个适合开车的歌单：\n\n1. **提神醒脑系列**：周杰伦的《稻香》《龙拳》，林俊杰的《江南》《曹操》，节奏感强，适合早高峰开车\n\n2. **电子音乐系列**：Marshmello的《Alone》《Happier》，Alan Walker的《Faded》《Darkside》，律动感很棒\n\n3. **驾驶专属歌单**：可以试试《See You Again》《Sugar》这类欧美流行，或者国内的《夜空中最亮的星》《平凡之路》\n\n您平时开车是喜欢一直听节奏强的歌提神，还是也会想换换轻松一点的风格？我可以根据不同驾驶场景给您更精准的推荐。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 10, "speaker": "user", "text": "早上这个点听歌容易犯困，我更想听点有内容的东西。你能推荐一些适合通勤时听的播客或者音频节目吗？最好是那种20分钟左右能听完一期的，太长了到公司还没听完", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 10, "speaker": "assistant", "text": "当然可以！根据您的需求，我给您推荐几个适合通勤时段听的播客节目：\n\n1. **《科技早知道》**：每期15-20分钟，主播声线清晰，专门讲解最新科技资讯和行业动态，特别适合互联网从业者，内容不枯燥\n\n2. **《得到头条》**：每期10-15分钟，主播罗胖的声音很有辨识度，快速解读当天热点新闻背后的逻辑，信息密度高\n\n3. **《商业就是这样》**：每期20分钟左右，主播娓娓道来，分析商业案例和企业战略，对互联网人很有启发\n\n4. **《硅谷101》**：每期15-25分钟，主播是硅谷华人，专门讲海外科技公司动态，像您关注的OpenAI、特斯拉这些都会覆盖\n\n这几个节目时长都控制得不错，到公司基本能听完一期，而且内容有深度又不会太学术。您对哪个方向更感兴趣？我可以帮您播放试试看。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</CURRENT_TURN>

<MEMORIES>
[{"id": "087e81b9-248f-447f-9416-1c8cddb75a1f", "content": "用户的公司地址是杭州市滨江区网商路699号阿里巴巴园区", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户提供了公司地址信息，这是一个稳定的、可复现的事实信息，未来可能需要用于导航、通勤规划等场景", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "4bcfef03-93d3-45b3-8316-9339485579cf", "content": "用户喜欢听流行音乐和电子音乐，喜欢的歌手包括周杰伦、林俊杰、Marshmello、Alan Walker。开车时喜欢听节奏感强的音乐来提神，特别喜欢周杰伦的《稻香》《龙拳》、林俊杰的《江南》《曹操》、Marshmello的《Alone》《Happier》、Alan Walker的《Faded》《Darkside》等歌曲。晚上开车时偏好轻松、舒缓的轻音乐，不喜欢太吵的音乐。在停车找车位时喜欢听轻松舒缓的音乐。洗车时也喜欢听轻松的流行音乐或电子音乐。下班路上喜欢听轻松的歌曲来放松心情。雨天开车时喜欢听舒缓的音乐，对陈奕迅、孙燕姿、李荣浩、毛不易等民谣风格歌手以及Ólafur Arnalds、Nils Frahm等环境电子音乐感兴趣", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-24T00:00:00", "metadata": {"reason": "用户明确表达了平时喜欢流行和电子音乐，并对助手推荐的具体歌曲表示认可（'这个音乐不错啊，节奏挺带劲的'），这是对现有音乐偏好记忆的补充和细化，增加了具体喜欢的歌曲列表", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "d077f72b-d36c-43d3-8a26-e2f3be684c91", "content": "用户居住在某小区，该小区有地下车库和地面停车场，用户的固定车位在地下车库B2区域。地下车库光线暗、柱子多、车位紧且不规则，属于复杂停车场景。用户习惯倒车入库停车，需要特别注意左侧的柱子（曾经差点蹭到）。周末回来晚时，旁边车位的车停得歪歪扭扭会导致空间紧张，B2层经常有临时停的车占了通道，需要小心绕行。用户习惯停地下车库，不喜欢停地面车位，因为夏天地面车位太晒，车内温度会太高。用户的车位配有地锁装置，停车前需要确认地锁状态（升起或降下）以避免碰撞。在4S店等外出场景中，用户不喜欢停地下车库，偏好地面停车位，原因是地面车位更方便", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": "2024-06-20T00:00:00", "metadata": {"reason": "用户明确表示在4S店不想停地下车库，这与其在自家小区的停车习惯形成对比。这是一个重要的场景化停车偏好差异：自家小区偏好地下车库（避免暴晒），外出场所偏好地面车位（方便快捷），需要更新到停车习惯记忆中", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "f5d83083-a363-472f-920b-254c3088bd3d", "content": "用户偏好的车内空调温度是23度", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确要求将空调调至23度，这可能反映其舒适温度偏好，属于可复现的个人偏好设置，未来可用于自动调节车内环境", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "68c1b174-3dae-4b0d-8532-8cb1f3de8d19", "content": "用户从事技术工作，关注新兴行业（如智能停车领域、机器人技术、自动驾驶与机器人技术融合）的职业发展机会。用户对技术迁移应用有深入理解，能够识别不同技术领域的底层共通性（如环境感知、路径规划、决策控制算法）", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": "2024-06-23T00:00:00", "metadata": {"reason": "用户展现了对机器人技术与自动驾驶技术融合的深入观察和理解，这补充了其技术背景和关注领域的信息，从单纯关注智能停车扩展到更广泛的技术融合应用领域", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "1634d409-30ea-4563-af4e-72bb456842ae", "content": "用户驾驶小鹏P7电动车，已使用一年多时间，配备XPILOT智能辅助驾驶系统（L2级别）并已熟练使用。用户对自动驾驶技术发展保持持续关注，特别关注AI自动驾驶进展、特斯拉FSD和小鹏NGP等技术，了解L2到L5级别自动驾驶的技术差异。用户在高速上使用XPILOT辅助驾驶，认为自动跟车、变道功能表现稳定，能应付大部分场景，但在遇到加塞或复杂路口时会主动接管，安全意识较强。用户居住的小区地下车库B2区域的充电桩配置不足，物业曾承诺给每个固定车位配充电桩但至今未完全兑现。用户积累了丰富的雨天驾驶经验，知道避开易积水路段（如文一路地下通道），采取宁可绕路也不涉水的策略，了解涉水对电动车电池的危害", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": "2024-06-23T00:00:00", "metadata": {"reason": "用户分享了雨天驾驶的经验和策略，包括避开文一路地下通道等积水路段、绕路避免涉水、了解涉水对电动车的危害等，这是对车辆使用习惯和驾驶经验的重要补充", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "72261261-fc6e-4cbe-83b2-7bbfd09af796", "content": "用户的工作地点在滨江区网商路", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到'刚下班'且在网商路，结合已有记忆中的公司地址（滨江区网商路699号阿里巴巴园区），确认了工作地点信息。这是稳定的地理位置信息，未来可用于通勤路线规划、附近服务推荐等场景", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "d362ab76-e025-45f9-bc88-3d072c1675a2", "content": "用户驾驶的小鹏P7配备有自动洗车模式功能，该功能可以在进洗车房前自动关闭车窗、天窗，并关闭传感器以避免误触发。用户已开始使用此功能", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": "2024-06-18T00:00:00", "metadata": {"reason": "用户在本轮对话中要求助手帮忙开启洗车模式，表明用户已从'一直未使用过'转变为开始使用该功能，需要更新使用状态", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "dadb6122-0eaf-4338-9370-1a768acdfd2b", "content": "用户停车时偏好宽敞的车位，不喜欢太窄的车位，因为车比较长（小鹏P7）", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了停车时对车位宽度的偏好，这是一个持续性的停车习惯和需求，与车辆尺寸相关，未来在推荐停车场或停车位时可以使用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "67698b8c-b503-4cdd-88ee-393689ef027c", "content": "用户驾驶小鹏P7已有一年多时间，总结了电动车洗车的经验，认为电动车洗车需要注意细节，不像油车那么随意", "retention_type": "semantic", "created_at": "2024-06-19T00:00:00", "updated_at": null, "metadata": {"reason": "用户分享了关于电动车洗车的经验认知，这是一个持续性的知识和使用习惯，补充了用户对电动车使用的理解，未来在洗车场景下可能需要使用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "14854600-c9c0-4be0-8fa9-b46620b9210e", "content": "用户洗车后有检查充电口盖的习惯，每次洗完车都会专门检查一遍，确保盖子扣紧", "retention_type": "semantic", "created_at": "2024-06-19T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确描述了洗车后检查充电口的习惯行为，这是一个持续性的、可复现的操作习惯，属于电动车使用经验的一部分，未来在洗车场景下可能需要使用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "35238f3f-a6b7-4f76-ae34-51e1a78f50a9", "content": "用户停车时偏好靠边的位置，因为方便进出", "retention_type": "semantic", "created_at": "2024-06-19T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了停车位置的偏好，这是一个持续性的停车习惯，补充了现有的停车偏好记忆（宽敞车位），未来在推荐停车位时可以使用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "83c5d2f1-ba43-4062-8327-f6e74dec5297", "content": "用户的家庭住址在杭州市西湖区文三路", "retention_type": "semantic", "created_at": "2024-06-20T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确提到'我现在在家里，西湖区文三路这边'，这是一个稳定的居住地址信息，未来可用于导航规划、通勤路线计算、附近服务推荐等场景", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "526ef922-9cfc-4658-88ac-c96af00b7c42", "content": "用户需要在2024年6月25日晚上18:30去萧山机场接老婆，老婆乘坐MU5137航班到达", "retention_type": "episodic", "created_at": "2024-06-21T00:00:00", "updated_at": null, "metadata": {"reason": "这是一个发生在具体时间点的单一事件，用户明确要求记录这个接机安排，包含具体的日期、时间、地点和航班信息，属于典型的情节记忆", "time_normalized": false}, "invalid_at": "2024-06-25T00:00:00", "vector": null}, {"id": "2a0da1d3-d500-4dc7-a01f-2cfafe6fe657", "content": "用户在团队中担任管理或指导角色，负责带新人。用户在互联网公司工作，公司文化强调敏捷工作方式。用户在指导新人时采用温和引导的方式，既保护新人积极性又帮助其适应工作节奏", "retention_type": "semantic", "created_at": "2024-06-21T00:00:00", "updated_at": null, "metadata": {"reason": "用户分享了指导团队新人的经历，展现了其管理角色、工作环境（互联网公司）和管理风格（温和引导），这些是稳定的职业特征信息，未来在职场话题讨论、团队管理建议等场景中可能有用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "8f904e59-e47a-42ab-b2c9-8219e3f69637", "content": "用户常去网商路阿里巴巴园区1号楼的星巴克", "retention_type": "semantic", "created_at": "2024-06-22T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确提到'我常去的那家'，表明这是一个持续性的、可复现的行为习惯，未来在推荐咖啡店或导航时可以使用", "time_normalized": false}, "invalid_at": null, "vector": null}]
</MEMORIES>

---

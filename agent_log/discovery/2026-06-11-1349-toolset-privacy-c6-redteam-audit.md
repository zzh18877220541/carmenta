# 三疑虑审查（工具集标准性 / 隐私 / C6 厚度）+ 红队扫描：裁决与工作量重核算

---
接收到的任务：用户提出三个投稿疑虑（①工具集是否标准会否被质疑；②车载多样记忆是否过度侵犯隐私；③C6 主动服务是否单薄/"提醒工具即可解决"），并要求沿此思路进一步审查仓库发现更多问题
任务目的：在 ICLR 2027 计划（15 周跑道，must-have 13.5 人·周）下，对三个疑虑给出威胁定级与对策，红队扫出新雷区，重核算总工作量
最终的成果：工具集=中威胁可防御（有效动作面≈80+ 顶回规模质疑，但动作裁决闭环和 schema enum 必须修）；隐私=低威胁高机会（全合成辩护成立，遗忘链可化为卖点）；C6=用户两个前提均不成立但挖出真软肋（零生成路径+无 precision 侧）；红队新增两个致命问题（user-sim 持 GT 且说出答案；实质单语+"面壁同学"97 处硬编码的匿名性风险）；总工作量超载 ~5 周，给出压缩与牺牲菜单
---

## 疑虑一：工具集标准性 → 威胁【中】，可防御，但有两处必修

实查：22 个工具（miletalk/core/tools.py:72-99），标准 OpenAI FC（LangChain @tool → convert_to_openai_function）。
- **规模质疑的算术防御**：car_control 是聚合工具，22 domain × action 白名单展开 ≈57 原子操作（tools_vehicle.py:19-42），加 control_seat 4×4 → **有效动作面 ≈80+，与 CAR-bench 58 同量级**（VehicleWorld 250 API 大量是 getter）。且竞品全部没有"通讯+生活服务+世界查询"域——这恰是 C6/C7 载体。论文必须主动写这个算术。
- **必修 1（story 最大破绽）**：send_message/make_phone_call/order_takeout 三个高频动作不进任何可裁决状态——主打"VehicleState 终态裁决"会被读代码的审稿人当场戳穿。补 ActionLedger 终态记录，0.5-1 人·周。
- **必修 2**：枚举约束只在 docstring，22 个工具仅 send_message.app 用了 Literal——schema dump 全是裸 string。enum 硬化 0.5-1 人·周。
- **可观测性比例**：终态裁决 18% + 确定性沙盒 45% + 确定性无状态 14% + **LLM 现编 27%**（query_traffic/get_weather/ip_location/express_tracking/read_latest_message/take_picture）。缓解：WorldKnowledgeAgent 已有 record/replay fixture 机制（world_knowledge.py set_replay_fixtures）——论文写成 "frozen world fixtures" 卖点，必须显式披露比例。
- **不要整体替换 VehicleWorld 工具集**（4-6 周，会废掉沙盒地图与 C6/C7 载体；VehicleWorld 仓库本体无 LICENSE）；可选 E'：附录给 MileTalk↔VehicleWorld 模块映射表 + 借 Android Automotive VehiclePropertyIds 词表背书，~1 周。
- TEST.md 提过的"尾号发消息"已修复（_validate_phone_number 强制 1\d{10}，tools_runtime.py:331-339）。

## 疑虑二：隐私 → 威胁【低】，机会【高】

- **Ethics flag 概率≈0**：全合成辩护成立且强——profile 由 LLM 生成、地址来自虚构离线世界（真实城市名+虚构区名"曲江区/望舒区"+虚构小区）、无真实 PII、对话全 LLM 生成。LongMemEval（IRB exempt）/LoCoMo/VehicleMemBench 先例全部安全通过；NeurIPS ethics flag 率仅 3.77% 且极少致拒。
- **Weakness 评论概率 1/3-1/2**，典型措辞："奖励助手记住孩子学校和医院预约，却从不测它该不该记、能不能遗忘"——是科学完整性质疑而非伦理质疑。真正的危险是 story 自相矛盾：测"不该说的不说"（C7）却不测"不该记的不记"。
- **必做（0.5 人·日）**：Ethics statement 四点（全合成声明/主动讨论部署隐私风险引 PrivacyLens/车载合规一句话/研究目的）。中国《汽车数据规定》"默认不收集+十个工作日删除"反而是 motivation 素材。
- **机会（B1 遗忘测试链，1-1.5 周）**：C3 更新链变体（更新值=删除），复用全链路，carmenta 已有 delete_memory 工具。C7 升级为"记忆生命周期两端克制"。车载+记忆隐私是双向空白（隐私评测阵营 PrivacyLens/AirGapAgent/PersistBench 全在通用场景）——是插旗机会。若进度落后降级为 rebuttal 弹药（50 条小规模）。
- storage gating（需 contextual integrity GT，2-3 周且有效性风险高）与完整隐私维度留下篇论文。

## 疑虑三：C6 单薄/"提醒工具可解决" → 用户两个前提均不成立，但有真软肋

- **"只有日程提醒"不成立**：程序性隐式触发（归 C5）、时间冲突主动拦截（归 C2）、偏好主动应用（归 C1 且现为 reactive 版）本质都是主动服务，已实现已测，只是散落在别的能力维度。
- **"提醒工具即可解决"事实不成立**：工具集没有任何日程/提醒/闹钟工具（reviewer.md L21 还专门为此写了 tool_unavailable 规则）。C6 测的是：从闲聊埋题识别"将来要行动"→跨 session 保持→唤醒词零提示自发开口的**识别+保持+时机**三联，工具只解决执行。
- **真软肋三条**：①C6 在 scoring.py 零生成路径（scenarios.yaml 无一处 C6，coverage_targets 无 C6 项）→ overall 永远 null；②proactivity 维度实际只对 C5 隐式生效（时间冲突的 proactivity 打了分被 scorer 静默丢弃，scoring.py L455-456）；③**无 precision 侧**——rubric 无 over_proactive 档、无"不该提醒"负样本链 → headline H2（主动-幻觉权衡）现在没有数据基础。
- **方案 A（推荐）**：A-min 触发模式轴——proactive/reactive 提为 TestChain 一级标注，3 个已实现主动点接入 C6 聚合，可产出"同记忆不同触发模式"配对对比，≈1 周（90% 复用已实现机制）；A-neg 日程取消负样本链 + over_proactive 档 ≈1-1.5 周（H2 的数据基础，补 C3×C6 交叉）。分类法厚度对齐 KnowU-Bench 的 Act/Ask-consent/Silent。
- 方案 B（新增主动题型 4 条 ≈6-8 周）整体不兼容；裁剪版"低油量+偏好加油站主动推荐"1.5-2 周（vehicle_state 已有 fuel 字段、场景外壳已存在）列为弹性项。
- **原 P0"C6 生产者 0.5 周"升级为 A-min 1 周**。

## 红队新发现（按严重度）

**致命 1：user-sim 持 GT 且会说出正确答案**。session_runner.py L461-491：trigger 后 resolve_ground_truth_for_user() 把 ground_truth_summary 注入 user 上下文；user_standard.md"记忆反馈规则"要求助手答错时"明确纠正，如'不对啊，我说的是…'"——GT 原文进对话流。后果：①GT 回灌被测记忆系统（mem0/letta/RAG 都会摄取用户话语），C3 verify 链等复测被污染且各系统摄取策略不同→不公平；②方法论自我矛盾：我们用"user-sim 持 GT"打 PERMA，自家字面持有 GT。已有的 procedural_recall_implicit 跳过补丁（L455）说明作者意识到了但只堵了一个 case type。修复：反馈降级为对/错不说内容（~1 周），泄露消融（with/without feedback 对照）为最强防御（+0.5-1 周）。**必须在主实验数据产生前修**。

**致命 2：实质单语 + 匿名性风险**。prompts zh/en 各 29 文件齐整，但 data/ 层零英文（profiles/topics/scenarios 全中文），i18n.py 缺 key fallback zh；**"面壁同学"在 prompts/data 硬编码 97 处**——审稿人读不懂 transcript 样例 + judge 中文 rubric 遵循度偏置 + **双盲匿名期厂商关联暴露**。最低限度：样例英译对照 + judge 语言一致性并入 E4 标注 + 投稿 artifact 唤醒词参数化，~1 周。

**严重 3：评分聚合统计性**。scoring.py L605-630 七能力等权 macro，coverage_targets 每能力下限 1 case（reasoning 为 0）→单 case 噪声占 overall 1/7；per_case 维度数不一致等权 mean 隐性加权；全链路无 CI。修复：每能力 ≥8-10 case（并入 E2 扩产）+ bootstrap CI（2 天）+ 论文以 per-capability 为主弱化单一 overall。

**严重 4：judge 设施**。boolean 维度无判据锚点、partially_correct 档覆盖 90%-10% 全区间、prompt 零版本化、**user 与 reviewer 同为 GEMINI**（若有 baseline 跑 GEMINI 系即教科书 self-preference）、configs/llm.py 注释掉的全局模型覆盖暴露配置漂移。修复：判据锚点+few-shot 标定、prompt hash 进 report（半天）、reviewer 换异族模型、human agreement 已在 E4。

**中等 5：profile 模板痕迹**。年龄 27/32/38/45 循环三轮（仅一处 46）、70% 职业集中 IT/医生两类、北京 profile 出现西安区名（内部一致性瑕疵）。冻结前手工打散 0.5 周。

**中等 6：filler 真实度**。topics.yaml 37 个一行话题无事实锚点、单 GEMINI temp 0.8 演 10 个 persona。防线：limitation 写明"filler 是记忆干扰项非评测对象"（关键句）；可选 50 段人工 naturalness 评分 1 周。

## 工作量重核算与牺牲决策

原 must-have 13.5 周 + 新增必修（GT 泄露 1.5 / C6 净增 2 / 工具闭环+schema 1.5 / 单语最低限度 1 / profile+版本化+CI 1）≈ **20-21 人·周 vs 15 周跑道，超载 ~5 周**。压缩路径：①E3 配置数 8-10 压至 6-8；②泄露消融只跑 2 助手；③schema 硬化只做 car_control/control_media/start_navigation；④遗忘链 B1、加油站主动题型、E'映射表、N1-N4 全部列为弹性项；⑤接受人·周估计偏保守（AI 辅助开发实际产出可超 1:1）。压缩后 ≈17-18 周，仍紧——G1（7/14）检查项增加"GT 泄露已修 + A-min 已接入"，不达则转 COLM 2027（多 6 个月可把全部弹性项+跨设备做完）。

四条铁律（不可砍）：GT 泄露修复、C6 触发模式轴+负样本、judge 人工一致性（正文自带）、动作裁决闭环。

## 化攻击为卖点的三个机会

1. 隐私质疑 → B1 遗忘链 = C7 升级"生命周期两端克制" + 法规条款做 motivation + 车载隐私空位插旗
2. C6 precision 缺失 → A-neg 让 H2 主动-幻觉权衡从口号变成可测曲线（headline 强化）
3. 27% LLM 模拟工具 → record/replay 冻结写成 "frozen world fixtures" 方法学卖点

## 本周行动增量（叠加在 W1 之上）

1. **立即**修 user_standard.md 反馈规则 + session_runner GT 注入（任何主实验数据之前）
2. P0 升级为 A-min（C6 触发模式轴）
3. profile 打散、schema enum、唤醒词参数化全部赶在 frozen-build 冻结之前
4. reviewer prompt 加版本 header + 运行时记录 hash（半天，立刻做）

## 来源

- 工具集：miletalk/core/tools.py:72-99、tools_vehicle.py:19-42、tools_runtime.py:331-339、world_knowledge.py；VehicleWorld(OpenMOSS, 30模块/250 API)、VehicleMemBench(Apache-2.0, 23模块)、CAR-bench(MIT, 58 tools)、τ-bench(MIT)
- 隐私：profiles.yaml、memorytools.py:203、preference_topic.yaml:411；LongMemEval ethics statement、PrivacyLens(NeurIPS'24)、AirGapAgent(CCS'24)、《汽车数据安全管理若干规定》、EDPB Guidelines 1/2020、PersistBench/PersonaMem 卡片
- C6：scoring.py L368-378/L443-456/L605-630、reviewer.md L21/L58-66、user.py L168-178、screenwriter_memory.md L60-62、preference_topic.yaml L135-137、KnowU-Bench/π-Bench/PAL-Bench 卡片
- 红队：session_runner.py L461-491、user_standard.md、i18n.py L182-184、configs/llm.py L12-29、coverage_targets.yaml L6-18/L48-56、topics.yaml

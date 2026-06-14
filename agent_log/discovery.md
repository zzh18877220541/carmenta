# 调研记录（Discovery Log）

本文档是调研任务的总索引。**每次开始调研前必读本文件**，避免重复调研。

调研含义：对代码库的内部调研，以及对外部资料（论文 / 开源项目 / 文档 / 网络）的外部调研，都算调研。

- 单次调研正文见 `agent_log/discovery/YYYY-MM-DD-HHMM-<标题>.md`
- 任务记录（实现 / handoff / review）见 `agent_log/updates/`
- 变更总索引见 `agent_log/changelog.md`
- 月度总结、审计和设计草案见 `docs/archive/`

索引条目格式：

```markdown
## YYYY-MM-DD HH:MM 标题
- 正文：`agent_log/discovery/YYYY-MM-DD-HHMM-<标题>.md`
- 任务：接收到的调研任务
- 目的：为什么调研
- 成果：调研得到的核心结论
```

---

## 2026-06

### 2026-06-12 20:00 GeoNames/GNIS 虚构名碰撞审计
- 正文：`agent_log/discovery/2026-06-12-2000-geonames-gnis-collision-audit.md`
- 任务：对 14 虚构城市及全词库做 GeoNames 全球 + USGS GNIS 精确碰撞校验，支撑 ICLR 论文 "verified zero-overlap" 声明
- 目的：验证当前虚构命名是否与真实地名词典存在精确重名，给出替换计划
- 成果：**169 个 blocking 碰撞，"zero-overlap" 声明当前不成立**。城市级：Wrenfield=真实宾州居民地（★★★，profiles.yaml 用 8 次），Bramleigh/Thornwick 弱（农庄/农场级），Sedgemoor 精确无命中但历史知名需替换；词库：37 district_stem + 42 road_stem + 11 brand 需替换；POI 碰撞 73 条属通用英文组合，论文可限定声明范围至城市/区/路层；外科替换方案：display-name-keeping-slug 零副作用 + 词库原位替换 + profiles sed-patch + GENERATOR_VERSION bump；替换验证工具 `scripts/check_name_collisions.py` 已落盘

### 2026-06-12 11:00 语言策略决断（英文单语）与虚构英文城市先例调研
- 正文：`agent_log/discovery/2026-06-12-1100-english-monolingual-fictional-city-precedents.md`
- 任务：用户问双语在顶会是否必要、城市该不该选美国/欧洲真实城市、英文纯虚拟城市生成有无已有工作
- 目的：定投稿语言策略与世界命名策略，并为 novelty 声明找可引文献
- 成果：**英文单语 + 纯虚构城市名**双决断（zh 移出投稿范围；真实城市外壳会泛化"北京+曲江区"预训练冲突问题）；两轮检索确认**无 LLM benchmark 用程序化虚构命名城市做防污染沙盒的直接先例**，三条相邻文献线可引（LiveBench/RepliOA 防污染动机、τ-bench/CAR-bench/DeliveryBench 合成环境、图形学 PCG 师承）；CAR-bench 用真实城市名是 related work 正面对比点；决策当日已全栈执行（见 updates 2026-06-12-1900）

### 2026-06-11 19:30 World 生成器机制、可扩展性边界与词库污染诊断
- 正文：`agent_log/discovery/2026-06-11-1930-world-generator-scalability-lexicon-diagnosis.md`
- 任务：用户问 world 生成是不是硬编码、为何区名/路名跨城重复、24×24/1024×1024 可不可行、POI 会不会"名字含 A 区却不在 A 区"，并要求 subagent 搜现成虚拟词库
- 目的：评估世界层是否撑得起 ICLR 规模化与防污染声明
- 成果：生成器是两段式程序化管线非硬编码；**纠正红队误判**——"北京用西安区名"不是 bug，profiles 与合成世界自洽，真 bug 是词库仅 ~10 个 district stem 且含真实地名（曲江区现身 9/14 城）；可扩展边界第一在词库（24×24~36×36 可行，1024×1024 无意义），算法瓶颈 O(E²) 掉边与 300 重试命名；POI 的名/址/区三方由 edge_district 派生**必然一致**，仅几何坐标可跨界 ~80m 且不可观测；无现成虚构词库可复用，程序化生成 + blocklist（THUOCL→后转 GeoNames/GNIS）是正解

### 2026-06-11 18:30 GT 注入起源考古与 feedback 机制评估
- 正文：`agent_log/discovery/2026-06-11-1830-gt-injection-origin-feedback-insight.md`
- 任务：用户问当初给 user-sim 加 GT 的原因，以及"助手错了让用户提醒、看后续能否答对"的 feedback 有无 insight
- 目的：决定红队发现的 GT leak 该怎么处置——纯删还是改造保留
- 成果：起源为 commit d6d594a（2026-02-09）有意设计的"累积反馈机制"非泄漏事故；裁决 **idea 有 insight（correction uptake 是少有覆盖的能力维度），always-on 实现污染数据**（回灌污染/不公平/方法论自我矛盾）；处方 = 默认 verdict-only（铁律项）+ correction-repair 专用测试链（C3 变体，~1-1.5 周弹性项，G1 gate 决断）

### 2026-06-11 13:49 三疑虑审查（工具集/隐私/C6）+ 红队扫描：裁决与工作量重核算
- 正文：`agent_log/discovery/2026-06-11-1349-toolset-privacy-c6-redteam-audit.md`
- 任务：用户提出三个投稿疑虑（工具集标准性 / 车载记忆隐私 / C6 主动服务单薄），并要求沿此思路红队审查仓库
- 目的：在 ICLR 15 周跑道下对疑虑定级给对策，扫出新雷区，重核算工作量
- 成果：工具集中威胁（有效动作面≈80+ 顶回规模质疑；必修动作裁决闭环+schema enum）；隐私低威胁高机会（全合成辩护成立，遗忘链可化为 C7 升级卖点）；C6 用户两前提均不成立（工具集根本没有提醒工具；程序性隐式/时间冲突拦截本质都是主动服务被归错维度）但真软肋是零生成路径+无 precision 侧；**红队新增致命两条：user-sim 持 GT 且会说出正确答案（session_runner L461-491，回灌污染+方法论自我矛盾）、实质单语+"面壁同学"97 处硬编码（双盲匿名风险）**；总工作量超载 ~5 周，给出四条铁律与压缩/牺牲菜单

### 2026-06-11 11:12 ICLR 2027 投稿战略：venue 决断 / story 定稿 / 实验包 / 倒排时间表
- 正文：`agent_log/discovery/2026-06-11-1112-iclr-2027-submission-strategy.md`
- 任务：用户询问如何把 MileTalk 冲 ICLR benchmark 论文，4 路并行（卡片证据底牌 / ICLR 接收标准与拒稿先例实查 / 8 篇 ICLR 接收 benchmark 精读 / 三条 story 压力测试）
- 目的：确定投稿 venue、论文 story、must-have 实验包与时间表
- 成果：主投 ICLR 2027（推算 full DDL ≈ 9/24，剩 15 周），备投 COLM 2027 → NeurIPS 2027 E&D，不占 ARR；story 定为「记忆→可靠动作+主动服务+克制」(C5/C6/C7) 主轴 + 两阶段协议骨架；**跨设备 claim 整条作废（grep 实锤代码零痕迹）**、"确定性沙盒"措辞放弃改报分层方差；must-have 13.5 人·周 vs 15 周跑道零冗余；G1=7/14、G2=8/18 决断点；headline 候选 H1 召回-行动鸿沟 / H4 pass^k 崩塌；judge kappa 与 user-sim 真实性审计必须正文自带（MemoryBench rebuttal 补救无效先例）

### 2026-06-10 21:46 项目现状全面盘点与推进路线图
- 正文：`agent_log/discovery/2026-06-10-2146-project-status-and-roadmap.md`
- 任务：用户询问项目当前应如何继续推进，五路并行核查仓库真实状态（沙盒迁移/测试/论文/git 卫生/实验就绪度）
- 目的：在沙盒迁移当天落地后，找出论文关键路径上的真实阻塞点并给出排序
- 成果：判定处于"基建期收尾、实验期未开局"交界；核心阻塞=历史上从未产出 overall_score 非空的评分（C6 无生产者 + 最新 run total_cases=0）；高危=.env 含 14 个真实 key 已进 codeup 远端历史；沙盒 P2 两项（确定性路况/anchor 接编剧）被跳过无记录；路线图：本周止血+评分出数 → 2-4 周主实验通路（no-memory 基线、外部助手回归、Phase 4 路况）→ 论文前可信性实验；附砍单清单与 5 个待拍板决策点

### 2026-06-10 14:25 离线沙盒地图论文做法对比 + 替换高德 API 设计提案
- 正文：`agent_log/discovery/2026-06-10-1425-offline-sandbox-map-design-proposal.md`
- 任务：为替换高德 API 构建离线沙盒地图，调研相关论文做法并给出适合本项目的提案
- 目的：实时 API 不符合 benchmark 精神（不可复现、数据污染、不可发布），需确定沙盒地图技术路线
- 成果：梳理三条路线（TravelPlanner 快照固化 / CAR-bench 真实骨架+合成内容 / DeliveryBench 纯程序化）；全量盘点出 MileTalk 实际需求面仅"4 查询 + 1 路线"且 polyline/任意中途起点硬需求排除纯查表方案；推荐"合成虚拟城市（代码管结构、LLM 管表皮）+ 在线图路由"杂交方案，附 4 个超越竞品的优化点（连续位置仿真/确定性路况/anchor manifest/零版权可发布）与迁移顺序

### 2026-06-05 15:23 MileTalk claim 与 benchmark cards 快速复核
- 正文：`agent_log/discovery/2026-06-05-1523-miletalk-claim-benchmark-cards-review.md`
- 任务：用户询问 benchmark cards 已有大量论文卡片的前提下，MileTalk 当前 claim 是否成立
- 目的：从已落盘对比表与最接近竞品卡片判断「车载场景 + 长时记忆 + 对话式 on-policy + 工具/问答结合 + 服务动作闭环」这一 claim 的可信度、风险点与更稳妥表述
- 成果：方向成立但独占性不足；不能再主打「on-policy 稀缺」。更稳 claim 是「长期记忆如何在车载服务 Agent 中转化为可靠动作与主动服务，并在不确定时克制」；若实现跨设备/跨端侧一致性，则「跨设备 + on-policy + action 闭环 + 长期记忆」可成为最硬 novelty

### 2026-06-01 03:00 on-policy 记忆评测广覆盖扫描：修正「只有 4 篇」偏低结论
- 正文：`agent_log/discovery/2026-06-01-0300-onpolicy-broad-scan-correction.md`
- 任务：用户质疑「on-policy 只有这么点吗」，承认此前 4 篇不可信(横扫任务空返回+只实锤已知候选)，5 路并行广覆盖扫描(对话/个性化/agent+user-sim/proactive/中文车载端侧)
- 目的：修正 on-policy 名单偏低问题，给出可信终值，重审 MileTalk 独占性
- 成果：**on-policy 远不止 4 个,现知 ≥7 个**——新增 PERMA/π-Bench/STATE-Bench(代码实锤)/PAL-Bench/LifeSim-Eval(中文,待全文核实)；传统对话记忆 benchmark(LoCoMo/MemoryBank/MSC等)经核实全 off-policy；**关键修正:「on-policy 稀缺」论述不再成立,MileTalk 真正核心壁垒是「跨设备」**(五路广扫无任何工作做跨设备记忆迁移评测),独占组合调整为「跨设备+on-policy+action+车载」,最接近威胁 π-Bench(缺跨设备)；3 篇重点(PERMA/STATE-Bench/π-Bench)派精读产卡片中

### 2026-06-01 01:30 AMemGym 种子调研：on-policy 评测版图 + 引用网络 + user-simulator 方法学
- 正文：`agent_log/discovery/2026-06-01-0130-amemgym-onpolicy-citation-network-usersim.md`
- 任务：以 AMemGym(arXiv:2603.01966) 为种子，核实「是否完全 on-policy」并 4 方向并行调研（卡片+4.2 / 引用网络 / on-policy 横扫 / user-sim 方法学）
- 目的：坐实 MileTalk「on-policy 优于 off-policy 回放」理论背书强度 + 摸清 on-policy 评测版图与独占性 + 为 MileTalk on-policy user simulator 设计提供可借方案
- 成果：核实 AMemGym 为「首句 off-policy 锚点 + 后续 on-policy」混合(整体判 on-policy，带 caveat)，非「完全」；补抓 4.2 reuse-bias 实证(off-policy 复用 gpt-4.1 轨迹致 memory 系统排名翻转 ▼3/▲2)，背书强度升「强」；on-policy 清单 2→3 篇(加 AMemGym)；引用网络定位 MemGym/MemoryArena/PerMem-Bench 等候选(3C 待 bg_a8280148 实锤)；所有同期工作均无「跨设备」维度，MileTalk 四元组合仍独占；user-sim 五类机制(schema-hiding/exposure一致/可复现/GT对齐/on-off可比)整理为 MileTalk 可借清单

### 2026-06-01 00:30 Benchmark 深度卡片 批次C-2：个性化 9 篇精读落盘
- 正文：`agent_log/discovery/2026-06-01-0030-benchmark-cards-batch-c2-personalization.md`
- 任务：多 agent 并行全文+代码精读「个性化」批次 9 篇 benchmark，逐篇产 14 维深度卡片并落盘
- 目的：补齐竞品卡片知识库的个性化版图，为 MileTalk related work 与 C3 维度差异化定位提供弹药
- 成果：9 张卡片落盘（MemoryCD/PrefEval/PersonaMem(v1+v2)/MemConflict/Memora/PerMemBench/PersistBench/EngramaBench/LongLaMP）；全部 frozen/离线/off-policy + no action/no device，on-policy 仍仅 2 篇，MileTalk 跨设备+on-policy+action 闭环独占进一步坐实；提炼 C3 可借诊断（FAMA / UOCS+CRS+双层评估 / storage gating F1·FNR·FPR / adversarial preference + collapse curve / 7类 in-situ query / abstention 单独计权 / leakage+sycophancy 安全轴）

## 2026-05

### 2026-05-31 23:44 北航导师匹配与上交大合并排序
- 正文：`agent_log/discovery/2026-05-31-2344-buaa-advisor-fit.md`
- 任务：在上海交大导师建议基础上，加入北航一起比较
- 目的：筛选北航与 MileTalk 项目方向匹配的老师，并和上交大候选合并排序
- 成果：北航首推柳泽明；第二梯队童咏昕、刘祥龙、刘偲；合并排序仍首推上交大张倬胜，柳泽明进入第一梯队

### 2026-05-31 23:40 上海交大导师匹配建议
- 正文：`agent_log/discovery/2026-05-31-2340-sjtu-advisor-fit.md`
- 任务：了解 MileTalk 项目，并判断适合找哪些上海交大老师指导
- 目的：把项目定位与上海交大相关导师方向匹配，给出优先联系建议
- 成果：首推张倬胜；组合建议张倬胜+胡川或张倬胜+温颖；具身扩展可找李永露/穆尧，语音对话产业化可找俞凯

### 2026-05-31 22:51 Benchmark 深度卡片体系 + 动静态三维口径定死 + P0 8 篇精读
- 正文：`agent_log/discovery/2026-05-31-2251-benchmark-cards-and-dynamics-rubric.md`
- 任务：按用户要求把对比表升级为"不读原文也能掌握全貌"的逐篇深度卡片，并把动静态定义定死写进 skill
- 目的：建可引用自解释竞品知识库 + 统一动静态判据
- 成果：3A/3B/3C 口径定死（3B=历史是否 agent 生成；3C 专指 user 语言）；新建 benchmark_cards/ + 8 张深度卡片；重判发现 on-policy 极稀缺（8 篇仅 CAR-bench），MileTalk 在线+on-policy 是真差异化

### 2026-05-31 21:00 U 维 on-policy/off-policy 重判与对比表修正
- 正文：`agent_log/discovery/2026-05-31-2100-on-policy-off-policy-reclassification.md`
- 任务：继续上轮未完成的 U 列重判收尾，把对比表旧 scripted/reactive 口径全面改为 on-policy/off-policy
- 目的：让 benchmark 对比表第 3 子维度口径正确、可用于论文 related work
- 成果：全表 40+ 行 U 列已无 scripted/reactive；执行域多 on-policy、纯对话/QA域多 off-policy；DialSim 等特例与 MileTalk on-policy（AMemGym 背书）落点已写入；skill 模板同步

### 2026-05-31 20:32 opencode thinking block 400
- 正文：`agent_log/discovery/2026-05-31-2032-opencode-thinking-block-400.md`
- 任务：排查 opencode 报错 `thinking or redacted thinking blocks in the latest assistant message cannot be modified`
- 目的：判断错误是否来自本仓库代码，并给出恢复与规避建议
- 成果：确认该错误高度符合 Claude/Anthropic extended thinking 多轮会话历史校验失败；本仓库未发现 opencode 配置或主动改写 signed thinking block 的业务链路；建议新开/清理 session、关闭 extended thinking 或升级 opencode/provider

### 2026-05-31 19:45 端侧记忆四领域深度调研（机器人/GUI/家居可穿戴/通用）
- 正文：`agent_log/discovery/2026-05-31-1945-on-device-memory-four-domain-deep-survey.md`
- 任务：以种子文献为起点，四领域各开 subagent 展开更大调研
- 目的：为"端侧统一记忆评测"提供完整竞品版图 + 各域 taxonomy + 坐实"统一"空白
- 成果：多方独立证实"跨端侧统一长期记忆评测"是真空白；各域单独已拥挤；提炼可借鉴评分范式（状态对齐拆分/memory-to-control gap/在线防泄漏/forgetting-aware/双轨评分）+ 统一框架差异化论证

### 2026-05-31 19:20 端侧/具身设备统一记忆评测 + VehicleMemBench 精读
- 正文：`agent_log/discovery/2026-05-31-1920-on-device-unified-memory-and-vehiclemembench-deepdive.md`
- 任务：精读 VehicleMemBench 全文并与 MileTalk 对比；调研端侧/具身设备记忆 benchmark 全景
- 目的：评估 MileTalk 是否扩展到"端侧设备统一记忆评测"
- 成果：确认"跨端侧统一记忆评测"高度空白；VehicleMemBench 与 MileTalk 互补非替代，MileTalk 在离线世界沙盒+主动服务+C1-C7 上独占优势；明确硬伤（多用户、LLM-judge 客观性）及反击点

### 2026-05-31 18:50 离线世界沙盒 + 车载记忆 Benchmark 外部调研
- 正文：`agent_log/discovery/2026-05-31-1850-offline-world-sandbox-and-vehicle-benchmark-survey.md`
- 任务：深挖 OSM+ 与 DeliveryBench 实现，调研车载/合成地图 benchmark
- 目的：为离线世界沙盒（world_sandbox.py）提供架构参照 + 摸清投稿竞品
- 成果：确认 VehicleMemBench / CAR-bench 两个直接竞品必须对标；确立"合成生成 + OSM-like schema + 本地路由 + 可审计 episode"沙盒方案

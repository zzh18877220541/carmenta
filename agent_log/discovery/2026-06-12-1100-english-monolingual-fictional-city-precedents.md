# 语言策略决断（英文单语）与虚构英文城市先例调研

## 任务

用户两问：① 顶会论文双语是必要的吗？原计划 zh+en，是不是英文就够了？城市选美国/欧洲的好不好？② 英文有"纯虚拟城市生成"的已有工作吗？

## 决断一：英文单语，放弃双语

- **双语在 ICLR 不是必要条件**：评审池以英文为工作语言，双语 benchmark 的边际加分远低于其工程成本；zh 轨从投稿范围移除，留作 camera-ready bonus / 未来 cross-lingual 工作
- 切换成本重估：i18n 与 prompts/en（29 文件）早已就绪，真正的工作量在**数据/世界层**（词库、城市注册表、time_utils 中文时间解析、~3600 行中文 YAML 数据、benchmark 全套），约 2-3 周——比原"单语补丁"方案（1 周）贵，但一并解决了"面壁同学"97 处硬编码的双盲匿名风险（唤醒词参数化 → "Hey Mibi."）

## 决断二：纯虚构城市名，不用真实美国/欧洲城市

- 真实城市外壳 + 虚构内容 = "北京+曲江区"问题的泛化（"Chicago 却没有 Michigan Avenue"）：模型预训练知识与沙盒事实冲突，既是噪声源也是污染面
- 全虚构英文城市名（Bramleigh/Costermere 风格），blocklist 从 THUOCL 换为 **GeoNames + USGS GNIS**

## 先例调研：没有直接先例，三条相邻文献线

两轮 web search 确认：**没有任何已有 LLM benchmark 用"程序化生成的虚构命名城市"做防污染沙盒**。组合点空白，但三条线各有可引先例：

1. **防污染 benchmark 设计（动机先例）**：LiveBench（ICLR'25，程序化生成题目抗污染——同款论证）；RepliOA（虚构实体防污染 QA——概念上最贴虚构地名）
2. **Agent 沙盒合成环境（同行先例）**：τ-bench（虚构零售/航空数据库，无城市）；CAR-bench（mock 地图但用**真实城市名**——恰好暴露在杂交问题下，是 related work 里的正面对比对象）；DeliveryBench（程序化城市，generator.py 两段式的直接师承，docstring 已注明）；AgentHarm（全合成工具）
3. **程序化城市生成本体（技术师承，图形学/机器人社区）**：Parish & Müller / CityEngine 一脉、Citygen、phiresky 综述——网格+扰动路网是几十年成熟 PCG 技术；SimWorld-Robotics、CityGenAgent（程序化 3D 城市给具身用，与我们是"照片级 3D vs 语言级语义"的平行宇宙）；OpenCity（LLM 模拟真实城市活动，方向相反）

## 论文措辞落点

- novelty 声明走最安全的形态：不喊 "first ever"，写 *"first to combine procedural city generation (geometry→semantic, following DeliveryBench) with contamination-resistance: all toponyms verified-fictional against GeoNames/GNIS"*——三条线都有人铺路，组合点没人占，每个字都查得到
- CAR-bench 用真实城市名这一点反向印证了纯虚构命名的差异化价值，写 related work 时不要自己抹掉这个对比点

## 后续

- 决策已于 2026-06-12 全栈执行完毕（`agent_log/updates/2026-06-12-1900-english-migration-changelog.md`）
- GeoNames/GNIS 碰撞校验未做（Sedgemoor/Thornwick 风险最高），是声明成立的前置工作
- 主要来源：LiveBench (openreview sKYHBTAxVa)、AgentHarm (arXiv 2410.09024)、OpenCity (arXiv 2410.21286)、SimWorld-Robotics (arXiv 2512.10046)、CityGenAgent (arXiv 2602.05362)、agent-based procedural city generation (arXiv 2211.01959)、Citygen (ResearchGate 357658334)、phiresky/procedural-cities (GitHub)

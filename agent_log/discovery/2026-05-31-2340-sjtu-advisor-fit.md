接收到的调研任务：了解 MileTalk 项目，并判断适合找哪些上海交大老师指导。
任务目的：把项目定位与上海交大相关导师方向匹配，给出优先联系建议。
最终给到的结果：优先建议联系张倬胜、温颖、胡川；备选李永露、穆尧、俞凯；按项目叙事侧重点选择不同老师。

## 调研范围

- 仓库内项目定位：`docs/ARCHITECTURE.md`、`docs/guides/MileTalk.md`、`docs/research/MEMORY_BENCHMARK_SURVEY.md`。
- 既有外部调研索引：`agent_log/discovery.md`。
- 外部公开信息：上海交大教师主页、学院页面、公开访谈与新闻资料。

## 关键信息与依据

- MileTalk 是面向车载/端侧 AI 助手的长期记忆评测框架，强调多天多 session、工具/导航/车控动作闭环、冻结 workload、在线 on-policy replay、C1-C7 能力体系与 AnswerStore/CompiledAnswerSpec 真值链。
- 项目相对竞品的核心卖点是 memory-to-action、主动服务、校准抗幻觉、程序性学习、跨端侧统一潜力，而不是单纯长上下文 QA。
- 张倬胜方向覆盖 LLM agents、Agent Continual Learning、GUI/OS agents、human-agent collaboration、Agent OS/context management 与 agent safety/robustness，并有 MemAgents Workshop keynote、GUI/tool-use continual learning相关工作，最贴近“agent 记忆评测 + 个人化/连续学习 + 工具执行评测”。
- 温颖方向覆盖强化学习、多智能体、大模型 agent、交互式在线学习、语言/多模态智能体的策略优化与反馈学习，适合指导 on-policy 评测、交互环境与反馈信号设计。
- 胡川在智能汽车研究所，方向包括智能网联汽车、智能座舱 HMI、人机信任/风险感知/疲劳/情绪、人机共驾，并出现 VLA/大模型/世界模型/具身智能方向描述，适合把 MileTalk 落到车载智能座舱和人车交互评价。
- 李永露、穆尧偏多模态具身智能、物理推理、机器人学习、仿真/评测/数据闭环，适合项目扩展到具身/端侧统一 benchmark，但若主线仍是车载对话助手记忆，匹配度略弱于前 3 位。
- 俞凯/X-LANCE 长期做对话系统、语音/NLP、多模态交互、大模型智能体与产业化智能语音，适合车载语音助手、对话交互和产业落地视角。

## 结论

- 如果只找 1 位：首推张倬胜。
- 如果找 2 位互补：张倬胜 + 胡川。
- 如果强调方法论与 on-policy 交互评测：张倬胜 + 温颖。
- 如果准备把论文叙事从车载扩到端侧/具身统一评测：张倬胜 + 李永露或穆尧。

## 可借鉴点

- 给老师展示时不要只说“车载记忆 benchmark”，应说“评测长期记忆如何转化成真实工具行动与主动服务的端侧 agent benchmark”。
- 对张倬胜强调 agent continual learning、personalization、tool/GUI agents、context/memory management、安全鲁棒。
- 对温颖强调 on-policy 交互、反馈驱动的 agent 策略评估、multi-agent/user simulator。
- 对胡川强调智能座舱场景、用户状态/人机信任、主动服务是否打扰、车控/导航动作正确性。

## 风险或不确定项

- 外部信息来自公开网页与新闻，导师当前招生名额、接收本科/硕士项目指导意愿、具体合作偏好需要邮件确认。
- “上海交大老师”范围很大，本次主要覆盖 AI/CS/机器人/智能汽车相关公开信息，未穷尽设计学院、人因工程、汽车学院全部导师。

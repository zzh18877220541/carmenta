# PSPA-Bench

> **一句话**：面向 personalized smartphone GUI agent 的真实手机 benchmark，用 **Task Decomposition Graph (TDG)** 把"通用步骤 vs 偏好敏感步骤"结构化，用 **trace–graph alignment** 做 process-level 细粒度评分（APR/PPR），同时评"单次个性化执行"与"长期适应"（Δ 指标）。process-graph 个性化评分对 MileTalk 有借鉴。
>
> 论文：arXiv:2603.29318（ACL ARR 2026 January）｜代码：anonymous.4open.science/status/PSPA-Bench（匿名期）｜单位：西工大 + 清华 + 北大 + BIMSA

---

## 1 领域
mobile GUI（Android）+ personalization。10 场景 / 22 apps / 100 personas / 12,855 personalized instructions。手机使用"inherently personalized"，同任务不同用户走不同路径，需长期持续支持。22 app 完整清单未找到。

## 2 工具/动作
GUI actions（tap/swipe/text input），环境 E=(S,A)，动作致 state transition。TDG 节点 = minimal GUI actions，source-to-sink path = 一种可行路径。**Fixed nodes U_f**（不变步骤如 launch app）vs **Flexible nodes U_p**（偏好步骤如 select preferred category）。例：shopping checklist（Open Taobao → Search → Set Filter → Add to Cart）。

## 3 动静态（Dynamics）
- **3A = live**：deployed on physical smartphones，含 UI latency/pop-ups/network variability。
- **3B = 在线**：agent 真实手机执行产 execution trace，再 trace–graph alignment 评分，非回放。
- **3C = off-policy**：指令 TDG template + slot instantiation（persona 偏好分布采样），长期部分是 benchmark 给定任务序列，无用户语言在线适配。

## 4 记忆类型
- **Persona-sensitive steps（flexible nodes U_p）**：PPR 只在 flexible nodes 统计完成率，直接反映 personalization。
- **Long-term adaptation**：积累执行经验 H_u 更新用户策略 π_u；用 ΔAPR/ΔPPR/ΔCT/ΔCPT 捕捉"随时间变好"。例：slot `<product_category>` 可来自长期偏好"organic snacks"或短期趋势"Halloween costumes"。

## 5 评分 + ground truth
- **structure-aware process-level scoring**：LLM alignment 把 trace action 映射到 unit instruction，在 TDG 所有可行路径选最匹配 P*（tie-break 偏 personalization）。
- 指标：**APR**（A-process Ratio，路径完成 unit instructions 占比）/ **PPR**（P-process Ratio，仅 flexible nodes）/ **CT**（Completion Time）/ **CPT**（Cost Per Task，token 成本）/ Δ 增量指标。
- GT/校验：human ratings 作 ground truth（25 任务，APR vs human ρ=0.95/MSE=0.005）；alignment human annotation（100 traces，Fleiss' κ=0.87，LLM vs human acc 0.93）。

## 6 数据构造
12,855 instructions / 10 scenarios / 22 apps / 100 personas。TDG flexible nodes 变 slots（带 semantic type）按 user profile preference 分布采样。偏好动态：长期权重 log growth + 短期权重 sinusoidal 混合采样。human 评估 dynamic vs static preference（Ours vs Static win-rate 72.5%）。

## 7 开源
匿名 4open.science（ARR 匿名期）。多校。OpenReview ACL ARR 2026 January。

## 8 时间尺度 + 防泄漏
单次执行（immediate）+ 跨任务序列长期适应（Δ 指标）。train/test split/防泄漏/账号隔离未找到。

## 9 被测对象 + baseline
11 方法（LLM-Base / general agent / GUI agent：ReAct/Self-Refine/Reflexion/AppAgent/M3A/Mobile-Agent V2/E）。关键（Table 2 low complexity）：LLM-Base APR 0.002/PPR 0；+A11y 0.625/0.586；Mobile-Agent E 0.695/0.621。长期（Table 3）：Mobile-Agent E ΔAPR +6.72/ΔPPR +3.68。无端到端二值 success rate。

## 10 失败归因
trace–graph alignment 后归因到 fixed nodes U_f vs flexible nodes U_p。LLM-human 分歧 3 因：ambiguous partial completions / alternative valid paths not enumerated / UI state changes between screenshots。

## 11 语言 / 多模态
英文（OpenReview "Languages: English"）。多模态：A11y trees + screenshots + SoM。evaluator 输入 trace screenshots（base64）+ checklist（JSON）。

## 12 难度分层 / 抗饱和
多维难度：**Complexity**（low/medium/high 按 unit instruction 数）+ **Clarity**（high/medium/low 指令明确度/歧义）。

## 13 insight
GUI agent 需"continuous support over long-term use"，"accumulate execution experience and adapt to evolving individual preferences"。5 发现：perception/reasoning/accuracy-efficiency trade-off/persistent memory/self-evolution。

## 14 对比表反向分析
- **wins**：process-level structure-aware scoring（TDG + alignment，APR/PPR 容忍合法路径差异，ρ=0.95 贴人评）；personalization decomposition（fixed vs flexible + PPR）；long-term adaptation Δ 指标；真实手机 + 22 third-party apps。
- **没列（= MileTalk 入口）**：22 apps 完整清单未找到；防泄漏/账号隔离未找到；跨设备（仅 Android，无 iOS）；artifact 匿名待解封。

## vs MileTalk
- **3 动静态**：live / 在线 / off-policy。
- **可借**：① **process-graph scoring（APR/PPR + alignment）**——若 MileTalk 偏端到端成功率，这是强对标；② long-term adaptation Δ 指标显式评"经验积累后提升"；③ fixed/flexible 节点拆分做个性化归因。
- **差异**：单设备 Android、off-policy、artifact 匿名——MileTalk 跨设备 + on-policy 是差异点。

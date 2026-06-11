# AndroTMem

> **一句话**：长链跨 App Android GUI agent 的诊断型 benchmark（AndroTMem-Bench），用带因果依赖的 **State Anchors** 把"任务完成"变成"是否正确保留/复用中间状态"，并提出结构化记忆表示 **Anchored State Memory (ASM)** 缓解长链记忆失败。
>
> 论文：arXiv:2603.18429（2026）｜代码：github.com/CVC2233/AndroTMem（MIT, ~24 star）｜单位：XJTU/HKUST(GZ)/HKUST/CityU/UTS 等｜venue：arXiv

---

## 1 领域
mobile GUI Android，long-horizon + cross-app workflow，强 step-to-step 因果依赖。一任务一 intent，分 8 类（Lookup/Compare&Decide/Purchase/Booking/Communicate/Share/Create/Configure）。

## 2 工具/动作
11 action types：`open_app/tap/long_press/swipe/input_text/swipe_two_points/wait/capture_screen/home/back/finish`。AMS 判定：tap/long_press 用点位距离阈值（14%）或 SAM2 分割命中；swipe 按方向；text 用 ANLS。例：JD/Taobao 比价 AirPods Pro 2 → 把更贵的加购 → WeChat 分享给 Alice（跨 app 信息收集→决策→执行）。

## 3 动静态（Dynamics）
- **3A = frozen**：评测在 pre-recorded trajectories + fixed screenshots + annotated actions 上进行。
- **3B = 离线**：被测轨迹预录，非 agent 测试时在线生成。（注：anchors 在评测时由模型 online generated，但轨迹本身预录，按口径仍离线。）
- **3C = off-policy**：每步输入固定 current UI state + user instruction（模板生成 + GPT-4o rewrite），无用户语言在线适配。

## 4 记忆类型
- **intra-task long-chain causal memory**：瓶颈定位为 within-task memory failures，稀疏但关键的中间状态决定下游决策。
- **Anchored State Memory (ASM)**：从轨迹抽 anchors，单 anchor = `⟨type, content, evidence, links⟩`。6 类 anchor：SUBGOAL/STATE_CHANGE/DEPENDENCY/EXCEPTION/CONTEXT_INFO/FINISH。links 显式表因果：例 `Cheaper_Item` 依赖 `Price_JD` 和 `Price_Taobao`。

## 5 评分 + ground truth
- **AMS = Action Matching Score**：step-level 动作准确率（类型匹配 + 点位/方向/文本相似度容忍）。
- **TCR = Task Completion Rate**：以 state anchors + causal dependencies 为成功定义（到 final anchor 且满足前序 anchors 因果依赖）。
- GT：标注的稀疏 state anchors + 预录轨迹。

## 6 数据构造
1,069 tasks / 34,473 steps（avg 32.1，max 65）/ 50 apps。pipeline：50 apps 按功能分组 → 70+ cross-app templates 诱导依赖 → GPT-4o rewrite 指令 → 人在环标注（截图+XML+action+reasoning+anchors）→ instruction/trajectory validation。指令偏 synthetic，轨迹 real execution（devices/emulators）。

## 7 开源
github ~24 star MIT。多校联合。arXiv。

## 8 时间尺度 + 防泄漏
任务内长链（avg 32.1，max 65 steps）跨 app。**明确不覆盖 cross-session long-term**（Limitations 承认未做 interruptions/days-long gaps/multi-episode）。防泄漏未找到。

## 9 被测对象 + baseline
closed/open-source/multi-agent GUI agents。关键（Table 2）：Gemini-3-Flash AMS 46.14/TCR 55.21；GPT-4o 14.24/11.75；UI-TARS-1.5-7B 35.62/34.55。ASM 提升：跨 12 agents TCR +5%~+30.16%（Gemini-2.5-Pro Raw 41.11→ASM 63.40）。

## 10 失败归因
长链退化主因 within-task memory failures（非单步 perception）。5 类：State Loss / State Mis-binding / Context Drift / Unverified Progress / Interruption Handling Failure。

## 11 语言 / 多模态
多模态：每步 screenshot + UI metadata（accessibility tree/XML）。指令模板生成 + GPT rewrite。语言分布未找到（英文句式 + 中文 app 名混用）。

## 12 难度分层 / 抗饱和
难度来源：长 horizon（30-60 steps）+ 跨 app 依赖 + 非局部 state reuse。抗饱和：显式 enforce strong step-to-step causal dependencies（稀疏关键中间状态决定成败）。

## 13 insight
"Raw traces dilute attention; compressed summaries omit fine-grained intermediate states; history representation is a key bottleneck for long-horizon GUI agents."

## 14 对比表反向分析
- **wins**：结构化记忆表示 ASM（anchors + causal links 四元组）；TCR 绑定因果依赖（比"到终态就成功"更 memory-diagnostic）；cross-app long chains。
- **没列（= MileTalk 入口）**：cross-session long-term/preference persistence（论文 Limitation 明确未覆盖）；环境动态性弱（冻结离线回放，"relatively stable app states"）；跨设备。

## vs MileTalk
- **3 动静态**：frozen / 离线 / off-policy。
- **可借**：ASM 结构化中间状态记忆（可检索/更新/带因果 links，非 raw replay 或 free-form summary）+ TCR 绑因果依赖的 memory-diagnostic 评分。
- **差异（MileTalk 强项对照）**：AndroTMem 自述 cross-session/preference persistence 弱 + 冻结离线——MileTalk 的跨 session + on-policy + 在线正是其空白。

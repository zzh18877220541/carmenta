# PERMA
> 一句话总结：事件驱动（event-driven）、跨 session、跨领域的个性化记忆 benchmark，含 MCQ probing + **LLM user simulator 交互式评测（偏好未满足时迭代反馈直到 TERMINATE）**——评测阶段真 on-policy（代码+论文双证据）。
> 论文：arXiv:2603.23231v2 (2026-05-17) https://arxiv.org/html/2603.23231v2 ｜ 代码：https://github.com/PolarisLiu1/PERMA (commit `d678640987170e8cfbe9260b311e0493b9cd2c31`，Apache-2.0)

> **on-policy 坐实结论**：**是（评测时 on-policy，强证据）**。`interact()` 主循环：assistant answer → 拼进 `history_user` → `user_llm.feedback_task(history=history_user)` 生成下一句 user → 含 `TERMINATE` 才 break。user 下一句条件依赖被测 agent 输出，满足 3C。**仅评测阶段判定，未把数据生成阶段 user-sim 当 on-policy。** caveat：user simulator 持有 GT preference annotations，更像「强监督纠错器」，可能高估真实用户下的鲁棒性。

---

## 1) 领域
- 面向「个性化长期记忆 agent / memory system」，强调 persona state（动态偏好 + episodic 互动史）在长时序、多领域噪声下的一致性与任务完成。
- 证据（quoted, 论文摘要）：“temporally ordered interaction events spanning multiple sessions and domains” https://arxiv.org/html/2603.23231v2#abstract1

## 2) 工具/动作
- 更像「对话式个人助理任务」（写作/规划/推荐/对比）；**无外部环境执行动作（无 API/设备 action-obs-reward 闭环）**；交互闭环 = user simulator 反馈驱动的多轮对话。
- 证据（quoted, 代码）：`interact()` 是「assistant answer → simulator feedback → next user」，无环境 action https://github.com/PolarisLiu1/PERMA/blob/d678640987170e8cfbe9260b311e0493b9cd2c31/code/src/evaluation.py#L178-L223

## 3) 动静态（3A/3B/3C）
### 3A frozen/live：**live**
- 评测时直接调在线 LLM API（`oai_client.chat.completions.create`，模型名来自环境变量 `CHAT_MODEL`），非离线固定快照。
- 证据（quoted, 代码）：https://github.com/PolarisLiu1/PERMA/blob/d678640987170e8cfbe9260b311e0493b9cd2c31/code/src/evaluation.py#L89-L90
- 注：若本地替换固定 checkpoint 可「操作上冻结」，但官方代码路径是 live API。

### 3B 离线/在线：**在线**
- 评测时由被测 agent 生成被考察对话轨迹（非回放既有 user 脚本）。`args.interactive` 且非 standalone 时进 `interact()`，`response()` 调被测模型生成回答，simulator 生成下一轮反馈，产 `history/turns` 写入 answer JSON。
- 证据（quoted, 代码）：https://github.com/PolarisLiu1/PERMA/blob/d678640987170e8cfbe9260b311e0493b9cd2c31/code/src/evaluation.py#L530-L575

### 3C on-policy/off-policy：**on-policy（坐实）**
- 决定性证据（quoted, 代码）：`interact()` 中 assistant answer 拼进 `history_user`（含 `"Assistant: "+answer`）→ `user_llm.feedback_task(history=history_user)` 生成下一句 user → `current_q=feedback_task` → 含 `TERMINATE` break。
  https://github.com/PolarisLiu1/PERMA/blob/d678640987170e8cfbe9260b311e0493b9cd2c31/code/src/evaluation.py#L201-L223
- user simulator prompt 强制「只有任务完成且满足偏好才输出 TERMINATE，否则继续给纠正/补充」。
  https://github.com/PolarisLiu1/PERMA/blob/d678640987170e8cfbe9260b311e0493b9cd2c31/code/src/prompt.py#L249-L288
- 论文原句（quoted）：“implement an LLM-based user simulator … provides supplemental information when preference is unmet … iterative feedback loop … continues until … satisfies” https://arxiv.org/html/2603.23231v2#S1

> Judge：离线/在线 → **在线**；on/off-policy → **on-policy**。

## 4) 记忆类型
- 核心 persona state = dynamic preferences + episodic memory（偏好随事件逐步显露/补充，含噪声、跨领域干扰、跨 session）。
- 证据（quoted, 论文摘要）：“preferences emerge gradually and accumulate across interactions within noisy contexts” https://arxiv.org/html/2603.23231v2#abstract1
- 证据（quoted, prompt）：timeline 事件类型含 `preference_emergence` / `preference_supplement`，跨 1-6 个月 https://github.com/PolarisLiu1/PERMA/blob/d678640987170e8cfbe9260b311e0493b9cd2c31/code/src/prompt.py#L15-L23
- 例子（论文 Table 2，inferred）：「Inconsistent Pref.」先要最大会议、后嫌拥挤改要 low-key，体现偏好随反馈更新 https://arxiv.org/html/2603.23231v2#S1.T2

## 5) 评分 + GT
- MCQ accuracy（任务完成/偏好一致/信息自信三维组合）+ 交互式成功率（Completion、Turn=1、Turn<=2）+ memory fidelity（BERT-F1、Memory Score）。
- 证据（quoted, README）：https://github.com/PolarisLiu1/PERMA/blob/d678640987170e8cfbe9260b311e0493b9cd2c31/README.md#L55-L72
- GT（quoted, 论文）：interactive user simulator “granted access to the ground-truth dialogue history and relevant preference annotations” https://arxiv.org/html/2603.23231v2#S4.SS3 （行级文本未完整抓取，标 anchor，建议本地 Ctrl+F “ground-truth dialogue history” 复核）

## 6) 数据
- 规模（quoted, 论文 Table 1）：Base(Clean/Noisy) ~808 events、580 queries、tokens ~324k/331k；Style-aligned long-context tokens ~1.165M。 https://arxiv.org/html/2603.23231v2#S1.T1
- pipeline（quoted, 论文）：两阶段（timeline generation agent → dialogue generation agent）+ LLM verification + human validation + 噪声注入 + 风格对齐。 https://arxiv.org/html/2603.23231v2#S1
- 切分（inferred）：按设置组织（single/multi-domain、clean/noisy/style、checkpoint Type1/2/3），非传统 train/val/test。

## 7) 开源
- 代码：https://github.com/PolarisLiu1/PERMA （Apache-2.0，README badge）
- Stars：约 7（quoted, 2026-06-01 检索，非 repo 内静态证据）
- 时间：arXiv v2 2026-05-17

## 8) 时间尺度 + 防泄漏
- 跨 session（quoted, 摘要）：“spanning multiple sessions” https://arxiv.org/html/2603.23231v2#abstract1
- 时间跨度（quoted, prompt）：“Generate events over a 1-6 month period” https://github.com/PolarisLiu1/PERMA/blob/d678640987170e8cfbe9260b311e0493b9cd2c31/code/src/prompt.py#L15-L17
- 防泄漏：**未找到**明确 anti-cheating / leakage 防护条款。

## 9) 被测对象 + baseline
- 被测对象（quoted, README）：standalone LLMs + memory systems（RAG/MemOS/Mem0/Lightmem/Memobase/EverMemOS/Supermemory）。 https://github.com/PolarisLiu1/PERMA/blob/d678640987170e8cfbe9260b311e0493b9cd2c31/README.md#L138-L176
- 关键数值（quoted, README）：Clean single-domain MemOS MCQ Acc 0.811、Completion 0.842、Turn<=2 0.801。 https://github.com/PolarisLiu1/PERMA/blob/d678640987170e8cfbe9260b311e0493b9cd2c31/README.md#L178-L188

## 10) 失败归因
- temporal depth + cross-domain interference 下 persona coherence 变差；Type2 vs Type3(post-intervention) 衡量遗忘/干扰。
- 证据（quoted, README）：“maintaining coherent persona across temporal depth and domain shifts remains a major challenge” https://github.com/PolarisLiu1/PERMA/blob/d678640987170e8cfbe9260b311e0493b9cd2c31/README.md#L26-L33

## 11) 语言 / 多模态
- 语言（quoted, Table 2）：含 multi-lingual 噪声例子（法语对话片段） https://arxiv.org/html/2603.23231v2#S1.T2
- 多模态：**未找到**。

## 12) 难度分层 / 抗饱和
- 数据变体：Clean / In-session Noise / Style-aligned long-context（quoted 论文 §1）。
- 任务设置：single-domain vs multi-domain、temporal checkpoints Type1/2/3（论文 §4.3.1 / README §73-114）。

## 13) Insight（on-policy 动机原句）
- on-policy 动机（quoted, 论文）：interactive user simulator “simulate real-world multi-turn interaction… iterative feedback loop… until satisfies preference”，动机是更贴近真实使用的多轮纠错。 https://arxiv.org/html/2603.23231v2#S1
- 反向分析（inferred）：user simulator 持 GT preference annotations，更像「强监督评审/纠错器」，可能高估系统在真实用户下的鲁棒性（真实用户未必能稳定给「对齐偏好的最短纠正反馈」）。

## 14) 对比表反向分析（PERMA 赢在哪 + 对 MileTalk 的 OMITTED/借鉴）
- PERMA 赢点：① 事件驱动偏好演化（emergence/supplement）+ temporal probing(Type1/2/3)；② 真 on-policy interactive eval（iterative feedback）；③ 噪声 taxonomy（in-session noise + style alignment）。
- 对 MileTalk OMITTED/借鉴：
  - **无 action/device 闭环**（纯对话记忆一致性）——MileTalk 有 action 可强调差异。
  - **无跨设备**——MileTalk 独占。
  - 可借鉴：temporal probing「干扰后再问」设计、噪声 taxonomy、interactive on-policy 评测范式（但注意 PERMA user-sim 持 GT 的鲁棒性高估风险）。

## vs MileTalk（含 3A/3B/3C，MileTalk=frozen/在线/on-policy/跨设备/action）
| 维度 | PERMA | MileTalk | 启示 |
|---|---|---|---|
| 3A frozen/live | **live**(在线 API) | frozen | MileTalk 更可复现，少受供应商模型漂移影响 |
| 3B 离线/在线 | **在线** | 在线 | 一致，都接近真实交互 |
| 3C on/off-policy | **on-policy(坐实)** | on-policy | 直接对照样本;但 PERMA user-sim 持 GT,MileTalk 需对齐口径 |
| 跨 session | 是 | 是 | PERMA temporal probing 可借鉴 |
| 跨设备 | **否** | **是** | MileTalk 独占点 |
| action 闭环 | 无 | 有 | MileTalk 差异点(PERMA 不覆盖) |

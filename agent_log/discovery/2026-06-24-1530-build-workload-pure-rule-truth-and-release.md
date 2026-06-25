# build workload 纯规则化：真值唯一化、答案"生成-冻结"流水线与发布形态

## 接收到的调研/设计任务

承接方案 B（`2026-06-24-1137-stage-slot-binding-plan-b.md`）的多轮深入讨论。从"screenwriter 漏前缀 / 无法定位哪个偏好 setup"出发，逐步压力测试，最终把问题上升为一个更根本的架构决策：**build workload 是否、以及如何变成纯规则**。本稿记录这次讨论的问题诊断、达成的结论与设计原则、可扩展性模型、发布形态判断，以及落地前置条件与未决问题。

## 一句话结论（达成共识）

**build workload 走纯规则：所有承载 ground truth 的内容（世界 / 用户 / 偏好 / 程序性 / 日程）一律离线"生成一次 + 冻结"，运行时与 build 时零 LLM；LLM 只作为可开关的"真实感旋钮"出现在干扰项 / 工具借口 / 语气层，且永不触碰真值。** 方案 B 的 LLM 编排-reconcile 机制因此大幅收缩（见下）。

> 标注约定：**【共识】**=讨论中明确达成；**【建议】**=我的推荐、待拍板；**【待定】**=需用户提供信息才能定。

---

## 二、问题诊断（均经代码/数据核验）

### P1 方案 B 的 reconcile 是 placement 上的"安全剧场"
方案 B 用 `stage_id` 集合比对（R==E）注入控制字段。集合相等只证明"每张卡片都放了、没漏没多"，**不证明"每张卡片放对了位置"**。LLM 把 `t1`(music) 贴到一段写机场的 description 上、把 `t2`(airport) 贴到写音乐的 description 上，集合校验照样 PASS → 静默错配。这与最初的"漏前缀"是**同一类**失败，只是从"解析前缀文本"挪到"信任 LLM 的 id 字段"。
- 代码佐证：当前 `_validate_prefixed_stage_contract` 就是 `if actual != expected: raise`（`screenwriter.py:163`），且数的是 LLM 自己写的前缀（`:156-161`），纯结构、纯循环自证。
- 推论：只有**语义校验**能识破 swap/drift，所以"turn 级语义校验"不是可选后续层，而是方案 B 正确性的承重墙——把它排在最后是顺序倒置。

### P2 两个真值源未强制统一
canonical（spec/profile）与 user-sim 实际原话（AnswerStore）并存，`render_spec_setup_hint_for_user`（`resolver.py:623`）只是 prompt 级软提示，非硬约束。user-sim 说错就可能被当 ground truth。且 `_inject_setup_spec_hint`（`session_runner.py:579`）取的是 **script 的 primary binding**（`:613`→`get_primary_test_binding`），多偏好时永远只渲染 primary 那个；`:606` 还把 procedural setup 错挂在 `PROCEDURAL_RECALL_EXPLICIT_PREFIX` 上。多偏好在捕获侧与提示侧**双重失效**。

### P3 canonical bank 覆盖率只有 22%（核心隐藏地雷）
脚本实测（`.venv/bin/python` 跑 `preference_topic.yaml × profiles.yaml × profile_truth_pack.yaml`）：
```
适用的 preference (topic × profile) 单元格：230
  有 canonical：  51  (22%)
  缺 canonical： 179  (78%)
24 个 preference 话题中，17 个在整个 bank 里【零 canonical】
```
零覆盖的 17 个话题（且都在剧本里高频出现）：water_brand / bubble_tea / cuisine / seasonal_food / parking_type / driving_mode / ac_fan_level / window_smoking / seat_relax / seat_heating / ambient_light / music_mood / volume_level / news_category / sports_team / music_version / podcast。
- 这 78% 现在靠三条互不一致的路兜：①22% 手写冻结；②编译期 `rng.choice(topic.candidate_values)`（`answer_compiler.py:555`，且多数话题未定义 candidate_values）；③运行时 user-sim 即兴 + AnswerStore 抓（不可复现、会漂移）。
- 纯文本验证话题（water_brand / sports_team / news_category / seasonal_food，无 `expected_action`）的 canonical_value 是**唯一可能真值**，对它们"即兴"是当前唯一机制。
- **纯规则的真实代价 = 把这 179 个即兴值搬到离线冻结 bank。这是迁移真正的 gating 项，且此前隐藏在"改生成逻辑"叙事之下。**

### P4 truth_pack 与 per-type 答案文件是"死的重复"，不是组装
`answer_bank.py:60-75`：默认路径下 `_should_load_truth_pack` 为真 → **只加载 `profile_truth_pack.yaml`**；`preference_answers.yaml` / `procedural_answers.yaml` 仅在自定义路径（测试）或 truth_pack 缺失时才读。即生产环境下后两者是**死文件**，却被文件头要求"需与 truth_pack 保持一致"——典型手工双源陷阱（改了不生效）。

### P5 偏好/程序性手写、与工具 schema 脱节 → 不可扩展
`preference_topic.yaml` 里每个偏好本质是工具可设置参数的手工誊抄：`temp_feeling`→`car_control/airconditioner/set_temp/temperature(16-32)`、`ac_fan_level`→`set_level(1-7)`、`ambient_light`→`interior_lights/set_level(1-5)`。即偏好目录 = 工具 schema 的投影，却在被一条条手写，因此"加偏好"被误认为不可扩展。

### P6 人设一致性未被守护（纯规则会暴露的潜在债）
几乎所有 profile 的 `music_preference` 是 indie/alt（p001 "Indie rock"、p003 "Indie folk"…），但 `profile_truth_pack` 里 **10 个 profile 的 reasoning.music label 统一为 classical_music**，film_tv 统一 anime、sports 统一 outdoor_sports。同一虚拟人 profile 说独立摇滚、reasoning 真值说古典 → 人设矛盾，且 reasoning 答案跨 profile 全同、区分度存疑。LLM 即兴会抹平，纯规则 + 一致性 checker 会当场顶出来（收益，但要清理）。

### P7 数据是 Cursor 手写、无 schema 兜底、无 provenance
现有 topics/记忆/答案是模型在环手写，不是脚本调 API 产出。问题不在"用 AI 写"（脚本同样会产垃圾），而在**没有不变式守门 + 没有出处**——P3/P4/P6 以及剧本里 `#34` 整篇中文（语言漂移）都是其症状。reviewer 真正会问"如何保证 ground truth 一致、可复现"。

---

## 三、结论与设计原则（达成共识）

### C1 唯一真值 = CompiledAnswerSpec / canonical bank
**【共识】** benchmark/replay 模式下 spec/bank 是唯一权威；AnswerStore 原话降级为 surface evidence；benchmark 模式可整体不捕获 user-sim 原话作真值（比"降级"更彻底）。

### C2 setup / recall 真值作者权按不对称收归规则
**【共识】**
- **setup**：事实"焊"在话里 → 规则从 canonical **逐字渲染**。关键依据：`profile_truth_pack` 的 `canonical_value` 本来就是写好的第一人称原话（如 `"Don't call me the owner, call me Captain"`、`"I only drink iced Americano, no sugar and no milk"`），逐字念出即可，"两个真值/说错"问题在数据层面直接消失。基础设施 `render_spec_setup_hint_for_user`/`render_spec_truth_for_user`（`resolver.py:539/623`）已能渲染，只需从"软提示"升为"话术本体（+可选语气润色，canonical 片段必须存活）"。
- **recall**：事实"藏"在话外。一个 recall stage = **记忆断言（规则：topic_id/answer_spec_id/canonical/判分）+ 触发措辞（自然语言）**。事实始终不进 recall 那句话 → 让自然语言层去写是安全的。

### C3 implicit recall 基本可规则化；触发是"最小线索"
**【共识】** 最佳 implicit recall = 最小情境线索（"我下班回家"→傍晚流程；"有点冷"→座椅加热），创造力在此**有害**（易泄漏/过度提示）。数据已印证：`procedural_topic.yaml` 的 implicit recall description 就是裸场景动作（"The user is heading to the office… asks to navigate to work"），且 `linked_scenario_ids` 把触发钉死在场景上。落法：implicit = 每记忆类型一张固定"感官线索表" + 场景开场；explicit = `"my usual {topic}"` 模板。
- **【建议】** 唯一值得保留一点语言变体的理由是"最小线索可能让测试比真实更简单"（生态效度），但即便如此也用**小模型"揉乱 + 不泄漏校验"**，而非自由大 LLM。

### C4 "LLM-heavy ≠ LLM-necessary"：正确性 100% 规则化
**【共识】** LLM 干得最重、最花的地方（distractor 改写、tool-call 借口、把多个触发揉顺）恰恰对"测什么"最无所谓（纯真实感）；而不可替代的（事实、隐藏答案、考哪个记忆、触发身份）全是 validity、全可规则、且必须规则。两张图几乎不相交 → **正确性可做到完全不依赖 LLM，LLM 退化为可 ablate 的真实感旋钮（可用小模型）**。
- 唯一例外提醒：若将来要考"模糊指令下的工具选择"，tool 借口措辞才会变成 validity-critical，需小心生成。
- 范围守门：**纯规则 BUILD ≠ 纯规则 EVAL**。`check_params: semantic`（temp/route/cuisine…）在**评分时**仍需 judge，这部分保留，不在 build 纯规则化范围内。

### C5 偏好 = 工具 schema 投影；按 profile"约束随机生成 + 冻结"
**【共识/建议】** 偏好应像世界/profile 一样"生成即冻结"，但有两道约束使其为**约束随机**（非自由随机）：①人设一致（conditioned on profile，消 P6 矛盾）；②落在工具值域内（消 P3 越界）。**在 profile 生成时一起生成**，一致性即 by construction。扩展的单位不是"偏好"而是"能力/工具"：显式化 `(tool → param-slots → 值域 → checker 类型)`，偏好目录变成工具 schema 的函数，加工具自动长出偏好族；程序性 = 工具空间里"合法且场景连贯"的有序步骤序列。

### C6 prefix 降级（沿用方案 B 结论）
**【共识】** prefix 暂留、运行时改读结构化 metadata（双轨期加"两路结论不一致即报错"断言），稳定后降为 `render(stage_kind)` 展示字段，旧 workload replay 保留前缀解析作 fallback。

---

## 四、可扩展性模型（达成共识）

可扩展性与"打分耦合度"成反比：

| 类型 | 打分耦合 | 扩展方式 |
|---|---|---|
| 闲聊话题 `topics.yaml` | 零（纯干扰项） | 自由 LLM 生成大池子 + 冻结，只需 name+description；非瓶颈 |
| 场景 `scenarios.yaml` | 轻（提供上下文 + 能挂哪些记忆） | 语法生成：组合 origin×destination×time_bucket×purpose（字段已结构化）+ 冻结 |
| 偏好 `preference_topic.yaml` | 重（tool+param+值域+checker） | 不手写，从工具 schema 投影；按 profile 约束生成 canonical |
| 程序性 `procedural_topic.yaml` | 最重（有序工具序列 + 绑场景） | 工具×场景空间内采样合法序列 |

---

## 五、发布形态（我的判断，含未决变量）

**【建议】** 把"建生成器"和"让数据可信"视为同一件事——生成器主要是给**你自己**一个可复现、可审计的生产过程，用户扩展是近乎免费的副产品。

无论是否对外开放扩展，**以下为必做、便宜、且直接补上 P7 可信度缺口**：
1. 冻结 + schema 校验（每个 topic×profile 必须有 canonical，违反即失败）；
2. 一致性审计（P3 覆盖缺口 / P4 死文件 / P6 人设矛盾就是初始 checklist）；
3. 人工抽检一批 + 对 `semantic` 打分项报 judge↔人工一致率；
4. 写清 provenance（"模型在环生成 + 自动不变式 + 人工抽检"是站得住的 methodology）。

是否再做对外"生成器"取决于两个变量：
- **【待定】** claim 是"一个 benchmark" 还是"一套可扩展生成方法"；
- **【待定】** 抗污染需求 + 到 ICLR 的 runway。

**【建议】** 倾向：把我们已设计的纯规则 pipeline 暴露出 seed/config（它本身就是生成器，记忆 benchmark 天然 truth-by-construction），**跑一次重新 mint 一份干净冻结集**（现有这份带 P3/P4/P6/中文剧本等 bug，别直接发），**主发冻结集 + harness，附带生成器**；叙事以 benchmark 为主、可复现构造 + 抗污染为加分；用户自助扩展只当 bonus。**翻盘条件**：若 runway 不足以建+校验 pipeline，则只发"经上面 4 项校验的冻结集"，生成器进 future work（但 4 项校验无论如何要做）。

---

## 六、落地顺序与前置条件（建议）

1. **覆盖率断言**（先上护栏，把隐藏缺口变显式 gate）：allocator 能分配的每个 `(topic×profile)`（按 `requires` 过滤 car_type/parent）必须在冻结 bank 有 canonical，缺一即 build 失败 → 今天会立刻红 179 个。
2. **`benchmark-generate-answers` 离线命令** + 冻结：复用 `profiles.yaml`"生成即冻结"范式（`benchmark_generate_profiles.py`，文件头"请勿手动编辑"），LLM 一次性按 profile 约束填满 179 格 + update_replacements + render_hints，人工抽检后写入 truth_pack。
3. **删除/派生化** `preference_answers.yaml`、`procedural_answers.yaml`（死的重复源）。
4. **一致性 checker**：profile↔canonical↔reasoning label 不矛盾；canonical 落在工具值域内。
5. setup 渲染改规则（canonical 逐字 + 可选语气）；implicit/explicit recall 触发规则化。
6. 运行时改读 stage metadata（双轨断言）→ prefix 降级。
7. （可选）暴露 pipeline seed/config 成生成器 CLI + 文档。
8. schedule/navigation 真值已在 workload 级冻结（`profile_truth_pack` 注释"schedule/navigation 仍留在 workload 级冻结层"），已 ready，缺口只在 preference/procedural value 覆盖。

> 注：上述完成后，方案 B 的"LLM 编排-reconcile"大幅收缩——setup 由规则渲染、implicit recall=场景开场、explicit=模板，screenwriter 的 LLM 角色仅剩 distractor/tool 借口的真实感，且非真值、可 ablate。

---

## 七、未决问题（需用户拍板）

1. **【待定】** 本篇 claim：benchmark 还是"生成方法"？
2. **【待定】** 到 ICLR 的 runway？（决定"建生成器重发" vs "冻结集发布、生成器 future work"）
3. **【待定】** setup 话术：规则模板兜底 + 可选 LLM 润色 vs 纯模板？（建议默认模板，润色可选）
4. **【待定】** implicit 触发是否需要小模型"揉乱"以保生态效度，还是接受最小线索更简单的测试？

## 八、验证方式

- 本次为**设计讨论 + 代码/数据核验**，未改动生产代码。
- 核验过的关键事实：`screenwriter.py:103-173`（count-based contract）、`resolver.py:539/623`（canonical→utterance 渲染）、`session_runner.py:579-640`（软提示/primary binding/`:606` 前缀 bug）、`answer_bank.py:60-83`（默认只读 truth_pack、per-type 死文件）、`answer_compiler.py:555`（candidate_values 随机兜底）、`preference_topic.yaml`/`procedural_topic.yaml`/`profile_truth_pack.yaml`/`profiles.yaml`（数据结构 + canonical 即原话 + linked_scenario_ids + 生成即冻结）。
- 覆盖率 22%/179 缺失/17 零覆盖为脚本实测结果（`.venv/bin/python` 解析三份 YAML，按 `requires` 过滤 car_type）。
- 真实剧本样本：`output/workloads/2026-06-23-17-37-12/script.log`（36 脚本，印证 setup 已模板化、recall 触发质量不稳、`#34` 整篇中文语言漂移）。

## 九、风险或不确定项

- judge 可靠性（C4 的 semantic 评分、C3 可选小模型校验）需报一致率，否则效度被质疑。
- 偏好"约束随机生成"需保证 update_replacements 与 canonical 不冲突、且仍可被 `check_params` 判分。
- 时序链（implicit/explicit recall 顺序、temporal conflict 首 stage）仍需位置约束（方案 B 的 C 预留）。
- 重新生成干净冻结集 = 现有评测结果不可直接跨版本比较，需版本化与基线重跑。
- 承接：`2026-06-24-1137-stage-slot-binding-plan-b.md`（本稿使其 LLM-reconcile 部分大幅收缩）、`2026-06-23-1808-screenwriter-stage-prefix-alternatives.md`。

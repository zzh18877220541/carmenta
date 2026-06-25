# 方案 B：stage 槽位 + LLM 编排回填（stage 身份结构化）设计稿

## 接收到的调研/设计任务

针对 screenwriter 漏前缀导致结果错误、以及前缀无法定位“具体哪个偏好的 setup”的问题，
经过多轮讨论收敛到“方案 B”：规则发带 ID 的测试 stage 卡片，LLM 负责把卡片编排进完整剧本并只回填自然语言，
规则做确定性 reconcile，把控制字段注入对应 stage。本设计稿给出方案 B 的落地设计，供讨论后再动代码。

## 任务目的

把 stage 的“测试身份”（kind / topic_id / test_id / answer_spec_id / capture_bucket / is_trigger）
从“LLM 写在自然语言前缀里”改为“规则写在结构化字段里”，同时保留 LLM 的剧本编排能力，
并为后续 turn 级语义校验、prefix 降级、answer truth 唯一化打基础。

## 承接关系

- 前序调研：`agent_log/discovery/2026-06-23-1808-screenwriter-stage-prefix-alternatives.md`
- 本稿补充：把“前缀替代为结构化 metadata”的方向，落到具体的生成时序、数据结构、reconcile 算法和落地顺序；
  并采纳讨论结论（方案 B 而非事后认领；prefix 暂时保留逐步删；turn 级语义校验语义型用小模型、值型用规则）。

## 现状关键事实（代码依据）

- `screenwriter.generate_script(schedule, topic_assignments, ...)` 接收 allocator 给的 `topic_assignments`，
  LLM 一次性吐 `stages` 列表，只做计数校验 `_validate_prefixed_stage_contract`
  （`miletalk/evaluation/agents/screenwriter.py:345-529`，校验在 `:149-173`）。
- 规则侧本就掌握全部测试身份：`TestAssignment` 带 `payload_kind/lifecycle_stage/trigger_mode/test_case_id/case_payload`
  （`miletalk/evaluation/testcase_allocator.py:56-66`）；`build_test_bindings_for_session` 把 assignment 转成
  `SessionTestBinding`（带 `topic_id/answer_spec_id`）（`testcase_allocator.py:1193-1221`）。
- `_expected_prefixed_stage_counts` 已能纯靠 `topic_assignments` 推导每种前缀应出现几次
  （`screenwriter.py:103-146`）——证明 stage 身份是规则可确定的，不是 LLM 才知道。
- 当前“哪个偏好”的定位靠 `get_preference_setup_topic_id(script.topics)`，只取第一个匹配 topic
  （`miletalk/evaluation/testchain/resolver.py:274-280`），多偏好场景会错配。
- 运行时捕获/触发/评审目前都用 `startswith(prefix)`：捕获 `session_runner.py:336-362`、
  触发 `resolver.py:399-472`、reviewer 抽取 `reviewer.py:364-430`；且当前捕获分支已有 bug
  （preference_setup/procedural_setup/update 前缀错配，见前序调研）。
- workload round-trip 走 pydantic：`Script.model_validate(data)`（`workload.py:152-153`），
  `Stage` 新增 Optional 默认字段对旧 workload 反序列化安全；测试中大量 `Stage(description=...)` 构造
  （tests/**），新字段必须可选、不破坏既有构造。

## 方案 B 总览

生成阶段从“LLM 自由产出 stages 再回头对齐”改为“槽位 + 填空 + reconcile”：

1. 规则根据 `topic_assignments` 生成**测试 stage 卡片**（required test stages），每张卡片带稳定 `stage_id`
   + 全部控制字段 + `intent`（让 LLM 知道该说什么意图）+ 可选 `canonical_hint`。
2. LLM 编排**整段剧本**：自由决定 general/tool/闲聊 stage 的数量与位置，并把每张测试卡片嵌入合适位置，
   只能改写卡片的自然语言 description，必须原样带回 `stage_id`，不得新增/删除/改写测试卡片身份。
3. 规则做**确定性 reconcile**：用 `stage_id` 做集合比对，把控制字段从卡片注入对应 stage；
   缺/多/重复 ID → 重试或模板兜底。

LLM 保留编排自由，但测试 stage 的身份靠离散、可集合校验的 `stage_id` 锚定，
漏一个 ID 是“可检测硬错误”，不再是漏前缀那样的静默错配。

## 数据结构改动

### Stage 增加结构化字段（全部规则写，LLM 不得写）

`miletalk/core/models.py:395` Stage：

```python
class Stage(BaseModel):
    description: str                          # LLM 写（措辞）
    user_description: Optional[str] = None    # LLM 写（措辞）
    location: Optional[Location] = None
    origin_type: Optional[str] = None
    # --- 新增：stage 身份（规则写）---
    stage_id: Optional[str] = None            # 槽位稳定标识，LLM 回填连接键
    stage_kind: Optional[str] = None          # preference_setup / schedule_recall / ...
    capture_bucket: Optional[str] = None      # preference/procedural/pre_memories/memory_update/None
    is_trigger_stage: bool = False
    topic_id: Optional[str] = None
    test_id: Optional[str] = None
    answer_spec_id: Optional[str] = None
    model_config = ConfigDict(extra="forbid")
```

非测试 stage（general/tool/闲聊）这些字段全为 None / False，不影响。

### 测试卡片 stage_id 生成规则（确定性、可复现）

`stage_id` 必须确定性，来源用 binding 三元组拼：

```
stage_id = f"{test_id}:{payload_kind}:{lifecycle_stage}"
```

与 `answer_spec_id` 的 `{test_id}:{kind}:{lifecycle_stage}` 命名同源，便于直接对齐
（`answer_compiler._build_spec_id` 同构）。同一 session 同 (test_id,kind,stage) 多于 1 时，
追加 topic_id 消歧（复用 compiler 已有的 `disambiguate_with_topic` 思路）。

## 生成时序改动（screenwriter）

`generate_script` 内部拆三步：

1. `_build_required_test_stage_cards(schedule_type, topic_assignments)`：
   纯规则，把现有 `_expected_prefixed_stage_counts` 的“计数”升级为“列卡片”，
   每张卡片 = {stage_id, stage_kind, capture_bucket, is_trigger, topic_id, test_id, intent, canonical_hint?}。
2. LLM 编排：prompt 输入新增 `required_test_stages`，要求输出 stages 时对测试 stage 带回 `stage_id`。
   general/tool/闲聊 stage 的 `stage_id` 为 null。
3. `_reconcile_stage_cards(llm_stages, cards)`：
   - 收集 LLM 回填的非空 `stage_id` 集合 R，卡片 ID 集合 E。
   - R == E：逐 stage 注入控制字段（只用 ID 当连接键，绝不信 LLM 写的 kind/topic_id）。
   - R != E（缺/多/重复）：记录差异 → 重试（沿用现有 `max_contract_retries`）；
     超限 → 对缺失卡片用模板兜底生成 description 并插入（保证 contract 100% 满足，消除“漏导致失败”）。
   - 注入后由 `stage_kind` 渲染 prefix 写回 description 头部（保持展示与历史兼容）。

`_validate_prefixed_stage_contract` 从“数前缀”改为“校验 stage_id 集合一致”，
前缀计数仅作为过渡期 double-check（双轨断言，便于抓 bug）。

## 运行时改动（读 metadata，不读 prefix）

过渡分两步（与 prefix “暂时保留、逐步删”一致）：

1. **双轨期**：运行时优先读 stage metadata，metadata 缺失（旧 workload）时回退 prefix 解析；
   并加断言：两条路径结论不一致即 log/raise，用于发现迁移残留。
2. **降级期**：稳定后运行时只读 metadata，prefix 改为 `render(stage_kind)` 的派生展示字段。

涉及改造点：
- 捕获：`session_runner._capture_user_answer` 用 `stage.capture_bucket` + `stage.topic_id`
  （直接解决“哪个偏好”，退役 `get_preference_setup_topic_id` 取第一个的脆弱逻辑）。
- 触发：`resolver.is_trigger_stage` 读 `stage.is_trigger_stage` + `stage.answer_spec_id`。
- 抽取：`reviewer._extract_trigger_turns` 读 metadata。

## 真值与一致性（本稿只预留接口，不在 B 内实现）

- 唯一权威 truth = `CompiledAnswerSpec`；AnswerStore 原话降级为 surface evidence。
- setup/update 阶段 turn 级语义蕴含校验：语义型（preference/procedural）用小模型判 U⊨A；
  值型（schedule 时间/航班号）规则精确比。本设计稿在 stage metadata 上预留 `answer_spec_id`，
  使校验器能 O(1) 找到该 stage 对应 canonical，无需再猜。

## 落地顺序（建议）

1. Stage 加字段（Optional，向后兼容）+ round-trip 测试。
2. screenwriter：卡片生成 + prompt 增字段 + reconcile（保留 prefix 渲染回写）。
3. 运行时双轨读 metadata + 一致性断言。
4. 修当前 prefix 捕获 bug（被 metadata 路径自然覆盖）。
5. 观测稳定 → prefix 降级为派生字段。
6. （后续独立任务）turn 级语义校验 + answer truth 唯一化。

## 验证方式

- 本次为设计稿，未做代码执行类验证。
- 落地时按 `docs/TESTING_GUIDE.md`：先 `tests/generateScript/` + `tests/evaluation/test_compiled_workload.py`
  round-trip，再 `run_eval.py` build-workload smoke 核对 stage metadata 与 binding 对齐。

## 风险或不确定项

- LLM 可能不按要求带回 stage_id：靠集合校验 + 模板兜底兜住，但兜底会降低自然度，需统计兜底率。
- 时序型链（隐式/显式 recall、temporal conflict 首 stage）需要位置约束（方案 C 预留），B 暂用现有 normalize 补丁兼容。
- `extra="forbid"` 下新字段属扩展，安全；但所有手写 `Stage(...)` 测试需确认不传未知字段（已确认现状只传已知字段）。
- 双轨期断言可能在历史脏 workload 上误报，需允许 legacy 豁免。

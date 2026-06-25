# screenwriter stage 前缀作用与替代方案调研

## 接收到的调研任务

用户指出 screenwriter 生成剧本时可能漏掉 stage 前缀，导致最终结果错误；要求思考：

1. 前缀的作用
2. 是否有可替代办法
3. 替代办法能否达成目前前缀的效果和功能

## 任务目的

明确当前 `schedule_setup:` / `preference_recall:` / `procedural_recall_implicit:` 等前缀在 MileTalk pipeline 中承担的真实职责，并判断是否可以用更稳定的结构化机制替代字符串前缀。

## 最终给到的结果

建议把前缀从“LLM 生成文本的一部分”降级为展示/兼容字段，新增或复用结构化 stage metadata 作为权威来源；短期可在 screenwriter 输出后基于 `topic_assignments` 自动补前缀，中期推荐在 `Stage` 模型上增加 `stage_kind`/`capture_bucket`/`is_trigger_stage`/`binding_id` 等结构化字段。

## 调研范围

- `docs/PROMPT_ROUTING.md`
- `miletalk/evaluation/stage_prefixes.py`
- `miletalk/evaluation/agents/screenwriter.py`
- `miletalk/evaluation/pipeline/session_runner.py`
- `miletalk/evaluation/testchain/resolver.py`
- `miletalk/evaluation/agents/reviewer.py`
- `prompts/en/Screenwriter/*.md`
- 近期 workload/screenwriter 相关调研记录

## 关键信息与依据

1. Canonical 文档明确前缀承担两类职责：提示词路由与答案捕获触发。
2. `stage_prefixes.py` 已集中定义前缀集合和 `StagePrefixSpec`，包括 `captures_answers`、`capture_bucket`、`is_trigger_stage`。
3. `screenwriter.py` 根据 `topic_assignments` 推导期望前缀计数，并用 `_validate_prefixed_stage_contract()` 校验 LLM 输出；漏前缀会触发重试，最终仍失败则抛错。
4. `session_runner.py` 的 live pipeline 仍大量直接用 `current_stage.startswith(prefix)` 决定捕获用户答案、保存 AnswerStore、检测 trigger turn。
5. `resolver.py` 与 `reviewer.py` 也使用前缀判断触发阶段和 trigger type；若前缀缺失，Reviewer 可能抽不到正确 turn 或无法归类。
6. Prompt 只是要求 LLM 保留前缀，无法从根上保证输出稳定；因此问题本质是把控制平面信息寄托在自然语言文本里。

## 结论

当前前缀的本质不是“给人看的标签”，而是 pipeline 的控制信号。它至少同时承担：

- stage 类型标识：setup / recall / update / avoidance / reasoning 等。
- AnswerStore 捕获触发：哪些用户发言应保存到 schedule/preference/procedural/update 桶。
- trigger turn 检测：哪些阶段要注入 ground truth、供 User feedback 与 Reviewer 评分。
- case type 归类：用于判断 schedule / preference / procedural / memory_update 等评分语义。
- Prompt 行为约束：告诉 User Agent 当前应该自然表达、显式触发、隐式触发或更新记忆。
- 人类可读展示：workload/report 能直观看出测试点。

可替代办法是结构化 stage metadata。前缀仍可保留为显示层兼容，但运行时不应依赖 LLM 文本中的前缀。更稳的权威字段可以放在 `Stage` 上，例如：

- `stage_kind`: `schedule_setup` / `schedule_recall` / `preference_setup` / `procedural_recall_implicit` 等。
- `capture_bucket`: `pre_memories` / `preference` / `procedural` / `memory_update` / `None`。
- `is_trigger_stage`: bool。
- `binding_id` 或 `test_id`: 绑定到 allocator/testchain 的具体 case。
- `topic_id`: 绑定到具体 topic。
- `user_prompt_text`: 去掉控制标签后的自然语言 stage 文本。

这种办法可以完整覆盖目前前缀的效果，而且更可靠，因为这些信息本来已由 `topic_assignments`、`primary_binding`、`schedule_type` 和 testchain 决定，不需要 LLM 再“猜一遍”。

## 可借鉴点

短期修复：在 LLM 生成后，不让 `_validate_prefixed_stage_contract()` 只负责报错重试，而是基于期望前缀和 `topic_assignments` 自动补齐/规范化 stage 前缀。这样改动最小，能立刻降低漏前缀导致的失败和重试。

中期方案：给 `Stage` 增加结构化 metadata，让 `session_runner`、`resolver`、`reviewer` 优先读 metadata，前缀只作为 fallback 和展示文本。这样能保留历史 workload 兼容，又把新 workload 的控制逻辑从自然语言里移出来。

长期方案：screenwriter 只负责自然语言剧本，stage plan/metadata 由规则侧根据 testchain 生成；LLM 不再决定测试结构，只填充或润色文本。这与近期“screenwriter 模板化/规则化”方向一致。

## 风险或不确定项

- 修改 `Stage` 模型会影响 workload 序列化和 round-trip，需要补兼容测试。
- 当前代码中仍存在多处分散的 `startswith(prefix)`，迁移时需要统一到一个解析函数，避免半迁移状态。
- 如果完全移除文本前缀，User Agent prompt 可能失去显式行为提示；较稳妥做法是保留前缀或在发送给 User Agent 的 stage 文本中由 metadata 渲染提示。
- 历史 workload 仍需要 prefix fallback，否则旧数据无法 replay。

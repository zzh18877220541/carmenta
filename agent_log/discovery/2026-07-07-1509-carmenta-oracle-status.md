# Carmenta oracle 状态调研

- 接收到的调研任务：确认当前 Carmenta 是否是 oracle，即是否把所有正确答案喂给它回答。
- 任务目的：区分 Carmenta 看到的是冻结答案、用户历史中自然说出的记忆、还是自身记忆系统召回结果，避免 baseline 解读错误。
- 最终给到的结果：当前 Carmenta 不是直接 oracle；它不会收到 `answer_specs` / `ground_truth_summary`。但 workload replay 会把 canonical truth 注入 user-simulator，使用户在 setup/update 阶段说出冻结答案，并在 trigger 后给反馈，所以它是 on-policy 交互里从用户话语学习的白盒记忆助手，不是“全答案 prompt oracle”。

## 调研范围

- Carmenta 主助手 prompt 构造：`miletalk/assistants/carmenta/assistant.py`
- runtime 传给助手的 `AssistantContext`：`miletalk/evaluation/runtime/orchestrator.py`
- session 内 user-sim truth 注入、trigger feedback 和记忆管理：`miletalk/evaluation/runtime/session_runner.py`
- 外部协议基线 request 结构：`miletalk/assistants/generic/adapter.py`, `miletalk/assistants/protocol_server.py`
- 对比提示词：`prompts/en/Assistant/assistant.md`, `prompts/en/User/user_standard.md`

## 关键信息与依据

1. Carmenta 主模型上下文只包含时间、turns、recaller 过滤后的 memories 和 recall flags。`_build_context_message()` 没有把 `answer_specs`、`compiled_specs` 或 `ground_truth_summary` 放进 `<memories>`。
2. `EvaluationPipeline._build_assistant_context()` 传入 `memories`、`recalled_memories`、scenario、time、recent turns 等字段，也没有传 `confirmed_memories`。
3. `confirmed_memories` 的 truth 路径在 `session_runner` 内存在，但消费者是 `user.generate_action(...)`：
   - setup/update 阶段：`_inject_setup_spec_hint()` 把 canonical setup hint 写入 `ctx.confirmed_memories`，让模拟用户自然说出冻结答案。
   - trigger 阶段之后：`_detect_trigger_and_accumulate()` 把 compiled spec / AnswerStore 解析出的正确记忆放入 `confirmed_memories`，供下一轮用户反馈。
4. Carmenta 的长期记忆来自 `MemoryTools`。每轮之后 `process_memory_for_turn(...)` 或助手返回的 memory operations 才会写入记忆库；下一轮由 `RecallerAgent` 从已有记忆中筛选相关项。
5. 外部协议基线的 `ChatRequest` 也只包含 message、user/session id、time、location、scenario、recent_conversation；generic adapter 明确没有把 user_profile 或 answer truth 放入 payload。

## 结论

当前 Carmenta 准确说法：白盒自研记忆助手 baseline，带自身 manager/recaller 和框架工具，不是 oracle-answer baseline。

它能看到的正确内容，来源是模拟用户在对话里说出来的内容，以及触发后用户可能基于 `confirmed_memories` 给出的纠错反馈。这属于评测交互机制的一部分。它看不到“一次性全量正确答案列表”。

## 可借鉴点

- 论文或实验表述里不要把 Carmenta 写成 oracle。
- 如果需要 oracle 上界，应新增独立 baseline，例如 `oracle_full_truth`，显式把当前 test 的 compiled ground truth 放入助手上下文，并在结果表中标为 upper bound。
- 如果担心 feedback 污染主评测，应单独开 correction-repair / feedback setting；当前代码已经对 procedural implicit recall 跳过了 `confirmed_memories`，说明项目知道这类泄漏风险。

## 风险或不确定项

- `confirmed_memories` 会让 user-sim 在 trigger 后纠错，这会影响后续轮次的记忆状态；它不是 assistant prompt oracle，但会形成 feedback learning。主实验需要明确是否启用、如何分组。
- `current_stage` 会传给 Carmenta，stage 描述可能包含任务意图；这属于 scenario 编排提示，不是正确答案列表，但仍可能让任务更容易，需要在方法描述中说明。
- 本次未执行 replay，只做静态代码路径核查。

# Workload 执行链路与运行时分层调研

## 任务

用户提出：当前文件夹分布和实际架构已经不一致，`build workload` 一个功能散落在多处；在明确 `core` 放基础东西、`evaluation/workload_build` 放 workload 构建后，还需要进一步理解“有了 workload 后，agent 如何基于角色档案和剧本对话、调用工具、user-sim 和 reviewer 如何读取 workload 答案”的代码组织方式。

## 目的

还原当前代码里从冻结 workload 到对话执行、工具调用、用户模拟、review 和 scoring 的真实链路，判断哪些职责应该留在 `core`，哪些应该属于 workload 构建，哪些应该属于 evaluation runtime，从而给后续重构提供清晰边界。

## 最终结果

当前代码已经以 `WorkloadBundle` 为 build/eval 之间的冻结契约，但运行时仍把多个层次放在 `miletalk/evaluation/pipeline/`、`miletalk/evaluation/agents/`、`miletalk/core/tools*.py`、`miletalk/core/navigation*.py` 和 `scripts/` 之间。建议后续把系统心智模型拆成五层：

1. `core`：基础模型、纯 schema、通用状态类型、可复用工具协议。
2. `evaluation/workload_build`：生成和冻结 workload，包括 profile/world/script/test_chains/answer_specs。
3. `evaluation/runtime` 或等价包：消费 frozen workload，负责 session loop、user-sim、director、tool execution context、truth rendering。
4. `assistants`：被测 agent 接口与 adapter，只接收 `AssistantContext` 并返回 `AssistantResponse`。
5. `evaluation/review` 或 `evaluation/judging`：reviewer、truth resolver、scoring、case aggregation。

## 调研范围

- Canonical 文档：`docs/ARCHITECTURE.md`、`docs/EVALUATION_SYSTEM.md`、`docs/ASSISTANT_PROTOCOL.md`、`docs/PROMPT_ROUTING.md`
- Workload 契约：`miletalk/evaluation/workload.py`
- Build 链路：`miletalk/evaluation/workload_builder.py`、`miletalk/evaluation/testchain/answer_compiler.py`、`miletalk/evaluation/benchmark/answer_bank.py`
- Runtime 链路：`miletalk/evaluation/pipeline/orchestrator.py`、`miletalk/evaluation/pipeline/session_runner.py`
- User/review/scoring：`miletalk/evaluation/agents/user.py`、`miletalk/evaluation/agents/reviewer.py`、`miletalk/evaluation/scoring.py`
- Assistant 与工具：`miletalk/assistants/interface.py`、`miletalk/assistants/generic/adapter.py`、`miletalk/assistants/carmenta/assistant.py`、`miletalk/core/tools.py`、`miletalk/core/tools_runtime.py`、`miletalk/core/tools_navigation.py`、`miletalk/core/navigationtools.py`、`miletalk/core/navigation_state.py`
- CLI：`scripts/_shared.py`、`scripts/benchmark_build.py`、`scripts/benchmark_replay.py`、`scripts/eval_workload.py`、`scripts/run_all.py`
- 测试：`tests/evaluation/test_compiled_workload.py`、`tests/evaluation/test_workload_bundle.py`

## 当前事实链路

### 1. Workload 是阶段间契约

`miletalk/evaluation/workload.py` 的 `WorkloadBundle` 持有：

- `metadata`
- `user_profile`
- `scripts`
- `navigation_facts`
- `world_fixtures`
- `test_chains`
- `answer_specs`

V2 loader 明确拒绝 legacy `answers`、`test_cases`、嵌入式 `test_bindings` 和旧 schedule fields。对应测试在 `tests/evaluation/test_workload_bundle.py` 里覆盖 round-trip 和 legacy 拒绝。

### 2. Build 阶段仍集中在 `workload_builder.py`

`miletalk/evaluation/workload_builder.py` 当前是三段式：

- Stage 1：`scheduler.generate_all_skeletons`
- Stage 2：`TestCaseAllocator.allocate` 生成 `test_chains`
- Stage 3：`screenwriter`、`location_planner`、`_prefill_route_for_script`、`BenchmarkAnswerCompiler.compile_for_script`

最终通过 `WorkloadBundle.from_pipeline(...)` 写出 frozen bundle。这里的职责已经接近一个独立 `workload_build` 包，但代码仍和 runtime 同在 `evaluation/` 根目录。

### 3. Eval/replay 阶段实际由 `EvaluationPipeline.run()` 消费 frozen workload

`miletalk/evaluation/pipeline/orchestrator.py` 里：

- 加载 `WorkloadBundle`
- 恢复 `user_profile`
- 注册 `test_chains`
- 反序列化 `answer_specs`
- 恢复 `navigation_facts`
- 每个 entry 还原为 `Script`
- `restore_compat_test_bindings_for_session(...)`
- 调 `generate_session(...)`
- session 后调用 reviewer 和 scorer

这条链路说明当前 eval 已经是 frozen workload replay 语义。

### 4. User-sim 通过 runtime 注入的 truth hint 使用 frozen answer

`session_runner.py` 在 workload replay 模式下调用 `_inject_setup_spec_hint(...)`，它从 `_compiled_answer_specs` 找到 spec，用 `render_spec_setup_hint_for_user(...)` 渲染后放入 `ctx.confirmed_memories`。`UserAgent.generate_action(...)` 再把 `confirmed_memories` 传给 prompt。

trigger 阶段 `_detect_trigger_and_accumulate(...)` 也会先尝试 `AnswerStore`，再回退到 compiled spec，并把 truth summary 追加到 `confirmed_memories`。这解释了 user-sim 为什么能在 replay 时读 workload 答案。

### 5. Reviewer 读取两路 truth，正式目标应收敛到 frozen spec

`reviewer.review(...)` 输入里同时有 `answer_store` 和 `compiled_specs`。Reviewer 先有从 primary binding 和 `AnswerStore` 解析 truth 的路径，缺 live answer 时用 compiled spec 回退。`docs/EVALUATION_SYSTEM.md` 也承认当前运行时真值和冻结真值并存。

如果目标是 frozen workload benchmark，review 阶段应把 `CompiledAnswerSpec` 作为主路径，把 `AnswerStore` 降为 live/debug 兼容。

### 6. 工具目前混合了三类东西

`miletalk/core/tools.py` 是工具聚合入口，下面实际混合：

- 被测助手可调用的业务工具：`tools_vehicle.py`、`tools_navigation.py`、`tools_communication.py`
- 工具执行时需要的运行时上下文：`tools_runtime.py` 的当前时间、user city、scenario、vehicle state、contacts
- 评测回放/导航模拟状态：`navigation_state.py`、`NavigationTools`

这解释了为什么 `navigationtools.py`、`tools_navigation.py`、`navigation_state.py` 看起来难理解：它们分别是“导航历史存储”、“可调用导航工具”、“车辆当前位置模拟状态”，属于不同概念层。

### 7. Assistant 层边界比较清楚

`miletalk/assistants/interface.py` 定义 `AssistantContext` 和 `AssistantResponse`。Carmenta 白盒助手直接绑定 `core.tools.ALL_TOOLS` 执行工具；Generic API adapter 则通过 `ResponseMapper` 把外部助手的 tool calls 转成标准格式。

所以 assistant 层应该保持“被测 agent 适配层”，不拥有 workload、truth、review。

### 8. CLI 入口已经从旧统一入口迁走

`scripts/run_eval.py` 现在是 stub，实际入口是：

- `scripts/benchmark_build.py`
- `scripts/benchmark_replay.py`
- `scripts/eval_workload.py`
- `scripts/run_all.py`

`docs/ARCHITECTURE.md` 仍称 `scripts/run_eval.py` 是统一入口，这和代码事实不一致，后续应同步修正文档。

## 建议目标组织

### A. `core/`

保留：

- 基础 Pydantic/domain models
- `WorkloadBundle` 所需的跨阶段 schema 中足够稳定的部分，或移动到独立 schema 包后由 core/evaluation 共用
- 工具 schema/注册接口中与评测无关的通用部分
- 时间/坐标/车辆状态这类纯基础状态模型

不建议继续放：

- answer capture / benchmark truth 解析
- testchain runtime registry
- 评测会话推进状态
- 只服务 replay 的 user-sim truth hint 注入

### B. `evaluation/workload_build/`

建议承接：

- `workload_builder.py`
- `scheduler.py`
- `testcase_allocator.py`
- `agents/screenwriter.py`
- `agents/location_planner.py`
- `benchmark/time_planner.py`
- `testchain/answer_compiler.py`
- profile/world build glue
- benchmark answer bank 只作为 build-time input，不被 replay 直接读取

### C. `evaluation/runtime/`

建议承接：

- workload loader / runtime plan restore
- `EvaluationPipeline.run`
- session loop
- director 调用
- user-sim 调用
- tool runtime context 注入
- navigation runtime state restoration
- `AnswerStore` live/debug 兼容
- compiled spec 到 user-sim hint 的渲染

当前候选迁移来源：

- `evaluation/pipeline/orchestrator.py`
- `evaluation/pipeline/session_runner.py`
- `evaluation/pipeline/navigation_runtime.py`
- `evaluation/pipeline/answer_capture.py`
- `evaluation/agents/user.py`
- `evaluation/agents/director.py`

### D. `evaluation/tools/` 或 `runtime/tools/`

可以把“评测环境工具面”从 core 中拆出：

- `ToolRegistry` / `ALL_TOOLS`
- tool execution context
- vehicle/navigation/communication/world tool implementations
- 工具调用记录标准化

保留在 `core` 的只应是工具参数/结果 schema 或极薄接口。这样“工具是 agent 对外部世界的动作面”会更符合你的理解。

需要注意：Carmenta 当前直接从 `miletalk.core.tools` import `ALL_TOOLS`，外部 adapter 也依赖标准 tool call 名称。迁移要先提供兼容 re-export。

### E. `evaluation/review/` 或 `evaluation/judging/`

建议承接：

- `agents/reviewer.py`
- `scoring.py`
- truth resolver/rendering
- case score aggregation
- reviewer prompt 相关适配

`testchain/resolver.py` 现在同时做 compat registry、trigger 判定、truth rendering、topic lookup。后续可拆成：

- `runtime/bindings.py`
- `runtime/triggers.py`
- `truth/rendering.py`
- `truth/lookup.py`

## 建议迁移顺序

1. 先修文档事实：把 `run_eval.py` 统一入口说法改成 `run_all.py` + 独立脚本。
2. 新建或规划 `evaluation/workload_build`，把 build-only 模块迁进去，并保持旧 import re-export。
3. 新建或规划 `evaluation/runtime`，先搬 pipeline/session runner 的执行层，不改行为。
4. 把 `core/tools*` 拆成工具 schema 与 runtime tool implementations 两层，先保留 `miletalk.core.tools` 兼容导出。
5. 将 review/scoring/truth rendering 从 `agents/` 和 `testchain/resolver.py` 中拆出来。
6. 最后删除 compat 层：旧 `SessionTestBinding/TestCaseDefinition`、live `AnswerStore` benchmark 依赖、per-type answer YAML fallback。

## 风险与不确定项

- `AnswerStore` 仍参与 live 模式和部分 replay fallback，直接删除会破坏已有测试和 debug 路径。
- `testchain/resolver.py` 的 registry 是当前 `Script` 无嵌入 binding 后的运行时桥接，迁移前需要有明确替代。
- `core.tools` 被 Carmenta、Reviewer、Pipeline 同时使用，拆分时需要兼容导出，避免一次性大爆炸。
- `evaluation/agents/user.py` 和 `evaluation/agents/reviewer.py` 目前都是 LLM agent，名字上同属 agents，但职责一个是 simulation，一个是 judging；后续可以按 runtime/review 重新归类。

## 验证

本次是只读架构调研，未修改运行代码，未执行 pytest。依据来自代码阅读和现有测试文件。

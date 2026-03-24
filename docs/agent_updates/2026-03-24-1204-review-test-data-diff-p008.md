# Review Test Data And Diff For p008

## 任务摘要

- 请求：对当前 verify → recall 重构状态执行 `/review-test-data` 与 `/review-diff`。
- 重点上下文：
  - 用户认为 verify 与 recall 本质相同，但重构可能不彻底、不干净。
  - 审阅生成结果：`output/workloads/2026-03-24-11-46-48/`
  - 审阅当前 phase1 / phase2 相关 diff。

## 本次检查/涉及文件

- `output/workloads/2026-03-24-11-46-48/workload.json`
- `output/workloads/2026-03-24-11-46-48/script.log`
- `miletalk/evaluation/testcase_allocator.py`
- `miletalk/evaluation/testchain/answer_compiler.py`
- `miletalk/evaluation/agents/screenwriter.py`
- 以及 phase1 / phase2 已改文件的相关 diff

## 关键结论

- verify → recall 的重构**确实不彻底**：
  - `screenwriter` / stage 前缀 / assignment 侧仍主要按 `recall` 工作
  - `test_chains` 节点物化时又把 `:post_update_recall` / `:post_update2_recall` 映成 `stage="verify"`
  - 结果是「脚本层叫 recall、图层叫 verify、compiler 仍多按 recall 编译」的分裂语义
- 生成数据还存在一类更高优先级问题：`avoidance:` 题干在多处直接复述 `false_memory_description`，造成题目泄露。
- 我在检查中补了一个**最小修复**：procedural 的 post-update recall assignment 现在会保留 `trigger_mode="explicit"`，避免 screenwriter 契约把它误判成缺少 `procedural_recall_explicit:` 前缀的阶段。

## 已做验证

- 只读审阅：
  - 静态数据目录
  - `2026-03-24-11-46-48` workload/script
  - 当前 phase1 / phase2 diff
- 代码侧最小验证：
  - `PYTHONPATH=. pytest -q tests/evaluation/test_testcase_allocator.py`
- 复现命令：
  - `python scripts/run_eval.py benchmark-build --benchmark-profile p008 --profile smoke`
  - 修复后，原先的 Stage 3 前缀契约报错不再是首个失败点，但 benchmark-build 仍可能在 scheduler 的 weekday-template memory slot 分配处失败（独立问题）。

## Review-diff 结论

- 本轮 diff 中最值得继续追的不是单个 typo，而是 **verify / recall 的跨层语义不统一**：
  - allocator assignment
  - test_chains node stage
  - answer_compiler spec kind / base_spec_id
  - screenwriter 前缀契约
- 兼容壳本身不是当前最危险的问题；真正的风险是「同一语义在不同层用不同名字、不同 spec 规则表达」。

## 剩余风险 / 后续

- 高优先级：清理 avoidance 题干泄露。
- 高优先级：决定 post-update / second-round 节点在系统里到底统一叫 `verify` 还是 `recall`，并贯通 allocator / compiler / resolver / reviewer。
- 中优先级：检查 `answer_compiler` 对 `base_spec_id` / `update_spec_id` 的拼接是否会因 `test_id` 带后缀而错链。

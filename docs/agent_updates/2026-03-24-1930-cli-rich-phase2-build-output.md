# CLI Rich Phase 2 — workload_builder.py build-time 输出

**日期**: 2026-03-24 19:30
**状态**: 已完成
**前序**: `2026-03-24-1830-cli-rich-polish-handoff.md` Phase 2

---

## 改动文件

| 文件 | 改动 |
|------|------|
| `miletalk/evaluation/workload_builder.py` | 全面改造 build-time 输出，从裸 `print()` + ANSI 转义码迁移到 Rich |

## 改动要点

### 移除的旧机制

- `_c()` 模块级 helper（调用 `configs/display.py` 的 `colorize()`）
- `_print()` / `_print_raw()` 闭包（内联在 `build_workload` 中）
- Stage 3 循环内对 `ConsoleOutputFormatter.session_start()` 的调用

### 6 个改造区域

1. **Stage headers**（4 处 `====` 横幅） → `console.rule()` Rich Rule
2. **Day/Session skeleton 树** → Rich Tree（自动管理 `├─`/`└─`），提取为 `_print_skeleton_tree()` 函数
3. **Topic chains 列表** → Rich Table（类型着色 + 链路着色），提取为 `_print_allocator_results()` 函数
4. **Session-native test chains** → 独立 Rich Table，合入 `_print_allocator_results()`
5. **Stage 3 循环** → Rich Progress bar（SpinnerColumn + BarColumn + MofNComplete + TimeElapsed），每个 session 完成后打印 stage 描述
6. **Summary** → Rich Panel（两行统计摘要，bold 数字 + dim 标签）

### 结构改进

- 提取 `_print_skeleton_tree()` 和 `_print_allocator_results()` 为模块级函数，`build_workload()` 主体聚焦业务逻辑
- `enable_console` flag 保留，所有 Rich 输出均在 `if enable_console:` 守卫内
- Rich 组件 lazy import（仅在 `enable_console=True` 时 import）
- 新增 `finally` 块确保 Progress bar 被正确清理（包括异常和中断场景）
- `configs/display.py` 的 `colorize()` 未被修改（其他 9 个文件仍在使用）

## 验证

- Linter: 无错误
- Import chain: `from miletalk.evaluation.workload_builder import build_workload` 正常
- 测试:
  - `test_compiled_workload.py` — 23 passed
  - `test_benchmark_auditor.py` + `test_benchmark_answer_bank.py` — 48 passed
- CLI: `run_eval.py --help` 正常

## Review-diff 结论

- 文件 489 行，在阈值内
- 依赖方向正确 (`evaluation/` → `presentation/`)
- 无新模型引入
- `json` 和 `Path` import 未使用（预存问题，低优先级）
- 无高/中风险

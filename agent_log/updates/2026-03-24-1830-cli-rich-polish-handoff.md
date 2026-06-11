# CLI Rich Polish — Handoff

**分支**: `feat/cli-presentation-polish`（基于 `refactor/separate-pipeline-assistant` @ `177b3bf`）
**状态**: Phase 1 已完成，Phase 2 待做
**日期**: 2026-03-24 18:30

---

## 已完成 (Phase 1)

引入 Rich 库，改造了 **静态 CLI 输出**（命令运行完成后的 summary 类输出）。

### 改动文件

| 文件 | 改动 |
|------|------|
| `requirements.txt` | 新增 `rich>=13.0` |
| `miletalk/presentation/_console.py` | **新文件** — 共享 `Console()` 实例 |
| `scripts/run_eval.py` | 6 个 `cmd_*` 函数的 header 从裸 `print()` 改为 Rich Panel |
| `miletalk/presentation/workload_report.py` | `cli_summary()` 函数整体重写 (~220 行) |

### cli_summary() 重写要点

- **概览**: Rich Panel 展示文件/版本/用户档案
- **统计**: 横排数字卡片 (Days/Scripts/Chains/Specs 等)
- **分布**: Schedule 类型 + 能力维度用 Rich Table + 内嵌柱状图，并排展示 (Columns)
- **Test Chain 链路视图**: 每条 chain 一个独立 Panel，内含对齐 Table (Stage / # / Script / Topic)，底部显示预存答案预览
- **Script 列表**: 一个大 Rich Table，Day 切换时插入 section 分隔行，binding 信息分散到 Type/Scenario/Cap/Topics 列中用 dim 样式和 `└` 前缀区分

### 已验证

- 用多个现有 workload.json 验证过输出效果（有/无 test_chains、有/无 bindings、有/无 capability 标注）
- `run_eval.py --help` 正常
- import 链正常

---

## 待做 (Phase 2) — workload_builder.py build-time 输出优化

**目标文件**: `miletalk/evaluation/workload_builder.py`（`build_workload()` 函数）

这是 `benchmark-build` / `build-workload` **执行过程中** 的实时输出（Stage 1/2/3），当前全部用裸 `print()` + 手写 ANSI 转义码。

### 需要改的 6 个区域

#### 1. Stage headers (行 85-87, 182-184, 243-245, 323-325)

当前:
```
============================================================
  Stage 1: Session Scheduler
============================================================
```

建议改为 Rich Rule:
```python
console.rule("[bold]Stage 1: Session Scheduler[/]", style="blue")
```

#### 2. Day/Session skeleton 树 (行 103-177)

当前: `├─ s7   pre   送孩子上学 [送孩子上学]  → memory=Day 4 s15 (gap_days=1)`

建议改为 Rich Tree:
- 顶层节点: `Day 01 | Workday | 2024-06-17 (Mon)`
- 子节点: session 条目，类型着色，链接信息用 dim 样式
- Rich Tree 自动管理缩进，不需要手工 `├─` / `└─`

#### 3. Topic chains 列表 (行 203-219)

当前: `[preference  ] pref_setup_water_brand   setup=s19 → recall=s34 → update=s37 → recall=s39`

建议改为 Rich Table:
| 类型 | Topic ID | 链路 |
|------|----------|------|
| preference | pref_setup_water_brand | setup=s19 → recall=s34 → update=s37 → recall=s39 |

链路中的 setup/recall/update 用不同颜色标记。

#### 4. Session-native test chains (行 221-238)

当前: `[navigation_recall   ] trigger=s40`

合并到上面 Topic chains 的 Table 下面（加一个 section 分隔），或做一个独立小 Table。

#### 5. Stage 3 循环 (行 247-314)

当前逐个打印 session header + stages 列表，没有整体进度感。

建议:
- 加 Rich Progress bar 或 counter: `[5/40] Session #5 — 送孩子上学`
- 每个 session 的 stages 列表保留但缩进到 progress 下方

#### 6. Summary (行 319-342)

当前同样用 `====` 分隔。

建议改为 Rich Panel，类似 Phase 1 中 cmd_* 的风格。

### 注意事项

- `_c()` 和 `_print()` / `_print_raw()` 是局部 helper，用了 `miletalk/configs/display.py` 的 ANSI `colorize()`。改完后这些 helper 可以直接替换为 `console.print()` + Rich markup
- `enable_console` flag 要保留——当 `enable_console=False` 时不输出任何内容
- 共享 Console 实例已在 `miletalk/presentation/_console.py` 中创建，直接 import 使用
- Stage 3 的循环里有 LLM 调用（screenwriter），是真正的长耗时操作，Progress bar 最有价值
- `configs/display.py` 的 `colorize()` 函数在其他地方还有使用，不要删除

### 依赖关系

Phase 2 改动完全在 `workload_builder.py` 一个文件内，不影响 Phase 1 的改动。

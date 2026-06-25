# output_patches 旧兼容 API 清理

## 任务摘要

- 接收到的任务：清理 `miletalk/core/output_patches.py` 中未被引用的旧兼容 API，保留活跃的 `fix_json_output` JSON 修复链，并同步 `__all__` 与相关测试。
- 最终实现的结果：删除未被外部引用的 `validate_and_fix_json`、旧 alias 和 no-op lambda，只保留当前被 LLM agent 使用的修复入口与内部 helper；新增 core 单元测试锁定主链行为和旧 API 删除状态。

## 承接关系

- 无 `agent_log/updates/` 中的前序 handoff。
- 本任务承接调研记录：`agent_log/discovery/2026-06-24-1658-core-and-frozen-workload-redundancy.md` 第 11 项。
- 本记录补充的是实际代码清理、验证结果和后续接手提示。

## 前续实现工作

- 读取 `AGENTS.md`、`docs/README.md`、`docs/AGENT_WORKFLOW.md` 和 `./.cursor/skills/explore-codebase/SKILL.md`。
- 执行 `rg` 确认生产代码只导入 `fix_json_output`；旧兼容名只在 `output_patches.py` 自身定义和导出。
- 确认当前工作树存在大量无关本地改动，本次只修改 `miletalk/core/output_patches.py`、新增 `tests/core/test_output_patches.py`，并维护本任务日志。

## 借鉴的调研成果

- 借鉴 `agent_log/discovery/2026-06-24-1658-core-and-frozen-workload-redundancy.md` 的结论：`validate_and_fix_json()` 无外部调用；`fix_quotes_in_json_values`、`fix_chinese_quotes_in_json`、`fix_invalid_escape_sequences`、`fix_unescaped_quotes_in_json` 属于未使用兼容旧 API。

## 修改计划

1. 保留 `fix_json_output()` 及其修复链 helper。
2. 删除未引用旧 API 定义。
3. 同步收窄 `__all__`。
4. 增加最近测试覆盖现有主链行为和旧 API 移除。
5. 运行最小 pytest / import / 编译验证。

## 修改的具体内容

- `miletalk/core/output_patches.py`
  - 删除 `validate_and_fix_json()`。
  - 删除旧兼容 alias：`fix_quotes_in_json_values`、`fix_chinese_quotes_in_json`。
  - 删除旧 no-op lambda：`fix_invalid_escape_sequences`、`fix_unescaped_quotes_in_json`。
  - 移除不再使用的 `typing.Any` / `Dict` import。
  - 更新 `__all__`，只导出 `extract_json_from_text`、`fix_json_markdown_wrapper`、`fix_missing_comma`、`normalize_quotes_in_string_values`、`fix_json_output`。
- `tests/core/test_output_patches.py`
  - 新增 `fix_json_output` 对 AIMessage-like content、markdown wrapper、混合文本 JSON 提取、缺逗号修复的回归测试。
  - 新增旧 API 不再导出且模块上不存在的负向断言。

## 验证方式

- `python - <<'PY' ... from miletalk.core.output_patches import fix_json_output ... PY`
- `pytest -q tests/core/test_output_patches.py`
- `python - <<'PY' ... from miletalk.core.output_patches import * ... PY`
- `python -m py_compile miletalk/core/output_patches.py tests/core/test_output_patches.py`
- `rg -n "fix_quotes_in_json_values|fix_chinese_quotes_in_json|fix_invalid_escape_sequences|fix_unescaped_quotes_in_json|validate_and_fix_json" . -g '!agent_log/discovery/2026-06-24-1658-core-and-frozen-workload-redundancy.md'`

## 验证或测试结果

- import smoke 通过，`fix_json_output('{"ok": true}')` 返回原 JSON，`__all__` 只包含当前公共 API。
- `pytest -q tests/core/test_output_patches.py`：`4 passed in 0.01s`。
- wildcard import smoke 通过，只导入当前五个公共 helper / 主入口。
- `py_compile` 通过。
- 旧 API 引用检查通过；除新增测试中的负向断言外，未发现活跃代码引用被删名称。

## review-diff 结论

- 已按 `./.cursor/skills/review-diff/SKILL.md` 检查当前 diff。
- 文件长度：`output_patches.py` 301 行，新增测试 47 行，均低于 600 行阈值。
- 耦合：改动只收窄 core 工具模块导出，没有新增跨层依赖。
- 模型：未新增 dataclass / Pydantic / TypedDict。
- 冗余：本次删除的兼容 shim 已由 `rg` 证明无外部调用；建议动作为 Delete，已执行。
- 重复实现：新增测试未引入生产逻辑重复。

## 剩余风险或未完成项

- 如果仓库外部脚本直接导入这些旧名称，会在升级后失败；仓库内未发现这类调用。
- 本次未跑全量测试，原因是改动范围限定在单个 core helper 的导出清理，已跑最近单元测试和 import/compile smoke。
- `normalize_quotes_in_string_values` 的内部修复策略没有重写；本任务只清理旧 API。

## 下一位接手人建议顺序

1. 先读 `miletalk/core/output_patches.py` 和 `tests/core/test_output_patches.py`。
2. 第一条验证命令跑 `pytest -q tests/core/test_output_patches.py`。
3. 如果继续清理 core 冗余，再读 `agent_log/discovery/2026-06-24-1658-core-and-frozen-workload-redundancy.md`。
4. 不要把当前工作树里 `.env`、benchmark 数据、CLI 脚本和 discovery 记录等无关改动当成本任务结果。

r"""验证 build console 的 stage 前缀上色（含 avoidance 这种无 _subtype 的前缀）。

display 用 _highlight_stage_desc 给 test-chain 前缀着色。avoidance 的前缀是光秃秃的
`avoidance:`（没有 category_subtype 结构），曾因正则要求 `_\w+` 后缀而漏色。
本测试锁定所有 6 类前缀都能被识别并套上对应颜色样式。
"""
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from miletalk.evaluation.workload_build.build_console import (
    _highlight_stage_desc,
    _PREFIX_STYLES,
)


def test_avoidance_prefix_gets_colored():
    # avoidance 前缀无 _subtype，必须也能被识别上色
    out = _highlight_stage_desc("avoidance: You casually bring up an old topic.")
    assert _PREFIX_STYLES["avoidance"] in out, f"avoidance 未上色: {out}"
    assert "avoidance:" in out


def test_subtyped_prefixes_still_colored():
    cases = {
        "preference_recall: foo": "preference",
        "procedural_setup: foo": "procedural",
        "schedule_setup: foo": "schedule",
        "navigation_recall: foo": "navigation",
        "reasoning_recall: foo": "reasoning",
    }
    for desc, category in cases.items():
        out = _highlight_stage_desc(desc)
        assert _PREFIX_STYLES[category] in out, f"{category} 未上色: {out}"


def test_plain_line_not_colored_with_prefix_style():
    # 普通对话行不该被套任何前缀色（只做 escape）
    out = _highlight_stage_desc("You chat with Mibi about Pets.")
    for style in _PREFIX_STYLES.values():
        assert style not in out, f"普通行被误上色 {style}: {out}"

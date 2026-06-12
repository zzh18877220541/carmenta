"""
Workload HTML Report Generator

将 workload.json 转换为可审阅的单文件 HTML 报告。
展示：元信息、用户档案、每个 script 的 schedule/stages/topics/case_metadata、
ground truth 答案、导航事实和 world fixtures 统计。
"""
from __future__ import annotations

import json
from datetime import datetime
from html import escape
from pathlib import Path
from typing import Any, Dict, List, Optional


SCHEDULE_TYPE_LABELS = {
    "standard": ("Standard", "#3b82f6"),
    "memory": ("Memory", "#8b5cf6"),
    "pre": ("Pre", "#f59e0b"),
    "navigation": ("Navigation", "#10b981"),
    "avoidance": ("Avoidance", "#ef4444"),
    "preference_reasoning": ("Preference Reasoning", "#ec4899"),
}

CAPABILITY_LABELS = {
    "C1": "精准检索",
    "C2": "时间与状态推理",
    "C3": "更新与版本管理",
    "C4": "归纳与抽象推理",
    "C5": "程序性学习",
    "C6": "主动服务",
    "C7": "校准与幻觉抵抗",
}

BINDING_ROLE_LABELS = {
    "setup": "Setup",
    "gap": "Gap",
    "trigger": "Trigger",
}

SPEC_KIND_LABELS = {
    "schedule": "日程",
    "preference": "偏好",
    "procedural": "程序性",
    "memory_update": "记忆更新",
    "memory_verify": "更新验证",
    "avoidance": "幻觉抵抗",
    "reasoning": "偏好推理",
    "navigation": "导航回忆",
}

DAY_TYPE_LABELS = {
    "workday": "Workday",
    "weekend": "Weekend",
}

SLOT_TAG_LABELS = {
    "first_session": "首次对话",
    "workday_school_dropoff": "送孩子上学",
    "workday_commute_outbound": "上班通勤",
    "workday_optional_day": "白天可选",
    "workday_school_pickup": "接孩子放学",
    "workday_commute_return": "下班回家",
    "workday_optional_night": "夜间可选",
    "weekend_optional_day": "周末白天",
    "weekend_optional_evening": "周末晚上",
}


def _esc(text: Any) -> str:
    return escape(str(text)) if text else ""


def _badge(text: str, color: str) -> str:
    return (
        f'<span style="display:inline-block;padding:2px 8px;border-radius:4px;'
        f'font-size:12px;font-weight:600;color:#fff;background:{color}">'
        f'{_esc(text)}</span>'
    )


def _template_context(script_json: Dict[str, Any]) -> Dict[str, Any]:
    return (script_json.get("schedule", {}) or {}).get("template_context", {}) or {}


def _template_brief(ctx: Dict[str, Any]) -> str:
    if not ctx:
        return ""
    day_index = int(ctx.get("day_index", 0) or 0)
    day_type = DAY_TYPE_LABELS.get(ctx.get("day_type", ""), ctx.get("day_type", ""))
    slot_tag = SLOT_TAG_LABELS.get(ctx.get("slot_tag", ""), ctx.get("slot_tag", ""))
    parts = []
    if day_index:
        parts.append(f"D{day_index:02d}")
    if day_type:
        parts.append(day_type)
    if slot_tag:
        parts.append(slot_tag)
    return " / ".join(parts)


def _resolve_reasoning_evidence_previews(
    spec: dict,
    spec_by_id: Optional[Dict[str, Dict[str, Any]]] = None,
) -> List[str]:
    evidence_previews: List[str] = []
    evidence_spec_ids = spec.get("evidence_spec_ids") or spec.get("sub_spec_ids") or []
    if spec_by_id:
        for spec_id in evidence_spec_ids:
            evidence_spec = spec_by_id.get(spec_id)
            if not evidence_spec:
                continue
            preview = evidence_spec.get("canonical_value") or evidence_spec.get("topic_id") or spec_id
            evidence_previews.append(str(preview))
    if evidence_previews:
        return evidence_previews
    return [str(item) for item in (spec.get("evidence_ids") or spec.get("selected_topic_ids") or [])]


def _render_spec_preview_cli(
    spec: dict,
    spec_by_id: Optional[Dict[str, Dict[str, Any]]] = None,
) -> str:
    """将 CompiledAnswerSpec dict 渲染为 CLI 单行预览文字。"""
    kind = spec.get("kind", "")
    if kind == "schedule":
        slots = spec.get("canonical_slots") or {}
        desc = (spec.get("event_description") or "")[:20]
        event_time = (spec.get("event_time") or "")[:10]
        slot_parts = [f"{k}:{v}" for k, v in list(slots.items())[:3] if v]
        parts = (([desc] if desc else []) + ([f"时间:{event_time}"] if event_time else []) + slot_parts)
        return " | ".join(parts) if parts else "(无候选值)"
    if kind == "preference":
        val = spec.get("canonical_value") or ""
        topic = spec.get("topic_id", "")
        stage = spec.get("lifecycle_stage", "setup")
        return f"[{stage}] {topic}: {val}" if val else f"[{stage}] {topic} (无候选值)"
    if kind == "procedural":
        steps = spec.get("canonical_steps") or []
        topic = spec.get("topic_id", "")
        stage = spec.get("lifecycle_stage", "setup")
        steps_str = " → ".join(steps[:3]) + ("…" if len(steps) > 3 else "")
        return f"[{stage}] {topic}: {steps_str}" if steps else f"[{stage}] {topic} (无候选步骤)"
    if kind == "avoidance":
        fmd = spec.get("false_memory_description") or ""
        return f"虚假记忆: 「{fmd[:40]}」"
    if kind == "reasoning":
        domain_name = spec.get("domain_name") or spec.get("domain_id") or "某个方面"
        label_name = spec.get("label_name") or spec.get("expected_super_category") or ""
        evidence = _resolve_reasoning_evidence_previews(spec, spec_by_id)
        if evidence:
            evidence_str = " / ".join(evidence[:2]) + ("…" if len(evidence) > 2 else "")
            return f"{domain_name}: 「{label_name}」 | 线索: {evidence_str}"
        return f"{domain_name}: 「{label_name}」"
    if kind == "navigation":
        dest = spec.get("destination") or ""
        time_expr = spec.get("user_time_expression") or ""
        correct = spec.get("correct", True)
        mark = "✓" if correct else "✗"
        return f"「{dest}」用户说:「{time_expr}」{mark}"
    if kind == "memory_update":
        nv = spec.get("new_canonical_value") or ""
        ns = spec.get("new_canonical_steps") or []
        topic = spec.get("topic_id", "")
        if nv:
            return f"更新「{topic}」→ {nv}"
        if ns:
            return f"更新「{topic}」→ " + " → ".join(ns[:2])
        return f"更新「{topic}」"
    if kind == "memory_verify":
        topic = spec.get("topic_id", "")
        mode = spec.get("verify_mode", "u1")
        return f"验证「{topic}」[{mode}]"
    return f"({kind})"


def _render_spec_html_rows(
    spec: dict,
    spec_by_id: Optional[Dict[str, Dict[str, Any]]] = None,
) -> str:
    """将 CompiledAnswerSpec dict 渲染为 HTML 表格行（用于嵌入 <table>）。"""
    kind = spec.get("kind", "")
    rows: List[str] = []

    def row(label: str, val: Any) -> str:
        return f'<tr><td style="width:130px;color:var(--muted)">{_esc(label)}</td><td>{_esc(val)}</td></tr>'

    rows.append(row("kind", SPEC_KIND_LABELS.get(kind, kind)))
    rows.append(row("test_id", (spec.get("test_id") or "")[:40]))

    if kind == "schedule":
        slots = spec.get("canonical_slots") or {}
        desc = spec.get("event_description") or ""
        event_time = spec.get("event_time") or ""
        if desc:
            rows.append(row("事件描述", desc))
        if event_time:
            rows.append(row("事件时间", event_time[:19]))
        for k, v in slots.items():
            rows.append(row(k, v))
        hints = spec.get("render_constraints") or []
        if hints:
            rows.append(row("渲染约束", " | ".join(hints)))

    elif kind == "preference":
        rows.append(row("话题 ID", spec.get("topic_id", "")))
        rows.append(row("生命周期", spec.get("lifecycle_stage", "")))
        val = spec.get("canonical_value") or ""
        rows.append(row("候选值", val if val else "（未填充）"))
        hints = spec.get("render_hints") or []
        if hints:
            rows.append(row("渲染提示", " | ".join(hints)))

    elif kind == "procedural":
        rows.append(row("话题 ID", spec.get("topic_id", "")))
        rows.append(row("生命周期", spec.get("lifecycle_stage", "")))
        steps = spec.get("canonical_steps") or []
        rows.append(row("操作步骤", " → ".join(steps) if steps else "（未填充）"))
        hints = spec.get("render_hints") or []
        if hints:
            rows.append(row("渲染提示", " | ".join(hints)))

    elif kind == "memory_update":
        rows.append(row("话题 ID", spec.get("topic_id", "")))
        rows.append(row("更新类型", spec.get("update_category", "")))
        nv = spec.get("new_canonical_value") or ""
        ns = spec.get("new_canonical_steps") or []
        if nv:
            rows.append(row("新偏好值", nv))
        if ns:
            rows.append(row("新操作步骤", " → ".join(ns)))
        rows.append(row("base_spec_id", (spec.get("base_spec_id") or "")[:36]))

    elif kind == "memory_verify":
        rows.append(row("话题 ID", spec.get("topic_id", "")))
        rows.append(row("更新类型", spec.get("update_category", "")))
        rows.append(row("验证模式", spec.get("verify_mode", "u1")))
        rows.append(row("update_spec_id", (spec.get("update_spec_id") or "")[:36]))

    elif kind == "avoidance":
        rows.append(row("虚假记忆描述", spec.get("false_memory_description", "")))
        rows.append(row("虚假记忆类别", spec.get("false_memory_category", "")))
        rows.append(row("期望行为", spec.get("expected_behavior", "refuse")))

    elif kind == "reasoning":
        rows.append(row("domain", spec.get("domain_name") or spec.get("domain_id", "")))
        rows.append(row("label", spec.get("label_name") or spec.get("expected_super_category", "")))
        if spec.get("label_id"):
            rows.append(row("label_id", spec.get("label_id", "")))
        evidence_ids = spec.get("evidence_ids") or spec.get("selected_topic_ids") or []
        rows.append(row("evidence IDs", ", ".join(evidence_ids)))
        evidence_previews = _resolve_reasoning_evidence_previews(spec, spec_by_id)
        if evidence_previews:
            rows.append(row("evidence 线索", " | ".join(evidence_previews)))

    elif kind == "navigation":
        rows.append(row("目的地", spec.get("destination", "")))
        rows.append(row("用户时间表达", spec.get("user_time_expression", "")))
        rows.append(row("时间是否正确", "✓ 正确" if spec.get("correct", True) else "✗ 错误"))
        actual = spec.get("actual_time_expression") or ""
        if actual:
            rows.append(row("实际时间表达", actual))

    return "\n".join(rows)


def _chain_nodes(chain: Dict[str, Any]) -> List[Dict[str, Any]]:
    return list(chain.get("nodes") or [])


def _chain_nodes_by_stage(chain: Dict[str, Any], *stages: str) -> List[Dict[str, Any]]:
    wanted = set(stages)
    return [node for node in _chain_nodes(chain) if node.get("stage") in wanted]


def _chain_preview_stage_order(case_type: str) -> tuple[str, ...]:
    if case_type == "procedural_recall_implicit":
        return ("implicit_recall", "recall", "verify", "update", "setup")
    if case_type.endswith("_update"):
        return ("verify", "recall", "implicit_recall", "update", "setup")
    return ("recall", "implicit_recall", "verify", "update", "setup")


def _fallback_chain_preview_spec(
    case_type: str,
    candidates: List[Dict[str, Any]],
) -> Optional[Dict[str, Any]]:
    if not candidates:
        return None

    if case_type == "reasoning":
        reasoning_spec = next((spec for spec in candidates if spec.get("kind") == "reasoning"), None)
        if reasoning_spec is not None:
            return reasoning_spec

    if case_type.endswith("_update"):
        for kind in ("memory_verify", "memory_update", "preference", "procedural"):
            matched = next((spec for spec in candidates if spec.get("kind") == kind), None)
            if matched is not None:
                return matched

    return candidates[0]


def _select_chain_preview_spec(
    chain: Dict[str, Any],
    spec_by_id: Dict[str, Dict[str, Any]],
    specs_by_test_id: Dict[str, List[Dict[str, Any]]],
) -> Optional[Dict[str, Any]]:
    case_type = chain.get("case_type", "")
    for stage in _chain_preview_stage_order(case_type):
        for node in _chain_nodes(chain):
            if node.get("stage") != stage:
                continue
            spec_id = node.get("answer_spec_id")
            if spec_id and spec_id in spec_by_id:
                return spec_by_id[spec_id]

    return _fallback_chain_preview_spec(
        case_type,
        specs_by_test_id.get(chain.get("test_id", ""), []),
    )


def _chain_topic_ids(chain: Dict[str, Any]) -> List[str]:
    seen: List[str] = []
    for node in _chain_nodes(chain):
        tid = node.get("topic_id")
        if tid and tid not in seen:
            seen.append(tid)
    return seen


def _chain_session_ids(chain: Dict[str, Any]) -> List[int]:
    seen: List[int] = []
    for node in _chain_nodes(chain):
        sid = node.get("session_id")
        if isinstance(sid, int) and sid not in seen:
            seen.append(sid)
    return seen


def generate_workload_html(bundle_data: Dict[str, Any], source_path: str = "") -> str:
    meta = bundle_data.get("metadata", {})
    config = meta.get("config", {})
    profile = bundle_data.get("user_profile", {})
    scripts = bundle_data.get("scripts", [])
    test_chains = bundle_data.get("test_chains", [])
    nav_facts = bundle_data.get("navigation_facts", [])
    world_fixtures = bundle_data.get("world_fixtures", [])
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    type_counts: Dict[str, int] = {}
    cap_counts: Dict[str, int] = {}
    for entry in scripts:
        sj = entry.get("script_json", {})
        st = sj.get("schedule", {}).get("schedule_type", "unknown")
        type_counts[st] = type_counts.get(st, 0) + 1
        cm = sj.get("case_metadata") or {}
        cap = cm.get("primary_capability", "")
        if cap:
            cap_counts[cap] = cap_counts.get(cap, 0) + 1

    answer_specs = bundle_data.get("answer_specs", []) or []
    spec_by_answer_spec_id = {
        spec.get("answer_spec_id", ""): spec
        for spec in answer_specs
        if spec.get("answer_spec_id", "")
    }
    total_fixtures = sum(len(swf.get("fixtures", [])) for swf in world_fixtures)
    template_scripts = []
    day_groups: Dict[int, List[Dict[str, Any]]] = {}
    slot_counts: Dict[str, int] = {}
    day_type_counts: Dict[str, int] = {}
    for entry in scripts:
        sj = entry.get("script_json", {})
        ctx = _template_context(sj)
        if not ctx:
            continue
        template_scripts.append(entry)
        day_index = int(ctx.get("day_index", 0) or 0)
        day_groups.setdefault(day_index, []).append(entry)
        slot_tag = ctx.get("slot_tag", "")
        day_type = ctx.get("day_type", "")
        if slot_tag:
            slot_counts[slot_tag] = slot_counts.get(slot_tag, 0) + 1
        if day_type:
            day_type_counts[day_type] = day_type_counts.get(day_type, 0) + 1

    parts: List[str] = []

    # ==================== Header ====================
    parts.append(f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Workload Report</title>
<style>
:root {{
  --bg: #f8fafc; --card: #fff; --text: #1e293b; --muted: #64748b;
  --border: #e2e8f0; --accent: #3b82f6; --accent-light: #eff6ff;
}}
@media (prefers-color-scheme: dark) {{
  :root {{
    --bg: #0f172a; --card: #1e293b; --text: #e2e8f0; --muted: #94a3b8;
    --border: #334155; --accent: #60a5fa; --accent-light: #1e3a5f;
  }}
}}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  background: var(--bg); color: var(--text); line-height: 1.6; padding: 24px; max-width: 1200px; margin: 0 auto; }}
h1 {{ font-size: 28px; margin-bottom: 8px; }}
h2 {{ font-size: 20px; margin: 32px 0 12px; border-bottom: 2px solid var(--accent); padding-bottom: 6px; }}
h3 {{ font-size: 16px; margin: 16px 0 8px; }}
.card {{ background: var(--card); border: 1px solid var(--border); border-radius: 8px; padding: 16px; margin-bottom: 12px; }}
.card-header {{ display: flex; align-items: center; gap: 8px; margin-bottom: 8px; flex-wrap: wrap; }}
.meta {{ color: var(--muted); font-size: 13px; }}
table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
th, td {{ padding: 6px 10px; border-bottom: 1px solid var(--border); text-align: left; }}
th {{ font-weight: 600; background: var(--accent-light); }}
.stage {{ background: var(--accent-light); border-left: 3px solid var(--accent); padding: 8px 12px; margin: 4px 0; border-radius: 0 4px 4px 0; font-size: 13px; }}
.stage-user {{ border-left-color: #10b981; }}
.topics {{ display: flex; gap: 4px; flex-wrap: wrap; }}
.topic-tag {{ display: inline-block; padding: 1px 6px; border-radius: 3px; font-size: 11px; background: var(--border); }}
details {{ margin: 4px 0; }}
summary {{ cursor: pointer; font-weight: 500; font-size: 14px; color: var(--accent); }}
.stats-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(180px, 1fr)); gap: 12px; }}
.stat-box {{ background: var(--card); border: 1px solid var(--border); border-radius: 8px; padding: 12px; text-align: center; }}
.stat-value {{ font-size: 28px; font-weight: 700; color: var(--accent); }}
.stat-label {{ font-size: 12px; color: var(--muted); margin-top: 2px; }}
pre {{ background: var(--accent-light); padding: 8px; border-radius: 4px; overflow-x: auto; font-size: 12px; white-space: pre-wrap; }}
</style>
</head>
<body>
<h1>Workload Report</h1>
<p class="meta">生成时间: {generated_at} | 源文件: {_esc(source_path)}</p>
""")

    # ==================== Overview Stats ====================
    parts.append('<h2>概览</h2><div class="stats-grid">')
    stats = [
        (str(config.get("day_count", 0) or len(day_groups)), "Days"),
        (str(len(scripts)), "Scripts"),
        (str(len(test_chains)), "Test Chains"),
        (str(len(answer_specs)), "Answer Specs"),
        (str(len(set(type_counts.keys()))), "Schedule 类型"),
        (str(len(cap_counts)), "能力维度"),
        (str(len(nav_facts)), "Canonical Nav Facts"),
        (str(total_fixtures), "World Fixtures"),
    ]
    for val, label in stats:
        parts.append(f'<div class="stat-box"><div class="stat-value">{val}</div><div class="stat-label">{label}</div></div>')
    parts.append('</div>')

    # ==================== Metadata ====================
    parts.append('<h2>元信息</h2><div class="card"><table>')
    meta_rows = [
        ("格式版本", meta.get("format_version", "")),
        ("创建时间", meta.get("created_at", "")),
        ("语言", meta.get("language", "")),
        ("描述", meta.get("description", "")),
        ("随机种子", meta.get("seed", "未设置")),
        ("布局", config.get("schedule_layout", "")),
        ("天数", config.get("day_count", "")),
        ("会话数", config.get("session_count", "") or config.get("number_of_groups", "")),
        ("Memory 组数", config.get("memory_count", "")),
        ("Navigation 数", config.get("navigation_count", "")),
        ("Memory Gap(day)", config.get("memory_gap_day_range", "")),
        ("Memory 比例", config.get("memory_ratio", "")),
        ("Navigation 比例", config.get("navigation_ratio", "")),
        ("Avoidance 比例", config.get("avoidance_ratio", "")),
        ("Pref. Reasoning 比例", config.get("preference_reasoning_ratio", "")),
        ("Insert 范围", config.get("insert_range", "")),
    ]
    for label, val in meta_rows:
        parts.append(f'<tr><th style="width:200px">{label}</th><td>{_esc(val)}</td></tr>')
    parts.append('</table></div>')

    # ==================== User Profile ====================
    parts.append('<h2>用户档案</h2><div class="card"><table>')
    profile_rows = [
        ("姓名", profile.get("name")),
        ("性别", profile.get("gender")),
        ("年龄", profile.get("age")),
        ("城市", profile.get("city")),
        ("家庭住址", profile.get("home_address")),
        ("工作地址", profile.get("work_address")),
        ("老家", f'{profile.get("hometown_city", "")} {profile.get("hometown_address", "")}'),
        ("孩子", f'{profile.get("child_name", "")} ({profile.get("child_age", "")}岁) {profile.get("child_school_type", "")}'),
        ("车型", profile.get("car_model")),
        ("车牌", profile.get("plate_number")),
        ("音乐偏好", profile.get("music_preference")),
        ("驾驶风格", profile.get("driving_style")),
    ]
    for label, val in profile_rows:
        if val and str(val).strip() and str(val).strip() != "(岁)":
            parts.append(f'<tr><th style="width:120px">{label}</th><td>{_esc(val)}</td></tr>')
    parts.append('</table></div>')

    # ==================== Schedule Type Distribution ====================
    parts.append('<h2>Schedule 类型分布</h2><div class="card"><table>')
    parts.append('<tr><th>类型</th><th>数量</th><th>占比</th></tr>')
    for st in sorted(type_counts, key=lambda x: type_counts[x], reverse=True):
        label, color = SCHEDULE_TYPE_LABELS.get(st, (st, "#6b7280"))
        pct = f"{type_counts[st] / len(scripts) * 100:.0f}%" if scripts else "0%"
        parts.append(f'<tr><td>{_badge(label, color)}</td><td>{type_counts[st]}</td><td>{pct}</td></tr>')
    parts.append('</table></div>')

    if cap_counts:
        parts.append('<h2>能力维度分布</h2><div class="card"><table>')
        parts.append('<tr><th>能力</th><th>名称</th><th>数量</th></tr>')
        for cap in sorted(cap_counts):
            parts.append(f'<tr><td><b>{cap}</b></td><td>{CAPABILITY_LABELS.get(cap, "")}</td><td>{cap_counts[cap]}</td></tr>')
        parts.append('</table></div>')

    if day_groups:
        parts.append('<h2>模板调度视图</h2>')
        parts.append('<div class="card"><table>')
        parts.append('<tr><th>维度</th><th>统计</th></tr>')
        day_summary = ", ".join(
            f"{DAY_TYPE_LABELS.get(k, k)}={v}" for k, v in sorted(day_type_counts.items())
        )
        slot_summary = ", ".join(
            f"{SLOT_TAG_LABELS.get(k, k)}={v}" for k, v in sorted(slot_counts.items())
        )
        parts.append(f'<tr><th style="width:160px">工作日/周末</th><td>{_esc(day_summary)}</td></tr>')
        parts.append(f'<tr><th style="width:160px">Slot 分布</th><td>{_esc(slot_summary)}</td></tr>')
        parts.append('</table></div>')

        for day_index in sorted(day_groups):
            entries = sorted(day_groups[day_index], key=lambda e: e.get("session_id", 0))
            ctx = _template_context(entries[0].get("script_json", {}))
            calendar_date = ctx.get("calendar_date", "")
            day_type = DAY_TYPE_LABELS.get(ctx.get("day_type", ""), ctx.get("day_type", ""))
            parts.append(
                f'<details><summary>Day {day_index:02d} | {_esc(day_type)} | {_esc(calendar_date)} '
                f'({len(entries)} sessions)</summary>'
            )
            for entry in entries:
                sid = entry.get("session_id", "?")
                sj = entry.get("script_json", {})
                sched = sj.get("schedule", {})
                slot_ctx = _template_context(sj)
                slot_tag = slot_ctx.get("slot_tag", "")
                scenario_name = sched.get("scenario", {}).get("name", "?")
                schedule_type = sched.get("schedule_type", "?")
                extra = ""
                if schedule_type == "pre":
                    extra = f' gap_days={_esc(sched.get("gap_days", ""))}'
                elif schedule_type == "navigation":
                    extra = f' min_days_before={_esc(sched.get("scenario", {}).get("min_days_before", ""))}'
                parts.append(
                    f'<div class="stage"><b>#{sid}</b> {_esc(schedule_type)} · {_esc(scenario_name)} '
                    f'<span class="meta">[{_esc(SLOT_TAG_LABELS.get(slot_tag, slot_tag))}]{extra}</span></div>'
                )
            parts.append('</details>')

    if test_chains and day_groups:
        session_index = {
            entry.get("session_id"): entry.get("script_json", {})
            for entry in scripts
        }
        spec_by_test_id = {
            spec.get("test_id", ""): spec
            for spec in answer_specs
            if spec.get("test_id", "")
        }
        relation_rows: List[str] = []
        for chain in test_chains:
            case_type = chain.get("case_type", "")
            nodes = _chain_nodes(chain)
            setup_nodes = _chain_nodes_by_stage(chain, "setup")
            trigger_nodes = _chain_nodes_by_stage(chain, "recall", "implicit_recall", "verify")
            trigger_sid = trigger_nodes[-1].get("session_id") if trigger_nodes else None
            trigger_ctx = _template_context(session_index.get(trigger_sid, {}))
            if case_type == "schedule_recall" and setup_nodes and trigger_ctx:
                pre_sid = setup_nodes[0].get("session_id")
                pre_ctx = _template_context(session_index.get(pre_sid, {}))
                if pre_ctx:
                    relation_rows.append(
                        "<tr>"
                        f"<td>schedule_recall</td>"
                        f"<td><a href=\"#script-{pre_sid}\" style=\"color:var(--accent)\">#{pre_sid}</a></td>"
                        f"<td>{_esc(_template_brief(pre_ctx))}</td>"
                        f"<td><a href=\"#script-{trigger_sid}\" style=\"color:var(--accent)\">#{trigger_sid}</a></td>"
                        f"<td>{_esc(_template_brief(trigger_ctx))}</td>"
                        f"<td>{int(trigger_ctx.get('day_index', 0) or 0) - int(pre_ctx.get('day_index', 0) or 0)}</td>"
                        "</tr>"
                    )
            elif case_type == "navigation_recall" and trigger_ctx:
                spec = spec_by_test_id.get(chain.get("test_id", ""))
                relation_rows.append(
                    "<tr>"
                    f"<td>navigation_recall</td>"
                    f"<td>-</td>"
                    f"<td>-</td>"
                    f"<td><a href=\"#script-{trigger_sid}\" style=\"color:var(--accent)\">#{trigger_sid}</a></td>"
                    f"<td>{_esc(_template_brief(trigger_ctx))}</td>"
                    f"<td>{_esc((spec or {}).get('user_time_expression', ''))}</td>"
                    "</tr>"
                )
        if relation_rows:
            parts.append('<h2>跨天关系</h2><div class="card"><table>')
            parts.append('<tr><th>类型</th><th>Setup</th><th>Setup Day</th><th>Trigger</th><th>Trigger Day</th><th>关系</th></tr>')
            parts.extend(relation_rows)
            parts.append('</table></div>')

    if test_chains:
        parts.append(f'<h2>Test Chains ({len(test_chains)})</h2><div class="card"><table>')
        parts.append('<tr><th>Test ID</th><th>Case Type</th><th>Nodes</th><th>Sessions</th><th>Topic IDs</th></tr>')
        for chain in test_chains:
            node_count = len(_chain_nodes(chain))
            session_str = ", ".join(str(v) for v in _chain_session_ids(chain))
            topic_str = ", ".join(_chain_topic_ids(chain))
            parts.append(
                '<tr>'
                f'<td>{_esc(chain.get("test_id", ""))}</td>'
                f'<td>{_esc(chain.get("case_type", ""))}</td>'
                f'<td>{node_count}</td>'
                f'<td>{_esc(session_str)}</td>'
                f'<td>{_esc(topic_str)}</td>'
                '</tr>'
            )
        parts.append('</table></div>')

    # ==================== Test Chain 链路视图 ====================
    if test_chains:
        session_index = {
            entry.get("session_id"): entry.get("script_json", {})
            for entry in scripts
        }

        CASE_TYPE_COLORS = {
            "preference_recall": "#8b5cf6",
            "preference_update": "#a855f7",
            "procedural_recall_explicit": "#06b6d4",
            "procedural_recall_implicit": "#0e7490",
            "procedural_update": "#0891b2",
            "schedule_recall": "#3b82f6",
            "navigation_recall": "#10b981",
            "avoidance": "#ef4444",
            "reasoning": "#ec4899",
        }

        def _script_label(sid):
            sj = session_index.get(sid, {})
            sched = sj.get("schedule", {})
            st = sched.get("schedule_type", "?")
            scenario_name = sched.get("scenario", {}).get("name", "?")
            short = scenario_name[:18] + ".." if len(str(scenario_name)) > 20 else scenario_name
            type_label, _ = SCHEDULE_TYPE_LABELS.get(st, (st, "#6b7280"))
            template_label = _template_brief(_template_context(sj))
            if template_label:
                return f"#{sid} {type_label} · {short} · {template_label}"
            return f"#{sid} {type_label} · {short}"

        parts.append(f'<h2>Test Chain 链路视图</h2>')
        for chain in test_chains:
            test_id = chain.get("test_id", "")
            primary = chain.get("case_type", "")
            topic_refs = _chain_topic_ids(chain)
            tc_color = CASE_TYPE_COLORS.get(primary, "#6b7280")

            parts.append(f'<div class="card" style="border-left:4px solid {tc_color}">')
            parts.append(
                f'<div class="card-header">'
                f'<code style="font-size:13px">{_esc(test_id)}</code>'
                f' {_badge(primary, tc_color)}'
                f'</div>'
            )
            if topic_refs:
                parts.append(
                    f'<p class="meta" style="margin-bottom:8px">话题: '
                    + " ".join(f'<span class="topic-tag">{_esc(t)}</span>' for t in topic_refs)
                    + '</p>'
                )
            parts.append('<table style="font-size:13px">')
            for node in _chain_nodes(chain):
                sid = node.get("session_id")
                stage = node.get("stage", "")
                topic_id = node.get("topic_id", "")
                role_label = {
                    "setup": "Setup",
                    "recall": "Recall",
                    "implicit_recall": "Implicit Recall",
                    "update": "Update",
                    "verify": "Verify",
                }.get(stage, stage or "Node")
                spec_id = node.get("answer_spec_id")
                extra = f" · topic={topic_id}" if topic_id else ""
                if spec_id:
                    extra += f" · spec={spec_id}"
                parts.append(
                    f'<tr><td style="width:120px;color:var(--muted)">{_esc(role_label)}</td>'
                    f'<td><a href="#script-{sid}" style="color:var(--accent)">{_esc(_script_label(sid))}</a>'
                    f'<span class="meta">{_esc(extra)}</span></td></tr>'
                )
            parts.append('</table></div>')

    # ==================== Scripts ====================
    parts.append(f'<h2>Scripts ({len(scripts)})</h2>')
    for entry in scripts:
        sid = entry.get("session_id", "?")
        sj = entry.get("script_json", {})
        sched = sj.get("schedule", {})
        st = sched.get("schedule_type", "unknown")
        scenario = sched.get("scenario", {})
        topics = sj.get("topics", [])
        stages = sj.get("stages", [])
        cm = sj.get("case_metadata") or {}
        origin = sj.get("origin_type", "")
        start_time = sched.get("start_time", "")
        end_time = sched.get("end_time", "")
        mem_time = sched.get("memory_topic_time", "")
        template_label = _template_brief(_template_context(sj))

        label, color = SCHEDULE_TYPE_LABELS.get(st, (st, "#6b7280"))
        cap = cm.get("primary_capability", "")
        cap_badge = _badge(cap, "#6366f1") if cap else ""

        parts.append(f'<div class="card" id="script-{sid}">')
        parts.append(f'<div class="card-header">')
        parts.append(f'<h3>Session #{sid}</h3> {_badge(label, color)} {cap_badge}')
        parts.append(f'</div>')

        parts.append(f'<p class="meta">')
        parts.append(f'场景: <b>{_esc(scenario.get("name", ""))}</b>')
        if start_time:
            parts.append(f' | 时间: {_esc(start_time[:16])} → {_esc((end_time or "")[:16])}')
        if mem_time:
            parts.append(f' | 记忆事件: {_esc(mem_time[:16])}')
        if origin:
            parts.append(f' | 起点: {_esc(origin)}')
        if template_label:
            parts.append(f' | 模板: {_esc(template_label)}')
        parts.append('</p>')

        if scenario.get("description"):
            parts.append(f'<p class="meta" style="margin-top:4px">{_esc(scenario["description"])}</p>')

        if topics:
            parts.append('<div class="topics" style="margin:8px 0">')
            for t in topics:
                label = t["id"] if isinstance(t, dict) else str(t)
                parts.append(f'<span class="topic-tag">{_esc(label)}</span>')
            parts.append('</div>')

        if stages:
            parts.append(f'<details><summary>Stages ({len(stages)})</summary>')
            for i, stage in enumerate(stages):
                desc = stage.get("description", "")
                user_desc = stage.get("user_description", "")
                loc = stage.get("location")
                loc_str = ""
                if loc and loc.get("name"):
                    loc_str = f' <span class="meta">[{_esc(loc["name"])}]</span>'

                cls = "stage stage-user" if user_desc else "stage"
                parts.append(f'<div class="{cls}"><b>Stage {i+1}</b>{loc_str}: {_esc(desc)}')
                if user_desc and user_desc != desc:
                    parts.append(f'<br><span class="meta">用户视角: {_esc(user_desc)}</span>')
                parts.append('</div>')
            parts.append('</details>')

        sched_keys = {
            "false_memory_description": "虚假记忆",
            "false_memory_category": "虚假记忆类别",
            "user_time_expression": "用户时间表达",
            "destination": "导航目的地",
            "correct": "时间正确",
            "expected_super_category": "期望超类别",
            "sub_preference_ids": "子偏好 IDs",
            "gap_days": "跨天间隔",
        }
        extra_rows = []
        for key, label in sched_keys.items():
            val = sched.get(key)
            if val is not None and val != "" and val != []:
                extra_rows.append((label, val))
        scenario_min_days = (sched.get("scenario") or {}).get("min_days_before")
        if scenario_min_days not in (None, "", 0):
            extra_rows.append(("最小回溯天数", scenario_min_days))
        if extra_rows:
            parts.append('<details><summary>Schedule 详情</summary><table>')
            for label, val in extra_rows:
                parts.append(f'<tr><th style="width:160px">{label}</th><td>{_esc(val)}</td></tr>')
            parts.append('</table></details>')

        # Test Bindings
        test_bindings = sj.get("test_bindings") or []
        if test_bindings:
            BINDING_ROLE_COLORS = {
                "setup": "#f59e0b", "gap": "#94a3b8", "trigger": "#ef4444",
            }
            PAYLOAD_KIND_COLORS = {
                "preference": "#8b5cf6", "procedural": "#06b6d4",
                "schedule": "#3b82f6", "avoidance": "#ef4444",
                "reasoning": "#ec4899", "navigation": "#10b981",
            }
            parts.append('<details><summary>Test Bindings</summary>')
            parts.append('<table style="font-size:12px">')
            parts.append('<tr><th style="width:90px">角色</th><th style="width:80px">类型</th>'
                         '<th style="width:60px">阶段</th><th style="width:50px">主绑定</th>'
                         '<th>Test ID</th></tr>')
            for b in test_bindings:
                role = b.get("role", "")
                pk = b.get("payload_kind", "") or ""
                stage = b.get("lifecycle_stage", "") or ""
                is_primary = b.get("is_primary", False)
                tid = b.get("test_id", "")
                trigger_mode = b.get("trigger_mode", "") or ""

                role_color = BINDING_ROLE_COLORS.get(role, "#6b7280")
                pk_color = PAYLOAD_KIND_COLORS.get(pk, "#6b7280")
                role_badge = _badge(role, role_color) if role else ""
                pk_badge = _badge(pk, pk_color) if pk else ""
                stage_str = _esc(stage) if stage else '<span style="color:var(--muted)">-</span>'
                primary_str = '<b style="color:#10b981">✓</b>' if is_primary else '<span style="color:var(--muted)">-</span>'
                trigger_hint = f' <span style="color:var(--muted);font-size:11px">({_esc(trigger_mode)})</span>' if trigger_mode else ""
                tid_short = f'{tid[:36]}{"…" if len(tid) > 36 else ""}'

                parts.append(
                    f'<tr><td>{role_badge}</td><td>{pk_badge}</td>'
                    f'<td>{stage_str}</td><td style="text-align:center">{primary_str}</td>'
                    f'<td><code style="font-size:11px">{_esc(tid_short)}</code>{trigger_hint}</td></tr>'
                )
            parts.append('</table></details>')

        if cm:
            tags = cm.get("content_tags", []) + cm.get("difficulty_tags", [])
            dims = cm.get("scoring_dimensions", [])
            if tags or dims:
                parts.append('<details><summary>评分元数据</summary><table>')
                if tags:
                    parts.append(f'<tr><th>标签</th><td>{_esc(", ".join(tags))}</td></tr>')
                if dims:
                    parts.append(f'<tr><th>评分维度</th><td>{_esc(", ".join(dims))}</td></tr>')
                if cm.get("proactive_expected"):
                    parts.append('<tr><th>期待主动行为</th><td>是</td></tr>')
                if cm.get("safety_sensitive"):
                    parts.append('<tr><th>安全敏感</th><td>是</td></tr>')
                if cm.get("verify_mode"):
                    parts.append(f'<tr><th>验证模式</th><td>{_esc(cm["verify_mode"])}</td></tr>')
                parts.append('</table></details>')

        parts.append('</div>')

    # ==================== Compiled Answer Specs ====================
    if answer_specs:
        SPEC_KIND_COLORS = {
            "schedule": "#3b82f6", "preference": "#8b5cf6", "procedural": "#06b6d4",
            "memory_update": "#a855f7", "memory_verify": "#7c3aed",
            "avoidance": "#ef4444", "reasoning": "#ec4899", "navigation": "#10b981",
        }
        parts.append(f'<h2>Compiled Answer Specs ({len(answer_specs)})</h2>')
        kind_groups: dict = {}
        for spec in answer_specs:
            k = spec.get("kind", "unknown")
            kind_groups.setdefault(k, []).append(spec)
        for k, items in sorted(kind_groups.items()):
            k_label = SPEC_KIND_LABELS.get(k, k)
            k_color = SPEC_KIND_COLORS.get(k, "#6b7280")
            parts.append(f'<details><summary>{_badge(k_label, k_color)} {_esc(k)} ({len(items)})</summary>')
            for item in items:
                spec_id = item.get("answer_spec_id", "")
                parts.append(
                    f'<div class="card" style="margin:6px 0;padding:10px;border-left:3px solid {k_color}">'
                    f'<div style="font-size:12px;color:var(--muted);margin-bottom:6px">'
                    f'<code>{_esc(spec_id)}</code></div>'
                    f'<table style="font-size:13px">'
                )
                parts.append(_render_spec_html_rows(item, spec_by_answer_spec_id))
                parts.append('</table></div>')
            parts.append('</details>')

    # ==================== Navigation Facts ====================
    if nav_facts:
        parts.append(f'<h2>导航事实 ({len(nav_facts)})</h2><div class="card"><table>')
        parts.append('<tr><th>目的地</th><th>时间</th></tr>')
        for nf in nav_facts:
            parts.append(f'<tr><td>{_esc(nf.get("destination", ""))}</td><td class="meta">{_esc(nf.get("timestamp", ""))}</td></tr>')
        parts.append('</table></div>')

    # ==================== World Fixtures ====================
    if world_fixtures:
        parts.append(f'<h2>World Fixtures ({total_fixtures})</h2>')
        for swf in world_fixtures:
            swf_sid = swf.get("session_id", "?")
            fixtures = swf.get("fixtures", [])
            parts.append(f'<details><summary>Session {swf_sid} ({len(fixtures)} fixtures)</summary>')
            for fx in fixtures:
                parts.append(f'<div class="stage"><b>{_esc(fx.get("tool_name", ""))}</b>'
                             f'<span class="meta"> args={_esc(json.dumps(fx.get("tool_args", {}), ensure_ascii=False))}</span>')
                parts.append(f'<pre>{_esc(json.dumps(fx.get("result"), ensure_ascii=False, indent=2))}</pre></div>')
            parts.append('</details>')

    parts.append('</body></html>')
    return "\n".join(parts)


def save_workload_html(bundle_data: Dict[str, Any], output_path: Path, source_path: str = "") -> Path:
    output_path = Path(output_path)
    html = generate_workload_html(bundle_data, source_path=source_path)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)
    return output_path


# ============================================================
# CLI Summary (terminal output)
# ============================================================

_CLI_SCHEDULE_LABELS = {
    "standard": "Standard",
    "memory": "Memory",
    "pre": "Pre",
    "navigation": "Navigation",
    "avoidance": "Avoidance",
    "preference_reasoning": "Pref.Reasoning",
}

_CLI_CAPABILITY_LABELS = {
    "C1": "精准检索",
    "C2": "时间/状态推理",
    "C3": "更新/版本管理",
    "C4": "归纳/抽象推理",
    "C5": "程序性学习",
    "C6": "主动服务",
    "C7": "校准/幻觉抵抗",
}

_CLI_SPEC_KIND_LABELS = {
    "schedule": "日程",
    "preference": "偏好",
    "procedural": "程序性",
    "memory_update": "记忆更新",
    "memory_verify": "更新验证",
    "avoidance": "幻觉抵抗",
    "reasoning": "偏好推理",
    "navigation": "导航回忆",
}


def cli_summary(data: Dict[str, Any], path: str) -> None:
    """在终端输出 workload 结构化摘要（Rich 版）。"""
    from rich.panel import Panel
    from rich.table import Table
    from rich.columns import Columns
    from rich.text import Text
    from rich.markup import escape as rich_escape
    from miletalk.presentation._console import console

    meta = data.get("metadata", {})
    config = meta.get("config", {})
    profile = data.get("user_profile", {})
    scripts = data.get("scripts", [])
    test_chains = data.get("test_chains", [])
    nav_facts = data.get("navigation_facts", [])
    world_fixtures = data.get("world_fixtures", [])

    total_fixtures = sum(len(swf.get("fixtures", [])) for swf in world_fixtures)
    answer_specs = data.get("answer_specs", []) or []
    day_groups: Dict[int, List[Dict[str, Any]]] = {}
    slot_counts: Dict[str, int] = {}
    day_type_counts: Dict[str, int] = {}

    for entry in scripts:
        ctx = _template_context(entry.get("script_json", {}))
        if not ctx:
            continue
        day_index = int(ctx.get("day_index", 0) or 0)
        day_groups.setdefault(day_index, []).append(entry)
        slot_tag = ctx.get("slot_tag", "")
        day_type = ctx.get("day_type", "")
        if slot_tag:
            slot_counts[slot_tag] = slot_counts.get(slot_tag, 0) + 1
        if day_type:
            day_type_counts[day_type] = day_type_counts.get(day_type, 0) + 1

    # ── 2a. 概览 Panel ──────────────────────────────────────────
    name = profile.get("name", "?")
    gender = profile.get("gender", "")
    age = profile.get("age", "")
    city = profile.get("city", "")
    car = profile.get("car_model", "")

    overview_lines = [
        f"[dim]文件:[/] {rich_escape(str(path))}",
        f"[dim]版本:[/] {meta.get('format_version', '?')}  [dim]创建:[/] {meta.get('created_at', '?')[:19]}",
        f"[dim]描述:[/] {rich_escape(str(meta.get('description', '-')))}",
        "",
        f"[bold]用户:[/] {rich_escape(name)} ({rich_escape(gender)}, {age}岁)  "
        f"[dim]城市:[/] {rich_escape(city)}  [dim]车型:[/] {rich_escape(car)}",
    ]
    # ── 2b. 数量统计 (嵌入 Panel) ────────────────────────────────
    stats_table = Table(show_header=False, show_edge=False, pad_edge=False, box=None)
    stat_pairs = [
        ("Scripts", str(len(scripts))),
        ("Test Chains", str(len(test_chains))),
        ("Answer Specs", str(len(answer_specs))),
        ("Nav Facts", str(len(nav_facts))),
        ("Fixtures", str(total_fixtures)),
    ]
    if day_groups:
        stat_pairs.insert(0, ("Days", str(config.get("day_count", len(day_groups)))))
        stat_pairs.append(("Workdays", str(day_type_counts.get("workday", 0))))
        stat_pairs.append(("Weekends", str(day_type_counts.get("weekend", 0))))

    for _ in stat_pairs:
        stats_table.add_column(justify="center")
    stats_table.add_row(*[f"[bold cyan]{v}[/]\n[dim]{k}[/]" for k, v in stat_pairs])

    from rich.console import Group
    panel_content = Group(
        "\n".join(overview_lines) + "\n",
        stats_table,
    )
    console.print()
    console.print(Panel(panel_content, title="[bold]WORKLOAD SUMMARY[/]", border_style="blue"))
    console.print()

    # ── 2c. Schedule 类型分布 + 能力维度分布 ──────────────────
    type_counts: Dict[str, int] = {}
    for entry in scripts:
        st = entry.get("script_json", {}).get("schedule", {}).get("schedule_type", "?")
        type_counts[st] = type_counts.get(st, 0) + 1

    cap_counts: Dict[str, int] = {}
    for entry in scripts:
        cm = entry.get("script_json", {}).get("case_metadata") or {}
        cap = cm.get("primary_capability", "")
        if cap:
            cap_counts[cap] = cap_counts.get(cap, 0) + 1

    sched_table = Table(title="Schedule 类型分布", title_style="bold", expand=False)
    sched_table.add_column("类型", min_width=16)
    sched_table.add_column("分布", min_width=24)
    sched_table.add_column("数量", justify="right")
    sched_table.add_column("%", justify="right")
    max_type_count = max(type_counts.values()) if type_counts else 1
    for st in sorted(type_counts, key=lambda x: type_counts[x], reverse=True):
        label = _CLI_SCHEDULE_LABELS.get(st, st)
        cnt = type_counts[st]
        pct = f"{cnt / len(scripts) * 100:.0f}%" if scripts else "0%"
        bar_len = int(cnt / max_type_count * 20)
        bar = "[cyan]" + "█" * bar_len + "[/][dim]" + "░" * (20 - bar_len) + "[/]"
        sched_table.add_row(label, bar, str(cnt), pct)

    tables_to_show = [sched_table]

    if cap_counts:
        cap_table = Table(title="能力维度分布", title_style="bold", expand=False)
        cap_table.add_column("能力", style="bold")
        cap_table.add_column("名称")
        cap_table.add_column("数量", justify="right")
        for cap in sorted(cap_counts):
            cap_table.add_row(cap, _CLI_CAPABILITY_LABELS.get(cap, ""), str(cap_counts[cap]))
        tables_to_show.append(cap_table)

    console.print(Columns(tables_to_show, padding=(0, 4)))
    console.print()

    # ── 模板调度分布 ──────────────────────────────────────────
    if day_groups and slot_counts:
        slot_table = Table(title="模板调度分布", title_style="bold", expand=False)
        slot_table.add_column("Slot")
        slot_table.add_column("数量", justify="right")
        if day_type_counts:
            day_summary = "  ".join(
                f"{DAY_TYPE_LABELS.get(k, k)}={v}" for k, v in sorted(day_type_counts.items())
            )
            slot_table.add_row(f"[dim]Day Types: {rich_escape(day_summary)}[/]", "")
            slot_table.add_section()
        for slot_tag in sorted(slot_counts):
            slot_table.add_row(
                SLOT_TAG_LABELS.get(slot_tag, slot_tag),
                str(slot_counts[slot_tag]),
            )
        console.print(slot_table)
        console.print()

    # ── 2d. Test Chain 链路视图 ──────────────────────────────
    session_index_cli: Dict[int, Dict] = {
        entry.get("session_id"): entry.get("script_json", {})
        for entry in scripts
    }

    _STAGE_STYLES = {
        "setup": "yellow",
        "recall": "green",
        "implicit_recall": "green",
        "update": "magenta",
        "verify": "cyan",
    }
    _STAGE_LABELS = {
        "setup": "Setup",
        "recall": "Recall",
        "implicit_recall": "Impl. Recall",
        "update": "Update",
        "verify": "Verify",
    }
    _CASE_TYPE_STYLES = {
        "preference_recall": "bright_magenta",
        "preference_update": "magenta",
        "procedural_recall_explicit": "bright_cyan",
        "procedural_recall_implicit": "cyan",
        "procedural_update": "cyan",
        "schedule_recall": "bright_blue",
        "navigation_recall": "bright_green",
        "avoidance": "bright_red",
        "reasoning": "bright_magenta",
    }

    def _cli_script_label(sid: int) -> str:
        sj = session_index_cli.get(sid, {})
        sched = sj.get("schedule", {})
        st = sched.get("schedule_type", "?")
        sname = sched.get("scenario", {}).get("name", "?")
        short = sname[:20] + ".." if len(str(sname)) > 22 else sname
        type_label = _CLI_SCHEDULE_LABELS.get(st, st)
        tmpl = _template_brief(_template_context(sj))
        if tmpl:
            return f"{type_label} · {short} · {tmpl}"
        return f"{type_label} · {short}"

    spec_by_answer_spec_id: Dict[str, dict] = {}
    specs_by_test_id: Dict[str, List[dict]] = {}
    for _spec in answer_specs:
        _sid = _spec.get("answer_spec_id", "")
        if _sid:
            spec_by_answer_spec_id[_sid] = _spec
        _tid = _spec.get("test_id", "")
        if _tid:
            specs_by_test_id.setdefault(_tid, []).append(_spec)

    if test_chains:
        from rich import box as rich_box
        from rich.console import Group

        console.rule("[bold]Test Chain 链路视图[/]", style="dim")

        for chain in test_chains:
            test_id = chain.get("test_id", "")
            primary_case = chain.get("case_type", "")
            nodes = _chain_nodes(chain)
            topic_refs = _chain_topic_ids(chain)
            case_style = _CASE_TYPE_STYLES.get(primary_case, "")

            ct = Table(
                show_header=True,
                box=rich_box.SIMPLE,
                expand=True,
                padding=(0, 1),
            )
            ct.add_column("Stage", style="bold", min_width=14)
            ct.add_column("#", justify="right", min_width=4)
            ct.add_column("Script", ratio=2, no_wrap=False)
            ct.add_column("Topic", style="dim", ratio=1, no_wrap=False)

            for node in nodes:
                sid = node.get("session_id")
                stage = node.get("stage", "")
                stage_label = _STAGE_LABELS.get(stage, stage)
                stage_style = _STAGE_STYLES.get(stage, "")
                topic_id = node.get("topic_id", "")
                ct.add_row(
                    f"[{stage_style}]{stage_label}[/]" if stage_style else stage_label,
                    f"#{sid}" if sid is not None else "?",
                    rich_escape(_cli_script_label(sid)),
                    rich_escape(topic_id) if topic_id else "",
                )

            spec = _select_chain_preview_spec(
                chain,
                spec_by_answer_spec_id,
                specs_by_test_id,
            )
            if spec:
                preview = _render_spec_preview_cli(spec, spec_by_answer_spec_id)
                kind = spec.get("kind", "")
                kind_label = _CLI_SPEC_KIND_LABELS.get(kind, kind)
                answer_line = f"[dim]预存答案:[/] \\[{rich_escape(kind_label)}] {rich_escape(preview)}"
            else:
                answer_line = "[dim]预存答案: (未编译)[/]"

            topics_line = ""
            if topic_refs:
                topics_line = "[dim]话题:[/] " + ", ".join(rich_escape(t) for t in topic_refs)

            inner_parts = []
            if topics_line:
                inner_parts.append(topics_line)
            inner_parts.append(ct)
            inner_parts.append(answer_line)

            panel_content = Group(*inner_parts)

            short_id = test_id[:36] + ".." if len(test_id) > 38 else test_id
            console.print()
            console.print(Panel(
                panel_content,
                title=f"[{case_style} bold]{rich_escape(primary_case)}[/] [dim]{rich_escape(short_id)}[/]",
                border_style=case_style or "dim",
                expand=True,
                padding=(1, 2),
            ))

    # ── 2e. Script 列表 ──────────────────────────────────────
    session_bindings_index: Dict[int, list] = {}
    for entry in scripts:
        sid = entry.get("session_id")
        sj = entry.get("script_json", {})
        bindings = sj.get("test_bindings") or []
        if sid is not None and bindings:
            session_bindings_index[sid] = bindings

    console.print()
    console.rule("[bold]Scripts[/]", style="dim")
    console.print()

    script_table = Table(show_header=True, expand=True)
    script_table.add_column("#", justify="right", style="bold", min_width=3)
    script_table.add_column("Type", min_width=10)
    script_table.add_column("Scenario", min_width=14)
    script_table.add_column("Cap", justify="center", min_width=3)
    script_table.add_column("Stg", justify="right", min_width=3)
    script_table.add_column("Day / Slot")
    script_table.add_column("Topics")

    _current_day: Optional[int] = None
    for entry in scripts:
        sid = entry.get("session_id", "?")
        sj = entry.get("script_json", {})
        sched = sj.get("schedule", {})
        st = sched.get("schedule_type", "?")
        scenario = sched.get("scenario", {}).get("name", "?")
        cm = sj.get("case_metadata") or {}
        cap = cm.get("primary_capability", "")
        stages = sj.get("stages", [])
        topics = sj.get("topics", [])
        label = _CLI_SCHEDULE_LABELS.get(st, st)
        ctx = _template_context(sj)
        template_label = _template_brief(ctx)

        day_index = int(ctx.get("day_index", 0) or 0) if ctx else 0
        if day_index and day_index != _current_day:
            if _current_day is not None:
                script_table.add_section()
            _current_day = day_index
            cal_date = ctx.get("calendar_date", "")
            day_type = DAY_TYPE_LABELS.get(ctx.get("day_type", ""), ctx.get("day_type", ""))
            script_table.add_row(
                "", "", f"[bold]D{day_index:02d} {day_type} {cal_date}[/]",
                "", "", "", "",
                style="dim on default",
            )

        scenario_short = scenario[:22] + ".." if len(str(scenario)) > 24 else scenario
        topic_ids = [t["id"] if isinstance(t, dict) else str(t) for t in topics]
        topics_str = ", ".join(topic_ids[:3])
        if len(topic_ids) > 3:
            topics_str += f" +{len(topic_ids) - 3}"

        type_style = {
            "standard": "", "memory": "magenta", "pre": "yellow",
            "navigation": "green", "avoidance": "red", "preference_reasoning": "bright_magenta",
        }.get(st, "")
        type_cell = f"[{type_style}]{rich_escape(label)}[/]" if type_style else rich_escape(label)
        cap_cell = f"[bold]{cap}[/]" if cap else ""

        script_table.add_row(
            str(sid),
            type_cell,
            rich_escape(scenario_short),
            cap_cell,
            str(len(stages)),
            rich_escape(template_label),
            rich_escape(topics_str),
        )

        bindings = session_bindings_index.get(int(sid) if isinstance(sid, int) else sid, [])
        for b in bindings:
            role = b.get("role", "")
            pk = b.get("payload_kind", "") or ""
            lc_stage = b.get("lifecycle_stage", "") or ""
            is_primary = b.get("is_primary", False)
            tid = b.get("test_id", "")
            tid_short = tid[-24:] if len(tid) > 24 else tid
            primary_mark = "★" if is_primary else ""
            stage_suffix = f":{lc_stage}" if lc_stage else ""
            script_table.add_row(
                "",
                f"[dim]└ {rich_escape(role)}[/]",
                f"[dim]{rich_escape(pk)}{rich_escape(stage_suffix)}[/]",
                f"[dim]{primary_mark}[/]",
                "",
                "",
                f"[dim]…{rich_escape(tid_short)}[/]",
                style="dim",
            )

    console.print(script_table)
    console.print()

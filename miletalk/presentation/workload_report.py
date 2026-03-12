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


def _esc(text: Any) -> str:
    return escape(str(text)) if text else ""


def _badge(text: str, color: str) -> str:
    return (
        f'<span style="display:inline-block;padding:2px 8px;border-radius:4px;'
        f'font-size:12px;font-weight:600;color:#fff;background:{color}">'
        f'{_esc(text)}</span>'
    )


def generate_workload_html(bundle_data: Dict[str, Any], source_path: str = "") -> str:
    meta = bundle_data.get("metadata", {})
    config = meta.get("config", {})
    profile = bundle_data.get("user_profile", {})
    scripts = bundle_data.get("scripts", [])
    test_cases = bundle_data.get("test_cases", [])
    nav_facts = bundle_data.get("navigation_facts", [])
    world_fixtures = bundle_data.get("world_fixtures", [])
    answers = bundle_data.get("answers", {})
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
    answer_counts = {k: len(v) for k, v in answers.items() if isinstance(v, list)}
    total_answers = sum(answer_counts.values())
    total_fixtures = sum(len(swf.get("fixtures", [])) for swf in world_fixtures)

    parts: List[str] = []

    # ==================== Header ====================
    parts.append(f"""<!DOCTYPE html>
<html lang="zh">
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
        (str(len(scripts)), "Scripts"),
        (str(len(test_cases)), "Test Cases"),
        (str(len(answer_specs)), "Answer Specs"),
        (str(len(set(type_counts.keys()))), "Schedule 类型"),
        (str(len(cap_counts)), "能力维度"),
        (str(total_answers), "Ground Truth (legacy)"),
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
        ("会话数", config.get("number_of_groups", "")),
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

    if test_cases:
        parts.append(f'<h2>Test Cases ({len(test_cases)})</h2><div class="card"><table>')
        parts.append('<tr><th>Test ID</th><th>Primary Case</th><th>Trigger Session</th><th>Supporting Sessions</th><th>Topic Refs</th></tr>')
        for test_case in test_cases:
            parts.append(
                '<tr>'
                f'<td>{_esc(test_case.get("test_id", ""))}</td>'
                f'<td>{_esc(test_case.get("primary_case_type", ""))}</td>'
                f'<td>{_esc(test_case.get("trigger_session_id", ""))}</td>'
                f'<td>{_esc(", ".join(str(v) for v in test_case.get("supporting_session_ids", [])))}</td>'
                f'<td>{_esc(", ".join(test_case.get("topic_refs", [])))}</td>'
                '</tr>'
            )
        parts.append('</table></div>')

    # ==================== Test Chain 链路视图 ====================
    if test_cases:
        session_index = {
            entry.get("session_id"): entry.get("script_json", {})
            for entry in scripts
        }

        CASE_TYPE_COLORS = {
            "preference_recall": "#8b5cf6",
            "preference_update": "#a855f7",
            "procedural_recall": "#06b6d4",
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
            return f"#{sid} {type_label} · {short}"

        parts.append(f'<h2>Test Chain 链路视图</h2>')
        for tc in test_cases:
            test_id = tc.get("test_id", "")
            primary = tc.get("primary_case_type", "")
            trigger_sid = tc.get("trigger_session_id")
            setup_sids = tc.get("supporting_session_ids", [])
            topic_refs = tc.get("topic_refs", [])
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
            if setup_sids:
                for sid in sorted(setup_sids):
                    parts.append(
                        f'<tr><td style="width:90px;color:var(--muted)">Setup</td>'
                        f'<td><a href="#script-{sid}" style="color:var(--accent)">'
                        f'{_esc(_script_label(sid))}</a></td></tr>'
                    )
            if trigger_sid is not None:
                role_label = "Trigger / Recall" if not setup_sids else "Trigger"
                parts.append(
                    f'<tr><td style="width:90px;font-weight:600">{role_label}</td>'
                    f'<td><a href="#script-{trigger_sid}" style="color:{tc_color};font-weight:600">'
                    f'{_esc(_script_label(trigger_sid))}</a></td></tr>'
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
        parts.append('</p>')

        if scenario.get("description"):
            parts.append(f'<p class="meta" style="margin-top:4px">{_esc(scenario["description"])}</p>')

        if topics:
            parts.append('<div class="topics" style="margin:8px 0">')
            for t in topics:
                parts.append(f'<span class="topic-tag">{_esc(t)}</span>')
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
        }
        extra_rows = []
        for key, label in sched_keys.items():
            val = sched.get(key)
            if val is not None and val != "" and val != []:
                extra_rows.append((label, val))
        if extra_rows:
            parts.append('<details><summary>Schedule 详情</summary><table>')
            for label, val in extra_rows:
                parts.append(f'<tr><th style="width:160px">{label}</th><td>{_esc(val)}</td></tr>')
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
        parts.append(f'<h2>Compiled Answer Specs ({len(answer_specs)})</h2>')
        kind_groups: dict = {}
        for spec in answer_specs:
            k = spec.get("kind", "unknown")
            kind_groups.setdefault(k, []).append(spec)
        for k, items in sorted(kind_groups.items()):
            parts.append(f'<details><summary>{_esc(k)} ({len(items)})</summary>')
            for item in items:
                parts.append(f'<pre>{_esc(json.dumps(item, ensure_ascii=False, indent=2))}</pre>')
            parts.append('</details>')

    # ==================== Answers (legacy) ====================
    if answers:
        parts.append(f'<h2>Ground Truth 答案 (legacy: {total_answers})</h2>')
        for category, items in answers.items():
            if not isinstance(items, list) or not items:
                continue
            parts.append(f'<details><summary>{_esc(category)} ({len(items)})</summary>')
            for item in items:
                parts.append(f'<pre>{_esc(json.dumps(item, ensure_ascii=False, indent=2))}</pre>')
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


def cli_summary(data: Dict[str, Any], path: str) -> None:
    """在终端输出 workload 结构化摘要。"""
    meta = data.get("metadata", {})
    config = meta.get("config", {})
    profile = data.get("user_profile", {})
    scripts = data.get("scripts", [])
    test_cases = data.get("test_cases", [])
    nav_facts = data.get("navigation_facts", [])
    world_fixtures = data.get("world_fixtures", [])
    answers = data.get("answers", {})

    total_fixtures = sum(len(swf.get("fixtures", [])) for swf in world_fixtures)
    answer_total = sum(len(v) for v in answers.values() if isinstance(v, list))
    answer_specs = data.get("answer_specs", []) or []

    print(f"\n{'='*60}")
    print(f"  WORKLOAD SUMMARY")
    print(f"{'='*60}")
    print(f"  文件: {path}")
    print(f"  版本: {meta.get('format_version', '?')}  |  创建: {meta.get('created_at', '?')[:19]}")
    print(f"  描述: {meta.get('description', '-')}")
    print(f"{'─'*60}")

    name = profile.get("name", "?")
    gender = profile.get("gender", "")
    age = profile.get("age", "")
    city = profile.get("city", "")
    car = profile.get("car_model", "")
    print(f"  用户: {name} ({gender}, {age}岁)  城市: {city}  车型: {car}")
    print(f"{'─'*60}")

    print(
        f"  Scripts: {len(scripts)}  |  Test Cases: {len(test_cases)}  |  "
        f"Answer Specs: {len(answer_specs)}  |  Ground Truth: {answer_total}  |  "
        f"Nav Facts: {len(nav_facts)}  |  Fixtures: {total_fixtures}"
    )
    print()

    type_counts: Dict[str, int] = {}
    for entry in scripts:
        st = entry.get("script_json", {}).get("schedule", {}).get("schedule_type", "?")
        type_counts[st] = type_counts.get(st, 0) + 1

    print("  Schedule 类型分布:")
    for st in sorted(type_counts, key=lambda x: type_counts[x], reverse=True):
        label = _CLI_SCHEDULE_LABELS.get(st, st)
        bar_len = int(type_counts[st] / len(scripts) * 30) if scripts else 0
        pct = f"{type_counts[st] / len(scripts) * 100:.0f}%" if scripts else "0%"
        print(f"    {label:<20s} {'█' * bar_len}{'░' * (30 - bar_len)} {type_counts[st]:>3d} ({pct})")

    cap_counts: Dict[str, int] = {}
    for entry in scripts:
        cm = entry.get("script_json", {}).get("case_metadata") or {}
        cap = cm.get("primary_capability", "")
        if cap:
            cap_counts[cap] = cap_counts.get(cap, 0) + 1

    if cap_counts:
        print()
        print("  能力维度分布:")
        for cap in sorted(cap_counts):
            label = _CLI_CAPABILITY_LABELS.get(cap, cap)
            print(f"    {cap} {label:<16s} {cap_counts[cap]:>3d}")

    if answers:
        print()
        print("  Ground Truth 分布:")
        for cat, items in answers.items():
            if isinstance(items, list) and items:
                print(f"    {cat:<20s} {len(items):>3d}")

    # Build session index for chain view
    session_index_cli: Dict[int, Dict] = {
        entry.get("session_id"): entry.get("script_json", {})
        for entry in scripts
    }

    def _cli_script_label(sid: int) -> str:
        sj = session_index_cli.get(sid, {})
        sched = sj.get("schedule", {})
        st = sched.get("schedule_type", "?")
        name = sched.get("scenario", {}).get("name", "?")
        short = name[:20] + ".." if len(str(name)) > 22 else name
        type_label = _CLI_SCHEDULE_LABELS.get(st, st)
        return f"#{sid} {type_label}/{short}"

    if test_cases:
        print()
        print("  Test Chain 链路视图:")
        print(f"  {'─'*60}")
        for test_case in test_cases:
            test_id = test_case.get("test_id", "")
            primary_case = test_case.get("primary_case_type", "")
            trigger_session_id = test_case.get("trigger_session_id")
            setup_sids = sorted(test_case.get("supporting_session_ids", []))
            topic_refs = test_case.get("topic_refs", [])

            refs_str = ", ".join(topic_refs[:2])
            if len(topic_refs) > 2:
                refs_str += f" +{len(topic_refs)-2}"

            short_id = test_id[:26] + ".." if len(test_id) > 28 else test_id
            print(f"  [{short_id}] {primary_case}")
            if refs_str:
                print(f"    话题: {refs_str}")
            for sid in setup_sids:
                print(f"    Setup  : {_cli_script_label(sid)}")
            if trigger_session_id is not None:
                role = "Trigger" if setup_sids else "Trigger/Recall"
                print(f"    {role:<10}: {_cli_script_label(trigger_session_id)}")

    print()
    print(f"  {'─'*60}")
    print(f"  {'#':<4s} {'Type':<18s} {'Scenario':<22s} {'Cap':<4s} {'Stages':<7s} {'Topics'}")
    print(f"  {'─'*60}")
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

        scenario_short = scenario[:20] + ".." if len(str(scenario)) > 22 else scenario
        topics_str = ", ".join(topics[:3])
        if len(topics) > 3:
            topics_str += f" +{len(topics)-3}"

        print(f"  {sid:<4} {label:<18s} {scenario_short:<22s} {cap:<4s} {len(stages):<7d} {topics_str}")

    print(f"  {'─'*60}")
    print()

"""Console rendering helpers for workload build."""
from __future__ import annotations

import re
from datetime import datetime
from typing import Dict, List, Optional

from miletalk.core.models import MemorySchedule, NavigationSchedule, PreSchedule
from miletalk.presentation._console import console


_SLOT_LABELS = {
    "first_session": "首次对话",
    "workday_school_dropoff": "送孩子上学",
    "workday_commute_outbound": "上班通勤",
    "workday_optional_day": "工作日白天",
    "workday_school_pickup": "接孩子放学",
    "workday_commute_return": "下班回家",
    "workday_optional_night": "工作日晚间",
    "weekend_optional_day": "周末白天",
    "weekend_optional_evening": "周末晚上",
}

_TYPE_STYLES = {
    "standard": "cyan",
    "pre": "yellow",
    "memory": "magenta",
    "navigation": "green",
}

# avoidance 前缀是光秃秃的 `avoidance:`（无 category_subtype），故 `_\w+` 后缀可选。
_STAGE_PREFIX_RE = re.compile(
    r"^((?:preference|procedural|avoidance|reasoning|navigation|schedule)(?:_\w+)?):\s*"
)
_PREFIX_STYLES = {
    "preference": "bright_magenta",
    "procedural": "bright_cyan",
    "avoidance": "bright_red",
    "reasoning": "magenta",
    "navigation": "bright_green",
    "schedule": "bright_blue",
}


def _highlight_stage_desc(desc: str) -> str:
    """Highlight known test-chain prefixes in stage descriptions."""
    from rich.markup import escape as rich_escape

    m = _STAGE_PREFIX_RE.match(desc)
    if m:
        prefix = m.group(1)
        category = prefix.split("_")[0]
        style = _PREFIX_STYLES.get(category, "bold")
        rest = desc[m.end():]
        return f"[{style} bold]{rich_escape(prefix)}:[/] {rich_escape(rest)}"
    return rich_escape(desc)


def _print_skeleton_tree(skeletons: list, day_count: Optional[int]) -> None:
    """Render session skeletons as a Rich Tree."""
    from rich.markup import escape as rich_escape
    from rich.tree import Tree

    template_days = sorted(
        {
            (getattr(sched, "template_context", None) or {}).get("day_index")
            for _, sched in skeletons
            if (getattr(sched, "template_context", None) or {}).get("layout") == "weekday_template"
        }
    )
    if template_days:
        total_days = day_count or len(template_days)
        console.print(f"  [green]→ {total_days} days → {len(skeletons)} session skeletons[/]")
    else:
        console.print(f"  [green]→ {len(skeletons)} session skeletons generated[/]")

    mem_id_to_sid = {getattr(s, "id", ""): sid for sid, s in skeletons}

    grouped: Dict[int, List[tuple]] = {}
    for sid, sched in skeletons:
        day_index = (getattr(sched, "template_context", None) or {}).get("day_index")
        if day_index is None:
            day_index = -1
        grouped.setdefault(day_index, []).append((sid, sched))

    skel_tree = Tree("[bold]Session Skeletons[/]")
    for day_index in sorted(grouped):
        day_entries = grouped[day_index]
        first_ctx = (getattr(day_entries[0][1], "template_context", None) or {})
        if day_index > 0:
            calendar_date = first_ctx.get("calendar_date", "")
            day_type = str(first_ctx.get("day_type", "")).title()
            weekday = ""
            try:
                weekday = datetime.strptime(calendar_date, "%Y-%m-%d").strftime("%a")
            except Exception:
                pass
            day_branch = skel_tree.add(
                f"[bold]Day {day_index:02d}[/] | {day_type} | {calendar_date} ({weekday})"
            )
        else:
            day_branch = skel_tree

        for sid, sched in day_entries:
            stype = sched.schedule_type.value if hasattr(sched.schedule_type, "value") else str(sched.schedule_type)
            sname = sched.scenario.name if sched.scenario else "?"
            ctx = getattr(sched, "template_context", None) or {}
            slot_tag = ctx.get("slot_tag", "")
            slot_label = _SLOT_LABELS.get(slot_tag, slot_tag)
            type_style = _TYPE_STYLES.get(stype, "")

            link = ""
            if isinstance(sched, PreSchedule):
                mem_sid = mem_id_to_sid.get(sched.related_memory_schedule_id, "?")
                mem_sched = next(
                    (target for _, target in skeletons
                     if getattr(target, "id", None) == sched.related_memory_schedule_id),
                    None,
                )
                mem_ctx = getattr(mem_sched, "template_context", None) or {}
                memory_day = mem_ctx.get("day_index")
                gap_days = getattr(sched, "gap_days", None)
                if gap_days is not None:
                    link = f"  [dim]→ memory=Day {memory_day} s{mem_sid} (gap_days={gap_days})[/]"
                else:
                    link = f"  [dim]→ memory=s{mem_sid} (gap={sched.insert_number})[/]"
            elif isinstance(sched, MemorySchedule):
                pre_sid = mem_id_to_sid.get(sched.related_pre_schedule_id, "?")
                pre_sched = next(
                    (target for _, target in skeletons
                     if getattr(target, "id", None) == sched.related_pre_schedule_id),
                    None,
                )
                pre_ctx = getattr(pre_sched, "template_context", None) or {}
                pre_day = pre_ctx.get("day_index")
                link = f"  [dim]← pre=Day {pre_day} s{pre_sid}[/]"
            elif isinstance(sched, NavigationSchedule):
                min_days = getattr(sched.scenario, "min_days_before", 0)
                link = f"  [dim](link={sched.pre_link_number}, min_days_before={min_days}, correct={sched.correct})[/]"

            type_markup = f"[{type_style}]{stype:<10s}[/]" if type_style else f"{stype:<10s}"
            slot_hint = f" \\[{slot_label}]" if slot_label else ""
            day_branch.add(f"s{sid:<3d} {type_markup} {rich_escape(sname)}{slot_hint}{link}")

    console.print(skel_tree)


def _print_allocator_results(
    allocator,
    test_chains: list,
    total_topics: int,
) -> None:
    """Render allocator results as Rich tables."""
    from rich.markup import escape as rich_escape
    from rich.table import Table as RichTable

    console.print(f"  [green]→ {len(test_chains)} test chains, {total_topics} topic assignments[/]")

    if hasattr(allocator, '_chains') and allocator._chains:
        chain_table = RichTable(
            title=f"{len(allocator._chains)} Topic Chains",
            title_style="bold",
            show_edge=False,
            pad_edge=False,
        )
        chain_table.add_column("类型", min_width=12, style="bold")
        chain_table.add_column("Topic ID", min_width=28)
        chain_table.add_column("链路", min_width=40)

        for c in allocator._chains:
            cat_style = "magenta" if c.category == "preference" else "cyan"
            parts = [f"[yellow]setup=s{c.setup_session}[/]"]
            if c.recall_session:
                parts.append(f"[green]recall=s{c.recall_session}[/]")
            if c.update_session:
                parts.append(f"[bright_magenta]update=s{c.update_session}[/]")
            if c.post_update_recall_session:
                parts.append(f"[green]recall=s{c.post_update_recall_session}[/]")
            if c.in_second_round:
                if c.update2_session:
                    parts.append(f"[bright_magenta]u2=s{c.update2_session}[/]")
                if c.post_update2_recall_session:
                    parts.append(f"[green]r2=s{c.post_update2_recall_session}[/]")
            chain_table.add_row(
                f"[{cat_style}]{c.category}[/]",
                rich_escape(c.topic_id[:30]),
                " → ".join(parts),
            )
        console.print(chain_table)

    non_chain = [
        chain for chain in test_chains
        if chain.case_type.value in ("schedule_recall", "navigation_recall", "avoidance", "reasoning")
    ]
    if non_chain:
        nc_table = RichTable(
            title=f"{len(non_chain)} Additional Test Chains",
            title_style="bold",
            show_edge=False,
            pad_edge=False,
        )
        nc_table.add_column("类型", min_width=20)
        nc_table.add_column("Trigger", justify="right", min_width=8)
        for chain in non_chain:
            trigger_session = next(
                (
                    node.session_id
                    for node in chain.nodes
                    if node.stage in ("recall", "implicit_recall", "verify")
                ),
                None,
            )
            nc_table.add_row(
                f"[dim]{chain.case_type.value}[/]",
                f"s{trigger_session}" if trigger_session is not None else "?",
            )
        console.print(nc_table)

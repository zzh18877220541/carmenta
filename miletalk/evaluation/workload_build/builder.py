"""
Three-stage workload builder -- replaces the old workload_only path in orchestrator.

Stage 1: Session Scheduler  -> generate session skeletons
Stage 2: TestCase Allocator  -> allocate test-cases and topics to sessions
Stage 3: Screenwriter        -> generate scripts from skeletons + topics

Usage:
    from miletalk.evaluation.workload_build.builder import build_workload
    bundle = build_workload(user_profile, config)
"""
from __future__ import annotations

import json
import logging
import re
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from miletalk.core.models import UserProfile, Script
from miletalk.evaluation.workload_build.testcase_allocator import TestCaseAllocator, TestAssignment
from miletalk.evaluation.workload_build.answer_compiler import get_benchmark_compiler
from miletalk.evaluation.workload import (
    WorkloadBundle,
    NavigationFact,
)
from miletalk.presentation.output_manager import OutputManager
from miletalk.presentation._console import console

logger = logging.getLogger(__name__)


def build_workload(
    user_profile: UserProfile,
    output_manager: OutputManager,
    *,
    day_count: Optional[int] = None,
    memory_count: int = 2,
    navigation_count: int = 2,
    gap_range: tuple = (0, 5),
    schedule_layout: str = "legacy_flat",
    memory_gap_day_range: Optional[tuple] = None,
    workday_optional_range: tuple = (0, 2),
    weekend_optional_range: tuple = (0, 2),
    calendar_anchor_date: Optional[str] = None,
    preference_count: int = 5,
    procedural_count: int = 3,
    avoidance_count: int = 1,
    second_round_preference: int = 1,
    second_round_procedural: int = 0,
    seed: Optional[int] = None,
    benchmark_profile_id: Optional[str] = None,
    callback_factory=None,
    topic_counts: Optional[Dict[str, int]] = None,
    enable_console: bool = True,
) -> WorkloadBundle:
    """Build a workload using the three-stage pipeline."""
    t0 = time.time()
    scripts_archive: Dict[str, Dict] = {}
    compiled_specs: list = []
    nav_facts: List[NavigationFact] = []
    skeletons: list = []
    allocator = None
    test_chains: list = []
    allocations: dict = {}
    scripts_done = 0
    _progress = None

    try:
        # ================================================================
        # Stage 1: Session Scheduler
        # ================================================================
        if enable_console:
            console.print()
            console.rule("[bold]Stage 1: Session Scheduler[/]", style="blue")

        from miletalk.evaluation.workload_build.scheduler import script_schedule_factory
        skeletons = script_schedule_factory.generate_all_skeletons(
            day_count=day_count,
            memory_count=memory_count,
            navigation_count=navigation_count,
            gap_range=gap_range,
            user_profile=user_profile,
            schedule_layout=schedule_layout,
            memory_gap_day_range=memory_gap_day_range,
            workday_optional_range=workday_optional_range,
            weekend_optional_range=weekend_optional_range,
            calendar_anchor_date=calendar_anchor_date,
        )

        if enable_console:
            _print_skeleton_tree(skeletons, day_count)

        # ================================================================
        # Stage 2: TestCase Allocator
        # ================================================================
        if enable_console:
            console.print()
            console.rule("[bold]Stage 2: TestCase Allocator[/]", style="blue")

        allocator = TestCaseAllocator(
            skeletons=skeletons,
            user_profile=user_profile,
            preference_count=preference_count,
            procedural_count=procedural_count,
            avoidance_count=avoidance_count,
            second_round_preference=second_round_preference,
            second_round_procedural=second_round_procedural,
            seed=seed,
        )
        allocations = allocator.allocate()
        test_chains = allocator.test_chains

        total_topics = sum(len(v) for v in allocations.values())
        if enable_console:
            _print_allocator_results(allocator, test_chains, total_topics)

        # ================================================================
        # Stage 3: Screenwriter
        # ================================================================
        if enable_console:
            console.print()
            console.rule("[bold]Stage 3: Screenwriter[/]", style="blue")

        from miletalk.evaluation.workload_build.screenwriter import screenwriter
        from miletalk.evaluation.workload_build.location_planner import get_location_planner
        from miletalk.evaluation.pipeline.helpers import _prefill_route_for_script
        from miletalk.evaluation.scoring import populate_case_metadata
        from miletalk.evaluation.testchain.resolver import (
            get_schedule_test_bindings_for_schedule,
            set_schedule_test_bindings,
        )

        if enable_console:
            from rich.progress import (
                Progress, SpinnerColumn, TextColumn, BarColumn,
                MofNCompleteColumn, TimeElapsedColumn,
            )
            _progress = Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                BarColumn(),
                MofNCompleteColumn(),
                TimeElapsedColumn(),
                console=console,
            )
            _task_id = _progress.add_task("Generating scripts…", total=len(skeletons))
            _progress.start()

        location_planner = get_location_planner()
        compiler = get_benchmark_compiler(seed=seed)

        def _process_session(session_id: int, schedule, topics: list) -> dict:
            """Worker: LLM-heavy per-session pipeline (thread-safe after benchmark_time_planner)."""
            script = screenwriter.generate_script(
                schedule=schedule,
                topic_assignments=topics,
                user_profile=user_profile,
                callback_factory=callback_factory,
                script_id=session_id,
                topic_counts=topic_counts,
            )

            bindings = allocator.build_test_bindings_for_session(session_id)
            set_schedule_test_bindings(script.schedule.id, bindings)

            script = location_planner.plan_locations(
                scenario=script.schedule.scenario,
                script=script,
                user_profile=user_profile,
            )

            _prefill_route_for_script(script)
            populate_case_metadata(script, session_id)

            new_specs = compiler.compile_for_script(script, session_id, user_profile=user_profile)
            bindings_for_sync = get_schedule_test_bindings_for_schedule(script.schedule)

            nav_fact = _extract_nav_fact_to_value(script, session_id)
            return {
                "session_id": session_id,
                "script": script,
                "new_specs": new_specs,
                "bindings_for_sync": bindings_for_sync,
                "nav_fact": nav_fact,
            }

        import os as _os
        _env_workers = _os.getenv("MILETALK_STAGE3_WORKERS")
        _default_workers = 4
        if _env_workers:
            try:
                _default_workers = max(1, int(_env_workers))
            except ValueError:
                pass
        max_workers = min(_default_workers, max(1, len(skeletons)))
        executor = ThreadPoolExecutor(max_workers=max_workers, thread_name_prefix="screenwriter")
        future_to_session = {}

        try:
            ordered_futures = []
            for session_id, schedule in skeletons:
                topics = allocations.get(session_id, [])
                fut = executor.submit(_process_session, session_id, schedule, topics)
                future_to_session[fut] = session_id
                ordered_futures.append(fut)

            # 生成并发，但按 session 顺序消费结果（result() 阻塞到该 future 完成），
            # 保证展示和副作用（archive/specs/nav_facts）严格有序。
            for fut in ordered_futures:
                result = fut.result()
                session_id = result["session_id"]
                script = result["script"]
                new_specs = result["new_specs"]
                bindings_for_sync = result["bindings_for_sync"]
                nav_fact = result["nav_fact"]

                allocator.sync_answer_spec_ids_for_session(session_id, bindings_for_sync)
                compiled_specs.extend(new_specs)

                scripts_archive[str(session_id)] = script.model_dump(
                    mode="json", serialize_as_any=True,
                )

                if nav_fact is not None:
                    nav_facts.append(nav_fact)
                scripts_done += 1

                if enable_console:
                    from rich.markup import escape as rich_escape
                    sname = script.schedule.scenario.name if script.schedule.scenario else "?"
                    stype_val = (
                        script.schedule.schedule_type.value
                        if hasattr(script.schedule.schedule_type, "value")
                        else str(script.schedule.schedule_type)
                    )
                    type_style = _TYPE_STYLES.get(stype_val, "")

                    hdr_parts = [f"[bold]s{session_id}[/]"]
                    hdr_parts.append(
                        f"[{type_style}]{stype_val}[/]" if type_style else stype_val
                    )
                    hdr_parts.append(rich_escape(sname))
                    if script.schedule.start_time:
                        _tfmt = lambda t: (
                            t.strftime("%H:%M") if hasattr(t, "strftime") else str(t)[:5]
                        )
                        time_str = _tfmt(script.schedule.start_time)
                        if script.schedule.end_time:
                            time_str += f"→{_tfmt(script.schedule.end_time)}"
                        hdr_parts.append(f"[dim]{time_str}[/]")
                    mem_time = getattr(script.schedule, "memory_topic_time", None)
                    if mem_time:
                        _mfmt = (
                            mem_time.strftime("%m-%d %H:%M")
                            if hasattr(mem_time, "strftime")
                            else str(mem_time)[:16]
                        )
                        hdr_parts.append(f"[dim]记忆:{_mfmt}[/]")

                    _progress.update(_task_id, advance=1, description=f"s{session_id} {sname}")
                    console.print(f"\n  {'  '.join(hdr_parts)}")
                    stage_lines = "\n".join(
                        f"    [dim]{i+1:2d}.[/] {_highlight_stage_desc(stage.description)}"
                        for i, stage in enumerate(script.stages)
                    )
                    if stage_lines:
                        console.print(stage_lines)

                if output_manager:
                    output_manager.log_script(script, script_id=session_id)

        except KeyboardInterrupt:
            if enable_console:
                console.print(f"\n  [yellow]⚠ 中断！已完成 {scripts_done}/{len(skeletons)} scripts[/]")
            for fut in future_to_session:
                fut.cancel()
        finally:
            executor.shutdown(wait=False, cancel_futures=True)
    finally:
        if _progress is not None:
            _progress.stop()
            _progress = None

    # ================================================================
    # Summary & Export (always runs, even after interrupt)
    # ================================================================
    elapsed = time.time() - t0

    if enable_console:
        from rich.panel import Panel

        template_days = {
            (getattr(sched, "template_context", None) or {}).get("day_index")
            for _, sched in skeletons
            if (getattr(sched, "template_context", None) or {}).get("layout") == "weekday_template"
        }
        line1 = f"[dim]耗时:[/] [bold]{elapsed:.1f}s[/]"
        if template_days:
            line1 += f"  [dim]Days:[/] [bold]{day_count or len(template_days)}[/]"
        line1 += (
            f"  [dim]Sessions:[/] [bold]{len(skeletons)}[/]"
            f"  [dim]Scripts:[/] [bold]{scripts_done}/{len(skeletons)}[/]"
        )
        line2 = (
            f"[dim]Test Chains:[/] [bold]{len(test_chains)}[/]"
            f"  [dim]Answer Specs:[/] [bold]{len(compiled_specs)}[/]"
            f"  [dim]Nav Facts:[/] [bold]{len(nav_facts)}[/]"
        )
        console.print()
        console.print(Panel(f"{line1}\n{line2}", title="[bold]Summary[/]", border_style="green"))

    if not scripts_archive:
        if enable_console:
            console.print("  [yellow]没有生成任何 script，跳过导出[/]")
        return None

    answer_bank_version = None
    if benchmark_profile_id:
        try:
            from miletalk.evaluation.benchmark.answer_bank import get_answer_bank_version
            answer_bank_version = get_answer_bank_version()
        except Exception:
            pass

    config_snapshot = {
        "number_of_groups": len(skeletons),
        "session_count": len(skeletons),
        "day_count": day_count or 0,
        "schedule_layout": schedule_layout,
        "memory_count": memory_count,
        "navigation_count": navigation_count,
        "gap_range": list(gap_range),
        "memory_gap_day_range": list(memory_gap_day_range or gap_range),
        "workday_optional_range": list(workday_optional_range),
        "weekend_optional_range": list(weekend_optional_range),
        "calendar_anchor_date": calendar_anchor_date or "",
        "topic_counts": topic_counts or {},
    }

    scripts_by_session = {
        int(sid_str): sj for sid_str, sj in scripts_archive.items()
    }

    bundle = WorkloadBundle.from_pipeline(
        user_profile=user_profile,
        scripts_by_session=scripts_by_session,
        config=config_snapshot,
        navigation_facts=nav_facts,
        world_fixtures=[],
        test_chains=test_chains,
        answer_specs=compiled_specs,
        description=f"Auto-generated workload ({memory_count}M/{navigation_count}N, gap {gap_range})",
        answer_bank_version=answer_bank_version,
    )

    workload_file = output_manager.save_workload(bundle)
    if enable_console:
        console.print(f"  [green]→ {workload_file}[/]")

    return bundle


# ────────────────────────────────────────────────────────────────
# Console helpers (extracted from build_workload for readability)
# ────────────────────────────────────────────────────────────────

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
    from rich.tree import Tree
    from rich.markup import escape as rich_escape
    from miletalk.core.models import PreSchedule, MemorySchedule, NavigationSchedule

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
    allocator: TestCaseAllocator,
    test_chains: list,
    total_topics: int,
) -> None:
    """Render allocator results (topic chains + additional test chains) as Rich Tables."""
    from rich.table import Table as RichTable
    from rich.markup import escape as rich_escape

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


def _extract_nav_fact(script: Script, session_id: int, nav_facts: list) -> None:
    """Extract canonical navigation fact from a script if applicable."""
    fact = _extract_nav_fact_to_value(script, session_id)
    if fact is not None:
        nav_facts.append(fact)


def _extract_nav_fact_to_value(script: Script, session_id: int) -> Optional[NavigationFact]:
    """Return canonical navigation fact from a script if applicable, else None."""
    from miletalk.evaluation.pipeline.helpers import _extract_canonical_nav_fact
    record = _extract_canonical_nav_fact(script, session_id)
    if record is None:
        return None
    ts = record.timestamp.replace(tzinfo=None) if record.timestamp.tzinfo else record.timestamp
    return NavigationFact(
        destination=record.destination,
        timestamp=ts.isoformat(),
        metadata=record.metadata,
    )

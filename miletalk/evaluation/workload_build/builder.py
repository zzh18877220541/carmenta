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

import logging
import time
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Dict, List, Optional

from miletalk.core.models import NavigationSchedule, UserProfile, Script
from miletalk.evaluation.workload_build.testcase_allocator import TestCaseAllocator
from miletalk.evaluation.workload_build.answer_compiler import get_benchmark_compiler
from miletalk.evaluation.workload_build.build_console import (
    _TYPE_STYLES,
    _highlight_stage_desc,
    _print_allocator_results,
    _print_skeleton_tree,
)
from miletalk.evaluation.workload_build.navigation_fill import (
    extract_nav_fact_to_value,
    fill_navigation_schedules_from_facts,
)
from miletalk.evaluation.workload import (
    WorkloadBundle,
    NavigationFact,
)
from miletalk.evaluation.cases.resolver import sync_stage_test_refs_for_script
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
    compact_case_packing: bool = False,
    seed: Optional[int] = None,
    benchmark_profile_id: Optional[str] = None,
    callback_factory=None,
    topic_counts: Optional[Dict[str, int]] = None,
    enable_console: bool = True,
) -> WorkloadBundle:
    """Build a workload using the three-stage pipeline."""
    t0 = time.time()
    scripts_archive: Dict[str, Dict] = {}
    script_objects_by_session: Dict[int, Script] = {}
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
            compact_case_packing=compact_case_packing,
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
        from miletalk.evaluation.runtime.helpers import _prefill_route_for_script
        from miletalk.evaluation.review.scoring import populate_case_metadata
        from miletalk.evaluation.cases.resolver import (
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
            sync_stage_test_refs_for_script(script, bindings_for_sync)

            nav_fact = extract_nav_fact_to_value(script, session_id)
            return {
                "session_id": session_id,
                "script": script,
                "new_specs": new_specs,
                "bindings_for_sync": bindings_for_sync,
                "nav_fact": nav_fact,
            }

        def _handle_session_result(result: dict) -> None:
            nonlocal scripts_done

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
            script_objects_by_session[session_id] = script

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

        import os as _os
        _env_workers = _os.getenv("MILETALK_STAGE3_WORKERS")
        _default_workers = 4
        if _env_workers:
            try:
                _default_workers = max(1, int(_env_workers))
            except ValueError:
                pass

        def _run_session_batch(session_items: list[tuple[int, Any]]) -> bool:
            if not session_items:
                return True
            max_workers = min(_default_workers, max(1, len(session_items)))
            executor = ThreadPoolExecutor(
                max_workers=max_workers,
                thread_name_prefix="screenwriter",
            )
            future_to_session = {}
            try:
                ordered_futures = []
                for session_id, schedule in session_items:
                    topics = allocations.get(session_id, [])
                    fut = executor.submit(_process_session, session_id, schedule, topics)
                    future_to_session[fut] = session_id
                    ordered_futures.append(fut)

                # 生成并发，但按传入顺序消费结果，保证 archive/spec/nav_facts 有序。
                for fut in ordered_futures:
                    _handle_session_result(fut.result())
                return True
            except KeyboardInterrupt:
                if enable_console:
                    console.print(
                        f"\n  [yellow]⚠ 中断！已完成 {scripts_done}/{len(skeletons)} scripts[/]"
                    )
                for fut in future_to_session:
                    fut.cancel()
                return False
            finally:
                executor.shutdown(wait=False, cancel_futures=True)

        navigation_sessions = [
            (session_id, schedule)
            for session_id, schedule in skeletons
            if isinstance(schedule, NavigationSchedule)
        ]
        non_navigation_sessions = [
            (session_id, schedule)
            for session_id, schedule in skeletons
            if not isinstance(schedule, NavigationSchedule)
        ]

        if _run_session_batch(non_navigation_sessions):
            fill_navigation_schedules_from_facts(
                navigation_sessions,
                nav_facts,
                seed=seed,
            )
            _run_session_batch(navigation_sessions)
    finally:
        if _progress is not None:
            _progress.stop()
            _progress = None
        _log_scripts_in_session_order(output_manager, script_objects_by_session)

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
            from miletalk.data_catalog.answer_bank import get_answer_bank_version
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
        "compact_case_packing": compact_case_packing,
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
        test_chains=test_chains,
        answer_specs=compiled_specs,
        description=f"Auto-generated workload ({memory_count}M/{navigation_count}N, gap {gap_range})",
        answer_bank_version=answer_bank_version,
    )

    workload_file = output_manager.save_workload(bundle)
    if enable_console:
        console.print(f"  [green]→ {workload_file}[/]")

    return bundle


def _log_scripts_in_session_order(
    output_manager: OutputManager,
    script_objects_by_session: Dict[int, Script],
) -> None:
    """Write build script logs in the same order as WorkloadBundle.scripts."""
    if not output_manager:
        return
    for session_id in sorted(script_objects_by_session):
        output_manager.log_script(
            script_objects_by_session[session_id],
            script_id=session_id,
        )

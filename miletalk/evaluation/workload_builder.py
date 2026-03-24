"""
Three-stage workload builder -- replaces the old workload_only path in orchestrator.

Stage 1: Session Scheduler  -> generate session skeletons
Stage 2: TestCase Allocator  -> allocate test-cases and topics to sessions
Stage 3: Screenwriter        -> generate scripts from skeletons + topics

Usage:
    from miletalk.evaluation.workload_builder import build_workload
    bundle = build_workload(user_profile, config)
"""
from __future__ import annotations

import json
import logging
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from miletalk.core.models import UserProfile, Script
from miletalk.evaluation.testcase_allocator import TestCaseAllocator, TestAssignment
from miletalk.evaluation.testchain.answer_compiler import get_benchmark_compiler
from miletalk.evaluation.workload import (
    WorkloadBundle,
    NavigationFact,
)
from miletalk.presentation.output_manager import OutputManager

logger = logging.getLogger(__name__)


def _c(text: str, tone: str) -> str:
    from miletalk.configs.display import colorize
    return colorize(text, tone)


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

    def _print(msg: str, tone: str = "info"):
        if enable_console:
            print(_c(msg, tone))

    def _print_raw(msg: str):
        if enable_console:
            print(msg)

    try:
        # ================================================================
        # Stage 1: Session Scheduler
        # ================================================================
        _print(f"\n{'='*60}", "banner")
        _print(f"  Stage 1: Session Scheduler", "title")
        _print(f"{'='*60}", "banner")

        from miletalk.evaluation.scheduler import script_schedule_factory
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
            template_days = sorted(
                {
                    (getattr(sched, "template_context", None) or {}).get("day_index")
                    for _, sched in skeletons
                    if (getattr(sched, "template_context", None) or {}).get("layout") == "weekday_template"
                }
            )
            if template_days:
                total_days = day_count or len(template_days)
                _print(f"  → {total_days} days expanded into {len(skeletons)} session skeletons", "success")
            else:
                _print(f"  → {len(skeletons)} session skeletons generated", "success")
            from miletalk.core.models import PreSchedule, MemorySchedule, NavigationSchedule
            mem_id_to_sid = {getattr(s, "id", ""): sid for sid, s in skeletons}
            TYPE_COLORS = {"standard": "info", "pre": "warning", "memory": "banner", "navigation": "success"}
            SLOT_LABELS = {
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
            grouped: Dict[int, List[tuple]] = {}
            for sid, sched in skeletons:
                day_index = (getattr(sched, "template_context", None) or {}).get("day_index")
                if day_index is None:
                    day_index = -1
                grouped.setdefault(day_index, []).append((sid, sched))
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
                        weekday = ""
                    _print_raw(f"     Day {day_index:02d} | {day_type} | {calendar_date} ({weekday})")
                for idx, (sid, sched) in enumerate(day_entries):
                    branch = "└─" if idx == len(day_entries) - 1 else "├─"
                    stype = sched.schedule_type.value if hasattr(sched.schedule_type, "value") else str(sched.schedule_type)
                    sname = sched.scenario.name if sched.scenario else "?"
                    ctx = getattr(sched, "template_context", None) or {}
                    slot_tag = ctx.get("slot_tag", "")
                    slot_label = SLOT_LABELS.get(slot_tag, slot_tag)
                    link = ""
                    if isinstance(sched, PreSchedule):
                        mem_sid = mem_id_to_sid.get(sched.related_memory_schedule_id, "?")
                        mem_sched = next((target for _, target in skeletons if getattr(target, "id", None) == sched.related_memory_schedule_id), None)
                        mem_ctx = getattr(mem_sched, "template_context", None) or {}
                        memory_day = mem_ctx.get("day_index")
                        gap_days = getattr(sched, "gap_days", None)
                        if gap_days is not None:
                            link = _c(f"  → memory=Day {memory_day} s{mem_sid} (gap_days={gap_days})", "detail")
                        else:
                            link = _c(f"  → memory=s{mem_sid} (gap={sched.insert_number})", "detail")
                    elif isinstance(sched, MemorySchedule):
                        pre_sid = mem_id_to_sid.get(sched.related_pre_schedule_id, "?")
                        pre_sched = next((target for _, target in skeletons if getattr(target, "id", None) == sched.related_pre_schedule_id), None)
                        pre_ctx = getattr(pre_sched, "template_context", None) or {}
                        pre_day = pre_ctx.get("day_index")
                        link = _c(f"  ← pre=Day {pre_day} s{pre_sid}", "detail")
                    elif isinstance(sched, NavigationSchedule):
                        min_days = getattr(sched.scenario, "min_days_before", 0)
                        link = _c(f"  (link={sched.pre_link_number}, min_days_before={min_days}, correct={sched.correct})", "detail")
                    tc = TYPE_COLORS.get(stype, "info")
                    slot_hint = f"[{slot_label}]" if slot_label else ""
                    _print_raw(f"       {branch} s{sid:<3d} {_c(f'{stype:<12s}', tc)} {sname} {slot_hint}{link}")

        # ================================================================
        # Stage 2: TestCase Allocator
        # ================================================================
        _print(f"\n{'='*60}", "banner")
        _print(f"  Stage 2: TestCase Allocator", "title")
        _print(f"{'='*60}", "banner")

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
            _print(f"  → {len(test_chains)} test chains, {total_topics} topic assignments", "success")

            if hasattr(allocator, '_chains') and allocator._chains:
                _print(f"  → {len(allocator._chains)} topic chains:", "info")
                for c in allocator._chains:
                    cat_color = "banner" if c.category == "preference" else "info"
                    chain_str = _c(f"setup=s{c.setup_session}", "detail")
                    if c.recall_session:
                        chain_str += _c(" → ", "detail") + _c(f"recall=s{c.recall_session}", "success")
                    if c.update_session:
                        chain_str += _c(" → ", "detail") + _c(f"update=s{c.update_session}", "warning")
                    if c.post_update_recall_session:
                        chain_str += _c(" → ", "detail") + _c(f"recall=s{c.post_update_recall_session}", "success")
                    if c.in_second_round:
                        if c.update2_session:
                            chain_str += _c(" → ", "detail") + _c(f"u2=s{c.update2_session}", "warning")
                        if c.post_update2_recall_session:
                            chain_str += _c(" → ", "detail") + _c(f"r2=s{c.post_update2_recall_session}", "success")
                    _print_raw(f"     {_c(f'[{c.category:12s}]', cat_color)} {c.topic_id[:30]:<30s} {chain_str}")

            non_chain = [
                chain for chain in test_chains
                if chain.case_type.value in ("schedule_recall", "navigation_recall", "avoidance", "reasoning")
            ]
            if non_chain:
                _print(f"  → {len(non_chain)} session-native test chains:", "info")
                for chain in non_chain:
                    trigger_session = next(
                        (
                            node.session_id
                            for node in chain.nodes
                            if node.stage in ("recall", "implicit_recall", "verify")
                        ),
                        None,
                    )
                    _print_raw(
                        f"     {_c(f'[{chain.case_type.value:20s}]', 'detail')} trigger=s{trigger_session}"
                    )

        # ================================================================
        # Stage 3: Screenwriter
        # ================================================================
        _print(f"\n{'='*60}", "banner")
        _print(f"  Stage 3: Screenwriter", "title")
        _print(f"{'='*60}", "banner")

        from miletalk.evaluation.agents.screenwriter import screenwriter

        for session_id, schedule in skeletons:
            topics = allocations.get(session_id, [])

            script = screenwriter.generate_script(
                schedule=schedule,
                topic_assignments=topics,
                user_profile=user_profile,
                callback_factory=callback_factory,
                script_id=session_id,
                topic_counts=topic_counts,
            )

            bindings = allocator.build_test_bindings_for_session(session_id)
            from miletalk.evaluation.testchain.resolver import set_schedule_test_bindings
            set_schedule_test_bindings(script.schedule.id, bindings)

            from miletalk.evaluation.agents.location_planner import get_location_planner
            location_planner = get_location_planner()
            script = location_planner.plan_locations(
                scenario=script.schedule.scenario,
                script=script,
                user_profile=user_profile,
            )

            from miletalk.evaluation.pipeline.helpers import _prefill_route_for_script
            _prefill_route_for_script(script)

            from miletalk.evaluation.scoring import populate_case_metadata
            populate_case_metadata(script, session_id)

            compiler = get_benchmark_compiler(seed=seed)
            new_specs = compiler.compile_for_script(script, session_id, user_profile=user_profile)
            allocator.sync_answer_spec_ids_for_session(session_id, bindings)
            compiled_specs.extend(new_specs)

            scripts_archive[str(session_id)] = script.model_dump(
                mode="json", serialize_as_any=True,
            )

            _extract_nav_fact(script, session_id, nav_facts)
            scripts_done += 1

            if enable_console:
                from miletalk.presentation.formatters.console import ConsoleOutputFormatter
                _console = ConsoleOutputFormatter()
                sname = script.schedule.scenario.name if script.schedule.scenario else "?"
                _console.session_start(
                    session_id=session_id,
                    total_sessions=len(skeletons),
                    scenario_name=sname,
                    start_time=script.schedule.start_time,
                    end_time=script.schedule.end_time,
                    memory_topic_time=getattr(script.schedule, "memory_topic_time", None),
                )
                for i, stage in enumerate(script.stages):
                    desc = stage.description[:90]
                    _print_raw(f"  {_c(f'{i+1:2d}.', 'detail')} {desc}")

            if output_manager:
                output_manager.log_script(script, script_id=session_id)

    except KeyboardInterrupt:
        _print(f"\n  ⚠ 中断！已完成 {scripts_done}/{len(skeletons)} scripts", "warning")

    # ================================================================
    # Summary & Export (always runs, even after interrupt)
    # ================================================================
    elapsed = time.time() - t0
    _print(f"\n{'='*60}", "banner")
    _print(f"  Summary", "title")
    _print(f"{'='*60}", "banner")
    template_days = {
        (getattr(sched, "template_context", None) or {}).get("day_index")
        for _, sched in skeletons
        if (getattr(sched, "template_context", None) or {}).get("layout") == "weekday_template"
    }
    if template_days:
        _print(
            f"  耗时: {elapsed:.1f}s | Days: {day_count or len(template_days)} | Sessions: {len(skeletons)} | "
            f"Scripts: {scripts_done}/{len(skeletons)} | Test Chains: {len(test_chains)}",
            "info",
        )
    else:
        _print(
            f"  耗时: {elapsed:.1f}s | Sessions: {len(skeletons)} | Scripts: {scripts_done}/{len(skeletons)} | Test Chains: {len(test_chains)}",
            "info",
        )
    _print(f"  Answer Specs: {len(compiled_specs)} | Nav Facts: {len(nav_facts)}", "info")

    if not scripts_archive:
        _print("  没有生成任何 script，跳过导出", "warning")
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
    _print(f"  → {workload_file}", "success")

    return bundle


def _extract_nav_fact(script: Script, session_id: int, nav_facts: list) -> None:
    """Extract canonical navigation fact from a script if applicable."""
    from miletalk.core.models import NavigationRecord
    from miletalk.evaluation.pipeline.helpers import _extract_canonical_nav_fact
    record = _extract_canonical_nav_fact(script, session_id)
    if record is not None:
        ts = record.timestamp.replace(tzinfo=None) if record.timestamp.tzinfo else record.timestamp
        nav_facts.append(NavigationFact(
            destination=record.destination,
            timestamp=ts.isoformat(),
            metadata=record.metadata,
        ))

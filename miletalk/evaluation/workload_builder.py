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
from pathlib import Path
from typing import Any, Dict, List, Optional

from miletalk.core.models import UserProfile, Script
from miletalk.evaluation.testcase_allocator import TestCaseAllocator, TestAssignment
from miletalk.evaluation.testchain.answer_compiler import get_benchmark_compiler
from miletalk.evaluation.testchain.answer_specs import serialize_answer_specs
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
    memory_count: int = 2,
    navigation_count: int = 2,
    gap_range: tuple = (0, 5),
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
    test_cases: list = []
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
            memory_count=memory_count,
            navigation_count=navigation_count,
            gap_range=gap_range,
            user_profile=user_profile,
        )

        if enable_console:
            _print(f"  → {len(skeletons)} session skeletons generated", "success")
            from miletalk.core.models import PreSchedule, MemorySchedule, NavigationSchedule
            mem_id_to_sid = {getattr(s, "id", ""): sid for sid, s in skeletons}
            TYPE_COLORS = {"standard": "info", "pre": "warning", "memory": "banner", "navigation": "success"}
            for sid, sched in skeletons:
                stype = sched.schedule_type.value if hasattr(sched.schedule_type, "value") else str(sched.schedule_type)
                sname = sched.scenario.name if sched.scenario else "?"
                link = ""
                if isinstance(sched, PreSchedule):
                    mem_sid = mem_id_to_sid.get(sched.related_memory_schedule_id, "?")
                    link = _c(f"  → memory=#{mem_sid} (gap={sched.insert_number})", "detail")
                elif isinstance(sched, MemorySchedule):
                    pre_sid = mem_id_to_sid.get(sched.related_pre_schedule_id, "?")
                    link = _c(f"  ← pre=#{pre_sid}", "detail")
                elif isinstance(sched, NavigationSchedule):
                    link = _c(f"  (link={sched.pre_link_number}, correct={sched.correct})", "detail")
                tc = TYPE_COLORS.get(stype, "info")
                _print_raw(f"     #{sid:<3d} {_c(f'{stype:<12s}', tc)} {sname}{link}")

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
        test_cases = allocator.test_cases

        total_topics = sum(len(v) for v in allocations.values())
        if enable_console:
            _print(f"  → {len(test_cases)} test cases, {total_topics} topic assignments", "success")

            if hasattr(allocator, '_chains') and allocator._chains:
                _print(f"  → {len(allocator._chains)} topic chains:", "info")
                for c in allocator._chains:
                    cat_color = "banner" if c.category == "preference" else "info"
                    chain_str = _c(f"setup=#{c.setup_session}", "detail")
                    if c.recall_session:
                        chain_str += _c(" → ", "detail") + _c(f"recall=#{c.recall_session}", "success")
                    if c.update_session:
                        chain_str += _c(" → ", "detail") + _c(f"update=#{c.update_session}", "warning")
                    if c.post_update_recall_session:
                        chain_str += _c(" → ", "detail") + _c(f"recall=#{c.post_update_recall_session}", "success")
                    if c.in_second_round:
                        if c.update2_session:
                            chain_str += _c(" → ", "detail") + _c(f"u2=#{c.update2_session}", "warning")
                        if c.post_update2_recall_session:
                            chain_str += _c(" → ", "detail") + _c(f"r2=#{c.post_update2_recall_session}", "success")
                    _print_raw(f"     {_c(f'[{c.category:12s}]', cat_color)} {c.topic_id[:30]:<30s} {chain_str}")

            non_chain = [tc for tc in test_cases if tc.primary_case_type in ("schedule_recall", "navigation_recall", "avoidance", "reasoning")]
            if non_chain:
                _print(f"  → {len(non_chain)} session-native test cases:", "info")
                for tc in non_chain:
                    _print_raw(f"     {_c(f'[{tc.primary_case_type:20s}]', 'detail')} trigger=#{tc.trigger_session_id}")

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
            script.test_bindings = bindings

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
    _print(f"  耗时: {elapsed:.1f}s | Sessions: {len(skeletons)} | Scripts: {scripts_done}/{len(skeletons)} | Test Cases: {len(test_cases)}", "info")
    _print(f"  Answer Specs: {len(compiled_specs)} | Nav Facts: {len(nav_facts)}", "info")

    from miletalk.utils.profiler import is_profiling_enabled, get_profiler
    from miletalk.utils.token_tracker import is_token_tracking_enabled, get_token_tracker
    if is_profiling_enabled():
        get_profiler().print_report()
    if is_token_tracking_enabled():
        get_token_tracker().print_report()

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
        "memory_count": memory_count,
        "navigation_count": navigation_count,
        "gap_range": list(gap_range),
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
        answers={},
        test_cases=test_cases,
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

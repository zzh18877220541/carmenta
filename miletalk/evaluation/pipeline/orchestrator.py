"""EvaluationPipeline 主编排类及向后兼容入口"""
from __future__ import annotations

import json
import signal
import sys
import threading
import traceback
from datetime import datetime
from pathlib import Path
from queue import Queue, Empty
from typing import List, Dict, Any, Optional, Tuple, Callable

from miletalk.evaluation.agents import (
    screenwriter,
    HistorySyncState,
    NavigationSyncState,  # backward-compat alias
    profile_generator,
    reviewer,
    get_world_knowledge_agent,
)
from miletalk.evaluation.agents.location_planner import get_location_planner
from miletalk.evaluation.scheduler import script_schedule_factory
from miletalk.assistants import (
    AssistantInterface,
    AssistantContext,
    AssistantType,
    create_assistant,
)
from miletalk.resgistry import TOPICS, TOOL_TOPICS
from miletalk.core.models import (
    Script,
    Session,
    Conversation,
    UserProfile,
    Memory,
    NavigationRecord,
)
from miletalk.core.memorytools import MemoryTools
from miletalk.core.navigationtools import NavigationTools
from miletalk.core.tools import set_navigation_tools
from miletalk.core.answer_store import AnswerStore
from miletalk.presentation.output_manager import OutputManager, PromptLoggingCallbackFactory
from miletalk.utils.checkpoint import (
    CheckpointManager,
    PipelineState,
    restore_pipeline_from_state,
    snapshot_pipeline_state,
)
from miletalk.presentation.formatters.console import ConsoleOutputFormatter
from miletalk.evaluation.testchain.registry import TestCaseRegistry
from miletalk.evaluation.testchain.answer_compiler import get_benchmark_compiler
from miletalk.evaluation.testchain.answer_specs import serialize_answer_specs, deserialize_answer_specs
from miletalk.evaluation.testchain.resolver import get_test_bindings
from miletalk.evaluation.pipeline.helpers import (
    PipelineResult,
    SessionContext,
    _prefill_route_for_script,
    _extract_canonical_nav_fact,
    _pipeline_log,
    _get_topic_manager_checkpoint_state,
    _serialize_checkpoint_conversation,
)
from miletalk.evaluation.pipeline.navigation_runtime import NavigationRuntimeMixin
from miletalk.evaluation.pipeline.answer_capture import AnswerCaptureMixin
from miletalk.evaluation.pipeline.session_runner import SessionRunnerMixin


class EvaluationPipeline(NavigationRuntimeMixin, AnswerCaptureMixin, SessionRunnerMixin):
    """
    评估流水线

    职责：
    1. 编排数据流（脚本生成、用户模拟）
    2. 调用被评估助手
    3. 评估助手表现
    """

    def __init__(
        self,
        assistant: AssistantInterface,
        memory_tools: Optional[MemoryTools] = None,
        navigation_tools: Optional[NavigationTools] = None,
        output_manager: Optional[OutputManager] = None,
        enable_console: bool = True,
        answer_store: Optional[AnswerStore] = None,
    ):
        self.assistant = assistant
        self.memory_tools = memory_tools
        self.navigation_tools = navigation_tools
        self.output_manager = output_manager
        self.enable_console = enable_console
        self.answer_store = answer_store

        from miletalk.evaluation.scoring import MileTalkScorer
        self.scorer = MileTalkScorer()

        if navigation_tools:
            set_navigation_tools(navigation_tools)

        self.formatter = ConsoleOutputFormatter() if enable_console else None
        self.callback_factory = PromptLoggingCallbackFactory(output_manager) if output_manager else None

        self._scripts_archive: Dict[str, Dict] = {}
        self.controller = None
        self.memory_tracker = None
        self._checkpoint_config: Dict[str, Any] = {}
        self._workload_path: Optional[str] = None
        self._benchmark_profile_id: Optional[str] = None
        self._navigation_waypoints_filled: bool = False
        self._test_registry = TestCaseRegistry()
        self._history_sync_state: Optional[HistorySyncState] = None  # set in run()
        self._compiled_answer_specs: list = []  # CompiledAnswerSpec list, accumulated across scripts

    # ------------------------------------------------------------------
    # Topic 生命周期
    # ------------------------------------------------------------------

    def _apply_topic_manager_lifecycle(self, session: Session) -> None:
        """根据 session 结果推进 recalled / updated 生命周期。"""
        if not session.script:
            return

        from miletalk.evaluation.testchain.topic_lifecycle import (
            get_preference_topic_manager,
            get_procedural_topic_manager,
        )

        pref_manager = get_preference_topic_manager()
        proc_manager = get_procedural_topic_manager()

        if session.terminated_early:
            return

        for topic_id in session.script.topics:
            if topic_id in pref_manager._topics:
                pref_manager.unlock(topic_id)
            if topic_id in proc_manager._topics:
                proc_manager.unlock(topic_id)

        for binding in get_test_bindings(session.script):
            payload_kind = getattr(binding, "payload_kind", None)
            lifecycle_stage = getattr(binding, "lifecycle_stage", None)
            topic_id = getattr(binding, "topic_id", None)
            if not topic_id or payload_kind not in {"preference", "procedural"}:
                continue
            if lifecycle_stage == "recall" and getattr(binding, "is_primary", False):
                if payload_kind == "preference" and topic_id in pref_manager._topics:
                    pref_manager.mark_recalled(topic_id)
                if payload_kind == "procedural" and topic_id in proc_manager._topics:
                    proc_manager.mark_recalled(topic_id)
            if lifecycle_stage == "update" and getattr(binding, "is_primary", False):
                if payload_kind == "preference" and topic_id in pref_manager._topics:
                    pref_manager.mark_updated(topic_id)
                if payload_kind == "procedural" and topic_id in proc_manager._topics:
                    proc_manager.mark_updated(topic_id)

    # ------------------------------------------------------------------
    # Checkpoint 辅助
    # ------------------------------------------------------------------

    def _build_pipeline_state_snapshot(
        self,
        *,
        user_profile,
        conversation,
        sessions_completed: int,
        total_groups: int,
        groups_started: Optional[int] = None,
        config: Optional[Dict[str, Any]] = None,
        current_session_id: Optional[int] = None,
        current_turn_id: Optional[int] = None,
        current_script=None,
    ) -> PipelineState:
        preference_manager_state, procedural_manager_state = _get_topic_manager_checkpoint_state()
        effective_groups_started = sessions_completed if groups_started is None else groups_started
        effective_config = self._checkpoint_config if config is None else config

        _hist = self._history_sync_state
        # 序列化 compiled_answer_specs -> List[Dict]
        from miletalk.evaluation.testchain.answer_specs import serialize_answer_specs as _ser_specs
        compiled_specs_raw = list(_ser_specs(self._compiled_answer_specs))
        return snapshot_pipeline_state(
            user_profile=user_profile,
            conversation=conversation,
            memory_tools=self.memory_tools,
            navigation_tools=self.navigation_tools,
            sessions_completed=sessions_completed,
            history_scripts_ready=_hist.history_scripts_ready if _hist else sessions_completed,
            canonical_navigation_facts=_hist.get_canonical_facts_as_dicts() if _hist else [],
            total_groups=total_groups,
            groups_started=effective_groups_started,
            config=effective_config,
            answers=self.answer_store.get_all_answers() if self.answer_store else {},
            preference_manager_state=preference_manager_state,
            procedural_manager_state=procedural_manager_state,
            scripts=self._scripts_archive,
            test_cases=self._test_registry.as_list(),
            memory_snapshots_index=self.memory_tracker.index if self.memory_tracker else {},
            current_session_id=current_session_id,
            current_turn_id=current_turn_id,
            current_script=current_script,
            answer_specs=compiled_specs_raw,
        )

    @staticmethod
    def _replace_checkpoint_state(
        checkpoint_manager: Optional[CheckpointManager],
        snapshot: PipelineState,
    ) -> None:
        if checkpoint_manager is None:
            return
        checkpoint_manager.replace_state(snapshot)

    @staticmethod
    def _can_produce_next_script(
        produced_scripts: int,
        sessions_completed: int,
        max_lookahead: int,
    ) -> bool:
        if max_lookahead < 0:
            return True
        return (produced_scripts - sessions_completed) < max_lookahead

    # ------------------------------------------------------------------
    # Benchmark Answer Compiler 辅助
    # ------------------------------------------------------------------

    def _compile_and_store_answer_specs(self, script, session_id: int, user_profile=None) -> None:
        """为已物化的 script 编译 CompiledAnswerSpec 并追加到 _compiled_answer_specs。"""
        try:
            from miletalk.evaluation.testchain.answer_compiler import get_benchmark_compiler
            compiler = get_benchmark_compiler()
            new_specs = compiler.compile_for_script(script, session_id, user_profile=user_profile)
            self._compiled_answer_specs.extend(new_specs)

            if new_specs:
                for binding in get_test_bindings(script):
                    test_id = getattr(binding, "test_id", None)
                    answer_spec_id = getattr(binding, "answer_spec_id", None)
                    if not test_id or not answer_spec_id:
                        continue
                    test_case = self._test_registry.cases.get(test_id)
                    if test_case is not None and answer_spec_id not in test_case.answer_spec_ids:
                        test_case.answer_spec_ids.append(answer_spec_id)

                # compile_for_script 可能回填 binding.answer_spec_id；同步刷新 scripts archive。
                self._scripts_archive[str(session_id)] = script.model_dump(
                    mode="json", serialize_as_any=True
                )

            if new_specs and self.enable_console:
                kinds = [s.kind for s in new_specs]
                _pipeline_log(f"[AnswerCompiler] Session {session_id}: 编译 {len(new_specs)} specs {kinds}", "detail")
        except Exception as e:
            _pipeline_log(f"[AnswerCompiler] Session {session_id} 编译失败（跳过）: {e}", "warning")

    # ------------------------------------------------------------------
    # Workload 导出
    # ------------------------------------------------------------------

    def _export_workload(
        self,
        *,
        user_profile,
        number_of_groups: int,
        memory_ratio: float,
        navigation_ratio: float,
        insert_range,
        topic_counts,
    ) -> None:
        """将 _scripts_archive 导出为 workload bundle JSON"""
        from miletalk.evaluation.workload import (
            WorkloadBundle,
            NavigationFact,
            SessionWorldFixtures,
            WorldFixtureEntry,
        )
        from miletalk.config import AVOIDANCE_RATIO, PREFERENCE_REASONING_RATIO

        # 导出 canonical navigation facts（来自已物化脚本，而非 runtime tool 调用记录）
        nav_facts: List[NavigationFact] = []
        if self._history_sync_state and self._history_sync_state._canonical_records:
            for record in self._history_sync_state._canonical_records.values():
                ts = record.timestamp.replace(tzinfo=None) if record.timestamp.tzinfo else record.timestamp
                nav_facts.append(NavigationFact(
                    destination=record.destination,
                    timestamp=ts.isoformat(),
                    metadata=record.metadata,
                ))
        elif self.navigation_tools:
            # 回退：live 模式下如果 canonical 为空，使用 runtime records（兼容旧行为）
            for record in self.navigation_tools._records.values():
                ts = record.timestamp.replace(tzinfo=None) if record.timestamp.tzinfo else record.timestamp
                nav_facts.append(NavigationFact(
                    destination=record.destination,
                    timestamp=ts.isoformat(),
                    metadata=record.metadata,
                ))

        world_fixtures_list = []
        try:
            wk_agent = get_world_knowledge_agent()
            raw_fixtures = wk_agent.get_recorded_fixtures()
            if raw_fixtures:
                grouped: Dict[int, list] = {}
                for f in raw_fixtures:
                    sid = f.get("session_id", 0)
                    grouped.setdefault(sid, []).append(f)
                for sid in sorted(grouped):
                    entries = [
                        WorldFixtureEntry(
                            tool_name=f["tool_name"],
                            tool_args=f.get("tool_args", {}),
                            result=f.get("result"),
                        )
                        for f in grouped[sid]
                    ]
                    world_fixtures_list.append(SessionWorldFixtures(session_id=sid, fixtures=entries))
        except Exception:
            pass

        scripts_by_session: Dict[int, Dict] = {
            int(sid_str): script_json
            for sid_str, script_json in self._scripts_archive.items()
        }

        config = {
            "number_of_groups": number_of_groups,
            "memory_ratio": memory_ratio,
            "navigation_ratio": navigation_ratio,
            "avoidance_ratio": AVOIDANCE_RATIO,
            "preference_reasoning_ratio": PREFERENCE_REASONING_RATIO,
            "insert_range": list(insert_range) if insert_range else [1, 2],
            "topic_counts": topic_counts or {},
        }

        answers_snapshot = {}
        if self.answer_store:
            try:
                answers_snapshot = self.answer_store.get_all_answers()
            except Exception:
                pass

        test_cases_snapshot = self._test_registry.as_list()
        if not test_cases_snapshot:
            scheduler_cases = getattr(script_schedule_factory, "test_cases", {})
            test_cases_snapshot = list(scheduler_cases.values())

        answer_bank_version = None
        if self._benchmark_profile_id:
            try:
                from miletalk.evaluation.benchmark.answer_bank import get_answer_bank_version
                answer_bank_version = get_answer_bank_version()
            except Exception:
                answer_bank_version = None

        bundle = WorkloadBundle.from_pipeline(
            user_profile=user_profile,
            scripts_by_session=scripts_by_session,
            config=config,
            navigation_facts=nav_facts,
            world_fixtures=world_fixtures_list,
            answers=answers_snapshot,
            test_cases=test_cases_snapshot,
            answer_specs=list(self._compiled_answer_specs),
            description=f"Auto-generated workload with {number_of_groups} sessions",
            answer_bank_version=answer_bank_version,
        )

        workload_file = self.output_manager.save_workload(bundle)
        if self.enable_console:
            print(f"📦 [Workload] 已导出冻结基准: {workload_file}")

    # ------------------------------------------------------------------
    # 助手上下文构建
    # ------------------------------------------------------------------

    def _build_assistant_context(
        self,
        script: Script,
        session: Session,
        memories: List[Memory],
        recalled_memories: List[Memory],
        user_profile: UserProfile,
        current_stage: str,
        stage_index: int,
        needs_user_info: bool = False,
        missing_info: str = "",
        has_reminder: bool = False,
        reminder_content: str = "",
    ) -> AssistantContext:
        """构建助手上下文"""
        schedule = script.schedule
        scenario = schedule.scenario
        start_time = getattr(schedule, "start_time", None)
        end_time = getattr(schedule, "end_time", None)

        current_location_dict = None
        from miletalk.core.amap_client import get_current_location as _get_sim_loc
        _sim_loc = _get_sim_loc()
        if _sim_loc and hasattr(_sim_loc, "coordinates") and _sim_loc.coordinates:
            current_location_dict = {
                "name": getattr(_sim_loc, "name", "当前位置"),
                "coordinates": list(_sim_loc.coordinates),
            }

        return AssistantContext(
            scenario={
                "name": scenario.name,
                "description": scenario.description or "",
            },
            current_stage=current_stage,
            stage_index=stage_index,
            total_stages=len(script.stages),
            current_time=start_time,
            end_time=end_time,
            turns=session.turns,
            memories=memories,
            recalled_memories=recalled_memories,
            needs_user_info=needs_user_info,
            missing_info=missing_info,
            has_reminder=has_reminder,
            reminder_content=reminder_content,
            user_profile=user_profile,
            schedule_type=schedule.schedule_type.value,
            current_location=current_location_dict,
        )

    # ------------------------------------------------------------------
    # 初始化 / checkpoint 恢复
    # ------------------------------------------------------------------

    def _init_or_restore(
        self,
        checkpoint_path,
        checkpoint_manager,
        enable_checkpoint,
        checkpoint_interval,
        skip_profile_generation=False,
        benchmark_profile_id: Optional[str] = None,
    ):
        """初始化或从 checkpoint 恢复用户档案和对话"""
        user_profile = None
        conversation = Conversation(id=1, sessions=[])
        sessions_completed = 0
        start_session_id = 1

        if checkpoint_path and Path(checkpoint_path).exists():
            if self.enable_console:
                print(f"📂 [Checkpoint] 从 {checkpoint_path} 恢复...")
            state = checkpoint_manager.load(Path(checkpoint_path)) if checkpoint_manager else PipelineState()
            mem_path = str(self.memory_tools.memory_file) if self.memory_tools else None
            nav_path = str(self.navigation_tools.navigation_file) if self.navigation_tools else None
            user_profile, conversation, self.memory_tools, self.navigation_tools = restore_pipeline_from_state(
                state, mem_path, nav_path, answer_store=self.answer_store
            )
            sessions_completed = state.sessions_completed
            start_session_id = sessions_completed + 1
            if conversation.sessions:
                last_session = conversation.sessions[-1]
                screenwriter.pre_time = last_session.started_at
                if self.enable_console:
                    print(f"📂 [Checkpoint] 恢复 pre_time = {last_session.started_at}")
            if state.scripts:
                self._scripts_archive = state.scripts
            if getattr(state, "test_cases", None):
                self._test_registry.restore_from_dicts(state.test_cases)
            if state.memory_snapshots_index and self.memory_tracker:
                self.memory_tracker.restore_index(state.memory_snapshots_index)
            # 恢复 canonical navigation facts
            canonical_facts = getattr(state, "canonical_navigation_facts", None) or []
            if canonical_facts and self._history_sync_state:
                from miletalk.core.models import NavigationRecord
                from datetime import datetime as _dt
                for fact_dict in canonical_facts:
                    ts = fact_dict.get("timestamp")
                    if isinstance(ts, str):
                        ts = _dt.fromisoformat(ts)
                    rec = NavigationRecord(
                        destination=fact_dict["destination"],
                        timestamp=ts,
                        metadata=fact_dict.get("metadata", {}),
                    )
                    self._history_sync_state._canonical_records[rec.id] = rec
            # 恢复 compiled answer specs（字段名 answer_specs）
            compiled_specs_raw = getattr(state, "answer_specs", None) or []
            if compiled_specs_raw:
                try:
                    from miletalk.evaluation.testchain.answer_specs import deserialize_answer_specs
                    self._compiled_answer_specs = list(deserialize_answer_specs(compiled_specs_raw))
                    if self.enable_console:
                        print(f"📂 [Checkpoint] 已恢复 {len(self._compiled_answer_specs)} 条 compiled answer specs")
                except Exception as e:
                    _pipeline_log(f"[Checkpoint] compiled answer specs 恢复失败（跳过）: {e}", "warning")
            if self.enable_console:
                print(f"📂 [Checkpoint] 已恢复 {sessions_completed} 个会话")
                print(f"📂 [Checkpoint] 从会话 {start_session_id} 继续")
                if state.scripts:
                    print(f"📂 [Checkpoint] 已恢复 {len(state.scripts)} 个 Script 存档")
                if getattr(state, "test_cases", None):
                    print(f"📂 [Checkpoint] 已恢复 {len(self._test_registry.cases)} 条 test case 定义")
                if canonical_facts:
                    print(f"📂 [Checkpoint] 已恢复 {len(canonical_facts)} 条 canonical nav facts")
        else:
            if hasattr(self.assistant, "reset_user_data"):
                if self.enable_console:
                    print(f"🧹 [评估准备] 清理 {self.assistant.assistant_type} 用户数据...")
                try:
                    self.assistant.reset_user_data("all")
                except Exception as e:
                    if self.enable_console:
                        print(f"⚠️  [评估准备] 清理失败（可忽略）: {e}")
            if not skip_profile_generation:
                # 优先级：benchmark_profile_id > online profile generation
                if benchmark_profile_id:
                    user_profile = self._load_benchmark_profile(benchmark_profile_id)
                else:
                    profile_callbacks = (
                        [self.callback_factory.create("profile_generator", session_id=0)]
                        if self.callback_factory and self.callback_factory.enabled
                        else None
                    )
                    user_profile = profile_generator.generate_profile(
                        callbacks=profile_callbacks, formatter=self.formatter,
                    )
                if self.formatter and user_profile:
                    self.formatter.user_profile_display(user_profile)

        if self.output_manager and user_profile:
            self.output_manager.save_user_profile(user_profile)

        return user_profile, conversation, sessions_completed, start_session_id

    def _load_benchmark_profile(self, benchmark_profile_id: str) -> "UserProfile":
        """从 benchmark profile registry 加载冻结 profile，并注入 benchmark_profile_id。"""
        from miletalk.evaluation.benchmark.profiles import get_benchmark_profile
        bp = get_benchmark_profile(benchmark_profile_id)
        if bp is None:
            raise ValueError(
                f"[BenchmarkProfile] 找不到 profile_id='{benchmark_profile_id}'。"
                f"请检查 data/benchmark/profiles.yaml。"
            )
        profile_dict = bp.to_user_profile_dict(inject_profile_id=True)
        user_profile = UserProfile.model_validate(profile_dict)
        if self.enable_console:
            print(
                f"🗂️  [Benchmark] 加载固定 profile: {benchmark_profile_id} "
                f"({user_profile.name} / {user_profile.city})"
            )
        return user_profile

    # ------------------------------------------------------------------
    # Session 后处理
    # ------------------------------------------------------------------

    def _post_session_processing(
        self,
        session,
        session_id,
        conversation,
        user_profile,
        review_results,
        review_reasoning_max_length,
        on_session_complete,
        checkpoint_manager,
        enable_checkpoint,
        number_of_groups,
        sessions_completed,
    ):
        """单个 session 完成后的处理：topic lifecycle + review + 指标 + 保存"""
        self._apply_topic_manager_lifecycle(session)
        self._test_registry.register_session(session)

        if session_id >= 1:
            reviewer_callbacks = (
                [self.callback_factory.create("reviewer", session_id=session_id)]
                if self.callback_factory and self.callback_factory.enabled
                else None
            )
            try:
                from miletalk.core.tools import ALL_TOOLS
                review_result = reviewer.review(
                    session=session,
                    conversation=conversation,
                    user_profile=user_profile,
                    navigation_records=(
                        list(self.navigation_tools._records.values()) if self.navigation_tools else []
                    ),
                    available_tools=ALL_TOOLS,
                    callbacks=reviewer_callbacks,
                    formatter=self.formatter,
                    reasoning_max_length=review_reasoning_max_length,
                    answer_store=self.answer_store,
                    compiled_specs=self._compiled_answer_specs or None,
                )
                scenario_name = "未知场景"
                if session.script and session.script.schedule:
                    scenario_name = session.script.schedule.scenario.name
                review_results[session_id] = {
                    "session_id": session_id,
                    "scenario": scenario_name,
                    "session_time": session.started_at.isoformat() if session.started_at else None,
                    "scenario_id": (
                        session.script.schedule.scenario.id
                        if session.script and session.script.schedule
                        else None
                    ),
                    "schedule_type": (
                        session.script.schedule.schedule_type.value
                        if session.script and session.script.schedule
                        else None
                    ),
                    "script_topics": list(session.script.topics) if session.script else [],
                    "test_ids": (
                        [binding.test_id for binding in get_test_bindings(session.script)]
                        if session.script
                        else []
                    ),
                    "test_bindings": (
                        [binding.model_dump(mode="json") for binding in get_test_bindings(session.script)]
                        if session.script
                        else []
                    ),
                    "primary_case_type": (
                        session.script.case_metadata.primary_case_type
                        if session.script and session.script.case_metadata
                        else None
                    ),
                    **review_result,
                }
            except Exception as e:
                if self.formatter:
                    self.formatter.review_error(str(e), session_id=session_id)
                review_results[session_id] = {
                    "session_id": session_id,
                    "error": str(e),
                    "reviews": [],
                    "session_summary": None,
                }

        if session.script and review_results.get(session_id):
            review_data = review_results[session_id]
            if "error" not in review_data:
                case_score = self.scorer.score_session(
                    session_id=session_id,
                    script=session.script,
                    review_result=review_data,
                )
                if case_score is not None:
                    review_data["primary_capability"] = case_score.primary_capability
                    review_data["primary_case_type"] = case_score.primary_case_type
                    review_data["case_id"] = case_score.case_id
                if case_score and self.enable_console:
                    cap = case_score.primary_capability
                    score_str = (
                        f"{case_score.per_case_score:.2f}"
                        if case_score.per_case_score is not None
                        else "N/A"
                    )
                    _pipeline_log(f"Case Score: {case_score.case_id} [{cap}] = {score_str}", "detail")

        if self.formatter:
            _user_chars = _assistant_chars = 0
            for t in session.turns:
                text_len = len(t.text or "")
                if t.speaker == "user":
                    _user_chars += text_len
                else:
                    _assistant_chars += text_len
                    for tc in (t.tool_calls or []):
                        _assistant_chars += len(json.dumps(tc, ensure_ascii=False))
            _user_visible = max(1, int(_user_chars / 1.5))
            _assistant_visible = max(1, int(_assistant_chars / 1.5))
            _visible_tokens = {
                "user": _user_visible,
                "assistant": _assistant_visible,
                "total": _user_visible + _assistant_visible,
            }
            from miletalk.utils.token_tracker import get_token_tracker, is_token_tracking_enabled
            _agent_stats = {}
            if is_token_tracking_enabled():
                _tracker = get_token_tracker()
                _session_stats = _tracker.get_session_stats(session_id)
                _agent_stats = _session_stats.get("agent_breakdown", {})
            self.formatter.session_metrics(session_id, _visible_tokens, _agent_stats)

        if self.output_manager:
            if review_results:
                self.output_manager.save_review_results(review_results)
            self.output_manager.save_conversation(conversation)
            if self.answer_store:
                self.output_manager.save_answers(self.answer_store)

        if on_session_complete:
            on_session_complete(session, session_id)

        if checkpoint_manager and enable_checkpoint:
            snapshot = self._build_pipeline_state_snapshot(
                user_profile=user_profile,
                conversation=conversation,
                sessions_completed=sessions_completed,
                total_groups=number_of_groups,
                current_session_id=session_id,
                current_turn_id=len(session.turns),
                current_script=session.script,
            )
            self._replace_checkpoint_state(checkpoint_manager, snapshot)
            checkpoint_manager.maybe_auto_save(sessions_completed)

        return user_profile

    # ------------------------------------------------------------------
    # 主运行入口
    # ------------------------------------------------------------------

    def run(
        self,
        number_of_groups: int,
        memory_ratio: float = 0.3,
        navigation_ratio: float = 0.1,
        insert_range: Tuple[int, int] = (1, 2),
        topic_counts: Optional[Dict[str, int]] = None,
        checkpoint_path: Optional[str] = None,
        checkpoint_interval: int = 5,
        enable_checkpoint: bool = True,
        enable_navigation_recording: bool = True,
        clear_memory_on_exit: bool = True,
        clear_navigation_on_exit: bool = True,
        review_reasoning_max_length: int = 100,
        on_session_complete: Optional[Callable] = None,
        rewind_target: Optional[Tuple[int, int]] = None,
        workload_path: Optional[str] = None,
        workload_only: bool = False,
        benchmark_profile_id: Optional[str] = None,
    ) -> PipelineResult:
        """运行评估流水线"""
        self._workload_path = workload_path
        self._benchmark_profile_id = benchmark_profile_id

        if workload_only:
            enable_checkpoint = False

        try:
            get_world_knowledge_agent().reset_record_mode()
        except Exception:
            pass

        checkpoint_manager = None
        interrupted = False
        review_results = {}

        if enable_checkpoint:
            checkpoint_manager = CheckpointManager(auto_save_interval=checkpoint_interval)
            checkpoint_file = (
                self.output_manager.output_dir / "checkpoint.json"
                if self.output_manager
                else Path("checkpoint.json")
            )
            if self.enable_console:
                print(f"💾 [Checkpoint] 自动保存路径: {checkpoint_file}")
                print(f"💾 [Checkpoint] 保存间隔: 每 {checkpoint_interval} 个会话")

        from miletalk.utils.pipeline_controller import KeyboardController
        from miletalk.utils.memory_tracker import MemoryTracker

        if workload_only:
            self.controller = None
            self.memory_tracker = None
        else:
            self.controller = KeyboardController()
            self.controller.start()

            snapshot_dir = (
                self.output_manager.output_dir / "memory_snapshots"
                if self.output_manager
                else Path("memory_snapshots")
            )
            tracker_user_id = getattr(self.assistant, "user_id", "miletalk_eval")
            self.memory_tracker = MemoryTracker(
                assistant=self.assistant,
                memory_tools=self.memory_tools,
                snapshot_dir=snapshot_dir,
                user_id=tracker_user_id,
            )

        user_profile, conversation, sessions_completed, start_session_id = self._init_or_restore(
            checkpoint_path,
            checkpoint_manager,
            enable_checkpoint,
            checkpoint_interval,
            skip_profile_generation=bool(workload_path),
            benchmark_profile_id=benchmark_profile_id,
        )

        if checkpoint_manager and enable_checkpoint:
            checkpoint_file = (
                self.output_manager.output_dir / "checkpoint.json"
                if self.output_manager
                else Path("checkpoint.json")
            )
            checkpoint_manager.setup_auto_save(checkpoint_file)

            config = {
                "number_of_groups": number_of_groups,
                "memory_ratio": memory_ratio,
                "navigation_ratio": navigation_ratio,
                "insert_range": insert_range,
                "topic_counts": topic_counts,
                "assistant_type": self.assistant.assistant_type,
                "workload_path": workload_path,
                "benchmark_profile_id": benchmark_profile_id,
            }
            self._checkpoint_config = config
            snapshot = self._build_pipeline_state_snapshot(
                user_profile=user_profile,
                conversation=conversation,
                sessions_completed=sessions_completed,
                total_groups=number_of_groups,
                config=config,
                current_session_id=start_session_id,
                current_turn_id=0,
            )
            self._replace_checkpoint_state(checkpoint_manager, snapshot)

        if rewind_target and checkpoint_path:
            from miletalk.utils.rewind import RewindEngine
            target_s, target_t = rewind_target
            current_state = (
                checkpoint_manager.get_current_state() if checkpoint_manager else None
            )
            if current_state is None:
                current_state = self._build_pipeline_state_snapshot(
                    user_profile=user_profile,
                    conversation=conversation,
                    sessions_completed=sessions_completed,
                    total_groups=number_of_groups,
                    config=self._checkpoint_config,
                )
            rw = RewindEngine()
            rw_result = rw.rewind_to(
                state=current_state,
                target_session=target_s,
                target_turn=target_t,
                assistant=self.assistant,
                memory_tracker=self.memory_tracker,
                memory_tools=self.memory_tools,
                navigation_tools=self.navigation_tools,
                answer_store=self.answer_store,
            )
            if rw_result.success:
                user_profile = rw_result.user_profile
                conversation = rw_result.conversation
                sessions_completed = rw_result.sessions_completed
                start_session_id = rw_result.start_session_id
                if self.enable_console:
                    print(f"⏪ [CLI 回溯] {rw_result.message}")
            else:
                if self.enable_console:
                    print(f"❌ [CLI 回溯] 失败: {rw_result.message}")

        def cleanup_memory():
            if self.memory_tools is not None and clear_memory_on_exit:
                self.memory_tools.clear_all_memories()

        def cleanup_navigation():
            if self.navigation_tools is not None and clear_navigation_on_exit:
                self.navigation_tools.clear_all_records()

        def save_checkpoint_on_interrupt():
            if checkpoint_manager and enable_checkpoint:
                state = self._build_pipeline_state_snapshot(
                    user_profile=user_profile,
                    conversation=conversation,
                    sessions_completed=sessions_completed,
                    total_groups=number_of_groups,
                    config={**self._checkpoint_config, "interrupted": True},
                )
                _cf = (
                    self.output_manager.output_dir / "checkpoint.json"
                    if self.output_manager
                    else Path("checkpoint.json")
                )
                checkpoint_manager.save(state, _cf)
                if self.enable_console:
                    print(f"💾 [Checkpoint] 已保存中断点: {_cf}")

        def signal_handler(signum, frame):
            nonlocal interrupted
            interrupted = True
            if self.enable_console:
                print("\n\n⚠️  [中断] 检测到 Ctrl+C，正在清理...")
            save_checkpoint_on_interrupt()
            if self.output_manager and review_results:
                try:
                    self.output_manager.save_review_results(review_results)
                except Exception:
                    pass
            if self.output_manager and conversation.sessions:
                try:
                    self.output_manager.save_conversation(conversation)
                    if self.enable_console:
                        print(
                            f"💾 [中断] 已保存 {len(conversation.sessions)} 个会话到 "
                            f"{self.output_manager.conversation_file}"
                        )
                except Exception as e:
                    if self.enable_console:
                        print(f"⚠️  [中断] 保存对话失败: {e}")
            try:
                import time as _time_mod_int
                _elapsed = _time_mod_int.monotonic() - _pipeline_start_time
                if self.formatter:
                    from miletalk.utils.token_tracker import get_token_tracker, is_token_tracking_enabled
                    _ti = _to = 0
                    _tc = 0.0
                    if is_token_tracking_enabled():
                        _s = get_token_tracker().get_total_stats()
                        _ti, _to, _tc = _s["total_input"], _s["total_output"], _s["total_cost_usd"]
                    self.formatter.conversation_metrics(_elapsed, _ti, _to, _tc)
            except NameError:
                pass
            except Exception:
                pass
            cleanup_memory()
            cleanup_navigation()
            self.assistant.cleanup()
            if self.enable_console:
                print("👋 [退出] 对话已中断")
            sys.exit(0)

        original_handler = signal.signal(signal.SIGINT, signal_handler)

        history_sync_state = HistorySyncState(
            navigation_tools=self.navigation_tools,
        )
        self._history_sync_state = history_sync_state
        # 向后兼容别名，传入 screenwriter.run() 时仍用 navigation_sync_state 参数名
        navigation_sync_state = history_sync_state

        if sessions_completed > 0:
            # resume 时：安全地将 readiness 折叠为 sessions_completed（已执行 ≤ 已就绪）
            history_sync_state.sessions_completed = sessions_completed
            history_sync_state.history_scripts_ready = sessions_completed
            if self.enable_console:
                print(f"📂 [Checkpoint] 恢复 sessions_completed = {sessions_completed}")

        import time as _time_mod

        # ========== Workload executor 或在线生成模式 ==========
        _workload_bundle = None
        if workload_path:
            from miletalk.evaluation.workload import WorkloadBundle
            _workload_bundle = WorkloadBundle.load(Path(workload_path))
            user_profile = UserProfile.model_validate(_workload_bundle.user_profile)
            number_of_groups = len(_workload_bundle.scripts)
            if self.output_manager:
                self.output_manager.save_user_profile(user_profile)
            if self.formatter:
                self.formatter.user_profile_display(user_profile)
            if checkpoint_manager and enable_checkpoint:
                self._checkpoint_config["workload_path"] = workload_path
                snapshot = self._build_pipeline_state_snapshot(
                    user_profile=user_profile,
                    conversation=conversation,
                    sessions_completed=sessions_completed,
                    total_groups=number_of_groups,
                    config=self._checkpoint_config,
                    current_session_id=start_session_id,
                    current_turn_id=0,
                )
                self._replace_checkpoint_state(checkpoint_manager, snapshot)
            if self.enable_console:
                ver = _workload_bundle.metadata.format_version
                print(f"📦 [Workload] 加载冻结基准: {workload_path} (v{ver}, {number_of_groups} scripts)")

            if _workload_bundle.world_fixtures:
                all_fixture_entries = []
                for swf in _workload_bundle.world_fixtures:
                    for entry in swf.fixtures:
                        all_fixture_entries.append(entry.model_dump(mode="json"))
                if all_fixture_entries:
                    wk_agent = get_world_knowledge_agent()
                    wk_agent.set_replay_fixtures(all_fixture_entries)
                    if self.enable_console:
                        print(
                            f"📦 [Workload] 加载 {len(all_fixture_entries)} 个世界知识 fixture (replay 模式)"
                        )

            if _workload_bundle.answers and self.answer_store:
                self.answer_store.restore_from_dict(_workload_bundle.answers)
                if self.enable_console:
                    total = sum(
                        len(v) for v in _workload_bundle.answers.values() if isinstance(v, list)
                    )
                    print(f"📦 [Workload] 恢复 {total} 条 ground truth 答案")

            if getattr(_workload_bundle, "test_cases", None):
                self._test_registry.restore_from_models(_workload_bundle.test_cases)
                if self.enable_console:
                    print(f"📦 [Workload] 恢复 {len(self._test_registry.cases)} 条 test case 定义")

            # 恢复 compiled answer specs
            if getattr(_workload_bundle, "answer_specs", None):
                from miletalk.evaluation.testchain.answer_specs import deserialize_answer_specs
                try:
                    self._compiled_answer_specs = list(
                        deserialize_answer_specs(_workload_bundle.answer_specs)
                    )
                    if self.enable_console:
                        print(f"📦 [Workload] 恢复 {len(self._compiled_answer_specs)} 条 compiled answer specs")
                except Exception as e:
                    _pipeline_log(f"[Workload] compiled answer specs 恢复失败（跳过）: {e}", "warning")

            # 恢复 canonical navigation facts 到 HistorySyncState
            if _workload_bundle.navigation_facts and history_sync_state:
                from miletalk.core.models import NavigationRecord as _NRec
                from datetime import datetime as _dt
                for nf in _workload_bundle.navigation_facts:
                    ts = _dt.fromisoformat(nf.timestamp)
                    rec = _NRec(
                        destination=nf.destination,
                        timestamp=ts,
                        metadata={**nf.metadata, "source": "canonical"},
                    )
                    history_sync_state._canonical_records[rec.id] = rec
                    history_sync_state.history_scripts_ready += 1
                if self.enable_console:
                    print(f"📦 [Workload] 恢复 {len(_workload_bundle.navigation_facts)} 条 canonical nav facts")

            if _workload_bundle.navigation_facts and self.navigation_tools:
                from miletalk.core.models import NavigationRecord as _NR
                for nf in _workload_bundle.navigation_facts:
                    rec = _NR(
                        destination=nf.destination,
                        timestamp=datetime.fromisoformat(nf.timestamp),
                        metadata=nf.metadata,
                    )
                    self.navigation_tools._records[rec.id] = rec
                if self.enable_console:
                    print(f"📦 [Workload] 恢复 {len(_workload_bundle.navigation_facts)} 条导航记录")

        if _workload_bundle is None:
            from miletalk.config import (
                AVOIDANCE_RATIO,
                PREFERENCE_REASONING_RATIO,
                ENABLE_GUARANTEE,
                GUARANTEE_CONFIG,
                PACKAGE_TARGETS,
                SCRIPT_PRODUCER_MAX_LOOKAHEAD,
            )
            script_schedule_factory.reset(
                memory_ratio=memory_ratio,
                navigation_ratio=navigation_ratio,
                avoidance_ratio=AVOIDANCE_RATIO,
                preference_reasoning_ratio=PREFERENCE_REASONING_RATIO,
                insert_range=insert_range,
                user_profile=user_profile,
                navigation_sync_state=navigation_sync_state,
                initial_schedule_count=sessions_completed,
                total_groups=number_of_groups,
                enable_guarantee=ENABLE_GUARANTEE,
                guarantee_config=GUARANTEE_CONFIG,
                package_targets=PACKAGE_TARGETS,
            )
            script_schedule_factory.answer_store = self.answer_store

        script_queue: Queue = Queue()
        script_counter = [start_session_id - 1]
        script_lock = threading.Lock()

        if self.enable_console:
            if workload_only:
                print(f"{'='*21}")
                print(f"   Workload 脚本生成   ")
                print(f"{'='*21}")
                print(f"\n📋 计划生成 {number_of_groups} 个脚本")
            else:
                mode_label = "Workload 回放" if _workload_bundle else "并行模式"
                print(f"{'='*21}")
                print(f"   评估流水线对话生成   ")
                print(f"{'='*21}")
                print(f"\n📋 计划生成 {number_of_groups} 个对话组（{mode_label}）")
                print(f"🤖 助手类型: {self.assistant.assistant_type}")
                from miletalk.core.tools import ALL_TOOLS
                print(f"🛠️  可用工具: {len(ALL_TOOLS)} 个")
                print(f"🧠 记忆管理: {'已启用' if self.memory_tools else '未启用'}")
                print(f"🧭 导航记录: {'已启用' if self.navigation_tools else '未启用'}")
                print(f"💾 Checkpoint: {'已启用' if enable_checkpoint else '未启用'}")

        if not workload_only:
            self.assistant.initialize()

        if _workload_bundle is not None:
            for entry in _workload_bundle.scripts:
                if entry.session_id <= sessions_completed:
                    continue
                script = entry.to_script()
                script_queue.put((entry.session_id, script))
                self._scripts_archive[str(entry.session_id)] = entry.script_json
                if self.output_manager:
                    self.output_manager.log_script(script, script_id=entry.session_id)
            script_queue.put(None)
            producer_thread = threading.Thread(target=lambda: None, daemon=True)
            producer_thread.start()
        else:
            def on_script_generated(script: Script):
                with script_lock:
                    if script_counter[0] >= number_of_groups:
                        return
                    script_counter[0] += 1
                    script_id = script_counter[0]
                script_queue.put((script_id, script))
                if self.output_manager:
                    self.output_manager.log_script(script, script_id=script_id)

            def script_producer():
                from miletalk.config import SCRIPT_PRODUCER_MAX_LOOKAHEAD
                _lookahead = -1 if workload_only else SCRIPT_PRODUCER_MAX_LOOKAHEAD
                target_sessions = number_of_groups
                while not interrupted:
                    with script_lock:
                        produced = script_counter[0]
                    if produced >= target_sessions:
                        break
                    if not self._can_produce_next_script(
                        produced_scripts=produced,
                        sessions_completed=sessions_completed,
                        max_lookahead=_lookahead,
                    ):
                        _time_mod.sleep(0.05)
                        continue
                    try:
                        script_schedule_factory.create_schedule()
                        screenwriter.run(
                            TOPICS,
                            TOOL_TOPICS,
                            callback_factory=self.callback_factory,
                            script_id=script_counter[0] + 1,
                            on_script_generated=on_script_generated,
                            user_profile=user_profile,
                            navigation_sync_state=navigation_sync_state,
                            topic_counts=topic_counts,
                        )
                    except Empty:
                        pass
                    except Exception as e:
                        if self.enable_console:
                            print(f"⚠️  [脚本生成] 错误: {e}")
                        traceback.print_exc()
                script_queue.put(None)

            producer_thread = threading.Thread(target=script_producer, daemon=True)
            producer_thread.start()

        _pipeline_start_time = _time_mod.monotonic()

        # ===== workload_only 模式：只收集脚本导出 workload =====
        if workload_only and _workload_bundle is None:
            collected_count = 0
            while True:
                try:
                    item = script_queue.get(timeout=1.0)
                except Empty:
                    if not producer_thread.is_alive():
                        break
                    continue
                if item is None:
                    break
                session_id, script = item
                location_planner = get_location_planner()
                script = location_planner.plan_locations(
                    scenario=script.schedule.scenario,
                    script=script,
                    user_profile=user_profile,
                )
                _prefill_route_for_script(script)
                from miletalk.evaluation.scoring import populate_case_metadata
                populate_case_metadata(script, session_id)
                scheduler_cases = getattr(script_schedule_factory, "test_cases", {})
                self._test_registry.register_script(script, session_id, scheduler_cases)
                self._scripts_archive[str(session_id)] = script.model_dump(
                    mode="json", serialize_as_any=True
                )

                # 脚本物化完成 → 通知 HistorySyncState，解锁可能等待的 navigation 脚本
                canonical_record = _extract_canonical_nav_fact(script, session_id)
                history_sync_state.notify_script_ready(canonical_record)

                # 编译 benchmark answer specs（传入 user_profile 以支持 profile-aware 候选过滤）
                self._compile_and_store_answer_specs(script, session_id, user_profile=user_profile)

                collected_count += 1

                if self.enable_console:
                    schedule = script.schedule
                    scenario = schedule.scenario
                    scenario_name = scenario.name if scenario else "未知场景"
                    start_time = getattr(schedule, "start_time", None)
                    end_time = getattr(schedule, "end_time", None)
                    sched_type = getattr(schedule, "schedule_type", "?")
                    sched_label = sched_type.value if hasattr(sched_type, "value") else str(sched_type)

                    _PREFIX_TAG = {
                        "preference_setup:": "偏好建立",
                        "preference_recall:": "偏好回忆",
                        "preference_update:": "偏好更新",
                        "procedural_setup:": "程序性教学",
                        "procedural_recall_explicit:": "程序性显式执行",
                        "procedural_recall_implicit:": "程序性隐式触发",
                        "procedural_update:": "程序性更新",
                        "schedule_setup:": "日程建立",
                        "schedule_recall:": "日程回忆",
                        "avoidance:": "回避测试",
                        "reasoning_recall:": "偏好推理",
                        # 向后兼容旧前缀
                        "preference:": "偏好回忆",
                        "procedural:": "程序性显式执行",
                        "procedural_implicit:": "程序性隐式触发",
                        "memory_update:": "记忆更新",
                        "memory_update_verify:": "更新验证",
                        "procedural_explicit_recall:": "程序性显式执行",
                        "procedural_implicit_recall:": "程序性隐式触发",
                    }
                    memory_tags = []
                    for stg in script.stages:
                        desc = (stg.user_description or stg.description or "").strip()
                        for pfx, tag in _PREFIX_TAG.items():
                            if desc.startswith(pfx) and tag not in memory_tags:
                                memory_tags.append(tag)

                    divider = "═" * 70
                    tag_str = f" | {', '.join(memory_tags)}" if memory_tags else ""
                    print(f"\n{divider}")
                    print(
                        f"  📋 脚本 {collected_count}/{number_of_groups} - "
                        f"{scenario_name} ({sched_label}{tag_str})"
                    )
                    if start_time:
                        ts = (
                            start_time.strftime("%Y-%m-%d %H:%M:%S")
                            if hasattr(start_time, "strftime")
                            else str(start_time)
                        )
                        print(f"  ⏰ 开始时间: {ts}")
                    if end_time:
                        ts = (
                            end_time.strftime("%Y-%m-%d %H:%M:%S")
                            if hasattr(end_time, "strftime")
                            else str(end_time)
                        )
                        print(f"  ⏰ 结束时间: {ts}")
                    stages_info = [
                        stg.user_description or stg.description or ""
                        for stg in script.stages
                        if stg.user_description or stg.description
                    ]
                    if stages_info:
                        print(f"  📖 阶段 ({len(stages_info)}):")
                        for i, desc in enumerate(stages_info, 1):
                            print(f"     {i}. {desc}")

                    loc_lines = []
                    for idx, stg in enumerate(script.stages):
                        loc = getattr(stg, "location", None)
                        if loc and getattr(loc, "coordinates", None):
                            coord = f"({loc.coordinates[0]:.4f},{loc.coordinates[1]:.4f})"
                            label = loc.name or loc.type or "?"
                            loc_lines.append(f"     [{idx}] {label} {coord}")
                    if loc_lines:
                        print(f"  📍 位置 ({len(loc_lines)}):")
                        for ll in loc_lines:
                            print(ll)

                    bindings_list = getattr(script, "test_bindings", None) or []
                    if bindings_list:
                        print(f"  🔗 测试绑定 ({len(bindings_list)} 条):")
                        for b in bindings_list:
                            role = getattr(b, "role", "") or ""
                            pk = getattr(b, "payload_kind", "") or ""
                            stage = getattr(b, "lifecycle_stage", "") or ""
                            is_primary = getattr(b, "is_primary", False)
                            tid = getattr(b, "test_id", "") or ""
                            trigger_mode = getattr(b, "trigger_mode", "") or ""
                            stage_str = f":{stage}" if stage else ""
                            primary_str = " [主]" if is_primary else ""
                            trigger_str = f" trigger_mode={trigger_mode}" if trigger_mode else ""
                            tid_short = f"…{tid[-24:]}" if len(tid) > 26 else tid
                            print(f"     [{role}] {pk}{stage_str}{primary_str}{trigger_str}  {tid_short}")

                    print(divider)

            producer_thread.join(timeout=5.0)

            if self.enable_console:
                print(f"\n✅ 脚本生成完成: {collected_count}/{number_of_groups}")

            if self.output_manager and self._scripts_archive:
                self._export_workload(
                    user_profile=user_profile,
                    number_of_groups=number_of_groups,
                    memory_ratio=memory_ratio,
                    navigation_ratio=navigation_ratio,
                    insert_range=insert_range,
                    topic_counts=topic_counts,
                )

            signal.signal(signal.SIGINT, original_handler)
            if self.controller:
                self.controller.stop()
            cleanup_memory()
            cleanup_navigation()
            self.assistant.cleanup()
            try:
                from miletalk.assistants.server_launcher import _shutdown_all
                _shutdown_all()
            except ImportError:
                pass

            return PipelineResult(
                conversation=conversation,
                user_profile=user_profile,
                sessions_completed=0,
                was_interrupted=False,
            )

        from miletalk.utils.pipeline_controller import RewindRequest
        from miletalk.utils.rewind import RewindEngine
        rewind_engine = RewindEngine()

        try:
            while not interrupted:
                try:
                    item = script_queue.get(timeout=1.0)

                    if item is None:
                        break

                    session_id, script = item

                    if _workload_bundle is None:
                        location_planner = get_location_planner()
                        script = location_planner.plan_locations(
                            scenario=script.schedule.scenario,
                            script=script,
                            user_profile=user_profile,
                        )
                        from miletalk.evaluation.scoring import populate_case_metadata
                        populate_case_metadata(script, session_id)
                        # live 模式下也尽早注册 test case（与 workload_only 统一）
                        scheduler_cases = getattr(script_schedule_factory, "test_cases", {})
                        self._test_registry.register_script(script, session_id, scheduler_cases)
                        self._scripts_archive[str(session_id)] = script.model_dump(
                            mode="json", serialize_as_any=True
                        )
                        # 脚本物化完成 → 通知 HistorySyncState，解锁等待中的 navigation 脚本
                        canonical_record = _extract_canonical_nav_fact(script, session_id)
                        history_sync_state.notify_script_ready(canonical_record)

                        # 编译 benchmark answer specs（live 与 workload_only 共用同一路径）
                        self._compile_and_store_answer_specs(script, session_id, user_profile=user_profile)

                    session = self.generate_session(
                        script=script,
                        session_id=session_id,
                        total_sessions=number_of_groups,
                        user_profile=user_profile,
                        enable_navigation_recording=enable_navigation_recording,
                    )

                    conversation.sessions.append(session)
                    sessions_completed = session_id

                    navigation_sync_state.notify_session_complete()

                    user_profile = self._post_session_processing(
                        session=session,
                        session_id=session_id,
                        conversation=conversation,
                        user_profile=user_profile,
                        review_results=review_results,
                        review_reasoning_max_length=review_reasoning_max_length,
                        on_session_complete=on_session_complete,
                        checkpoint_manager=checkpoint_manager,
                        enable_checkpoint=enable_checkpoint,
                        number_of_groups=number_of_groups,
                        sessions_completed=sessions_completed,
                    )

                except RewindRequest as rr:
                    if self.enable_console:
                        print(f"\n⏪ [回溯] 执行回溯 -> Session {rr.session_id}, Turn {rr.turn_id}")

                    current_state = (
                        checkpoint_manager.get_current_state() if checkpoint_manager else None
                    )
                    if current_state is None:
                        current_state = self._build_pipeline_state_snapshot(
                            user_profile=user_profile,
                            conversation=conversation,
                            sessions_completed=sessions_completed,
                            total_groups=number_of_groups,
                            config=self._checkpoint_config,
                        )

                    result = rewind_engine.rewind_to(
                        state=current_state,
                        target_session=rr.session_id,
                        target_turn=rr.turn_id,
                        assistant=self.assistant,
                        memory_tracker=self.memory_tracker,
                        memory_tools=self.memory_tools,
                        navigation_tools=self.navigation_tools,
                        answer_store=self.answer_store,
                    )

                    if result.success:
                        user_profile = result.user_profile
                        conversation = result.conversation
                        sessions_completed = result.sessions_completed
                        if result.target_script:
                            script_queue.put((rr.session_id, result.target_script))
                        if self.enable_console:
                            print(f"✅ [回溯] {result.message}")
                    else:
                        if self.enable_console:
                            print(f"❌ [回溯] 失败: {result.message}")
                    continue

                except Empty:
                    continue
                except Exception as e:
                    if self.enable_console:
                        print(f"⚠️  [会话生成] 错误: {e}")
                    traceback.print_exc()
                    continue

            if self.formatter:
                self.formatter.conversation_complete(sessions_completed)

            _total_elapsed = _time_mod.monotonic() - _pipeline_start_time
            if self.formatter:
                from miletalk.utils.token_tracker import get_token_tracker, is_token_tracking_enabled
                _total_input = _total_output = 0
                _total_cost = 0.0
                if is_token_tracking_enabled():
                    _tracker = get_token_tracker()
                    _total_stats = _tracker.get_total_stats()
                    _total_input = _total_stats["total_input"]
                    _total_output = _total_stats["total_output"]
                    _total_cost = _total_stats["total_cost_usd"]
                self.formatter.conversation_metrics(
                    total_time=_total_elapsed,
                    total_input_tokens=_total_input,
                    total_output_tokens=_total_output,
                    total_cost_usd=_total_cost,
                )

            scoring_report = self.scorer.aggregate()
            if self.output_manager:
                self.output_manager.save_scoring_report(
                    report=scoring_report,
                    case_scores=self.scorer.case_scores,
                )
            if self.formatter and scoring_report.total_cases > 0:
                self.formatter.scoring_summary(scoring_report)

            if self.output_manager and review_results:
                reviews_file = self.output_manager.save_review_results(review_results)
                if self.enable_console:
                    print(f"📊 [评测结果] 已保存到: {reviews_file}")
                if conversation.sessions:
                    try:
                        self.output_manager.save_conversation(conversation)
                    except Exception:
                        pass

            if self.output_manager and self._scripts_archive and not self._workload_path:
                self._export_workload(
                    user_profile=user_profile,
                    number_of_groups=number_of_groups,
                    memory_ratio=memory_ratio,
                    navigation_ratio=navigation_ratio,
                    insert_range=insert_range,
                    topic_counts=topic_counts,
                )

        finally:
            signal.signal(signal.SIGINT, original_handler)

            if self.controller:
                self.controller.stop()

            if not interrupted:
                cleanup_memory()
                cleanup_navigation()

            self.assistant.cleanup()

            try:
                from miletalk.assistants.server_launcher import _shutdown_all
                _shutdown_all()
            except ImportError:
                pass

            producer_thread.join(timeout=5.0)

        return PipelineResult(
            conversation=conversation,
            user_profile=user_profile,
            sessions_completed=sessions_completed,
            was_interrupted=interrupted,
        )


# =================================================
# 向后兼容的入口函数
# =================================================

def generate_pipeline(
    number_of_groups: int,
    output_manager: Optional[OutputManager] = None,
    enable_console: bool = True,
    memory_file_path: Optional[str] = None,
    clear_memory_on_exit: bool = True,
    on_session_complete: Optional[Callable] = None,
    memory_ratio: float = 0.3,
    navigation_ratio: float = 0.1,
    insert_range: Tuple[int, int] = (1, 2),
    navigation_file_path: Optional[str] = None,
    enable_navigation_recording: bool = True,
    clear_navigation_on_exit: bool = True,
    topic_counts: Optional[Dict[str, int]] = None,
    checkpoint_path: Optional[str] = None,
    checkpoint_interval: int = 5,
    enable_checkpoint: bool = True,
    review_reasoning_max_length: int = 100,
    assistant_type: AssistantType = AssistantType.CARMENTA,
    assistant_config: Optional[Dict[str, Any]] = None,
    rewind_target: Optional[Tuple[int, int]] = None,
    workload_path: Optional[str] = None,
    workload_only: bool = False,
    benchmark_profile_id: Optional[str] = None,
) -> Tuple[Conversation, UserProfile]:
    """并行流水线主入口（向后兼容）"""
    is_carmenta = assistant_type == AssistantType.CARMENTA
    memory_tools = MemoryTools(memory_file_path) if (memory_file_path and is_carmenta) else None
    navigation_tools = NavigationTools(navigation_file_path) if navigation_file_path else None

    assistant_config = assistant_config or {}
    if is_carmenta:
        assistant_config.setdefault("memory_tools", memory_tools)
        assistant_config.setdefault("navigation_tools", navigation_tools)

    assistant = create_assistant(assistant_type, **assistant_config)

    from miletalk.config import ANSWER_STORE_DIR, ENABLE_ANSWER_STORE
    answer_store_instance = None
    if ENABLE_ANSWER_STORE:
        answer_store_instance = AnswerStore(Path(ANSWER_STORE_DIR))
        if not checkpoint_path:
            answer_store_instance.clear_all()

    pipeline = EvaluationPipeline(
        assistant=assistant,
        memory_tools=memory_tools,
        navigation_tools=navigation_tools,
        output_manager=output_manager,
        enable_console=enable_console,
        answer_store=answer_store_instance,
    )

    result = pipeline.run(
        number_of_groups=number_of_groups,
        memory_ratio=memory_ratio,
        navigation_ratio=navigation_ratio,
        insert_range=insert_range,
        topic_counts=topic_counts,
        checkpoint_path=checkpoint_path,
        checkpoint_interval=checkpoint_interval,
        enable_checkpoint=enable_checkpoint,
        enable_navigation_recording=enable_navigation_recording,
        clear_memory_on_exit=clear_memory_on_exit,
        clear_navigation_on_exit=clear_navigation_on_exit,
        review_reasoning_max_length=review_reasoning_max_length,
        on_session_complete=on_session_complete,
        rewind_target=rewind_target,
        workload_path=workload_path,
        workload_only=workload_only,
        benchmark_profile_id=benchmark_profile_id,
    )

    return result.conversation, result.user_profile

"""EvaluationPipeline 主编排类及向后兼容入口"""
from __future__ import annotations

import json
import inspect
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple, Callable

from miletalk.evaluation.review import reviewer
from miletalk.assistants import (
    AssistantInterface,
    AssistantContext,
    AssistantType,
    create_assistant,
)
from miletalk.core.models import (
    Script,
    Session,
    Conversation,
    UserProfile,
    Memory,
)
from miletalk.core.memorytools import MemoryTools
from miletalk.core.navigationtools import NavigationTools
from miletalk.environment.tools.catalog import set_navigation_tools
from miletalk.core.answer_store import AnswerStore
from miletalk.presentation.output_manager import OutputManager, PromptLoggingCallbackFactory
from miletalk.presentation.formatters.console import ConsoleOutputFormatter
from miletalk.evaluation.cases.registry import TestCaseRegistry
from miletalk.evaluation.cases.resolver import (
    clear_schedule_test_bindings_registry,
    clear_test_chains_registry,
    get_test_bindings,
    get_primary_test_binding,
    get_primary_test_bindings,
    restore_compat_test_bindings_for_session,
    set_test_chains_registry,
    find_compiled_spec_for_binding,
    find_compiled_spec_for_script,
    render_spec_truth_for_user,
)
from miletalk.evaluation.runtime.helpers import (
    PipelineResult,
    _pipeline_log,
)
from miletalk.evaluation.runtime.navigation_runtime import NavigationRuntimeMixin
from miletalk.evaluation.runtime.answer_capture import AnswerCaptureMixin
from miletalk.evaluation.runtime.session_runner import SessionRunnerMixin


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

        from miletalk.evaluation.review.scoring import MileTalkScorer
        self.scorer = MileTalkScorer()

        if navigation_tools:
            set_navigation_tools(navigation_tools)

        self.formatter = ConsoleOutputFormatter() if enable_console else None
        self.callback_factory = PromptLoggingCallbackFactory(output_manager) if output_manager else None

        self._scripts_archive: Dict[str, Dict] = {}
        self.controller = None
        self.memory_tracker = None
        self._workload_path: Optional[str] = None
        self._benchmark_profile_id: Optional[str] = None
        self._navigation_waypoints_filled: bool = False
        self._test_registry = TestCaseRegistry()
        self._compiled_answer_specs: list = []  # CompiledAnswerSpec list, accumulated across scripts
        self._test_chains: list = []
        self._active_session_context = None

    def _build_oracle_metadata(self, script: Script) -> Dict[str, Any]:
        """Return current-case gold truth for the explicit oracle baseline."""
        if getattr(self.assistant, "assistant_type", None) != "oracle":
            return {}
        if not self._compiled_answer_specs:
            return {
                "oracle_mode": "current_case_truth",
                "oracle_ground_truth": "",
                "oracle_answer_spec_ids": [],
            }

        truth_items: List[str] = []
        spec_ids: List[str] = []
        primary_bindings = get_primary_test_bindings(script) or [get_primary_test_binding(script)]
        for binding in primary_bindings:
            spec = (
                find_compiled_spec_for_binding(self._compiled_answer_specs, binding)
                if binding is not None
                else find_compiled_spec_for_script(self._compiled_answer_specs, script)
            )
            payload_kind = getattr(binding, "payload_kind", None) if binding is not None else None
            lifecycle_stage = getattr(binding, "lifecycle_stage", None) if binding is not None else None
            truth = render_spec_truth_for_user(
                spec,
                payload_kind,
                lifecycle_stage,
                compiled_specs=self._compiled_answer_specs,
            )
            spec_id = getattr(spec, "answer_spec_id", None) if spec is not None else None
            if truth:
                truth_items.append(truth)
            if spec_id and spec_id not in spec_ids:
                spec_ids.append(spec_id)

        return {
            "oracle_mode": "current_case_truth",
            "oracle_ground_truth": "\n".join(truth_items),
            "oracle_answer_spec_ids": spec_ids,
        }

    def _primary_case_type_for_script(self, script: Script) -> Optional[str]:
        pb = get_primary_test_binding(script)
        if pb is None:
            return None
        tc = self._test_registry.cases.get(pb.test_id)
        return tc.primary_case_type if tc else None

    def _call_assistant_lifecycle(
        self,
        method_name: str,
        *,
        session_id: Optional[int] = None,
        current_time: Optional[datetime] = None,
    ) -> None:
        method = getattr(self.assistant, method_name, None)
        if not callable(method):
            return
        kwargs: Dict[str, Any] = {}
        try:
            params = inspect.signature(method).parameters
        except (TypeError, ValueError):
            params = {}
        if session_id is not None and "session_id" in params:
            kwargs["session_id"] = str(session_id)
        if current_time is not None and "current_time" in params:
            kwargs["current_time"] = current_time
        try:
            method(**kwargs)
        except TypeError:
            if method_name == "start_session" and session_id is not None:
                method(str(session_id))
            else:
                method()

    # ------------------------------------------------------------------
    # Topic 生命周期
    # ------------------------------------------------------------------

    def _apply_topic_manager_lifecycle(self, session: Session) -> None:
        """根据 session 结果推进 recalled / updated 生命周期。"""
        if not session.script:
            return

        from miletalk.evaluation.cases.topic_lifecycle import (
            get_preference_topic_manager,
            get_procedural_topic_manager,
        )

        pref_manager = get_preference_topic_manager()
        proc_manager = get_procedural_topic_manager()

        if session.terminated_early:
            return

        for topic in session.script.topics:
            topic_id = getattr(topic, "id", None)
            if topic_id is None:
                continue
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
    # Benchmark Answer Compiler 辅助
    # ------------------------------------------------------------------

    def _compile_and_store_answer_specs(self, script, session_id: int, user_profile=None) -> None:
        """为已物化的 script 编译 CompiledAnswerSpec 并追加到 _compiled_answer_specs。"""
        try:
            from miletalk.evaluation.workload_build.answer_compiler import get_benchmark_compiler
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
        from miletalk.environment.state.navigation_state import get_current_location as _get_sim_loc
        _sim_loc = _get_sim_loc()
        if _sim_loc and hasattr(_sim_loc, "coordinates") and _sim_loc.coordinates:
            current_location_dict = {
                "name": getattr(_sim_loc, "name", "当前位置"),
                "coordinates": list(_sim_loc.coordinates),
            }

        metadata = self._build_oracle_metadata(script)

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
            metadata=metadata,
        )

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
                from miletalk.environment.tools.catalog import ALL_TOOLS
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
                    "script_topics": [getattr(t, "id", str(t)) for t in session.script.topics] if session.script else [],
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
                        self._primary_case_type_for_script(session.script)
                        if session.script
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
                case_scores = self.scorer.score_session_cases(
                    session_id=session_id,
                    script=session.script,
                    review_result=review_data,
                )
                if case_scores:
                    first_score = case_scores[0]
                    review_data["primary_capability"] = first_score.primary_capability
                    review_data["primary_case_type"] = first_score.primary_case_type
                    review_data["case_id"] = first_score.case_id
                    review_data["case_ids"] = [score.case_id for score in case_scores]
                    review_data["primary_capabilities"] = [
                        score.primary_capability for score in case_scores
                    ]
                    review_data["primary_case_types"] = [
                        score.primary_case_type for score in case_scores
                    ]
                    review_data["case_scores"] = [
                        score.model_dump(mode="json")
                        for score in case_scores
                    ]
                if case_scores and self.enable_console:
                    for case_score in case_scores:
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

        return user_profile

    def _append_active_session_on_failure(
        self,
        conversation: Conversation,
        exc: Exception,
        *,
        fallback_session_id: Optional[int] = None,
    ) -> tuple[Optional[int], Optional[int]]:
        """异常中断时把正在生成的 session 放进主产物。"""
        ctx = getattr(self, "_active_session_context", None)
        session = getattr(ctx, "session", None)
        failed_session_id = (
            getattr(ctx, "session_id", None)
            or getattr(session, "id", None)
            or fallback_session_id
        )
        last_turn_id = getattr(ctx, "turn_id", None)
        if last_turn_id is None and session and session.turns:
            last_turn_id = session.turns[-1].id

        if session is not None:
            session.terminated_early = True
            reason = f"{type(exc).__name__}: {exc}"
            session.termination_reason = reason[:1000]
            if not any(existing.id == session.id for existing in conversation.sessions):
                conversation.sessions.append(session)

        return failed_session_id, last_turn_id

    def _save_run_snapshot(
        self,
        *,
        conversation: Conversation,
        review_results: Dict[int, Any],
        status: str,
        completed_sessions: int,
        total_sessions: int,
        failed_session_id: Optional[int] = None,
        last_turn_id: Optional[int] = None,
        error: Optional[Exception] = None,
    ) -> bool:
        """保存当前 run 的可审计快照。失败路径也应生成固定产物。"""
        if not self.output_manager:
            return False

        error_data = None
        if error is not None:
            error_data = {
                "type": type(error).__name__,
                "message": str(error),
            }

        scoring_written = False
        try:
            self.output_manager.save_conversation(conversation)
            self.output_manager.save_review_results(review_results)
            if self.answer_store:
                self.output_manager.save_answers(self.answer_store)

            scoring_report = self.scorer.aggregate()
            self.output_manager.save_scoring_report(
                report=scoring_report,
                case_scores=self.scorer.case_scores,
            )
            scoring_written = True

            if error_data is not None:
                self.output_manager.save_error_report(
                    {
                        "status": status,
                        "completed_sessions": completed_sessions,
                        "total_sessions": total_sessions,
                        "failed_session_id": failed_session_id,
                        "last_turn_id": last_turn_id,
                        "error": error_data,
                    }
                )

            self.output_manager.update_run_manifest(
                status=status,
                completed_sessions=completed_sessions,
                total_sessions=total_sessions,
                failed_session_id=failed_session_id,
                last_turn_id=last_turn_id,
                error=error_data,
                scoring_written=scoring_written,
            )
            return scoring_written
        except Exception as save_exc:
            _pipeline_log(f"保存 run 快照失败（忽略）: {save_exc}", "warning")
            return scoring_written

    # ------------------------------------------------------------------
    # 主运行入口
    # ------------------------------------------------------------------

    def run(
        self,
        workload_path: str,
        number_of_groups: int = 0,
        session_ids: Optional[List[int]] = None,
        enable_navigation_recording: bool = True,
        clear_memory_on_exit: bool = True,
        clear_navigation_on_exit: bool = True,
        review_reasoning_max_length: int = 100,
        on_session_complete: Optional[Callable] = None,
        benchmark_profile_id: Optional[str] = None,
    ) -> PipelineResult:
        """运行冻结 workload 评估流水线（加载 bundle → 逐会话执行 → 评测）。"""
        self._workload_path = workload_path
        self._benchmark_profile_id = benchmark_profile_id

        review_results: Dict[int, Any] = {}
        conversation = Conversation(id=1, sessions=[])
        sessions_completed = 0

        wp = Path(workload_path)
        if not wp.is_file():
            raise FileNotFoundError(f"[Workload] 找不到文件: {workload_path}")

        if hasattr(self.assistant, "reset_user_data"):
            if self.enable_console:
                print(f"🧹 [评估准备] 清理 {self.assistant.assistant_type} 用户数据...")
            try:
                reset_ok = self.assistant.reset_user_data("all")
                if reset_ok is False:
                    raise RuntimeError(
                        f"{self.assistant.assistant_type} reset_user_data returned false"
                    )
            except Exception as e:
                raise RuntimeError(
                    f"Failed to reset assistant state before evaluation: {e}"
                ) from e

        from miletalk.evaluation.workload import WorkloadBundle

        _workload_bundle = WorkloadBundle.load(wp)
        clear_schedule_test_bindings_registry()
        clear_test_chains_registry()
        user_profile = UserProfile.model_validate(_workload_bundle.user_profile)
        self._test_chains = list(getattr(_workload_bundle, "test_chains", []) or [])
        if self._test_chains:
            set_test_chains_registry(self._test_chains)
            if self.enable_console:
                print(f"📦 [Workload] 恢复 {len(self._test_chains)} 条 test chains")
        all_entries = list(_workload_bundle.scripts)
        if session_ids:
            requested_ids = set(session_ids)
            script_entries = [
                entry for entry in all_entries if entry.session_id in requested_ids
            ]
            found_ids = {entry.session_id for entry in script_entries}
            missing_ids = sorted(requested_ids - found_ids)
            if missing_ids:
                raise ValueError(f"[Workload] 找不到指定 session: {missing_ids}")
            if self.enable_console:
                print(
                    f"📦 [Workload] 按 session_ids={session_ids} 执行 "
                    f"{len(script_entries)}/{len(all_entries)} 个会话"
                )
        elif number_of_groups > 0:
            script_entries = all_entries[:number_of_groups]
            if len(script_entries) < len(all_entries) and self.enable_console:
                print(
                    f"📦 [Workload] 按 number_of_groups={number_of_groups} 执行前 {len(script_entries)}/"
                    f"{len(all_entries)} 个会话"
                )
        else:
            script_entries = all_entries
        total_sessions = len(script_entries)
        display_total_sessions = len(all_entries) if session_ids else total_sessions

        if self.output_manager:
            self.output_manager.save_user_profile(user_profile)
        if self.formatter:
            self.formatter.user_profile_display(user_profile)
        if self.enable_console:
            ver = _workload_bundle.metadata.format_version
            print(
                f"📦 [Workload] 加载冻结基准: {workload_path} (v{ver}, {len(all_entries)} scripts)"
            )

        if getattr(_workload_bundle, "answer_specs", None):
            from miletalk.evaluation.cases.answer_specs import deserialize_answer_specs

            try:
                self._compiled_answer_specs = list(
                    deserialize_answer_specs(_workload_bundle.answer_specs)
                )
                if self.enable_console:
                    print(
                        f"📦 [Workload] 恢复 {len(self._compiled_answer_specs)} 条 compiled answer specs"
                    )
            except Exception as e:
                _pipeline_log(f"[Workload] compiled answer specs 恢复失败（跳过）: {e}", "warning")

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
                print(
                    f"📦 [Workload] 恢复 {len(_workload_bundle.navigation_facts)} 条导航记录"
                )

        import time as _time_mod

        _pipeline_start_time = _time_mod.monotonic()

        if self.enable_console:
            print(f"{'=' * 21}")
            print("   评估流水线（冻结 workload）   ")
            print(f"{'=' * 21}")
            print(f"\n📋 计划执行 {total_sessions} 个对话组")
            print(f"🤖 助手类型: {self.assistant.assistant_type}")
            from miletalk.environment.tools.catalog import ALL_TOOLS

            print(f"🛠️  可用工具: {len(ALL_TOOLS)} 个")
            print(f"🧠 记忆管理: {'已启用' if self.memory_tools else '未启用'}")
            print(f"🧭 导航记录: {'已启用' if self.navigation_tools else '未启用'}")

        self.assistant.initialize()

        try:
            current_session_id = None
            for entry in script_entries:
                session_id = entry.session_id
                current_session_id = session_id
                script = entry.to_script()
                restore_compat_test_bindings_for_session(script, session_id)
                self._scripts_archive[str(session_id)] = entry.script_json
                if self.output_manager:
                    self.output_manager.log_script(script, script_id=session_id)

                self._call_assistant_lifecycle(
                    "start_session",
                    session_id=session_id,
                    current_time=getattr(script.schedule, "start_time", None),
                )
                try:
                    session = self.generate_session(
                        script=script,
                        session_id=session_id,
                        total_sessions=display_total_sessions,
                        user_profile=user_profile,
                        enable_navigation_recording=enable_navigation_recording,
                    )
                finally:
                    self._call_assistant_lifecycle(
                        "end_session",
                        current_time=getattr(script.schedule, "end_time", None),
                    )
                conversation.sessions.append(session)

                user_profile = self._post_session_processing(
                    session=session,
                    session_id=session_id,
                    conversation=conversation,
                    user_profile=user_profile,
                    review_results=review_results,
                    review_reasoning_max_length=review_reasoning_max_length,
                    on_session_complete=on_session_complete,
                )
                sessions_completed += 1

            if self.formatter:
                self.formatter.conversation_complete(sessions_completed)

            _total_elapsed = _time_mod.monotonic() - _pipeline_start_time
            if self.formatter:
                from miletalk.utils.token_tracker import (
                    get_token_tracker,
                    is_token_tracking_enabled,
                )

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

            if self.output_manager:
                reviews_file = self.output_manager.save_review_results(review_results)
                if self.enable_console and review_results:
                    print(f"📊 [评测结果] 已保存到: {reviews_file}")
                if conversation.sessions:
                    try:
                        self.output_manager.save_conversation(conversation)
                    except Exception:
                        pass
                self._save_run_snapshot(
                    conversation=conversation,
                    review_results=review_results,
                    status="completed",
                    completed_sessions=sessions_completed,
                    total_sessions=total_sessions,
                )

        except Exception as exc:
            failed_session_id, last_turn_id = self._append_active_session_on_failure(
                conversation,
                exc,
                fallback_session_id=current_session_id,
            )
            self._save_run_snapshot(
                conversation=conversation,
                review_results=review_results,
                status="failed_partial",
                completed_sessions=sessions_completed,
                total_sessions=total_sessions,
                failed_session_id=failed_session_id,
                last_turn_id=last_turn_id,
                error=exc,
            )
            raise
        finally:
            if self.memory_tools is not None and clear_memory_on_exit:
                self.memory_tools.clear_all_memories()
            if self.navigation_tools is not None and clear_navigation_on_exit:
                self.navigation_tools.clear_all_records()

            self.assistant.cleanup()

            try:
                from miletalk.assistants.server_launcher import _shutdown_all

                _shutdown_all()
            except ImportError:
                pass

        return PipelineResult(
            conversation=conversation,
            user_profile=user_profile,
            sessions_completed=sessions_completed,
            was_interrupted=False,
        )


# =================================================
# 向后兼容的入口函数
# =================================================

def generate_pipeline(
    workload_path: str,
    number_of_groups: int = 0,
    session_ids: Optional[List[int]] = None,
    output_manager: Optional[OutputManager] = None,
    enable_console: bool = True,
    memory_file_path: Optional[str] = None,
    clear_memory_on_exit: bool = True,
    on_session_complete: Optional[Callable] = None,
    navigation_file_path: Optional[str] = None,
    enable_navigation_recording: bool = True,
    clear_navigation_on_exit: bool = True,
    review_reasoning_max_length: int = 100,
    assistant_type: AssistantType = AssistantType.CARMENTA,
    assistant_config: Optional[Dict[str, Any]] = None,
    benchmark_profile_id: Optional[str] = None,
) -> Tuple[Conversation, UserProfile]:
    """冻结 workload 评估入口（创建流水线并调用 run）。"""
    is_carmenta = assistant_type == AssistantType.CARMENTA
    memory_tools = MemoryTools(memory_file_path) if (memory_file_path and is_carmenta) else None
    navigation_tools = NavigationTools(navigation_file_path) if navigation_file_path else None

    assistant_config = assistant_config or {}
    if is_carmenta:
        assistant_config.setdefault("memory_tools", memory_tools)
        assistant_config.setdefault("navigation_tools", navigation_tools)

    assistant = create_assistant(assistant_type, **assistant_config)

    from miletalk.configs import ANSWER_STORE_DIR, ENABLE_ANSWER_STORE

    answer_store_instance = None
    if ENABLE_ANSWER_STORE:
        answer_store_instance = AnswerStore(Path(ANSWER_STORE_DIR))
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
        workload_path=workload_path,
        number_of_groups=number_of_groups,
        session_ids=session_ids,
        enable_navigation_recording=enable_navigation_recording,
        clear_memory_on_exit=clear_memory_on_exit,
        clear_navigation_on_exit=clear_navigation_on_exit,
        review_reasoning_max_length=review_reasoning_max_length,
        on_session_complete=on_session_complete,
        benchmark_profile_id=benchmark_profile_id,
    )

    return result.conversation, result.user_profile

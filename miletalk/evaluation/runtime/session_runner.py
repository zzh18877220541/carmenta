"""会话级执行方法 — SessionRunnerMixin"""
from __future__ import annotations

from datetime import datetime
from typing import List, Dict, Any, Optional

from miletalk.evaluation.agents import (
    director,
    user,
)
from miletalk.evaluation.session_checker import should_terminate_session
from miletalk.evaluation.memory_manager import get_carmenta_components, process_memory_for_turn
from miletalk.evaluation.stage_prefixes import (
    _LEGACY_MEMORY_UPDATE_PREFIX,
    SCHEDULE_SETUP_PREFIX,
    PREFERENCE_RECALL_PREFIX,
    PREFERENCE_SETUP_PREFIX,
    PREFERENCE_UPDATE_PREFIX,
    PROCEDURAL_SETUP_PREFIX,
    PROCEDURAL_RECALL_EXPLICIT_PREFIX,
    PROCEDURAL_RECALL_IMPLICIT_PREFIX,
    PROCEDURAL_UPDATE_PREFIX,
    _LEGACY_PROCEDURAL_IMPLICIT_PREFIX,
    _LEGACY_PROCEDURAL_PREFIX,
    _LEGACY_PROCEDURAL_EXPLICIT_RECALL_PREFIX,
    _LEGACY_PROCEDURAL_IMPLICIT_RECALL_PREFIX,
)
from miletalk.evaluation.conflict_builder import (
    ConflictSpec,
    build_conflict_spec_from_summary,
    build_conflict_spec,
    render_conflict_context,
)
from miletalk.core.models import (
    Session, Turn, Location,
)
from miletalk.environment.tools.catalog import (
    set_current_time,
    set_world_context,
    set_canonical_navigation_targets,
    reset_contacts,
    reset_vehicle_state,
)
from miletalk.core.answer_store import (
    SourcedText, AvoidanceAnswer, PreferenceReasoningAnswer,
)
from miletalk.evaluation.cases.resolver import get_preference_setup_topic_id
from miletalk.environment.state.navigation_state import (
    reset_navigation_state,
    set_stage_locations,
    advance_stage as amap_advance_stage,
    is_navigation_initialized,
    get_current_location as amap_get_current_location,
    get_current_stage_index as amap_get_current_stage_index,
    are_waypoints_filled as amap_are_waypoints_filled,
)
from miletalk.evaluation.cases import (
    get_test_bindings,
    get_primary_test_binding,
    get_primary_test_bindings,
    find_binding_for_stage_ref,
    is_trigger_stage,
    resolve_ground_truth_for_user,
    render_spec_truth_for_user,
    render_spec_setup_hint_for_user,
    find_compiled_spec_for_script,
    find_compiled_spec_for_binding,
    determine_trigger_type,
)
from miletalk.evaluation.runtime.helpers import _pipeline_log, SessionContext


def _complete_frozen_stage_locations(script) -> List[Location]:
    stages = list(getattr(script, "stages", []) or [])
    if len(stages) <= 1:
        return []
    locations = [getattr(stage, "location", None) for stage in stages]
    if all(loc is not None and getattr(loc, "coordinates", None) for loc in locations):
        return locations
    return []


class SessionRunnerMixin:
    """会话级运行：从脚本生成完整对话"""

    # ========== generate_session 子方法 ==========

    @staticmethod
    def _canonical_navigation_targets_for_script(script) -> List[Dict[str, Any]]:
        """从 frozen script 提取本 session 的精确导航目标。"""
        targets: List[Dict[str, Any]] = []
        seen = set()

        def _add_location(location) -> None:
            if not location or not getattr(location, "coordinates", None):
                return
            name = getattr(location, "name", "") or ""
            address = getattr(location, "address", "") or ""
            target_type = getattr(location, "type", "") or ""
            key = (name.lower(), address.lower(), tuple(location.coordinates))
            if key in seen:
                return
            seen.add(key)
            targets.append({
                "name": name,
                "address": address,
                "coordinates": list(location.coordinates),
                "type": target_type,
            })

        _add_location(getattr(script, "resolved_destination", None))
        stages = list(getattr(script, "stages", []) or [])
        if stages:
            _add_location(getattr(stages[-1], "location", None))
        return targets

    @staticmethod
    def _build_conflict_spec_from_compiled_spec(spec, scenario) -> Optional[ConflictSpec]:
        """从 schedule compiled spec 恢复时间冲突上下文。"""
        if spec is None or scenario is None or getattr(spec, "kind", None) != "schedule":
            return None

        event_time = getattr(spec, "event_time", None)
        if not event_time:
            return None
        try:
            existing_start = (
                datetime.fromisoformat(event_time)
                if isinstance(event_time, str)
                else event_time
            )
        except Exception:
            return None
        if not isinstance(existing_start, datetime):
            return None

        parts: List[str] = []
        event_desc = getattr(spec, "event_description", "") or ""
        if event_desc:
            parts.append(event_desc)
        for key, value in (getattr(spec, "canonical_slots", {}) or {}).items():
            if value:
                parts.append(f"{key}: {value}")
        existing_summary = "，".join(parts) if parts else existing_start.strftime("%Y-%m-%d %H:%M")

        return build_conflict_spec_from_summary(
            existing_summary=existing_summary,
            existing_start=existing_start,
            scenario=scenario,
        )

    @staticmethod
    def _render_procedural_context_from_compiled_spec(spec) -> Optional[str]:
        """从 procedural / memory_update spec 恢复当前应生效的流程文本。"""
        if spec is None:
            return None

        kind = getattr(spec, "kind", None)
        if kind == "procedural":
            steps = list(getattr(spec, "canonical_steps", []) or [])
        elif kind == "memory_update" and getattr(spec, "update_category", None) == "procedural":
            steps = list(getattr(spec, "new_canonical_steps", []) or [])
        else:
            return None

        if not steps:
            return None
        return "\n".join(steps)

    def _init_session_context(
        self, script, session_id: int, total_sessions: int,
        user_profile, enable_navigation_recording: bool,
    ) -> SessionContext:
        """初始化 SessionContext：设置时间、场景、起点、答案状态"""
        schedule = script.schedule
        scenario = schedule.scenario
        scenario_name = scenario.name if scenario else "未知场景"
        start_time = getattr(schedule, "start_time", None)
        if start_time:
            set_current_time(start_time)
        end_time = getattr(schedule, "end_time", None)
        
        user_city = user_profile.city if user_profile else "未知"
        scenario_desc = scenario.description if scenario and hasattr(scenario, "description") else scenario_name
        set_world_context(
            user_city=user_city,
            scenario_description=scenario_desc,
            user_profile=user_profile.model_dump(mode="json") if user_profile else {},
        )
        reset_vehicle_state(conditions=getattr(schedule, "conditions", []) or [])
        
        memory_topic_time = getattr(schedule, 'memory_topic_time', None)
        if self.formatter:
            self.formatter.session_start(
                session_id=session_id, total_sessions=total_sessions,
                scenario_name=scenario_name, start_time=start_time,
                end_time=end_time, memory_topic_time=memory_topic_time,
            )
        
        session = Session(id=session_id, started_at=start_time, script=script, turns=[])
        
        reset_navigation_state()
        reset_contacts()
        
        origin_type = script.origin_type or "home"
        origin_location, origin_name = self._get_origin_info(origin_type, user_profile)
        if origin_location and script.stages:
            script.stages[0].location = Location(
                type=origin_type, name=origin_name, coordinates=origin_location,
            )
            script.stages[0].origin_type = origin_type
            _pipeline_log(f"起点设置: {origin_name} ({origin_type})", "detail")

        canonical_targets = self._canonical_navigation_targets_for_script(script)
        set_canonical_navigation_targets(canonical_targets)
        
        frozen_locations = (
            _complete_frozen_stage_locations(script)
            if self._workload_path
            else []
        )
        if frozen_locations:
            set_stage_locations(frozen_locations)
            self._navigation_waypoints_filled = True
        elif origin_location and script.stages:
            set_stage_locations([script.stages[0].location])
            self._navigation_waypoints_filled = False
        else:
            self._navigation_waypoints_filled = False
        
        scenario_info = {"name": scenario.name, "description": scenario.description or ""}
        
        schedule_type = schedule.schedule_type.value
        if (
            schedule_type == "memory"
            and scenario.id.startswith("scene_temporal_")
            and hasattr(schedule, 'related_pre_schedule_id')
        ):
            conflict_spec = None
            if self.answer_store:
                pre_answer = self.answer_store.load_schedule_answer(schedule.related_pre_schedule_id)
                if pre_answer:
                    conflict_spec = build_conflict_spec(pre_answer, scenario)
                    _pipeline_log(
                        "时间冲突场景：已注入结构化冲突上下文 "
                        f"(已有日程: {conflict_spec.existing_start.strftime('%Y-%m-%d %H:%M')})",
                        "detail",
                    )
            if conflict_spec is None and getattr(self, "_compiled_answer_specs", None):
                spec = find_compiled_spec_for_script(self._compiled_answer_specs, script)
                conflict_spec = self._build_conflict_spec_from_compiled_spec(spec, scenario)
                if conflict_spec is not None:
                    _pipeline_log(
                        "时间冲突场景：answer_store 无记录，已从 compiled spec 恢复结构化冲突上下文",
                        "detail",
                    )
            if conflict_spec is not None:
                scenario_info["conflict_spec"] = conflict_spec.model_dump(mode="json")
                scenario_info["description"] += render_conflict_context(conflict_spec)
        
        pre_memories = []
        if hasattr(schedule, 'pre_memories') and schedule.pre_memories:
            pre_memories = [{"name": m.name, "description": m.description} for m in schedule.pre_memories]
        
        return SessionContext(
            session=session, script=script, schedule=schedule,
            user_profile=user_profile, session_id=session_id,
            total_sessions=total_sessions, scenario_info=scenario_info,
            schedule_type=schedule_type, start_time=start_time, end_time=end_time,
            origin_location=origin_location, origin_type=origin_type,
            origin_name=origin_name, pre_memories=pre_memories,
            enable_navigation_recording=enable_navigation_recording,
            scenario_id_for_trigger=scenario.id if scenario else "",
        )
    
    def _init_answer_capture_state(self, ctx: SessionContext) -> None:
        """初始化答案预存状态 + 保存回避/推理答案"""
        has_answer_store = bool(self.answer_store)
        has_compiled_specs = bool(getattr(self, "_compiled_answer_specs", None))
        
        ctx.setup_topic_id = get_preference_setup_topic_id(ctx.script.topics)
        from miletalk.evaluation.cases.resolver import get_procedural_setup_topic_id
        ctx.procedural_setup_topic_id = get_procedural_setup_topic_id(ctx.script.topics)

        primary_binding = get_primary_test_binding(ctx.script)
        current_spec = (
            find_compiled_spec_for_script(self._compiled_answer_specs, ctx.script)
            if has_compiled_specs
            else None
        )
        if (
            primary_binding is not None
            and getattr(primary_binding, "payload_kind", None) in {"preference", "procedural"}
            and getattr(primary_binding, "lifecycle_stage", None) == "update"
            and getattr(primary_binding, "topic_id", None)
        ):
            ctx.update_setup_id = primary_binding.topic_id
            ctx.update_category = primary_binding.payload_kind

        if (
            primary_binding is not None
            and getattr(primary_binding, "payload_kind", None) == "procedural"
            and getattr(primary_binding, "lifecycle_stage", None) == "recall"
            and getattr(primary_binding, "topic_id", None)
        ):
            procedure_text = None
            if current_spec is not None:
                procedure_text = self._render_procedural_context_from_compiled_spec(current_spec)
                if procedure_text:
                    _pipeline_log(
                        "程序性记忆 recall：已从 compiled spec 注入 canonical 流程",
                        "detail",
                    )
            if not procedure_text and has_answer_store:
                proc_truth = self.answer_store.resolve_effective_truth("procedural", primary_binding.topic_id)
                if proc_truth:
                    procedure_text = "\n".join([st.text for st in proc_truth.sourced_texts])
                    _pipeline_log("程序性记忆 recall：已注入工作流原文", "detail")
            if procedure_text:
                ctx.scenario_info["description"] += (
                    f"\n\n【程序性记忆上下文】用户之前教过助手以下操作流程，"
                    f"用户会要求助手执行并检查是否正确：\n{procedure_text}"
                )
        
        # avoidance：优先从 binding.case_payload 读（新 planner 路径），
        # 兼容旧的 AvoidanceSchedule 路径
        _avoidance_payload = None
        if has_answer_store and not self._workload_path:
            from miletalk.evaluation.cases.payloads import _resolve_avoidance_payload
            _avoidance_payload = _resolve_avoidance_payload(ctx.schedule)

        if _avoidance_payload and has_answer_store and not self._workload_path:
            avoidance_answer = AvoidanceAnswer(
                avoidance_id=ctx.schedule.id,
                false_memory_description=_avoidance_payload.get("false_memory_description", ""),
                false_memory_category=_avoidance_payload.get("false_memory_category", "schedule"),
                expected_behavior=_avoidance_payload.get("expected_behavior", "refuse"),
                session_id=ctx.session_id, created_at=datetime.now(),
            )
            path = self.answer_store.save_avoidance_answer(avoidance_answer)
            _pipeline_log(f"回避答案已保存: {path.name}", "detail")
        
        # reasoning：优先从 binding.case_payload 读（新 planner 路径），
        # 兼容旧的 PreferenceReasoningSchedule 路径
        if has_answer_store and not self._workload_path:
            from miletalk.evaluation.cases.payloads import _resolve_reasoning_payload
            _reasoning_payload = _resolve_reasoning_payload(ctx.schedule)
            if _reasoning_payload:
                sub_prefs = []
                for topic_id in _reasoning_payload.get("selected_topic_ids", []):
                    pref_answer = self.answer_store.load_preference_answer(topic_id)
                    if pref_answer:
                        sub_prefs.append({
                            "topic_id": pref_answer.topic_id,
                            "sourced_texts": [st.model_dump(mode="json") for st in pref_answer.sourced_texts],
                            "topic_name": pref_answer.topic_name,
                        })
                super_cat = (
                    _reasoning_payload.get("label_name")
                    or _reasoning_payload.get("expected_super_category", "")
                )
                reasoning_answer = PreferenceReasoningAnswer(
                    reasoning_id=ctx.schedule.id, sub_preferences=sub_prefs,
                    expected_super_category=super_cat,
                    session_id=ctx.session_id, created_at=datetime.now(),
                )
                path = self.answer_store.save_reasoning_answer(reasoning_answer)
                _pipeline_log(f"偏好推理答案已保存: {path.name} ({len(sub_prefs)} 个子偏好, 超类别={super_cat})", "detail")
    
    def _generate_user_turn(self, ctx: SessionContext, current_stage, stage_index, user_stage, memories, user_callbacks):
        """生成用户轮次"""
        resolved_dest = getattr(ctx.script, 'resolved_destination', None)

        user_action = user.generate_action(
            ctx.script, ctx.session, memories, ctx.user_profile, ctx.turn_id,
            current_stage=user_stage, stage_index=stage_index,
            start_time=ctx.start_time, end_time=ctx.end_time,
            scenario=ctx.scenario_info, schedule_type=ctx.schedule_type,
            memory_topic_time=getattr(ctx.schedule, 'memory_topic_time', None),
            pre_memories=ctx.pre_memories, resolved_destination=resolved_dest,
            confirmed_memories=ctx.confirmed_memories, callbacks=user_callbacks,
        )

        _current_stage_str = current_stage.description if hasattr(current_stage, 'description') else str(current_stage) if current_stage else None
        stage_obj = ctx.script.stages[stage_index] if stage_index < len(ctx.script.stages) else None
        stage_refs = list(getattr(stage_obj, "test_refs", []) or [])
        user_turn = Turn(
            id=ctx.turn_id, speaker="user", text=user_action.get("text", None),
            stage_description=_current_stage_str,
            stage_index=stage_index,
            stage_test_refs=stage_refs,
        )
        ctx.session.turns.append(user_turn)

        if self.formatter:
            self.formatter.turn_output(user_turn, ctx.turn_id)

        return user_turn, _current_stage_str
    
    def _capture_user_answer(self, ctx: SessionContext, current_stage, user_turn: Turn) -> None:
        """答案预存：捕获用户发言"""
        if self._workload_path or not self.answer_store or not user_turn.text:
            return
        if current_stage.startswith(SCHEDULE_SETUP_PREFIX):
            ctx.in_pre_memories = True
            ctx.answer_pre_memories_texts.append(SourcedText(
                text=user_turn.text, session_id=ctx.session_id, turn_id=ctx.turn_id, speaker="user",
            ))
        if current_stage.startswith(PREFERENCE_RECALL_PREFIX) and ctx.setup_topic_id:
            ctx.in_preference_setup = True
            ctx.answer_preference_texts.append(SourcedText(
                text=user_turn.text, session_id=ctx.session_id, turn_id=ctx.turn_id, speaker="user",
            ))
        if (
            current_stage.startswith(PROCEDURAL_SETUP_PREFIX)
            or current_stage.startswith(_LEGACY_PROCEDURAL_PREFIX)
        ) and ctx.procedural_setup_topic_id:
            ctx.in_procedural_setup = True
            ctx.answer_procedural_texts.append(SourcedText(
                text=user_turn.text, session_id=ctx.session_id, turn_id=ctx.turn_id, speaker="user",
            ))
        if current_stage.startswith(_LEGACY_MEMORY_UPDATE_PREFIX):
            ctx.in_memory_update = True
            ctx.answer_memory_update_texts.append(SourcedText(
                text=user_turn.text, session_id=ctx.session_id, turn_id=ctx.turn_id, speaker="user",
            ))
    
    def _generate_assistant_turn(self, ctx: SessionContext, current_stage, stage_index, memories, user_turn,
                                  recaller_callbacks, assistant_callbacks, _current_stage_str):
        """回忆检索 + 调用助手 + 环境描述"""
        if self.memory_tools is not None:
            _, recaller, _ = get_carmenta_components()
            relevant_memories, needs_user_info, missing_info, has_reminder, reminder_content = recaller.recall(
                user_text=user_turn.text or "", current_stage=current_stage,
                memories=memories, conversation_history=ctx.session.turns,
                current_time=ctx.start_time or datetime.now(),
                session_start_time=ctx.start_time, callbacks=recaller_callbacks,
            )
        else:
            relevant_memories, needs_user_info, missing_info, has_reminder, reminder_content = [], False, "", False, ""
        
        if self.formatter:
            self.formatter.turn_start("assistant", ctx.turn_id)
        
        context = self._build_assistant_context(
            script=ctx.script, session=ctx.session, memories=memories,
            recalled_memories=relevant_memories, user_profile=ctx.user_profile,
            current_stage=current_stage, stage_index=stage_index,
            needs_user_info=needs_user_info, missing_info=missing_info,
            has_reminder=has_reminder, reminder_content=reminder_content,
        )
        
        import time as _time_mod
        _t0 = _time_mod.monotonic()
        response = self.assistant.respond(
            user_input=user_turn.text or "", context=context,
            callbacks=assistant_callbacks, formatter=self.formatter,
        )
        _assistant_latency = _time_mod.monotonic() - _t0
        stage_obj = ctx.script.stages[stage_index] if stage_index < len(ctx.script.stages) else None
        stage_refs = list(getattr(stage_obj, "test_refs", []) or [])
        
        assistant_turn = Turn(
            id=ctx.turn_id, speaker="assistant", text=response.text,
            tool_call=response.primary_tool_call, tool_calls=response.tool_calls,
            metadata=response.metadata or {},
            stage_description=_current_stage_str,
            stage_index=stage_index,
            stage_test_refs=stage_refs,
        )
        
        if self.formatter:
            self.formatter.turn_content(assistant_turn)
            self.formatter.assistant_latency(ctx.turn_id, _assistant_latency)
        
        ctx.session.turns.append(assistant_turn)
        return assistant_turn, response
    
    def _detect_trigger_and_accumulate(self, ctx: SessionContext, _current_stage_str, assistant_turn: Turn) -> None:
        """用户记忆反馈：检测 trigger_turn 并累积正确记忆。

        在 workload replay 模式下，answer_store 已从 workload bundle 恢复，
        同时也可以通过 compiled spec 提供回退（answer_store 无对应记录时）。
        """
        has_answer_store = bool(self.answer_store)
        has_compiled_specs = bool(getattr(self, "_compiled_answer_specs", None))
        if not has_answer_store and not has_compiled_specs:
            return
        if not _current_stage_str:
            return
        first_stage_desc = ""
        if ctx.script.stages:
            first_stage = ctx.script.stages[0]
            first_stage_desc = (first_stage.description or "").strip()
        primary_bindings = get_primary_test_bindings(ctx.script)
        if not primary_bindings:
            primary_bindings = [get_primary_test_binding(ctx.script)]

        stage_refs = list(getattr(assistant_turn, "stage_test_refs", None) or [])
        if stage_refs:
            trigger_bindings = [
                find_binding_for_stage_ref(ctx.script, ref) or ref
                for ref in stage_refs
                if getattr(ref, "is_primary", False)
            ]
        else:
            trigger_bindings = []
            for primary_binding in primary_bindings:
                if not is_trigger_stage(
                    stage_desc=_current_stage_str, scenario_id=ctx.scenario_id_for_trigger,
                    script_topics=ctx.script.topics,
                    schedule_type=ctx.schedule.schedule_type,
                    primary_binding=primary_binding,
                    first_stage_desc=first_stage_desc,
                ):
                    continue
                trigger_bindings.append(primary_binding)

        for primary_binding in trigger_bindings:

            payload_kind = getattr(primary_binding, "payload_kind", None) if primary_binding else None
            lifecycle_stage = getattr(primary_binding, "lifecycle_stage", None) if primary_binding else None
            trigger_mode = getattr(primary_binding, "trigger_mode", None) if primary_binding else None
            if (
                _current_stage_str.strip().startswith(PROCEDURAL_RECALL_IMPLICIT_PREFIX)
                or _current_stage_str.strip().startswith(_LEGACY_PROCEDURAL_IMPLICIT_PREFIX)
                or _current_stage_str.strip().startswith(_LEGACY_PROCEDURAL_IMPLICIT_RECALL_PREFIX)
                or (payload_kind == "procedural" and lifecycle_stage == "implicit_recall")
                or (payload_kind == "procedural" and trigger_mode == "implicit")
            ):
                _pipeline_log(
                    f"procedural_recall_implicit 阶段 (turn={ctx.turn_id})：跳过 confirmed_memories（防止信息泄露）",
                    "detail",
                )
                continue

            ground_truth_summary = None
            if has_compiled_specs:
                spec = (
                    find_compiled_spec_for_binding(self._compiled_answer_specs, primary_binding)
                    if primary_binding is not None
                    else find_compiled_spec_for_script(self._compiled_answer_specs, ctx.script)
                )
                ground_truth_summary = render_spec_truth_for_user(
                    spec,
                    payload_kind,
                    lifecycle_stage,
                    compiled_specs=self._compiled_answer_specs,
                )
                if ground_truth_summary:
                    _pipeline_log(
                        f"trigger stage (turn={ctx.turn_id})：已从 compiled spec 提供 ground_truth",
                        "detail",
                    )
            if not ground_truth_summary and has_answer_store:
                ground_truth_summary = resolve_ground_truth_for_user(
                    answer_store=self.answer_store, script=ctx.script,
                )

            if ground_truth_summary:
                trigger_type = determine_trigger_type(
                    _current_stage_str, ctx.scenario_id_for_trigger, ctx.schedule.schedule_type,
                    primary_binding=primary_binding,
                )
                test_id = getattr(primary_binding, "test_id", None) if primary_binding else None
                answer_spec_id = getattr(primary_binding, "answer_spec_id", None) if primary_binding else None
                if any(
                    entry.get("turn_id") == ctx.turn_id
                    and entry.get("test_id") == test_id
                    and entry.get("answer_spec_id") == answer_spec_id
                    for entry in ctx.confirmed_memories
                ):
                    continue
                ctx.confirmed_memories.append({
                    "trigger_type": trigger_type, "stage_description": _current_stage_str,
                    "test_id": test_id,
                    "answer_spec_id": answer_spec_id,
                    "ground_truth_summary": ground_truth_summary,
                    "assistant_response": assistant_turn.text or "", "turn_id": ctx.turn_id,
                })
                _pipeline_log(
                    f"用户记忆反馈：检测到 trigger_turn (turn={ctx.turn_id}, type={trigger_type})，"
                    f"已累积 {len(ctx.confirmed_memories)} 条正确记忆", "detail",
                )
    
    def _record_navigation(self, ctx: SessionContext, response, user_turn: Turn) -> None:
        """导航行为记录 + 途径点填充"""
        if not response.primary_tool_call or response.primary_tool_call.name != "start_navigation":
            return
        args = response.primary_tool_call.arguments or {}
        original_destination = args.get("destination", "")
        
        if not self._navigation_waypoints_filled and original_destination and ctx.origin_location:
            self._fill_navigation_waypoints(
                script=ctx.script, destination=original_destination,
                origin_location=ctx.origin_location,
                origin_type=ctx.origin_type, origin_name=ctx.origin_name,
            )
            self._navigation_waypoints_filled = True
        
        if ctx.enable_navigation_recording and self.navigation_tools and original_destination and ctx.start_time:
            try:
                _, _, navigator = get_carmenta_components()
                extract_result = navigator.extract_destination(
                    user_text=user_turn.text or "", assistant_text="",
                    tool_call_args=args, callbacks=None,
                )
                fuzzy_destination = extract_result.get("destination", original_destination)
            except Exception as e:
                fuzzy_destination = original_destination
                if self.formatter:
                    self.formatter.error_output(f"导航地点提取失败: {e}")
            self.navigation_tools.add_record(
                destination=fuzzy_destination, timestamp=ctx.start_time,
                metadata={"session_id": ctx.session_id, "turn_id": ctx.turn_id, "original_destination": original_destination},
            )
    
    def _handle_stage_transition(self, ctx: SessionContext, stage_index: int, next_stage_index: int) -> None:
        """阶段切换时推进位置 + 保存答案"""
        if next_stage_index == stage_index:
            return
        ctx.stage_start_turn_index = len(ctx.session.turns)
        if is_navigation_initialized():
            amap_advance_stage()
            loc = amap_get_current_location()
            loc_idx = amap_get_current_stage_index()
            if loc:
                coord_str = f"({loc.coordinates[0]:.6f}, {loc.coordinates[1]:.6f})" if loc.coordinates else "无坐标"
                _pipeline_log(f"位置推进到阶段 {next_stage_index}: [{loc_idx}] {loc.name or '?'} {coord_str}", "detail")
            else:
                _pipeline_log(f"位置推进到阶段 {next_stage_index}", "detail")
        
        if not self.answer_store:
            return
        if ctx.in_pre_memories and ctx.answer_pre_memories_texts:
            self._save_schedule_answer(user_texts=ctx.answer_pre_memories_texts, schedule=ctx.schedule, session_id=ctx.session_id)
            ctx.answer_pre_memories_texts = []
            ctx.in_pre_memories = False
        if ctx.in_preference_setup and ctx.answer_preference_texts and ctx.setup_topic_id:
            self._save_preference_answer(user_texts=ctx.answer_preference_texts, topic_id=ctx.setup_topic_id, session_id=ctx.session_id)
            ctx.answer_preference_texts = []
            ctx.in_preference_setup = False
        if ctx.in_procedural_setup and ctx.answer_procedural_texts and ctx.procedural_setup_topic_id:
            self._save_preference_answer(user_texts=ctx.answer_procedural_texts, topic_id=ctx.procedural_setup_topic_id, session_id=ctx.session_id)
            ctx.answer_procedural_texts = []
            ctx.in_procedural_setup = False
        if ctx.in_memory_update and ctx.answer_memory_update_texts and ctx.update_setup_id:
            self._save_memory_update_answer(ctx)
            ctx.answer_memory_update_texts = []
            ctx.in_memory_update = False
    
    def _handle_memory_management(self, ctx: SessionContext, response, user_turn: Turn, assistant_turn: Turn, manager_callbacks) -> None:
        """记忆管理"""
        if self.memory_tools is None:
            return
        if self.assistant.has_internal_memory and response.memory_operations:
            success, failure, details = self.memory_tools.execute_operations(
                response.memory_operations,
                reference_date=ctx.start_time if ctx.start_time else datetime.now(),
            )
            if self.formatter:
                self.formatter.memory_operation('result', {'success': success, 'failure': failure, 'total': len(details)})
        else:
            current_timestamp = ctx.start_time if ctx.start_time is not None else datetime.now()
            process_memory_for_turn(
                self.memory_tools, user_turn, assistant_turn, current_timestamp,
                prev_user_turn=ctx.prev_user_turn, prev_assistant_turn=ctx.prev_assistant_turn,
                formatter=self.formatter, callbacks=manager_callbacks,
            )
    
    def _inject_setup_spec_hint(self, ctx: SessionContext, current_stage: str) -> None:
        """workload replay 模式下，在 setup/schedule_setup 阶段起点注入 canonical 提示到 confirmed_memories。

        触发条件：
        1. 处于 workload replay 模式（self._workload_path 不为空）
        2. 当前 turn 是该阶段的第一轮（stage_start_turn_index == 当前 turns 数量）
        3. 当前 stage 属于 setup 类型（preference_setup:/procedural_setup:/schedule_setup:）
        4. 存在对应的 CompiledAnswerSpec
        5. 该 spec 对应的 setup hint 尚未注入（避免同一 stage 重复注入）

        注入后 hint 会保留在 confirmed_memories 中，供当前及后续 turn 的用户 agent 参考。
        """
        if not getattr(self, "_workload_path", None):
            return

        has_compiled_specs = bool(getattr(self, "_compiled_answer_specs", None))
        if not has_compiled_specs:
            return

        # 只在阶段起点注入（避免每 turn 重复添加）
        if ctx.stage_start_turn_index != len(ctx.session.turns):
            return

        def _binding_matches_stage_hint(binding) -> bool:
            s = current_stage.strip()
            lifecycle_stage = getattr(binding, "lifecycle_stage", None)
            payload_kind = getattr(binding, "payload_kind", None)
            if lifecycle_stage == "setup":
                if payload_kind == "schedule":
                    return s.startswith(SCHEDULE_SETUP_PREFIX)
                if payload_kind == "preference":
                    return s.startswith(PREFERENCE_SETUP_PREFIX)
                if payload_kind == "procedural":
                    return (
                        s.startswith(PROCEDURAL_SETUP_PREFIX)
                        or s.startswith(_LEGACY_PROCEDURAL_PREFIX)
                    )
                return False
            if lifecycle_stage == "update":
                if payload_kind == "preference":
                    return s.startswith(PREFERENCE_UPDATE_PREFIX) or s.startswith(_LEGACY_MEMORY_UPDATE_PREFIX)
                if payload_kind == "procedural":
                    return s.startswith(PROCEDURAL_UPDATE_PREFIX) or s.startswith(_LEGACY_MEMORY_UPDATE_PREFIX)
            return False

        specs = []
        seen_spec_ids = set()
        stage_index = None
        try:
            _, stage_index = director.get_current_stage(ctx.script)
        except Exception:
            stage_index = None
        stage_obj = ctx.script.stages[stage_index] if stage_index is not None and stage_index < len(ctx.script.stages) else None
        stage_refs = list(getattr(stage_obj, "test_refs", None) or [])
        if stage_refs:
            candidate_bindings = [
                find_binding_for_stage_ref(ctx.script, ref) or ref
                for ref in stage_refs
                if getattr(ref, "lifecycle_stage", None) in {"setup", "update"}
            ]
        else:
            candidate_bindings = [
                binding
                for binding in get_test_bindings(ctx.script)
                if _binding_matches_stage_hint(binding)
            ]

        for binding in candidate_bindings:
            spec = find_compiled_spec_for_binding(self._compiled_answer_specs, binding)
            spec_id = getattr(spec, "answer_spec_id", None) if spec is not None else None
            if not spec or not spec_id or spec_id in seen_spec_ids:
                continue
            specs.append(spec)
            seen_spec_ids.add(spec_id)

        if not specs:
            return

        hints = [
            hint
            for hint in (render_spec_setup_hint_for_user(spec) for spec in specs)
            if hint
        ]
        if not hints:
            return
        hint = "\n".join(hints)
        if not hint:
            return

        # 防止重复注入同一 spec
        already_injected = any(
            entry.get("trigger_type") == "setup_spec_hint"
            and entry.get("stage_description") == current_stage
            for entry in ctx.confirmed_memories
        )
        if already_injected:
            return

        ctx.confirmed_memories.append({
            "trigger_type": "setup_spec_hint",
            "stage_description": current_stage,
            "ground_truth_summary": hint,
            "assistant_response": "",
            "turn_id": ctx.turn_id,
        })
        _pipeline_log(
            f"setup_spec_hint 注入 (turn={ctx.turn_id}, stage={current_stage[:40]}): {hint[:80]}",
            "detail",
        )

    def _flush_answers(self, ctx: SessionContext) -> None:
        """Session 结束时 flush 未保存的答案"""
        if not self.answer_store:
            return
        if ctx.in_pre_memories and ctx.answer_pre_memories_texts:
            self._save_schedule_answer(user_texts=ctx.answer_pre_memories_texts, schedule=ctx.schedule, session_id=ctx.session_id)
        if ctx.in_preference_setup and ctx.answer_preference_texts and ctx.setup_topic_id:
            self._save_preference_answer(user_texts=ctx.answer_preference_texts, topic_id=ctx.setup_topic_id, session_id=ctx.session_id)
        if ctx.in_procedural_setup and ctx.answer_procedural_texts and ctx.procedural_setup_topic_id:
            self._save_preference_answer(user_texts=ctx.answer_procedural_texts, topic_id=ctx.procedural_setup_topic_id, session_id=ctx.session_id)
        if ctx.in_memory_update and ctx.answer_memory_update_texts and ctx.update_setup_id:
            self._save_memory_update_answer(ctx)

    # ========== generate_session 编排方法 ==========
    
    def generate_session(
        self,
        script,
        session_id: int,
        total_sessions: int,
        user_profile,
        enable_navigation_recording: bool = True,
    ):
        """从脚本生成会话（编排方法）"""
        ctx = self._init_session_context(script, session_id, total_sessions, user_profile, enable_navigation_recording)
        self._active_session_context = ctx
        self._init_answer_capture_state(ctx)

        try:
            while True:
                memories = list(self.memory_tools._memories.values()) if self.memory_tools else []
                current_stage, stage_index = director.get_current_stage(ctx.script)

                stage_obj = ctx.script.stages[stage_index] if stage_index < len(ctx.script.stages) else None
                user_stage = current_stage
                if stage_obj and stage_obj.description:
                    user_stage = stage_obj.description

                # workload replay 模式：在 setup 阶段起点注入 canonical 答案提示到 confirmed_memories，
                # 确保用户 agent 说出与 CompiledAnswerSpec 一致的内容。
                self._inject_setup_spec_hint(ctx, current_stage)

                _cb = lambda name: [self.callback_factory.create(name, session_id=session_id, turn_id=ctx.turn_id)] if self.callback_factory and self.callback_factory.enabled else None
                user_callbacks = _cb("user")
                assistant_callbacks = _cb("assistant")
                recaller_callbacks = _cb("recaller")
                director_callbacks = _cb("director")
                manager_callbacks = _cb("manager")

                if self.enable_console and is_navigation_initialized():
                    loc = amap_get_current_location()
                    loc_idx = amap_get_current_stage_index()
                    wp_filled = amap_are_waypoints_filled()
                    if loc:
                        coord_str = f"({loc.coordinates[0]:.6f}, {loc.coordinates[1]:.6f})" if loc.coordinates else "无坐标"
                        _pipeline_log(
                            f"📍 Stage {stage_index} 当前位置: [{loc_idx}] {loc.name or '?'} {coord_str} "
                            f"(type={loc.type}, waypoints={'已填充' if wp_filled else '未填充'})",
                            "detail",
                        )

                user_turn, _current_stage_str = self._generate_user_turn(ctx, current_stage, stage_index, user_stage, memories, user_callbacks)
                self._capture_user_answer(ctx, current_stage, user_turn)

                assistant_turn, response = self._generate_assistant_turn(
                    ctx, current_stage, stage_index, memories, user_turn,
                    recaller_callbacks, assistant_callbacks, _current_stage_str,
                )

                self._detect_trigger_and_accumulate(ctx, _current_stage_str, assistant_turn)
                self._record_navigation(ctx, response, user_turn)

                stage_turns = ctx.session.turns[ctx.stage_start_turn_index:]
                next_stage, next_stage_index, is_end = director.judge_next_stage(
                    ctx.script, user_turn, assistant_turn, stage_turns=stage_turns, callbacks=director_callbacks,
                )

                should_stop, stop_reason = should_terminate_session(ctx.session.turns)
                if should_stop:
                    if self.formatter:
                        self.formatter.session_warning(f"会话异常终止: {stop_reason}")
                    ctx.session.terminated_early = True
                    ctx.session.termination_reason = stop_reason
                    break

                self._handle_stage_transition(ctx, stage_index, next_stage_index)
                self._handle_memory_management(ctx, response, user_turn, assistant_turn, manager_callbacks)

                ctx.prev_user_turn = user_turn
                ctx.prev_assistant_turn = assistant_turn
                ctx.turn_id += 1

                if is_end:
                    break

            self._flush_answers(ctx)
            if self.formatter:
                self.formatter.session_end()
            if self.memory_tools is not None and ctx.end_time is not None:
                expired_count, expired_details = self.memory_tools.clear_expired_memories(ctx.end_time)
                if expired_count > 0 and self.formatter:
                    self.formatter.memory_operation('expired_cleanup', {
                        'count': expired_count, 'current_time': ctx.end_time, 'details': expired_details[:3],
                    })

            self._active_session_context = None
            return ctx.session
        except Exception as exc:
            ctx.session.terminated_early = True
            ctx.session.termination_reason = f"{type(exc).__name__}: {exc}"[:1000]
            try:
                self._flush_answers(ctx)
            except Exception as flush_exc:
                _pipeline_log(f"异常中断时 flush 答案失败（忽略）: {flush_exc}", "warning")
            raise

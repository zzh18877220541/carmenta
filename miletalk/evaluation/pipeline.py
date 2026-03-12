# miletalk/evaluation/pipeline.py
"""
评估流水线 - 对话生成与评估核心模块

架构概述：
- 使用 AssistantInterface 抽象，支持多种助手实现
- Producer-Consumer 模式：脚本生成与对话生成并行
- 支持 checkpoint 断点恢复
- 集成 reviewer 智能体进行质量审核
"""
from __future__ import annotations

import json
import signal
import sys
import threading
import traceback
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from queue import Queue, Empty
from typing import List, Dict, Any, Optional, Tuple, Callable, TYPE_CHECKING

# 评估相关 Agents
from miletalk.evaluation.agents import (
    screenwriter, NavigationSyncState,
    director,
    user,
    profile_generator,
    reviewer,
    get_world_knowledge_agent,
)
from miletalk.evaluation.agents.location_planner import get_location_planner
from miletalk.evaluation.conflict_builder import build_conflict_spec, render_conflict_context
from miletalk.evaluation.stage_prefixes import (
    MEMORY_UPDATE_PREFIX,
    PRE_MEMORIES_PREFIX,
    PREFERENCE_PREFIX,
    PROCEDURAL_IMPLICIT_PREFIX,
    PROCEDURAL_PREFIX,
)

# 会话质量检测
from miletalk.evaluation.session_checker import should_terminate_session
# 记忆管理
from miletalk.evaluation.memory_manager import get_carmenta_components, process_memory_for_turn

# 助手接口
from miletalk.assistants import (
    AssistantInterface,
    AssistantContext,
    AssistantResponse,
    AssistantType,
    create_assistant,
)

# 核心模块
from miletalk.resgistry import SCENARIOS, TOPICS, TOOL_TOPICS
from miletalk.evaluation.scheduler import script_schedule_factory
from miletalk.core.models import (
    Script, ToolCall, Session, Conversation, UserProfile, Turn,
    ScheduleType, NavigationSchedule, AvoidanceSchedule, PreferenceReasoningSchedule, Memory, Location,
    TestCaseDefinition,
)
from miletalk.core.memorytools import MemoryTools
from miletalk.core.navigationtools import NavigationTools
from miletalk.core.tools import set_navigation_tools, set_current_time, set_world_context, reset_contacts
from miletalk.core.answer_store import (
    AnswerStore, ScheduleAnswer, PreferenceAnswer, AvoidanceAnswer, PreferenceReasoningAnswer,
    SourcedText, build_preference_lookup, get_preference_setup_topic_id,
    is_trigger_stage, resolve_ground_truth_for_user, determine_trigger_type,
    get_test_bindings, get_primary_test_binding,
)
from miletalk.core.address_provider import (
    get_address_provider,
    SUPPORTED_CITIES,
    get_random_city,
    get_category_display_name,
)
from miletalk.core.amap_client import (
    is_amap_available,
    reset_navigation_state,
    set_stage_locations,
    advance_stage as amap_advance_stage,
    is_navigation_initialized,
    build_stage_locations_from_route,
    get_current_location as amap_get_current_location,
    get_current_stage_index as amap_get_current_stage_index,
    are_waypoints_filled as amap_are_waypoints_filled,
)
from miletalk.presentation.output_manager import OutputManager, PromptLoggingCallbackFactory
from miletalk.utils.checkpoint import (
    CheckpointManager, PipelineState,
    restore_pipeline_from_state, snapshot_pipeline_state
)
from miletalk.presentation.formatters.console import ConsoleOutputFormatter


# =================================================
# = 类型定义
# =================================================

@dataclass
class PipelineResult:
    """Pipeline 执行结果"""
    conversation: Conversation
    user_profile: UserProfile
    sessions_completed: int
    was_interrupted: bool = False


@dataclass
class SessionContext:
    """generate_session 内部的共享上下文，替代局部变量群"""
    session: Session
    script: Script
    schedule: Any  # ScriptSchedule 的各种子类
    user_profile: UserProfile
    session_id: int
    total_sessions: int
    scenario_info: dict
    schedule_type: str
    start_time: Optional[datetime]
    end_time: Optional[datetime]
    origin_location: Optional[Tuple[float, float]]
    origin_type: str
    origin_name: str
    pre_memories: list
    enable_navigation_recording: bool
    # 对话循环状态
    turn_id: int = 1
    stage_start_turn_index: int = 0
    prev_user_turn: Optional[Turn] = None
    prev_assistant_turn: Optional[Turn] = None
    # 答案预存状态
    answer_pre_memories_texts: List[SourcedText] = field(default_factory=list)
    answer_preference_texts: List[SourcedText] = field(default_factory=list)
    answer_procedural_texts: List[SourcedText] = field(default_factory=list)
    answer_memory_update_texts: List[SourcedText] = field(default_factory=list)
    in_pre_memories: bool = False
    in_preference_setup: bool = False
    in_procedural_setup: bool = False
    in_memory_update: bool = False
    setup_topic_id: Optional[str] = None
    procedural_setup_topic_id: Optional[str] = None
    update_setup_id: Optional[str] = None
    update_category: Optional[str] = None
    # 用户记忆反馈
    confirmed_memories: List[Dict[str, Any]] = field(default_factory=list)
    scenario_id_for_trigger: str = ""


# =================================================
# = 辅助函数
# =================================================

def _prefill_route_for_script(script) -> None:
    """在 workload 阶段为脚本预填充驾驶路线途径点。

    需要起点和终点都有坐标才能规划路线。
    """
    if not script.stages or len(script.stages) < 2:
        return
    origin_loc = script.stages[0].location
    dest_loc = script.stages[-1].location
    if not origin_loc or not getattr(origin_loc, "coordinates", None):
        return
    if not dest_loc or not getattr(dest_loc, "coordinates", None):
        return

    if not is_amap_available():
        return

    try:
        from miletalk.core.amap_client import get_amap_client
        client = get_amap_client()
        origin_str = f"{origin_loc.coordinates[0]},{origin_loc.coordinates[1]}"
        dest_str = f"{dest_loc.coordinates[0]},{dest_loc.coordinates[1]}"

        route = client.plan_driving_route(origin=origin_str, destination=dest_str)
        if not route:
            return

        route.destination_name = dest_loc.name
        route.destination_address = dest_loc.address

        locations = build_stage_locations_from_route(
            origin_location=origin_loc.coordinates,
            origin_name=origin_loc.name or "起点",
            origin_type=origin_loc.type or "home",
            route=route,
            stage_count=len(script.stages),
        )

        for i, location in enumerate(locations):
            if i < len(script.stages):
                script.stages[i].location = location
    except Exception as e:
        logger.warning(f"workload 途径点预填充失败: {e}")


def _pipeline_log(message: str, level: str = "info", enable_console: bool = True):
    """统一的日志输出"""
    if not enable_console:
        return
    
    timestamp = datetime.now().strftime("%H:%M:%S")
    prefix_map = {
        "info": "ℹ️ ",
        "success": "✅",
        "warning": "⚠️ ",
        "error": "❌",
        "detail": "   ",
    }
    prefix = prefix_map.get(level, "")
    print(f"{prefix} [{timestamp}] {message}" if prefix else f"[{timestamp}] {message}")


def _get_topic_manager_checkpoint_state() -> Tuple[Dict[str, Any], Dict[str, Any]]:
    from miletalk.core.preference_manager import (
        get_preference_topic_manager,
        get_procedural_topic_manager,
    )

    return (
        get_preference_topic_manager().get_runtime_state(),
        get_procedural_topic_manager().get_runtime_state(),
    )


def _serialize_checkpoint_conversation(conversation) -> Dict[str, Any]:
    if conversation is None:
        return {}
    return conversation.model_dump(mode="json")


# =================================================
# = EvaluationPipeline 类
# =================================================

class EvaluationPipeline:
    """
    评估流水线
    
    职责：
    1. 编排数据流（脚本生成、用户模拟）
    2. 调用被评估助手
    3. 评估助手表现
    
    使用示例：
        # 使用 Carmenta 助手
        pipeline = EvaluationPipeline(
            assistant=create_assistant(AssistantType.CARMENTA),
            memory_tools=memory_tools,
            navigation_tools=navigation_tools,
        )
        result = pipeline.run(number_of_groups=10)
        
        # 使用外部助手
        pipeline = EvaluationPipeline(
            assistant=create_assistant(
                AssistantType.MEM0,
                user_id="eval_user",
            ),
            memory_tools=memory_tools,
            navigation_tools=navigation_tools,
        )
        result = pipeline.run(number_of_groups=10)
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
        """
        初始化评估流水线
        
        Args:
            assistant: 被评估的助手实例
            memory_tools: 记忆工具实例
            navigation_tools: 导航工具实例
            output_manager: 输出管理器
            enable_console: 是否启用控制台输出
            answer_store: 答案预存管理器
        """
        self.assistant = assistant
        self.memory_tools = memory_tools
        self.navigation_tools = navigation_tools
        self.output_manager = output_manager
        self.enable_console = enable_console
        self.answer_store = answer_store
        
        # 正式评分器
        from miletalk.evaluation.scoring import MileTalkScorer
        self.scorer = MileTalkScorer()
        
        # 注入导航工具
        if navigation_tools:
            set_navigation_tools(navigation_tools)
        
        # 创建控制台格式化器
        self.formatter = ConsoleOutputFormatter() if enable_console else None
        
        # 创建回调工厂
        self.callback_factory = PromptLoggingCallbackFactory(output_manager) if output_manager else None
        
        # Bad Case 重放：脚本存档 + 控制器 + 记忆追踪器
        self._scripts_archive: Dict[str, Dict] = {}
        self.controller = None  # KeyboardController, set in run()
        self.memory_tracker = None  # MemoryTracker, set in run()
        self._checkpoint_config: Dict[str, Any] = {}
        self._workload_path: Optional[str] = None
        self._runtime_test_cases: Dict[str, TestCaseDefinition] = {}

    @staticmethod
    def _infer_primary_case_type_from_binding(binding) -> Optional[str]:
        if binding is None:
            return None
        payload_kind = getattr(binding, "payload_kind", None)
        lifecycle_stage = getattr(binding, "lifecycle_stage", None)
        if payload_kind == "schedule":
            return "schedule_recall"
        if payload_kind == "preference":
            if lifecycle_stage in ("update", "verify"):
                return "preference_update"
            if lifecycle_stage == "recall":
                return "preference_recall"
        if payload_kind == "procedural":
            if lifecycle_stage in ("update", "verify"):
                return "procedural_update"
            if lifecycle_stage == "recall":
                return "procedural_recall"
        if payload_kind == "avoidance":
            return "avoidance"
        if payload_kind == "reasoning":
            return "reasoning"
        if payload_kind == "navigation":
            return "navigation_recall"
        return None

    def _register_script_test_bindings(self, script: Script, session_id: int) -> None:
        if not script:
            return

        bindings = get_test_bindings(script)
        if not bindings:
            return

        scheduler_cases = getattr(script_schedule_factory, "test_cases", {})
        for binding in bindings:
            test_id = getattr(binding, "test_id", None)
            if not test_id:
                continue

            test_case = self._runtime_test_cases.get(test_id)
            if test_case is None:
                inferred_case_type = self._infer_primary_case_type_from_binding(binding)
                if test_id in scheduler_cases:
                    test_case = scheduler_cases[test_id].model_copy(deep=True)
                else:
                    test_case = TestCaseDefinition(
                        test_id=test_id,
                        primary_case_type=inferred_case_type or "schedule_recall",
                    )
                self._runtime_test_cases[test_id] = test_case
            else:
                inferred_case_type = self._infer_primary_case_type_from_binding(binding)
                if inferred_case_type and (
                    getattr(binding, "is_primary", False)
                    or test_case.primary_case_type == "schedule_recall"
                ):
                    test_case.primary_case_type = inferred_case_type

            topic_id = getattr(binding, "topic_id", None)
            if topic_id and topic_id not in test_case.topic_refs:
                test_case.topic_refs.append(topic_id)

            if getattr(binding, "is_primary", False):
                test_case.trigger_session_id = session_id
            elif session_id not in test_case.supporting_session_ids:
                test_case.supporting_session_ids.append(session_id)

        primary_binding = get_primary_test_binding(script)
        if primary_binding is None or script.case_metadata is None:
            return

        primary_test = self._runtime_test_cases.get(primary_binding.test_id)
        if primary_test is None:
            return

        script.case_metadata.case_id = primary_test.test_id
        script.case_metadata.primary_case_type = primary_test.primary_case_type
        script.case_metadata.supporting_session_ids = list(primary_test.supporting_session_ids)

    def _register_session_test_bindings(self, session: Session) -> None:
        if not session.script:
            return
        self._register_script_test_bindings(session.script, session.id)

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

        return snapshot_pipeline_state(
            user_profile=user_profile,
            conversation=conversation,
            memory_tools=self.memory_tools,
            navigation_tools=self.navigation_tools,
            sessions_completed=sessions_completed,
            total_groups=total_groups,
            groups_started=effective_groups_started,
            config=effective_config,
            answers=self.answer_store.get_all_answers() if self.answer_store else {},
            preference_manager_state=preference_manager_state,
            procedural_manager_state=procedural_manager_state,
            scripts=self._scripts_archive,
            test_cases=list(self._runtime_test_cases.values()),
            memory_snapshots_index=self.memory_tracker.index if self.memory_tracker else {},
            current_session_id=current_session_id,
            current_turn_id=current_turn_id,
            current_script=current_script,
        )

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
            WorkloadBundle, NavigationFact, SessionWorldFixtures, WorldFixtureEntry,
        )
        from miletalk.config import (
            AVOIDANCE_RATIO, PREFERENCE_REASONING_RATIO,
        )

        nav_facts: List[NavigationFact] = []
        if self.navigation_tools:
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

        scripts_by_session: Dict[int, Dict] = {}
        for sid_str, script_json in self._scripts_archive.items():
            scripts_by_session[int(sid_str)] = script_json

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

        test_cases_snapshot = list(self._runtime_test_cases.values())
        if not test_cases_snapshot:
            scheduler_cases = getattr(script_schedule_factory, "test_cases", {})
            test_cases_snapshot = list(scheduler_cases.values())

        bundle = WorkloadBundle.from_pipeline(
            user_profile=user_profile,
            scripts_by_session=scripts_by_session,
            config=config,
            navigation_facts=nav_facts,
            world_fixtures=world_fixtures_list,
            answers=answers_snapshot,
            test_cases=test_cases_snapshot,
            description=f"Auto-generated workload with {number_of_groups} sessions",
        )

        workload_file = self.output_manager.save_workload(bundle)
        if self.enable_console:
            print(f"📦 [Workload] 已导出冻结基准: {workload_file}")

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
        
        # 获取当前位置信息（供外部助手初始化导航状态）
        current_location_dict = None
        from miletalk.core.amap_client import get_current_location as _get_sim_loc
        _sim_loc = _get_sim_loc()
        if _sim_loc and hasattr(_sim_loc, 'coordinates') and _sim_loc.coordinates:
            current_location_dict = {
                "name": getattr(_sim_loc, 'name', '当前位置'),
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

    def _infer_city_from_profile(self, user_profile: Optional[UserProfile]) -> str:
        """从用户档案中推断城市"""
        if not user_profile:
            return get_random_city()
        
        # 优先使用档案中的城市字段
        if user_profile.city and user_profile.city in SUPPORTED_CITIES:
            return user_profile.city

        # 回退：从地址中推断
        candidates = [
            user_profile.home_address or "",
            user_profile.work_address or "",
        ]

        for city in SUPPORTED_CITIES:
            for text in candidates:
                if city and city in text:
                    return city

        return get_random_city()
    
    def _get_origin_info(
        self, 
        origin_type: str, 
        user_profile: Optional[UserProfile]
    ) -> Tuple[Optional[Tuple[float, float]], str]:
        """
        根据起点类型获取起点坐标和名称
        
        Args:
            origin_type: 起点类型 ("home" | "work" | "hometown" | "random" | "nearby_4s")
            user_profile: 用户档案
            
        Returns:
            元组 (coordinates, name)
            - coordinates: 经纬度元组 (lng, lat)，如果无法获取则返回 None
            - name: 起点名称字符串
        """
        # random 类型：使用高德 API 随机获取市内真实地址
        if origin_type == "random":
            return self._get_random_origin(user_profile)
        
        # nearby_4s 类型：在用户家附近搜索 4S 店作为起点
        if origin_type == "nearby_4s":
            return self._get_nearby_4s_origin(user_profile)
        
        # home/work 类型：从用户档案获取
        if not user_profile:
            return None, "起点"
        
        # 根据起点类型获取地址和名称
        address = None
        name = "起点"
        
        if origin_type == "home" and user_profile.home_address:
            address = user_profile.home_address
            name = "家"
        elif origin_type == "work" and user_profile.work_address:
            address = user_profile.work_address
            name = "公司"
        elif origin_type == "hometown" and user_profile.hometown_address:
            address = user_profile.hometown_address
            name = "老家"
        else:
            # 无法匹配的类型，回退到 random
            _pipeline_log(f"origin_type '{origin_type}' 无法匹配用户档案地址，使用随机地址", "warning")
            return self._get_random_origin(user_profile)
        
        if not address:
            return None, name
        
        # 尝试地理编码获取坐标
        if is_amap_available():
            try:
                from miletalk.core.amap_client import get_amap_client
                client = get_amap_client()
                coords = client.geocode(address)
                if coords:
                    return coords, name
            except Exception as e:
                _pipeline_log(f"地理编码失败: {e}", "warning")
        
        # 返回默认坐标（杭州市中心）
        return (120.153576, 30.287459), name
    
    def _get_nearby_4s_origin(
        self,
        user_profile: Optional[UserProfile]
    ) -> Tuple[Optional[Tuple[float, float]], str]:
        """
        在用户家附近搜索 4S 店（汽车销售）作为起点。
        
        先获取用户家的坐标，然后在周边搜索 4S 店；
        如果用户没有家庭地址或搜索失败，回退到按城市搜索。
        """
        if not is_amap_available():
            _pipeline_log("高德 API 不可用，无法搜索附近 4S 店", "warning")
            return (120.153576, 30.287459), "4S店"
        
        try:
            from miletalk.core.amap_client import get_amap_client
            import random
            
            client = get_amap_client()
            city = self._infer_city_from_profile(user_profile)
            
            # 优先：基于用户家的坐标做周边搜索
            home_coords = None
            if user_profile and user_profile.home_address:
                try:
                    home_coords = client.geocode(user_profile.home_address)
                except Exception:
                    pass
            
            if home_coords:
                location_str = f"{home_coords[0]},{home_coords[1]}"
                pois = client.search_poi_around(
                    location=location_str,
                    radius=10000,
                    types="010700",
                    page_size=10,
                )
                if pois:
                    poi = random.choice(pois)
                    if poi.location:
                        _pipeline_log(f"家附近 4S 店起点: {poi.name} ({city})", "detail")
                        return poi.location, poi.name
            
            # 回退：按城市搜索 4S 店
            pois = client.search_poi_by_type(city=city, poi_type="car_dealer", limit=10)
            if pois:
                poi = random.choice(pois)
                if poi.location:
                    _pipeline_log(f"城市 4S 店起点: {poi.name} ({city})", "detail")
                    return poi.location, poi.name
                    
        except Exception as e:
            _pipeline_log(f"搜索附近 4S 店失败: {e}", "warning")
        
        return (120.153576, 30.287459), "4S店"
    
    def _get_random_origin(
        self, 
        user_profile: Optional[UserProfile]
    ) -> Tuple[Optional[Tuple[float, float]], str]:
        """
        使用高德 API 随机获取市内真实地址作为起点
        
        Args:
            user_profile: 用户档案（用于推断城市）
            
        Returns:
            元组 (coordinates, name)
        """
        if not is_amap_available():
            _pipeline_log("高德 API 不可用，使用默认起点", "warning")
            return (120.153576, 30.287459), "当前位置"
        
        try:
            from miletalk.core.amap_client import get_amap_client
            import random
            
            client = get_amap_client()
            city = self._infer_city_from_profile(user_profile)
            
            # 随机选择一个 POI 类型
            poi_types = ["mall", "cafe", "restaurant", "park", "cinema", "supermarket"]
            poi_type = random.choice(poi_types)
            
            # 搜索该类型的 POI
            pois = client.search_poi_by_type(city=city, poi_type=poi_type, limit=10)
            
            if pois:
                # 随机选择一个 POI
                poi = random.choice(pois)
                if poi.location:
                    _pipeline_log(f"随机起点: {poi.name} ({city})", "detail")
                    return poi.location, poi.name
            
            # 回退：使用城市名搜索
            pois = client.search_poi(keywords=city, city=city, offset=5)
            if pois and pois[0].location:
                return pois[0].location, pois[0].name
                
        except Exception as e:
            _pipeline_log(f"随机获取起点失败: {e}", "warning")
        
        return (120.153576, 30.287459), "当前位置"
    
    def _get_origin_location(
        self, 
        origin_type: str, 
        user_profile: Optional[UserProfile]
    ) -> Optional[Tuple[float, float]]:
        """
        根据起点类型从用户档案获取起点坐标（兼容旧接口）
        
        Args:
            origin_type: 起点类型 ("home" | "work" | "hometown" | "random" | "nearby_4s")
            user_profile: 用户档案
            
        Returns:
            经纬度元组 (lng, lat)，如果无法获取则返回 None
        """
        coords, _ = self._get_origin_info(origin_type, user_profile)
        return coords
    
    def _get_origin_name(self, origin_type: str) -> str:
        """
        根据起点类型返回起点名称（兼容旧接口，不推荐使用）
        
        推荐使用 _get_origin_info 获取完整信息。
        
        Args:
            origin_type: 起点类型
            
        Returns:
            起点名称字符串
        """
        name_map = {
            "home": "家",
            "work": "公司",
            "hometown": "老家",
            "random": "当前位置",
            "nearby_4s": "4S店",
        }
        return name_map.get(origin_type, "起点")
    
    def _fill_navigation_waypoints(
        self,
        script: Script,
        destination: str,
        origin_location: Tuple[float, float],
        origin_type: str,
        origin_name: str,
    ) -> bool:
        """
        填充导航途径点
        
        在首次导航调用时，使用 v5 API 获取路线并采样途径点填充到 stages 中。
        
        Args:
            script: 脚本对象
            destination: 目的地名称
            origin_location: 起点坐标
            origin_type: 起点类型
            origin_name: 起点名称
            
        Returns:
            是否成功填充
        """
        if not is_amap_available():
            _pipeline_log("高德 API 不可用，跳过途径点填充", "warning")
            return False
        
        try:
            from miletalk.core.amap_client import get_amap_client
            
            client = get_amap_client()
            origin_str = f"{origin_location[0]},{origin_location[1]}"
            
            # 1. 搜索目的地获取经纬度
            pois = client.search_poi(keywords=destination, offset=1)
            if not pois:
                _pipeline_log(f"未找到目的地: {destination}", "warning")
                return False
            
            dest_poi = pois[0]
            if not dest_poi.location:
                _pipeline_log(f"目的地无坐标信息: {destination}", "warning")
                return False
            
            dest_location = f"{dest_poi.location[0]},{dest_poi.location[1]}"
            
            # 2. 规划路线
            route = client.plan_driving_route(
                origin=origin_str,
                destination=dest_location,
            )
            
            if not route:
                _pipeline_log(f"导航路线规划失败: {destination}", "warning")
                return False
            
            # 补充目的地信息
            route.destination_name = dest_poi.name
            route.destination_address = dest_poi.address
            
            # 构建各阶段的位置
            stage_count = len(script.stages)
            locations = build_stage_locations_from_route(
                origin_location=origin_location,
                origin_name=origin_name,
                origin_type=origin_type,
                route=route,
                stage_count=stage_count,
            )
            
            # 填充 stages 的 location
            for i, location in enumerate(locations):
                if i < len(script.stages):
                    script.stages[i].location = location
            
            # 更新位置状态管理器
            set_stage_locations(locations)
            
            _pipeline_log(f"途径点填充完成: {len(locations)} 个位置", "success")
            for i, loc in enumerate(locations):
                coord_str = f"({loc.coordinates[0]:.6f}, {loc.coordinates[1]:.6f})" if loc.coordinates else "无坐标"
                _pipeline_log(f"  [{i}] {loc.name or '?'} {coord_str} (type={loc.type})", "detail")
            return True
            
        except Exception as e:
            _pipeline_log(f"途径点填充失败: {e}", "error")
            return False

    def _build_poi_candidates(
        self,
        search_request: Dict[str, Any],
        user_profile: Optional[UserProfile],
        limit: int = 5,
    ) -> List[Dict[str, Any]]:
        """根据搜索请求生成 POI 候选列表
        
        统一使用中文关键词搜索高德 POI，不再依赖固定的英文 category 映射。
        兼容旧格式：如果有 category 字段也会作为辅助关键词。
        """
        provider = get_address_provider()
        keywords = search_request.get("keywords", "")
        category = search_request.get("category", "")
        city = search_request.get("city") or self._infer_city_from_profile(user_profile)

        # 兼容旧格式：如果只有 category 没有 keywords，用 category 的中文名做关键词
        if not keywords and category:
            keywords = get_category_display_name(category)

        try:
            limit_value = int(search_request.get("limit", limit) or limit)
        except (TypeError, ValueError):
            limit_value = limit

        limit_value = max(1, min(limit_value, 10))

        # 统一走关键词搜索，不再走 category 映射
        addresses = provider.search_poi_candidates(
            city=city,
            category="",
            keywords=keywords,
            limit=limit_value,
        )

        candidates: List[Dict[str, Any]] = []
        for idx, address in enumerate(addresses, start=1):
            candidates.append({
                "poi_id": f"poi_{idx}",
                "name": address.name,
                "address": address.address or address.to_full_address(),
                "category": address.type_name or keywords,
            })

        return candidates
    
    # ========== 答案预存辅助方法 ==========
    
    def _save_schedule_answer(self, user_texts: List[SourcedText], schedule, session_id: int):
        """保存日程答案（pre_memories 阶段用户原文）"""
        if not self.answer_store or self._workload_path:
            return
        
        memory_topic_time = getattr(schedule, 'memory_topic_time', None)
        pre_memories = getattr(schedule, 'pre_memories', [])
        
        answer = ScheduleAnswer(
            pre_schedule_id=schedule.id,
            sourced_texts=user_texts,
            pre_memories_description=", ".join([m.name for m in pre_memories]) if pre_memories else "",
            memory_topic_time=memory_topic_time or datetime.now(),
            session_id=session_id,
            created_at=datetime.now(),
        )
        path = self.answer_store.save_schedule_answer(answer)
        _pipeline_log(f"日程答案已保存: {path.name} ({len(user_texts)} 条用户发言)", "detail")
    
    def _save_memory_update_answer(self, ctx: SessionContext) -> None:
        """保存记忆更新答案（memory_update 阶段用户原文 + 旧值）"""
        if self._workload_path or not self.answer_store or not ctx.update_setup_id or not ctx.update_category:
            return
        if not ctx.answer_memory_update_texts:
            return

        from miletalk.core.answer_store import MemoryUpdateAnswer

        base_answer = self.answer_store.load_preference_answer(ctx.update_setup_id)
        old_sourced_texts = base_answer.sourced_texts if base_answer else []
        topic_name = base_answer.topic_name if base_answer else ctx.update_setup_id
        topic_description = base_answer.topic_description if base_answer else ""

        import uuid as _uuid
        answer = MemoryUpdateAnswer(
            update_id=str(_uuid.uuid4()),
            update_category=ctx.update_category,
            target_id=ctx.update_setup_id,
            topic_name=topic_name,
            topic_description=topic_description,
            old_sourced_texts=old_sourced_texts,
            new_sourced_texts=ctx.answer_memory_update_texts,
            action="replace",
            session_id=ctx.session_id,
            created_at=datetime.now(),
        )
        path = self.answer_store.save_memory_update_answer(answer)
        _pipeline_log(
            f"记忆更新答案已保存: {path.name} (target={ctx.update_setup_id}, "
            f"category={ctx.update_category}, {len(ctx.answer_memory_update_texts)} 条新值)",
            "detail",
        )

    def _save_preference_answer(self, user_texts: List[SourcedText], topic_id: str, session_id: int):
        """保存偏好答案（preference_setup 阶段用户原文）"""
        if not self.answer_store or self._workload_path:
            return
        
        from miletalk.resgistry import PREFERENCE_TOPICS
        topic = next((t for t in PREFERENCE_TOPICS if t.id == topic_id), None)
        
        answer = PreferenceAnswer(
            topic_id=topic_id,
            sourced_texts=user_texts,
            topic_name=topic.name if topic else topic_id,
            topic_description=topic.description if topic else "",
            session_id=session_id,
            created_at=datetime.now(),
        )
        path = self.answer_store.save_preference_answer(answer)
        _pipeline_log(f"偏好答案已保存: {path.name} ({len(user_texts)} 条用户发言)", "detail")

    # ========== generate_session 子方法 ==========
    
    def _init_session_context(
        self, script: Script, session_id: int, total_sessions: int,
        user_profile: UserProfile, enable_navigation_recording: bool,
    ) -> SessionContext:
        """初始化 SessionContext：设置时间、场景、起点、答案状态"""
        schedule = script.schedule
        scenario = schedule.scenario
        scenario_name = scenario.name if scenario else "未知场景"
        start_time = getattr(schedule, "start_time", None)
        if start_time:
            set_current_time(start_time)
        end_time = getattr(schedule, "end_time", None)
        
        # 设置场景上下文
        user_city = user_profile.city if user_profile else "未知"
        scenario_desc = scenario.description if scenario and hasattr(scenario, "description") else scenario_name
        set_world_context(user_city=user_city, scenario_description=scenario_desc)
        
        # 输出会话开始
        memory_topic_time = getattr(schedule, 'memory_topic_time', None)
        if self.formatter:
            self.formatter.session_start(
                session_id=session_id, total_sessions=total_sessions,
                scenario_name=scenario_name, start_time=start_time,
                end_time=end_time, memory_topic_time=memory_topic_time,
            )
        
        # 创建会话对象
        session = Session(id=session_id, started_at=start_time, script=script, turns=[])
        
        # 重置运行时状态
        reset_navigation_state()
        reset_contacts()
        
        # 设置起点
        origin_type = script.origin_type or "home"
        origin_location, origin_name = self._get_origin_info(origin_type, user_profile)
        if origin_location and script.stages:
            script.stages[0].location = Location(
                type=origin_type, name=origin_name, coordinates=origin_location,
            )
            script.stages[0].origin_type = origin_type
            set_stage_locations([script.stages[0].location])
            _pipeline_log(f"起点设置: {origin_name} ({origin_type})", "detail")
        
        # workload 回放模式下 stages 已含冻结位置，跳过运行时填充
        has_frozen_locations = self._workload_path and any(
            s.location and s.location.coordinates for s in script.stages
        )
        self._navigation_waypoints_filled = has_frozen_locations
        
        # 构建场景信息
        scenario_info = {"name": scenario.name, "description": scenario.description or ""}
        
        # 时间冲突场景注入
        schedule_type = schedule.schedule_type.value
        if (self.answer_store and schedule_type == "memory"
                and scenario.id.startswith("scene_temporal_")
                and hasattr(schedule, 'related_pre_schedule_id')):
            pre_answer = self.answer_store.load_schedule_answer(schedule.related_pre_schedule_id)
            if pre_answer:
                conflict_spec = build_conflict_spec(pre_answer, scenario)
                scenario_info["conflict_spec"] = conflict_spec.model_dump(mode="json")
                scenario_info["description"] += render_conflict_context(conflict_spec)
                _pipeline_log(
                    "时间冲突场景：已注入结构化冲突上下文 "
                    f"(已有日程: {conflict_spec.existing_start.strftime('%Y-%m-%d %H:%M')})",
                    "detail",
                )
        
        # 前置记忆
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
        if not self.answer_store:
            return
        
        ctx.setup_topic_id = get_preference_setup_topic_id(ctx.script.topics)
        from miletalk.core.answer_store import get_procedural_setup_topic_id
        ctx.procedural_setup_topic_id = get_procedural_setup_topic_id(ctx.script.topics)

        primary_binding = get_primary_test_binding(ctx.script)
        if (
            primary_binding is not None
            and getattr(primary_binding, "payload_kind", None) in {"preference", "procedural"}
            and getattr(primary_binding, "lifecycle_stage", None) == "update"
            and getattr(primary_binding, "topic_id", None)
        ):
            ctx.update_setup_id = primary_binding.topic_id
            ctx.update_category = primary_binding.payload_kind

        # 程序性记忆 recall：注入工作流原文
        if (
            primary_binding is not None
            and getattr(primary_binding, "payload_kind", None) == "procedural"
            and getattr(primary_binding, "lifecycle_stage", None) == "recall"
            and getattr(primary_binding, "topic_id", None)
        ):
            proc_truth = self.answer_store.resolve_effective_truth("procedural", primary_binding.topic_id)
            if proc_truth:
                procedure_text = "\n".join([st.text for st in proc_truth.sourced_texts])
                ctx.scenario_info["description"] += (
                    f"\n\n【程序性记忆上下文】用户之前教过助手以下操作流程，"
                    f"用户会要求助手执行并检查是否正确：\n{procedure_text}"
                )
                _pipeline_log(f"程序性记忆 recall：已注入工作流原文", "detail")
        
        # 回避场景
        if isinstance(ctx.schedule, AvoidanceSchedule) and not self._workload_path:
            avoidance_answer = AvoidanceAnswer(
                avoidance_id=ctx.schedule.id,
                false_memory_description=ctx.schedule.false_memory_description,
                false_memory_category=ctx.schedule.false_memory_category,
                expected_behavior="refuse",
                session_id=ctx.session_id, created_at=datetime.now(),
            )
            path = self.answer_store.save_avoidance_answer(avoidance_answer)
            _pipeline_log(f"回避答案已保存: {path.name}", "detail")
        
        # 偏好推理场景
        if isinstance(ctx.schedule, PreferenceReasoningSchedule) and not self._workload_path:
            sub_prefs = []
            for topic_id in ctx.schedule.sub_preference_ids:
                pref_answer = self.answer_store.load_preference_answer(topic_id)
                if pref_answer:
                    sub_prefs.append({
                        "topic_id": pref_answer.topic_id,
                        "sourced_texts": [st.model_dump(mode="json") for st in pref_answer.sourced_texts],
                        "topic_name": pref_answer.topic_name,
                    })
            reasoning_answer = PreferenceReasoningAnswer(
                reasoning_id=ctx.schedule.id, sub_preferences=sub_prefs,
                expected_super_category=ctx.schedule.expected_super_category,
                session_id=ctx.session_id, created_at=datetime.now(),
            )
            path = self.answer_store.save_reasoning_answer(reasoning_answer)
            _pipeline_log(f"偏好推理答案已保存: {path.name} ({len(sub_prefs)} 个子偏好, 超类别={ctx.schedule.expected_super_category})", "detail")
    
    def _generate_user_turn(self, ctx: SessionContext, current_stage, stage_index, user_stage, memories, user_callbacks):
        """生成用户轮次（含 POI 搜索重试）"""
        poi_candidates: List[Dict[str, Any]] = []
        user_tool_calls: List[dict] = []
        
        user_action = user.generate_action(
            ctx.script, ctx.session, memories, ctx.user_profile, ctx.turn_id,
            current_stage=user_stage, stage_index=stage_index,
            start_time=ctx.start_time, end_time=ctx.end_time,
            scenario=ctx.scenario_info, schedule_type=ctx.schedule_type,
            memory_topic_time=getattr(ctx.schedule, 'memory_topic_time', None),
            pre_memories=ctx.pre_memories, poi_candidates=poi_candidates,
            confirmed_memories=ctx.confirmed_memories, callbacks=user_callbacks,
        )
        
        if user_action.get("type") == "search_poi":
            search_args = {k: v for k, v in user_action.items() if k != "type" and v}
            poi_candidates = self._build_poi_candidates(user_action, ctx.user_profile)
            user_tool_calls.append({"name": "search_poi", "args": search_args, "result": poi_candidates})
            
            user_action = user.generate_action(
                ctx.script, ctx.session, memories, ctx.user_profile, ctx.turn_id,
                current_stage=user_stage, stage_index=stage_index,
                start_time=ctx.start_time, end_time=ctx.end_time,
                scenario=ctx.scenario_info, schedule_type=ctx.schedule_type,
                memory_topic_time=getattr(ctx.schedule, 'memory_topic_time', None),
                pre_memories=ctx.pre_memories, poi_candidates=poi_candidates,
                confirmed_memories=ctx.confirmed_memories, log_stage=False, callbacks=user_callbacks,
            )
            
            if user_action.get("type") == "search_poi":
                if poi_candidates:
                    fallback_choice = poi_candidates[0]
                    user_action = {"type": "say", "text": f"就去{fallback_choice['name']}吧。", "poi_id": fallback_choice["poi_id"]}
                else:
                    user_action = {"type": "say", "text": "就近找个地方吧。"}
        
        _current_stage_str = current_stage.description if hasattr(current_stage, 'description') else str(current_stage) if current_stage else None
        user_turn = Turn(
            id=ctx.turn_id, speaker="user", text=user_action.get("text", None),
            tool_calls=user_tool_calls, stage_description=_current_stage_str,
        )
        ctx.session.turns.append(user_turn)
        
        if self.formatter:
            self.formatter.turn_output(user_turn, ctx.turn_id)
        
        return user_turn, _current_stage_str
    
    def _capture_user_answer(self, ctx: SessionContext, current_stage, user_turn: Turn) -> None:
        """答案预存：捕获用户发言"""
        if self._workload_path or not self.answer_store or not user_turn.text:
            return
        if current_stage.startswith(PRE_MEMORIES_PREFIX):
            ctx.in_pre_memories = True
            ctx.answer_pre_memories_texts.append(SourcedText(
                text=user_turn.text, session_id=ctx.session_id, turn_id=ctx.turn_id, speaker="user",
            ))
        if current_stage.startswith(PREFERENCE_PREFIX) and ctx.setup_topic_id:
            ctx.in_preference_setup = True
            ctx.answer_preference_texts.append(SourcedText(
                text=user_turn.text, session_id=ctx.session_id, turn_id=ctx.turn_id, speaker="user",
            ))
        if current_stage.startswith(PROCEDURAL_PREFIX) and ctx.procedural_setup_topic_id:
            ctx.in_procedural_setup = True
            ctx.answer_procedural_texts.append(SourcedText(
                text=user_turn.text, session_id=ctx.session_id, turn_id=ctx.turn_id, speaker="user",
            ))
        if current_stage.startswith(MEMORY_UPDATE_PREFIX):
            ctx.in_memory_update = True
            ctx.answer_memory_update_texts.append(SourcedText(
                text=user_turn.text, session_id=ctx.session_id, turn_id=ctx.turn_id, speaker="user",
            ))
    
    def _generate_assistant_turn(self, ctx: SessionContext, current_stage, stage_index, memories, user_turn,
                                  recaller_callbacks, assistant_callbacks, _current_stage_str):
        """回忆检索 + 调用助手 + 环境描述"""
        # 回忆检索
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
        
        assistant_turn = Turn(
            id=ctx.turn_id, speaker="assistant", text=response.text, answer=False,
            tool_call=response.primary_tool_call, tool_calls=response.tool_calls,
            stage_description=_current_stage_str,
        )
        
        if self.formatter:
            self.formatter.turn_content(assistant_turn)
            self.formatter.assistant_latency(ctx.turn_id, _assistant_latency)
        
        # 环境描述
        ENV_DESCRIPTION_TOOLS = {"take_picture", "car_control", "control_seat"}
        relevant_tool_calls = [tc for tc in response.tool_calls if tc.get("name") in ENV_DESCRIPTION_TOOLS]
        if relevant_tool_calls:
            world_knowledge = get_world_knowledge_agent()
            wk_callbacks = [self.callback_factory.create("world_knowledge", session_id=ctx.session_id, turn_id=ctx.turn_id)] if self.callback_factory and self.callback_factory.enabled else None
            env_description = world_knowledge.generate_environment_description(
                scenario=ctx.scenario_info, user_profile=ctx.user_profile.model_dump() if ctx.user_profile else {},
                current_stage=current_stage, current_time=ctx.start_time or datetime.now(),
                user_text=user_turn.text or "", assistant_text=assistant_turn.text or "",
                tool_calls=relevant_tool_calls, callbacks=wk_callbacks,
            )
            if env_description and not env_description.startswith("（"):
                assistant_turn.environment_description = env_description
                if self.formatter:
                    self.formatter.environment_output(env_description)
        
        ctx.session.turns.append(assistant_turn)
        return assistant_turn, response
    
    def _detect_trigger_and_accumulate(self, ctx: SessionContext, _current_stage_str, assistant_turn: Turn) -> None:
        """用户记忆反馈：检测 trigger_turn 并累积正确记忆"""
        if not self.answer_store or not _current_stage_str:
            return
        if is_trigger_stage(
            stage_desc=_current_stage_str, scenario_id=ctx.scenario_id_for_trigger,
            script_topics=ctx.script.topics,
            schedule_type=ctx.schedule.schedule_type,
            primary_binding=get_primary_test_binding(ctx.script),
        ):
            # procedural_implicit 阶段：不传递 ground truth 给用户，防止信息泄露。
            # 该阶段仍是 trigger（reviewer 会评分），但 user agent 不应知道流程步骤。
            if _current_stage_str.strip().startswith(PROCEDURAL_IMPLICIT_PREFIX):
                _pipeline_log(
                    f"procedural_implicit 阶段 (turn={ctx.turn_id})：跳过 confirmed_memories（防止信息泄露）",
                    "detail",
                )
                return
            
            ground_truth_summary = resolve_ground_truth_for_user(
                answer_store=self.answer_store, script=ctx.script,
            )
            if ground_truth_summary:
                trigger_type = determine_trigger_type(
                    _current_stage_str, ctx.scenario_id_for_trigger, ctx.schedule.schedule_type,
                )
                ctx.confirmed_memories.append({
                    "trigger_type": trigger_type, "stage_description": _current_stage_str,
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

    def _apply_topic_manager_lifecycle(self, session: Session) -> None:
        """根据 session 结果推进 recalled / updated / assigned 生命周期。

        基于 script.topics 中的 topic ID 后缀判断阶段：
        - *_recall → mark_recalled(setup_id)
        - *_update → mark_updated(setup_id) （如果 update answer 已保存）
        """
        if not session.script:
            return

        from miletalk.core.preference_manager import (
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
    
    # ========== generate_session 编排方法 ==========
    
    def generate_session(
        self,
        script: Script,
        session_id: int,
        total_sessions: int,
        user_profile: UserProfile,
        enable_navigation_recording: bool = True,
    ) -> Session:
        """从脚本生成会话（编排方法）"""
        try:
            get_world_knowledge_agent().set_current_session_id(session_id)
        except Exception:
            pass
        ctx = self._init_session_context(script, session_id, total_sessions, user_profile, enable_navigation_recording)
        self._init_answer_capture_state(ctx)
        
        while True:
            memories = list(self.memory_tools._memories.values()) if self.memory_tools else []
            current_stage, stage_index = director.get_current_stage(ctx.script)
            
            # 用户视角阶段描述
            stage_obj = ctx.script.stages[stage_index] if stage_index < len(ctx.script.stages) else None
            user_stage = current_stage
            if stage_obj and stage_obj.user_description:
                user_stage = stage_obj.user_description
            
            # 创建 callbacks
            _cb = lambda name: [self.callback_factory.create(name, session_id=session_id, turn_id=ctx.turn_id)] if self.callback_factory and self.callback_factory.enabled else None
            user_callbacks = _cb("user")
            assistant_callbacks = _cb("assistant")
            recaller_callbacks = _cb("recaller")
            director_callbacks = _cb("director")
            manager_callbacks = _cb("manager")
            
            # 输出当前 stage 位置信息（调试用）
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
            
            # 用户轮
            user_turn, _current_stage_str = self._generate_user_turn(ctx, current_stage, stage_index, user_stage, memories, user_callbacks)
            self._capture_user_answer(ctx, current_stage, user_turn)
            
            # 助手轮
            assistant_turn, response = self._generate_assistant_turn(
                ctx, current_stage, stage_index, memories, user_turn,
                recaller_callbacks, assistant_callbacks, _current_stage_str,
            )
            
            # 触发检测 + 导航记录
            self._detect_trigger_and_accumulate(ctx, _current_stage_str, assistant_turn)
            self._record_navigation(ctx, response, user_turn)
            
            # 阶段判断
            stage_turns = ctx.session.turns[ctx.stage_start_turn_index:]
            next_stage, next_stage_index, is_end = director.judge_next_stage(
                ctx.script, user_turn, assistant_turn, stage_turns=stage_turns, callbacks=director_callbacks,
            )
            
            # 会话质量检测
            quality_callbacks = [self.callback_factory.create("session_quality", session_id, ctx.turn_id)] if self.callback_factory else None
            should_stop, stop_reason = should_terminate_session(ctx.session.turns, callbacks=quality_callbacks)
            if should_stop:
                if self.formatter:
                    self.formatter.session_warning(f"会话异常终止: {stop_reason}")
                ctx.session.terminated_early = True
                ctx.session.termination_reason = stop_reason
                break
            
            # 阶段切换 + 记忆管理
            self._handle_stage_transition(ctx, stage_index, next_stage_index)
            self._handle_memory_management(ctx, response, user_turn, assistant_turn, manager_callbacks)
            
            # ===== Turn 边界：记忆快照 + 交互控制 =====
            if self.memory_tracker:
                self.memory_tracker.check_and_snapshot(session_id, ctx.turn_id)
            if self.controller:
                self.controller.update_position(session_id, ctx.turn_id)
                if self.memory_tracker:
                    self.controller.update_snapshot_labels(list(self.memory_tracker.index.keys()))
                cmd = self.controller.check_at_turn_boundary()
                if cmd is not None:
                    cmd_name, cmd_payload = cmd
                    if cmd_name == "rewind":
                        from miletalk.utils.pipeline_controller import RewindRequest
                        raise RewindRequest(session_id=cmd_payload[0], turn_id=cmd_payload[1])
                    elif cmd_name == "quit":
                        ctx.session.terminated_early = True
                        ctx.session.termination_reason = "user_quit"
                        break
            
            # 更新轮次
            ctx.prev_user_turn = user_turn
            ctx.prev_assistant_turn = assistant_turn
            ctx.turn_id += 1
            
            if is_end:
                break
        
        # 清理
        self._flush_answers(ctx)
        if self.formatter:
            self.formatter.session_end()
        if self.memory_tools is not None and ctx.end_time is not None:
            expired_count, expired_details = self.memory_tools.clear_expired_memories(ctx.end_time)
            if expired_count > 0 and self.formatter:
                self.formatter.memory_operation('expired_cleanup', {
                    'count': expired_count, 'current_time': ctx.end_time, 'details': expired_details[:3],
                })
        
        return ctx.session
    
    # ========== run() 子方法 ==========
    
    def _init_or_restore(self, checkpoint_path, checkpoint_manager, enable_checkpoint, checkpoint_interval, skip_profile_generation=False):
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
            # 恢复 Bad Case 重放状态
            if state.scripts:
                self._scripts_archive = state.scripts
            if getattr(state, "test_cases", None):
                self._runtime_test_cases = {
                    test_case["test_id"]: TestCaseDefinition.model_validate(test_case)
                    for test_case in state.test_cases
                    if isinstance(test_case, dict) and test_case.get("test_id")
                }
            if state.memory_snapshots_index and self.memory_tracker:
                self.memory_tracker.restore_index(state.memory_snapshots_index)
            if self.enable_console:
                print(f"📂 [Checkpoint] 已恢复 {sessions_completed} 个会话")
                print(f"📂 [Checkpoint] 从会话 {start_session_id} 继续")
                if state.scripts:
                    print(f"📂 [Checkpoint] 已恢复 {len(state.scripts)} 个 Script 存档")
                if getattr(state, "test_cases", None):
                    print(f"📂 [Checkpoint] 已恢复 {len(self._runtime_test_cases)} 条 test case 定义")
        else:
            # 清理外部助手数据
            if hasattr(self.assistant, 'reset_user_data'):
                if self.enable_console:
                    print(f"🧹 [评估准备] 清理 {self.assistant.assistant_type} 用户数据...")
                try:
                    self.assistant.reset_user_data("all")
                except Exception as e:
                    if self.enable_console:
                        print(f"⚠️  [评估准备] 清理失败（可忽略）: {e}")
            if not skip_profile_generation:
                profile_callbacks = [self.callback_factory.create("profile_generator", session_id=0)] if self.callback_factory and self.callback_factory.enabled else None
                user_profile = profile_generator.generate_profile(
                    callbacks=profile_callbacks, formatter=self.formatter,
                )
                if self.formatter:
                    self.formatter.user_profile_display(user_profile)
        
        # 保存用户档案
        if self.output_manager and user_profile:
            self.output_manager.save_user_profile(user_profile)
        
        return user_profile, conversation, sessions_completed, start_session_id
    
    def _post_session_processing(
        self, session, session_id, conversation, user_profile, review_results,
        review_reasoning_max_length, on_session_complete,
        checkpoint_manager, enable_checkpoint, number_of_groups, sessions_completed,
    ):
        """单个 session 完成后的处理：review + 档案更新 + 指标 + 保存"""
        self._apply_topic_manager_lifecycle(session)
        self._register_session_test_bindings(session)

        # 调用 Reviewer
        if session_id >= 1:
            reviewer_callbacks = [self.callback_factory.create("reviewer", session_id=session_id)] if self.callback_factory and self.callback_factory.enabled else None
            try:
                from miletalk.core.tools import ALL_TOOLS
                review_result = reviewer.review(
                    session=session, conversation=conversation, user_profile=user_profile,
                    navigation_records=list(self.navigation_tools._records.values()) if self.navigation_tools else [],
                    available_tools=ALL_TOOLS, callbacks=reviewer_callbacks,
                    formatter=self.formatter, reasoning_max_length=review_reasoning_max_length,
                    answer_store=self.answer_store,
                )
                scenario_name = "未知场景"
                if session.script and session.script.schedule:
                    scenario_name = session.script.schedule.scenario.name
                review_results[session_id] = {
                    "session_id": session_id, "scenario": scenario_name,
                    "session_time": session.started_at.isoformat() if session.started_at else None,
                    "scenario_id": session.script.schedule.scenario.id if session.script and session.script.schedule else None,
                    "schedule_type": session.script.schedule.schedule_type.value if session.script and session.script.schedule else None,
                    "script_topics": list(session.script.topics) if session.script else [],
                    "test_ids": [binding.test_id for binding in get_test_bindings(session.script)] if session.script else [],
                    "test_bindings": [
                        binding.model_dump(mode="json") for binding in get_test_bindings(session.script)
                    ] if session.script else [],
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
                    "session_id": session_id, "error": str(e), "reviews": [], "session_summary": None,
                }
        
        # 正式评分：将 reviewer 输出映射为三维度分数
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
                    score_str = f"{case_score.per_case_score:.2f}" if case_score.per_case_score is not None else "N/A"
                    _pipeline_log(f"Case Score: {case_score.case_id} [{cap}] = {score_str}", "detail")

        # 检测并更新用户档案（workload 回放模式下冻结 profile，跳过更新）
        if not self._workload_path:
            try:
                from miletalk.core.user_profile_manager import get_profile_manager
                profile_manager = get_profile_manager()
                runtime_path = profile_manager.get_default_path()
                changed, updated_profile = profile_generator.check_and_update_profile(
                    session=session, user_profile=user_profile, runtime_path=runtime_path,
                )
                if changed and updated_profile:
                    user_profile = updated_profile
                    if self.enable_console:
                        print(f"📝 [档案更新] 用户档案已根据对话内容更新")
            except Exception as e:
                if self.enable_console:
                    print(f"⚠️  [档案检测] 档案变更检测失败: {e}")
        
        # Session 级性能指标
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
            _visible_tokens = {"user": _user_visible, "assistant": _assistant_visible, "total": _user_visible + _assistant_visible}
            from miletalk.utils.token_tracker import get_token_tracker, is_token_tracking_enabled
            _agent_stats = {}
            if is_token_tracking_enabled():
                _tracker = get_token_tracker()
                _session_stats = _tracker.get_session_stats(session_id)
                _agent_stats = _session_stats.get("agent_breakdown", {})
            self.formatter.session_metrics(session_id, _visible_tokens, _agent_stats)
        
        # 保存对话（先保存 reviews 再保存 conversation，确保 HTML 能嵌入评审结果）
        if self.output_manager:
            if review_results:
                self.output_manager.save_review_results(review_results)
            self.output_manager.save_conversation(conversation)
            if self.answer_store:
                self.output_manager.save_answers(self.answer_store)
        
        # 回调
        if on_session_complete:
            on_session_complete(session, session_id)
        
        # 自动保存 checkpoint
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
    
    # ========== run() 编排方法 ==========
    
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
    ) -> PipelineResult:
        """
        运行评估流水线
        
        Args:
            number_of_groups: 要生成的对话组数量
            memory_ratio: 记忆场景比例
            navigation_ratio: 导航场景比例
            insert_range: 插入标准脚本数量范围
            topic_counts: 话题数量配置
            checkpoint_path: checkpoint 恢复路径
            checkpoint_interval: checkpoint 保存间隔
            enable_checkpoint: 是否启用 checkpoint
            enable_navigation_recording: 是否记录导航行为
            clear_memory_on_exit: 结束时是否清空记忆
            clear_navigation_on_exit: 结束时是否清空导航记录
            review_reasoning_max_length: 审核推理文字显示的最大长度
            on_session_complete: 会话完成回调
            workload_path: 预生成的 workload bundle 路径。
                提供时跳过 scheduler/screenwriter，直接消费 bundle 内的冻结脚本。
            workload_only: 只生成冻结 workload（出题模式），生成完脚本后
                立即导出 workload bundle 并返回，不执行对话。
        
        Returns:
            PipelineResult
        """
        self._workload_path = workload_path

        if workload_only:
            enable_checkpoint = False

        try:
            wk_agent = get_world_knowledge_agent()
            if workload_path:
                wk_agent.reset_record_mode()
            else:
                wk_agent.reset_record_mode()
        except Exception:
            pass
        # 初始化变量
        checkpoint_manager = None
        interrupted = False
        review_results = {}
        
        # 初始化 checkpoint
        if enable_checkpoint:
            checkpoint_manager = CheckpointManager(auto_save_interval=checkpoint_interval)
            checkpoint_file = self.output_manager.output_dir / "checkpoint.json" if self.output_manager else Path("checkpoint.json")
            if self.enable_console:
                print(f"💾 [Checkpoint] 自动保存路径: {checkpoint_file}")
                print(f"💾 [Checkpoint] 保存间隔: 每 {checkpoint_interval} 个会话")
        
        # ===== Bad Case 重放基础设施（在 _init_or_restore 之前，因为恢复时需要） =====
        from miletalk.utils.pipeline_controller import KeyboardController
        from miletalk.utils.memory_tracker import MemoryTracker

        if workload_only:
            self.controller = None
            self.memory_tracker = None
        else:
            self.controller = KeyboardController()
            self.controller.start()

            snapshot_dir = self.output_manager.output_dir / "memory_snapshots" if self.output_manager else Path("memory_snapshots")
            tracker_user_id = getattr(self.assistant, "user_id", "miletalk_eval")
            self.memory_tracker = MemoryTracker(
                assistant=self.assistant,
                memory_tools=self.memory_tools,
                snapshot_dir=snapshot_dir,
                user_id=tracker_user_id,
            )
        
        # 初始化或恢复（workload 模式跳过 profile 生成，后续从 bundle 加载）
        user_profile, conversation, sessions_completed, start_session_id = self._init_or_restore(
            checkpoint_path, checkpoint_manager, enable_checkpoint, checkpoint_interval,
            skip_profile_generation=bool(workload_path),
        )
        
        # 设置 checkpoint 初始状态
        if checkpoint_manager and enable_checkpoint:
            checkpoint_file = self.output_manager.output_dir / "checkpoint.json" if self.output_manager else Path("checkpoint.json")
            checkpoint_manager.setup_auto_save(checkpoint_file)
            
            config = {
                "number_of_groups": number_of_groups,
                "memory_ratio": memory_ratio,
                "navigation_ratio": navigation_ratio,
                "insert_range": insert_range,
                "topic_counts": topic_counts,
                "assistant_type": self.assistant.assistant_type,
                "workload_path": workload_path,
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
        
        # ===== CLI 回溯：在 checkpoint 加载后立即执行 =====
        if rewind_target and checkpoint_path:
            from miletalk.utils.rewind import RewindEngine
            target_s, target_t = rewind_target
            current_state = checkpoint_manager.get_current_state() if checkpoint_manager else None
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
                target_session=target_s, target_turn=target_t,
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
        
        # 清理函数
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
                checkpoint_file = self.output_manager.output_dir / "checkpoint.json" if self.output_manager else Path("checkpoint.json")
                checkpoint_manager.save(state, checkpoint_file)
                if self.enable_console:
                    print(f"💾 [Checkpoint] 已保存中断点: {checkpoint_file}")
        
        # 信号处理
        def signal_handler(signum, frame):
            nonlocal interrupted
            interrupted = True
            if self.enable_console:
                print(f"\n\n⚠️  [中断] 检测到 Ctrl+C，正在清理...")
            save_checkpoint_on_interrupt()
            # 先保存评测结果（这样后续 HTML 生成时能读到 reviews.json）
            if self.output_manager and review_results:
                try:
                    self.output_manager.save_review_results(review_results)
                except Exception:
                    pass
            # 保存已完成的对话（JSON + HTML，HTML 会嵌入上面保存的 reviews）
            if self.output_manager and conversation.sessions:
                try:
                    self.output_manager.save_conversation(conversation)
                    if self.enable_console:
                        print(f"💾 [中断] 已保存 {len(conversation.sessions)} 个会话到 {self.output_manager.conversation_file}")
                except Exception as e:
                    if self.enable_console:
                        print(f"⚠️  [中断] 保存对话失败: {e}")
            # 输出性能报告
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
                pass  # _pipeline_start_time 尚未定义（启动阶段就中断）
            except Exception:
                pass
            cleanup_memory()
            cleanup_navigation()
            self.assistant.cleanup()
            if self.enable_console:
                print("👋 [退出] 对话已中断")
            sys.exit(0)
        
        original_handler = signal.signal(signal.SIGINT, signal_handler)
        
        # 导航同步状态
        navigation_sync_state = NavigationSyncState(
            navigation_tools=self.navigation_tools,
        )
        
        if sessions_completed > 0:
            navigation_sync_state.sessions_completed = sessions_completed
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
                        print(f"📦 [Workload] 加载 {len(all_fixture_entries)} 个世界知识 fixture (replay 模式)")

            if _workload_bundle.answers and self.answer_store:
                self.answer_store.restore_from_dict(_workload_bundle.answers)
                if self.enable_console:
                    total = sum(len(v) for v in _workload_bundle.answers.values() if isinstance(v, list))
                    print(f"📦 [Workload] 恢复 {total} 条 ground truth 答案")

            if getattr(_workload_bundle, "test_cases", None):
                self._runtime_test_cases = {
                    test_case.test_id: test_case.model_copy(deep=True)
                    for test_case in _workload_bundle.test_cases
                }
                if self.enable_console:
                    print(f"📦 [Workload] 恢复 {len(self._runtime_test_cases)} 条 test case 定义")

            if _workload_bundle.navigation_facts and self.navigation_tools:
                from miletalk.core.models import NavigationRecord
                for nf in _workload_bundle.navigation_facts:
                    rec = NavigationRecord(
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

        # 脚本队列
        script_queue = Queue()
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
        
        # 初始化助手（workload_only 模式不需要，因为不执行对话）
        if not workload_only:
            self.assistant.initialize()

        if _workload_bundle is not None:
            # ===== Workload 回放模式：直接灌入冻结脚本 =====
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
            # ===== 在线生成模式：producer-consumer =====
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
                            TOPICS, TOOL_TOPICS,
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
        
        # 记录流水线开始时间（用于 conversation 级性能指标）
        _pipeline_start_time = _time_mod.monotonic()

        # ===== workload_only 模式：只收集脚本、导出 workload，不执行对话 =====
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
                self._register_script_test_bindings(script, session_id)
                self._scripts_archive[str(session_id)] = script.model_dump(mode="json", serialize_as_any=True)
                collected_count += 1

                if self.enable_console:
                    schedule = script.schedule
                    scenario = schedule.scenario
                    scenario_name = scenario.name if scenario else "未知场景"
                    start_time = getattr(schedule, "start_time", None)
                    end_time = getattr(schedule, "end_time", None)
                    sched_type = getattr(schedule, "schedule_type", "?")
                    sched_label = sched_type.value if hasattr(sched_type, "value") else str(sched_type)

                    from miletalk.evaluation.stage_prefixes import ALL_STAGE_PREFIXES
                    _PREFIX_TAG = {
                        "preference:": "偏好设置",
                        "preference_recall:": "偏好回忆",
                        "procedural:": "程序性记忆",
                        "procedural_implicit:": "程序性隐式触发",
                        "pre_memories:": "前置记忆",
                        "memory_topic:": "记忆话题",
                        "avoidance:": "回避测试",
                        "memory_update:": "记忆更新",
                        "memory_update_verify:": "更新验证",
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
                    print(f"  📋 脚本 {collected_count}/{number_of_groups} - {scenario_name} ({sched_label}{tag_str})")
                    if start_time:
                        ts = start_time.strftime("%Y-%m-%d %H:%M:%S") if hasattr(start_time, "strftime") else str(start_time)
                        print(f"  ⏰ 开始时间: {ts}")
                    if end_time:
                        ts = end_time.strftime("%Y-%m-%d %H:%M:%S") if hasattr(end_time, "strftime") else str(end_time)
                        print(f"  ⏰ 结束时间: {ts}")
                    stages_info = []
                    for stg in script.stages:
                        desc = stg.user_description or stg.description or ""
                        if desc:
                            stages_info.append(desc)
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

                    binding_tags = []
                    for b in getattr(script, "test_bindings", []) or []:
                        tag = f"{b.payload_kind}:{b.lifecycle_stage}" if b.lifecycle_stage else b.payload_kind
                        if tag and tag not in binding_tags:
                            binding_tags.append(tag)
                    if binding_tags:
                        print(f"  🔗 测试绑定: {', '.join(binding_tags)}")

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
                        # 在线生成模式：补全位置和评分元数据
                        location_planner = get_location_planner()
                        script = location_planner.plan_locations(
                            scenario=script.schedule.scenario,
                            script=script,
                            user_profile=user_profile,
                        )

                        from miletalk.evaluation.scoring import populate_case_metadata
                        populate_case_metadata(script, session_id)

                        self._scripts_archive[str(session_id)] = script.model_dump(mode="json", serialize_as_any=True)
                    
                    # 生成会话
                    session = self.generate_session(
                        script=script,
                        session_id=session_id,
                        total_sessions=number_of_groups,
                        user_profile=user_profile,
                        enable_navigation_recording=enable_navigation_recording,
                    )
                    
                    conversation.sessions.append(session)
                    sessions_completed = session_id
                    
                    # 通知导航同步状态
                    navigation_sync_state.notify_session_complete()
                    
                    # Session 后处理（review + 档案 + 指标 + 保存）
                    user_profile = self._post_session_processing(
                        session=session, session_id=session_id,
                        conversation=conversation, user_profile=user_profile,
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
                    
                    current_state = checkpoint_manager.get_current_state() if checkpoint_manager else None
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
            
            # ===== Conversation 级性能指标输出 =====
            _total_elapsed = _time_mod.monotonic() - _pipeline_start_time
            if self.formatter:
                from miletalk.utils.token_tracker import get_token_tracker, is_token_tracking_enabled
                _total_input = 0
                _total_output = 0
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
            
            # 生成正式评分报告
            scoring_report = self.scorer.aggregate()
            if self.output_manager:
                self.output_manager.save_scoring_report(
                    report=scoring_report,
                    case_scores=self.scorer.case_scores,
                )
            if self.formatter and scoring_report.total_cases > 0:
                self.formatter.scoring_summary(scoring_report)

            # 保存评测结果，然后重新生成 HTML（确保最终 HTML 包含完整评审）
            if self.output_manager and review_results:
                reviews_file = self.output_manager.save_review_results(review_results)
                if self.enable_console:
                    print(f"📊 [评测结果] 已保存到: {reviews_file}")
                # 重新生成 HTML 以嵌入最终评审结果
                if conversation.sessions:
                    try:
                        self.output_manager.save_conversation(conversation)
                    except Exception:
                        pass

            # 导出 workload bundle（冻结的 schedule/script/stage 基准）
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
            
            # 关闭所有自动启动的外部服务器（Mem0 / Letta / RAG）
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
# = 向后兼容的入口函数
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
) -> Tuple[Conversation, UserProfile]:
    """
    并行流水线主入口（向后兼容）
    
    Args:
        number_of_groups: 要生成的对话组数量
        output_manager: 输出管理器
        enable_console: 是否启用控制台输出
        memory_file_path: 记忆文件路径
        clear_memory_on_exit: 结束时是否清空记忆
        on_session_complete: 会话完成回调
        memory_ratio: 记忆场景比例
        navigation_ratio: 导航场景比例
        insert_range: 插入标准脚本数量范围
        navigation_file_path: 导航记录文件路径
        enable_navigation_recording: 是否记录导航行为
        clear_navigation_on_exit: 结束时是否清空导航记录
        topic_counts: 话题数量配置
        checkpoint_path: checkpoint 恢复路径
        checkpoint_interval: checkpoint 保存间隔
        enable_checkpoint: 是否启用 checkpoint
        review_reasoning_max_length: 审核推理文字显示的最大长度
        assistant_type: 助手类型（新增）
        assistant_config: 助手配置（新增）
    
    Returns:
        (Conversation, UserProfile) 元组
    """
    # 初始化记忆工具（仅 Carmenta 需要，其他助手都有自己的记忆系统）
    is_carmenta = (assistant_type == AssistantType.CARMENTA)
    memory_tools = MemoryTools(memory_file_path) if (memory_file_path and is_carmenta) else None
    
    # 初始化导航工具
    navigation_tools = NavigationTools(navigation_file_path) if navigation_file_path else None
    
    # 创建助手
    assistant_config = assistant_config or {}
    if is_carmenta:
        assistant_config.setdefault("memory_tools", memory_tools)
        assistant_config.setdefault("navigation_tools", navigation_tools)
    
    assistant = create_assistant(assistant_type, **assistant_config)
    
    # 创建答案预存管理器
    from miletalk.config import ANSWER_STORE_DIR, ENABLE_ANSWER_STORE
    answer_store_instance = None
    if ENABLE_ANSWER_STORE:
        answer_store_instance = AnswerStore(Path(ANSWER_STORE_DIR))
        # 非 checkpoint 恢复时清空上次的答案
        if not checkpoint_path:
            answer_store_instance.clear_all()
    
    # 创建评估流水线
    # memory_tools 已根据助手类型正确设置（有内部记忆的助手为 None）
    pipeline = EvaluationPipeline(
        assistant=assistant,
        memory_tools=memory_tools,
        navigation_tools=navigation_tools,
        output_manager=output_manager,
        enable_console=enable_console,
        answer_store=answer_store_instance,
    )
    
    # 运行流水线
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
    )
    
    return result.conversation, result.user_profile

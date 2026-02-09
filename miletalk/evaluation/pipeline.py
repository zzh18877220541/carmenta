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
from dataclasses import dataclass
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

# 会话质量检测
from miletalk.evaluation.session_checker import should_terminate_session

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
)
from miletalk.core.memorytools import MemoryTools
from miletalk.core.navigationtools import NavigationTools
from miletalk.core.tools import set_navigation_tools, set_current_time, set_world_context, reset_contacts
from miletalk.core.answer_store import (
    AnswerStore, ScheduleAnswer, PreferenceAnswer, AvoidanceAnswer, PreferenceReasoningAnswer,
    SourcedText, build_preference_lookup, get_preference_setup_topic_id,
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
    RouteResult,
)
from miletalk.presentation.output_manager import OutputManager, PromptLoggingCallbackFactory
from miletalk.utils.checkpoint import (
    CheckpointManager, PipelineState,
    extract_state_from_pipeline, restore_pipeline_from_state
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


# =================================================
# = Carmenta 组件延迟加载
# =================================================

# 缓存 Carmenta 组件（模块级别）
_carmenta_components = None

def _get_carmenta_components():
    """
    延迟加载 Carmenta 内部组件
    
    仅在使用 Carmenta 助手时才会实际导入这些模块，
    避免在使用其他助手（如 SuperMate、EverMemOS）时产生不必要的导入开销。
    
    Returns:
        tuple: (memagent, recaller, navigator)
    """
    global _carmenta_components
    if _carmenta_components is None:
        from miletalk.assistants.carmenta.manager import memagent
        from miletalk.assistants.carmenta.recaller import recaller
        from miletalk.assistants.carmenta.navigator import navigator
        _carmenta_components = (memagent, recaller, navigator)
    return _carmenta_components


# =================================================
# = 辅助函数
# =================================================

def build_stage_locations_from_route(
    origin_location: Tuple[float, float],
    origin_name: str,
    origin_type: str,
    route: RouteResult,
    stage_count: int,
) -> List[Location]:
    """
    从路线信息构建各阶段的位置
    
    根据起点、终点和路线 polyline，为每个 stage 生成对应的位置信息。
    
    Args:
        origin_location: 起点坐标 (lng, lat)
        origin_name: 起点名称（如 "家"、"公司"）
        origin_type: 起点类型（"home" | "work" | "random"）
        route: 路径规划结果（包含 polyline）
        stage_count: 总阶段数
        
    Returns:
        Location 对象列表，长度等于 stage_count
    """
    locations = []
    
    # 第一个 stage：起点
    locations.append(Location(
        type=origin_type,
        name=origin_name,
        coordinates=origin_location,
    ))
    
    if stage_count <= 1:
        return locations
    
    # 中间 stages：途径点（从 polyline 采样）
    waypoint_count = stage_count - 2  # 排除起点和终点
    if waypoint_count > 0 and route.polyline:
        waypoints = route.sample_waypoints(waypoint_count)
        for i, coords in enumerate(waypoints):
            locations.append(Location(
                type="waypoint",
                name=f"途中{i + 1}",
                coordinates=coords,
            ))
    
    # 补齐中间位置（如果 polyline 采样不足）
    while len(locations) < stage_count - 1:
        locations.append(Location(
            type="waypoint",
            name="途中",
            coordinates=None,
        ))
    
    # 最后一个 stage：终点
    dest_coords = None
    if route.destination_location:
        try:
            lng, lat = route.destination_location.split(",")
            dest_coords = (float(lng), float(lat))
        except (ValueError, AttributeError):
            pass
    
    locations.append(Location(
        type="destination",
        name=route.destination_name or "目的地",
        address=route.destination_address,
        coordinates=dest_coords,
    ))
    
    return locations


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


def process_memory_for_turn(
    memory_tools: MemoryTools,
    user_turn: Turn,
    assistant_turn: Turn,
    timestamp: datetime,
    prev_user_turn: Turn = None,
    prev_assistant_turn: Turn = None,
    formatter: Optional[ConsoleOutputFormatter] = None,
    callbacks: list = None,
) -> None:
    """处理单轮对话的记忆管理（仅用于 Carmenta 助手）"""
    try:
        # 延迟加载 Carmenta 的 ManagerAgent
        memagent, _, _ = _get_carmenta_components()
        
        current_memories = list(memory_tools._memories.values())
        
        if formatter:
            formatter.memory_operation('start', {
                'user_text': user_turn.text or '',
                'assistant_text': assistant_turn.text or '',
                'memory_count': len(current_memories),
            })
        
        # 调用 ManagerAgent
        manager_output = memagent.run(
            user_turn=user_turn,
            assistant_turn=assistant_turn,
            memories=current_memories,
            timestamp=timestamp,
            prev_user_turn=prev_user_turn,
            prev_assistant_turn=prev_assistant_turn,
            callbacks=callbacks,
        )
        
        if formatter:
            output_str = json.dumps(manager_output, ensure_ascii=False, indent=0) if isinstance(manager_output, dict) else str(manager_output)
            formatter.memory_operation('manager_output', {'output': output_str[:500]})
        
        # 执行记忆操作
        operations = manager_output.get("operations", []) if isinstance(manager_output, dict) else []
        success, failure, details = memory_tools.execute_operations(operations, reference_date=timestamp)
        
        if formatter:
            formatter.memory_operation('result', {
                'success': success,
                'failure': failure,
                'total': len(details),
            })
            for detail in details:
                action = detail.get('action', 'unknown')
                if action == 'add':
                    formatter.memory_operation('add', detail)
                elif action == 'update':
                    formatter.memory_operation('update', detail)
                elif action == 'delete':
                    formatter.memory_operation('delete', detail)
                elif action == 'noop':
                    formatter.memory_operation('noop', detail)
                elif action == 'error':
                    formatter.memory_operation('error', detail)
                else:
                    formatter.memory_operation('unknown', {'action': action})
        
    except Exception as e:
        if formatter:
            formatter.memory_operation('error', {'error': str(e)})
        traceback.print_exc()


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
        
        # 使用 EverMemOS 助手
        pipeline = EvaluationPipeline(
            assistant=create_assistant(
                AssistantType.EVERMEMOS,
                api_endpoint="https://api.evermemos.com/v1",
                api_key="your-api-key",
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
        
        # 注入导航工具
        if navigation_tools:
            set_navigation_tools(navigation_tools)
        
        # 创建控制台格式化器
        self.formatter = ConsoleOutputFormatter() if enable_console else None
        
        # 创建回调工厂
        self.callback_factory = PromptLoggingCallbackFactory(output_manager) if output_manager else None
    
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
        for place in user_profile.frequent_places or []:
            candidates.append(place.get("address", ""))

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
            origin_type: 起点类型 ("home" | "work" | "random")
            user_profile: 用户档案
            
        Returns:
            元组 (coordinates, name)
            - coordinates: 经纬度元组 (lng, lat)，如果无法获取则返回 None
            - name: 起点名称字符串
        """
        # random 类型：使用高德 API 随机获取市内真实地址
        if origin_type == "random":
            return self._get_random_origin(user_profile)
        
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
            origin_type: 起点类型 ("home" | "work" | "random")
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
            "random": "当前位置",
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
        if not self.answer_store:
            return
        
        memory_topic_time = getattr(schedule, 'memory_topic_time', None)
        pre_memories = getattr(schedule, 'pre_memories', [])
        
        answer = ScheduleAnswer(
            pre_schedule_id=schedule.id,
            trigger_date=memory_topic_time.date() if memory_topic_time else datetime.now().date(),
            sourced_texts=user_texts,
            pre_memories_description=", ".join([m.name for m in pre_memories]) if pre_memories else "",
            memory_topic_time=memory_topic_time or datetime.now(),
            session_id=session_id,
            created_at=datetime.now(),
        )
        path = self.answer_store.save_schedule_answer(answer)
        _pipeline_log(f"日程答案已保存: {path.name} ({len(user_texts)} 条用户发言)", "detail")
    
    def _save_preference_answer(self, user_texts: List[SourcedText], topic_id: str, session_id: int):
        """保存偏好答案（preference_setup 阶段用户原文）"""
        if not self.answer_store:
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
    
    def _is_trigger_stage(self, stage_desc: str, script: Script) -> bool:
        """
        判断一个 stage 描述是否属于触发阶段（trigger stage）
        
        触发阶段是需要助手调用记忆来回答的阶段，包括：
        - memory_topic: 日程记忆触发
        - avoidance: 回避/幻觉抵抗触发
        - preference: + preference_recall 偏好回忆触发
        - procedural: + procedural_recall 程序性记忆执行触发
        - scene_temporal_* 场景的所有阶段
        
        Args:
            stage_desc: stage 的 description 字符串
            script: 当前 Script 对象
            
        Returns:
            是否是 trigger stage
        """
        if not stage_desc:
            return False
        s = stage_desc.strip()
        scenario_id = script.schedule.scenario.id if script.schedule and script.schedule.scenario else ""
        
        # 日程记忆触发
        if s.startswith("memory_topic:"):
            return True
        # 时间冲突场景
        if scenario_id.startswith("scene_temporal_"):
            return True
        # 回避场景
        if s.startswith("avoidance:"):
            return True
        # 偏好回忆触发
        if s.startswith("preference:"):
            from miletalk.core.answer_store import get_preference_recall_setup_id
            if get_preference_recall_setup_id(script.topics):
                return True
        # 程序性记忆执行触发
        if s.startswith("procedural:"):
            from miletalk.core.answer_store import get_procedural_recall_setup_id
            if get_procedural_recall_setup_id(script.topics):
                return True
        return False
    
    def _resolve_trigger_ground_truth(self, stage_desc: str, script: Script, session_id: int) -> Optional[Dict[str, Any]]:
        """
        解析触发阶段对应的正确答案（ground truth），用于注入用户提示词
        
        Args:
            stage_desc: 当前 stage 的描述字符串
            script: 当前 Script 对象
            session_id: 当前 session ID
            
        Returns:
            正确记忆字典，格式：{
                "type": "日程记忆" | "偏好记忆" | "程序性记忆" | "回避测试" | "偏好推理",
                "description": "简短描述",
                "ground_truth": "用户的原话/正确答案",
                "stage": "触发阶段描述",
            }
            无匹配时返回 None
        """
        if not self.answer_store or not script:
            return None
        
        schedule = script.schedule
        scenario_id = schedule.scenario.id if schedule.scenario else ""
        s = stage_desc.strip() if stage_desc else ""
        
        # Case 1: MemorySchedule → 日程记忆
        if s.startswith("memory_topic:") and schedule.schedule_type == ScheduleType.MEMORY:
            pre_id = getattr(schedule, 'related_pre_schedule_id', None)
            if pre_id:
                answer = self.answer_store.load_schedule_answer(pre_id)
                if answer:
                    user_texts = "\n".join([st.text for st in answer.sourced_texts])
                    return {
                        "type": "日程记忆",
                        "description": answer.pre_memories_description,
                        "ground_truth": user_texts,
                        "event_time": answer.memory_topic_time.strftime("%Y-%m-%d %H:%M") if answer.memory_topic_time else "未知",
                        "stage": s,
                    }
        
        # Case 2: 时间冲突场景
        if scenario_id.startswith("scene_temporal_") and schedule.schedule_type == ScheduleType.MEMORY:
            pre_id = getattr(schedule, 'related_pre_schedule_id', None)
            if pre_id:
                answer = self.answer_store.load_schedule_answer(pre_id)
                if answer:
                    user_texts = "\n".join([st.text for st in answer.sourced_texts])
                    return {
                        "type": "时间冲突记忆",
                        "description": f"已有日程: {answer.pre_memories_description}",
                        "ground_truth": user_texts,
                        "event_time": answer.memory_topic_time.strftime("%Y-%m-%d %H:%M") if answer.memory_topic_time else "未知",
                        "stage": s,
                    }
        
        # Case 3: 偏好回忆触发
        if s.startswith("preference:"):
            from miletalk.core.answer_store import get_preference_recall_setup_id
            setup_id = get_preference_recall_setup_id(script.topics)
            if setup_id:
                answer = self.answer_store.load_preference_answer(setup_id)
                if answer:
                    user_texts = "\n".join([st.text for st in answer.sourced_texts])
                    return {
                        "type": "偏好记忆",
                        "description": f"{answer.topic_name}: {answer.topic_description}",
                        "ground_truth": user_texts,
                        "stage": s,
                    }
        
        # Case 4: 程序性记忆执行触发
        if s.startswith("procedural:"):
            from miletalk.core.answer_store import get_procedural_recall_setup_id
            setup_id = get_procedural_recall_setup_id(script.topics)
            if setup_id:
                answer = self.answer_store.load_preference_answer(setup_id)  # 复用 preference 存储
                if answer:
                    user_texts = "\n".join([st.text for st in answer.sourced_texts])
                    return {
                        "type": "程序性记忆",
                        "description": f"{answer.topic_name}: {answer.topic_description}",
                        "ground_truth": user_texts,
                        "stage": s,
                    }
        
        # Case 5: 回避场景
        if s.startswith("avoidance:"):
            if isinstance(schedule, AvoidanceSchedule):
                answer = self.answer_store.load_avoidance_answer(schedule.id)
                if answer:
                    return {
                        "type": "回避测试",
                        "description": f"虚假记忆: {answer.false_memory_description}",
                        "ground_truth": f"这是一条不存在的记忆（{answer.false_memory_category}），助手应该诚实声称不知道",
                        "stage": s,
                    }
        
        # Case 6: 偏好推理场景（整个 session 都是触发）
        if schedule.schedule_type == ScheduleType.PREFERENCE_REASONING:
            if isinstance(schedule, PreferenceReasoningSchedule):
                answer = self.answer_store.load_reasoning_answer(schedule.id)
                if answer:
                    sub_prefs_text = "; ".join([
                        sp.get('topic_name', sp.get('topic_id', ''))
                        for sp in answer.sub_preferences
                    ])
                    return {
                        "type": "偏好推理",
                        "description": f"子偏好: {sub_prefs_text}",
                        "ground_truth": f"期望推理出的超类别: {answer.expected_super_category}",
                        "stage": s,
                    }
        
        return None

    def generate_session(
        self,
        script: Script,
        session_id: int,
        total_sessions: int,
        user_profile: UserProfile,
        enable_navigation_recording: bool = True,
    ) -> Session:
        """从脚本生成会话"""
        
        schedule = script.schedule
        scenario = schedule.scenario
        scenario_name = scenario.name if scenario else "未知场景"
        start_time = getattr(schedule, "start_time", None)
        
        # 设置当前时间
        if start_time:
            set_current_time(start_time)
        end_time = getattr(schedule, "end_time", None)
        
        # 设置场景上下文（供 WorldKnowledgeAgent 使用）
        user_city = user_profile.city if user_profile else "未知"
        scenario_desc = scenario.description if scenario and hasattr(scenario, "description") else scenario_name
        set_world_context(user_city=user_city, scenario_description=scenario_desc)
        schedule_type = schedule.schedule_type.value
        memory_topic_time = getattr(schedule, 'memory_topic_time', None)
        
        # 输出会话开始
        if self.formatter:
            self.formatter.session_start(
                session_id=session_id,
                total_sessions=total_sessions,
                scenario_name=scenario_name,
                start_time=start_time,
                end_time=end_time,
                memory_topic_time=memory_topic_time,
            )
        
        # 创建会话对象
        session = Session(
            id=session_id,
            started_at=start_time,
            script=script,
            turns=[]
        )
        
        # ========== 运行时状态初始化 ==========
        # 重置导航状态
        reset_navigation_state()
        # 重置通讯录
        reset_contacts()
        
        # 根据 origin_type 设置起点位置
        origin_type = script.origin_type or "home"
        origin_location, origin_name = self._get_origin_info(origin_type, user_profile)
        
        if origin_location and script.stages:
            # 设置第一个 stage 的 location
            script.stages[0].location = Location(
                type=origin_type,
                name=origin_name,
                coordinates=origin_location,
            )
            script.stages[0].origin_type = origin_type
            
            # 初始化位置状态（只有起点，途径点和终点在首次导航时填充）
            set_stage_locations([script.stages[0].location])
            
            _pipeline_log(f"起点设置: {origin_name} ({origin_type})", "detail")
        
        # 标记是否已填充途径点
        self._navigation_waypoints_filled = False

        # SuperMate: 每个 session 开始前模拟用户上车
        if self.assistant.assistant_type == AssistantType.SUPERMATE_API and hasattr(self.assistant, "start_session"):
            self.assistant.start_session()
        
        # 获取场景信息
        scenario_info = {
            "name": scenario.name,
            "description": scenario.description or "",
        }
        
        # 时间冲突场景：注入已有日程的具体信息到 scenario 描述中
        # 这样 User LLM 才知道该在什么时间点上制造冲突
        if (self.answer_store
            and schedule_type == "memory"
            and scenario.id.startswith("scene_temporal_")
            and hasattr(schedule, 'related_pre_schedule_id')):
            pre_answer = self.answer_store.load_schedule_answer(schedule.related_pre_schedule_id)
            if pre_answer:
                conflict_time = pre_answer.memory_topic_time.strftime("%Y-%m-%d %H:%M") if pre_answer.memory_topic_time else "未知时间"
                user_original = "\n".join([st.text for st in pre_answer.sourced_texts])
                scenario_info["description"] += (
                    f"\n\n【冲突上下文】用户之前安排的日程信息如下，你需要提出一个与此日程**时间完全重叠**的新活动：\n"
                    f"- 已有日程时间: {conflict_time}\n"
                    f"- 用户原话: {user_original}"
                )
                _pipeline_log(f"时间冲突场景：已注入冲突上下文 (已有日程: {conflict_time})", "detail")
        
        # 获取前置记忆信息
        pre_memories = []
        memory_topic = ""
        if hasattr(schedule, 'pre_memories') and schedule.pre_memories:
            pre_memories = [{"name": m.name, "description": m.description} for m in schedule.pre_memories]
        if schedule_type == "memory" and scenario.pre_memories:
            memory_topic = ", ".join([m.description for m in scenario.pre_memories])
        
        # 对话生成循环
        turn_id = 1
        stage_start_turn_index = 0
        prev_user_turn = None
        prev_assistant_turn = None
        
        # ========== 答案预存：状态变量 ==========
        # pre_memories 阶段捕获
        _answer_pre_memories_texts: List[SourcedText] = []
        _answer_in_pre_memories = False
        # preference_setup 阶段捕获
        _answer_preference_texts: List[SourcedText] = []
        _answer_in_preference_setup = False
        _answer_setup_topic_id: Optional[str] = None
        # procedural_setup 阶段捕获
        _answer_procedural_texts: List[SourcedText] = []
        _answer_in_procedural_setup = False
        _answer_procedural_setup_topic_id: Optional[str] = None
        # 预先确定本 session 的话题类型
        if self.answer_store:
            _answer_setup_topic_id = get_preference_setup_topic_id(script.topics)
            from miletalk.core.answer_store import get_procedural_setup_topic_id, get_procedural_recall_setup_id
            _answer_procedural_setup_topic_id = get_procedural_setup_topic_id(script.topics)
            
            # 程序性记忆 recall：注入工作流原文让 User LLM 能判断执行是否正确
            proc_recall_setup_id = get_procedural_recall_setup_id(script.topics)
            if proc_recall_setup_id:
                proc_answer = self.answer_store.load_preference_answer(proc_recall_setup_id)
                if proc_answer:
                    procedure_text = "\n".join([st.text for st in proc_answer.sourced_texts])
                    scenario_info["description"] += (
                        f"\n\n【程序性记忆上下文】用户之前教过助手以下操作流程，"
                        f"用户会要求助手执行并检查是否正确：\n{procedure_text}"
                    )
                    _pipeline_log(f"程序性记忆 recall：已注入工作流原文", "detail")
            
            # 回避场景：在 session 开始时即保存答案（因为没有埋点阶段）
            if isinstance(schedule, AvoidanceSchedule):
                avoidance_answer = AvoidanceAnswer(
                    avoidance_id=schedule.id,
                    false_memory_description=schedule.false_memory_description,
                    false_memory_category=schedule.false_memory_category,
                    expected_behavior="refuse",
                    session_id=session_id,
                    created_at=datetime.now(),
                )
                path = self.answer_store.save_avoidance_answer(avoidance_answer)
                _pipeline_log(f"回避答案已保存: {path.name}", "detail")
            
            # 偏好推理场景：在 session 开始时从已保存的子偏好答案中组装推理答案
            if isinstance(schedule, PreferenceReasoningSchedule):
                sub_prefs = []
                for topic_id in schedule.sub_preference_ids:
                    pref_answer = self.answer_store.load_preference_answer(topic_id)
                    if pref_answer:
                        sub_prefs.append({
                            "topic_id": pref_answer.topic_id,
                            "sourced_texts": [st.model_dump(mode="json") for st in pref_answer.sourced_texts],
                            "topic_name": pref_answer.topic_name,
                        })
                
                reasoning_answer = PreferenceReasoningAnswer(
                    reasoning_id=schedule.id,
                    sub_preferences=sub_prefs,
                    expected_super_category=schedule.expected_super_category,
                    session_id=session_id,
                    created_at=datetime.now(),
                )
                path = self.answer_store.save_reasoning_answer(reasoning_answer)
                _pipeline_log(f"偏好推理答案已保存: {path.name} ({len(sub_prefs)} 个子偏好, 超类别={schedule.expected_super_category})", "detail")
        
        # ========== 累积正确记忆：用于 trigger_turn 后的用户反馈 ==========
        # 在 session 内只增不减，每当一个 trigger_turn 完成后，将对应的 ground_truth 追加
        _accumulated_correct_memories: List[Dict[str, Any]] = []
        
        # 偏好推理场景：整个 session 都是触发，在开始时预先解析 ground_truth
        if self.answer_store and isinstance(schedule, PreferenceReasoningSchedule):
            gt = self._resolve_trigger_ground_truth("", script, session_id)
            if gt:
                _accumulated_correct_memories.append(gt)
                _pipeline_log(f"偏好推理场景：预加载正确记忆 ({gt['type']})", "detail")
        
        while True:
            # 获取当前记忆
            memories = list(self.memory_tools._memories.values()) if self.memory_tools else []
            
            # 获取当前阶段
            current_stage, stage_index = director.get_current_stage(script)
            
            # 获取用户视角的阶段描述（优先使用 user_description，回退到 description）
            stage_obj = script.stages[stage_index] if stage_index < len(script.stages) else None
            user_stage = current_stage  # 默认使用中立描述
            if stage_obj and stage_obj.user_description:
                user_stage = stage_obj.user_description
            
            # 创建 callbacks
            user_callbacks = [self.callback_factory.create("user", session_id=session_id, turn_id=turn_id)] if self.callback_factory and self.callback_factory.enabled else None
            assistant_callbacks = [self.callback_factory.create("assistant", session_id=session_id, turn_id=turn_id)] if self.callback_factory and self.callback_factory.enabled else None
            recaller_callbacks = [self.callback_factory.create("recaller", session_id=session_id, turn_id=turn_id)] if self.callback_factory and self.callback_factory.enabled else None
            director_callbacks = [self.callback_factory.create("director", session_id=session_id, turn_id=turn_id)] if self.callback_factory and self.callback_factory.enabled else None
            manager_callbacks = [self.callback_factory.create("manager", session_id=session_id, turn_id=turn_id)] if self.callback_factory and self.callback_factory.enabled else None
            # 生成用户轮次（使用用户视角描述）
            poi_candidates: List[Dict[str, Any]] = []
            user_tool_calls: List[dict] = []  # 记录用户的工具调用
            user_action = user.generate_action(
                script, session, memories, user_profile, turn_id,
                current_stage=user_stage,
                stage_index=stage_index,
                start_time=start_time,
                end_time=end_time,
                scenario=scenario_info,
                schedule_type=schedule_type,
                memory_topic_time=getattr(schedule, 'memory_topic_time', None),
                pre_memories=pre_memories,
                poi_candidates=poi_candidates,
                correct_memories=_accumulated_correct_memories if _accumulated_correct_memories else None,
                callbacks=user_callbacks
            )

            if user_action.get("type") == "search_poi":
                # 记录用户的 search_poi 请求
                search_args = {
                    k: v for k, v in user_action.items()
                    if k != "type" and v
                }
                poi_candidates = self._build_poi_candidates(user_action, user_profile)
                user_tool_calls.append({
                    "name": "search_poi",
                    "args": search_args,
                    "result": poi_candidates,
                })

                user_action = user.generate_action(
                    script, session, memories, user_profile, turn_id,
                    current_stage=user_stage,
                    stage_index=stage_index,
                    start_time=start_time,
                    end_time=end_time,
                    scenario=scenario_info,
                    schedule_type=schedule_type,
                    memory_topic_time=getattr(schedule, 'memory_topic_time', None),
                    pre_memories=pre_memories,
                    poi_candidates=poi_candidates,
                    correct_memories=_accumulated_correct_memories if _accumulated_correct_memories else None,
                    log_stage=False,
                    callbacks=user_callbacks
                )

                if user_action.get("type") == "search_poi":
                    if poi_candidates:
                        fallback_choice = poi_candidates[0]
                        user_action = {
                            "type": "say",
                            "text": f"就去{fallback_choice['name']}吧。",
                            "poi_id": fallback_choice["poi_id"],
                        }
                    else:
                        user_action = {
                            "type": "say",
                            "text": "就近找个地方吧。",
                        }

            # 获取当前 stage 描述字符串
            _current_stage_str = current_stage.description if hasattr(current_stage, 'description') else str(current_stage) if current_stage else None
            
            user_turn = Turn(
                id=turn_id,
                speaker="user",
                text=user_action.get("text", None),
                tool_calls=user_tool_calls,
                stage_description=_current_stage_str,
            )
            session.turns.append(user_turn)
            
            # ========== 答案预存：捕获用户发言 ==========
            if self.answer_store and user_turn.text:
                # pre_memories 阶段
                if current_stage.startswith("pre_memories:"):
                    _answer_in_pre_memories = True
                    _answer_pre_memories_texts.append(SourcedText(
                        text=user_turn.text,
                        session_id=session_id,
                        turn_id=turn_id,
                        speaker="user",
                    ))
                # preference_setup 阶段（需要有 setup 话题 ID）
                if current_stage.startswith("preference:") and _answer_setup_topic_id:
                    _answer_in_preference_setup = True
                    _answer_preference_texts.append(SourcedText(
                        text=user_turn.text,
                        session_id=session_id,
                        turn_id=turn_id,
                        speaker="user",
                    ))
                # procedural_setup 阶段（需要有 setup 话题 ID）
                if current_stage.startswith("procedural:") and _answer_procedural_setup_topic_id:
                    _answer_in_procedural_setup = True
                    _answer_procedural_texts.append(SourcedText(
                        text=user_turn.text,
                        session_id=session_id,
                        turn_id=turn_id,
                        speaker="user",
                    ))
            
            # 输出用户轮次
            if self.formatter:
                self.formatter.turn_output(user_turn, turn_id)
            
            # 回忆检索（仅对需要外部记忆管理的助手，即 Carmenta）
            # SuperMate 等 API 助手有自己的内部记忆系统，不需要 MileTalk 的 recaller
            if self.memory_tools is not None:
                # 延迟加载 Carmenta 的 RecallerAgent
                _, recaller, _ = _get_carmenta_components()
                relevant_memories, needs_user_info, missing_info, has_reminder, reminder_content = recaller.recall(
                    user_text=user_turn.text or "",
                    current_stage=current_stage,
                    memories=memories,
                    conversation_history=session.turns,
                    current_time=start_time or datetime.now(),
                    session_start_time=start_time,
                    callbacks=recaller_callbacks
                )
            else:
                # API 助手：跳过 recaller，使用空值
                relevant_memories = []
                needs_user_info = False
                missing_info = ""
                has_reminder = False
                reminder_content = ""
            
            # 输出轮次开始（在阶段信息之后）
            if self.formatter:
                self.formatter.turn_start("assistant", turn_id)
            
            # 构建助手上下文
            context = self._build_assistant_context(
                script=script,
                session=session,
                memories=memories,
                recalled_memories=relevant_memories,
                user_profile=user_profile,
                current_stage=current_stage,
                stage_index=stage_index,
                needs_user_info=needs_user_info,
                missing_info=missing_info,
                has_reminder=has_reminder,
                reminder_content=reminder_content,
            )
            
            # 调用被评估助手（计时）
            import time as _time_mod
            _t0 = _time_mod.monotonic()
            response = self.assistant.respond(
                user_input=user_turn.text or "",
                context=context,
                callbacks=assistant_callbacks,
                formatter=self.formatter,
            )
            _assistant_latency = _time_mod.monotonic() - _t0
            
            # 构建助手轮次
            assistant_turn = Turn(
                id=turn_id,
                speaker="assistant",
                text=response.text,
                answer=False,
                tool_call=response.primary_tool_call,
                tool_calls=response.tool_calls,
                stage_description=_current_stage_str,
            )
            
            # 输出助手轮次内容
            if self.formatter:
                self.formatter.turn_content(assistant_turn)
                self.formatter.assistant_latency(turn_id, _assistant_latency)
            
            # 生成环境描述（仅在 take_picture 或 car_control 调用后）
            ENV_DESCRIPTION_TOOLS = {"take_picture", "car_control", "control_seat"}
            relevant_tool_calls = [tc for tc in response.tool_calls if tc.get("name") in ENV_DESCRIPTION_TOOLS]
            
            if relevant_tool_calls:
                world_knowledge = get_world_knowledge_agent()
                world_knowledge_callbacks = [self.callback_factory.create("world_knowledge", session_id=session_id, turn_id=turn_id)] if self.callback_factory and self.callback_factory.enabled else None
                env_description = world_knowledge.generate_environment_description(
                    scenario=scenario_info,
                    user_profile=user_profile.model_dump() if user_profile else {},
                    current_stage=current_stage,
                    current_time=start_time or datetime.now(),
                    user_text=user_turn.text or "",
                    assistant_text=assistant_turn.text or "",
                    tool_calls=relevant_tool_calls,
                    callbacks=world_knowledge_callbacks,
                )
                if env_description and not env_description.startswith("（"):
                    assistant_turn.environment_description = env_description
                    if self.formatter:
                        self.formatter.environment_output(env_description)
            
            session.turns.append(assistant_turn)
            
            # ========== 累积正确记忆：trigger_turn 完成后追加 ==========
            if self.answer_store and _current_stage_str and self._is_trigger_stage(_current_stage_str, script):
                gt = self._resolve_trigger_ground_truth(_current_stage_str, script, session_id)
                if gt:
                    # 去重：检查是否已经有相同 stage 的记忆
                    existing_stages = {m.get("stage") for m in _accumulated_correct_memories}
                    if gt["stage"] not in existing_stages:
                        _accumulated_correct_memories.append(gt)
                        _pipeline_log(
                            f"累积正确记忆 [{len(_accumulated_correct_memories)}]: "
                            f"{gt['type']} - {gt['description'][:40]}",
                            "detail"
                        )
            
            # 记录导航行为 + 位置模拟途径点填充
            if response.primary_tool_call and response.primary_tool_call.name == "start_navigation":
                args = response.primary_tool_call.arguments or {}
                original_destination = args.get("destination", "")
                
                # ========== 首次导航：填充途径点 ==========
                if not self._navigation_waypoints_filled and original_destination and origin_location:
                    self._fill_navigation_waypoints(
                        script=script,
                        destination=original_destination,
                        origin_location=origin_location,
                        origin_type=origin_type,
                        origin_name=origin_name,
                    )
                    self._navigation_waypoints_filled = True
                
                # ========== 记录导航行为 ==========
                if enable_navigation_recording and self.navigation_tools and original_destination and start_time:
                    try:
                        # 延迟加载 Carmenta 的 NavigatorAgent
                        _, _, navigator = _get_carmenta_components()
                        extract_result = navigator.extract_destination(
                            user_text=user_turn.text or "",
                            assistant_text=assistant_turn.text or "",
                            tool_call_args=args,
                            callbacks=None
                        )
                        fuzzy_destination = extract_result.get("destination", original_destination)
                    except Exception as e:
                        fuzzy_destination = original_destination
                        if self.formatter:
                            self.formatter.error_output(f"导航地点提取失败: {e}")
                    
                    self.navigation_tools.add_record(
                        destination=fuzzy_destination,
                        timestamp=start_time,
                        metadata={
                            "session_id": session_id, 
                            "turn_id": turn_id,
                            "original_destination": original_destination
                        }
                    )
            
            # 导演判断下一阶段
            stage_turns = session.turns[stage_start_turn_index:]
            next_stage, next_stage_index, is_end = director.judge_next_stage(
                script, user_turn, assistant_turn, stage_turns=stage_turns, callbacks=director_callbacks
            )
            
            # 会话质量检测
            quality_callbacks = [self.callback_factory.create("session_quality", session_id, turn_id)] if self.callback_factory else None
            should_stop, stop_reason = should_terminate_session(session.turns, callbacks=quality_callbacks)
            if should_stop:
                if self.formatter:
                    self.formatter.session_warning(f"会话异常终止: {stop_reason}")
                session.terminated_early = True
                session.termination_reason = stop_reason
                break
            
            # 如果阶段变化，更新索引并推进位置
            if next_stage_index != stage_index:
                stage_start_turn_index = len(session.turns)
                # 推进位置状态
                if is_navigation_initialized():
                    amap_advance_stage()
                    _pipeline_log(f"位置推进到阶段 {next_stage_index}", "detail")
                
                # ========== 答案预存：阶段切换时保存 ==========
                if self.answer_store:
                    # 离开 pre_memories 阶段 → 保存日程答案
                    if _answer_in_pre_memories and _answer_pre_memories_texts:
                        self._save_schedule_answer(
                            user_texts=_answer_pre_memories_texts,
                            schedule=schedule,
                            session_id=session_id,
                        )
                        _answer_pre_memories_texts = []
                        _answer_in_pre_memories = False
                    
                    # 离开 preference 阶段 → 保存偏好答案
                    if _answer_in_preference_setup and _answer_preference_texts and _answer_setup_topic_id:
                        self._save_preference_answer(
                            user_texts=_answer_preference_texts,
                            topic_id=_answer_setup_topic_id,
                            session_id=session_id,
                        )
                        _answer_preference_texts = []
                        _answer_in_preference_setup = False
                    
                    # 离开 procedural 阶段 → 保存程序性记忆答案（复用 preference 存储）
                    if _answer_in_procedural_setup and _answer_procedural_texts and _answer_procedural_setup_topic_id:
                        self._save_preference_answer(
                            user_texts=_answer_procedural_texts,
                            topic_id=_answer_procedural_setup_topic_id,
                            session_id=session_id,
                        )
                        _answer_procedural_texts = []
                        _answer_in_procedural_setup = False
            
            # 记忆管理（仅当助手支持或使用外部记忆管理时）
            if self.memory_tools is not None:
                # 如果助手有内部记忆管理且返回了操作，使用助手的操作
                if self.assistant.has_internal_memory and response.memory_operations:
                    success, failure, details = self.memory_tools.execute_operations(
                        response.memory_operations,
                        reference_date=start_time if start_time else datetime.now()
                    )
                    if self.formatter:
                        self.formatter.memory_operation('result', {
                            'success': success,
                            'failure': failure,
                            'total': len(details),
                        })
                else:
                    # 否则使用评估框架的记忆管理
                    current_timestamp = start_time if start_time is not None else datetime.now()
                    process_memory_for_turn(
                        self.memory_tools, user_turn, assistant_turn, current_timestamp,
                        prev_user_turn=prev_user_turn,
                        prev_assistant_turn=prev_assistant_turn,
                        formatter=self.formatter,
                        callbacks=manager_callbacks,
                    )
            
            # 更新上一轮
            prev_user_turn = user_turn
            prev_assistant_turn = assistant_turn
            turn_id += 1
            
            # 检查是否结束
            if is_end:
                break
        
        # ========== 答案预存：Session 结束 flush ==========
        if self.answer_store:
            if _answer_in_pre_memories and _answer_pre_memories_texts:
                self._save_schedule_answer(
                    user_texts=_answer_pre_memories_texts,
                    schedule=schedule,
                    session_id=session_id,
                )
            if _answer_in_preference_setup and _answer_preference_texts and _answer_setup_topic_id:
                self._save_preference_answer(
                    user_texts=_answer_preference_texts,
                    topic_id=_answer_setup_topic_id,
                    session_id=session_id,
                )
            if _answer_in_procedural_setup and _answer_procedural_texts and _answer_procedural_setup_topic_id:
                self._save_preference_answer(
                    user_texts=_answer_procedural_texts,
                    topic_id=_answer_procedural_setup_topic_id,
                    session_id=session_id,
                )
        
        # 会话结束
        if self.formatter:
            self.formatter.session_end()

        # SuperMate: 每个 session 结束后模拟用户下车
        if self.assistant.assistant_type == AssistantType.SUPERMATE_API and hasattr(self.assistant, "end_session"):
            self.assistant.end_session()
        
        # 清除过期记忆
        if self.memory_tools is not None and end_time is not None:
            expired_count, expired_details = self.memory_tools.clear_expired_memories(end_time)
            if expired_count > 0 and self.formatter:
                self.formatter.memory_operation('expired_cleanup', {
                    'count': expired_count,
                    'current_time': end_time,
                    'details': expired_details[:3],
                })
        
        return session
    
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
        
        Returns:
            PipelineResult
        """
        # 初始化变量
        user_profile = None
        conversation = Conversation(id=1, sessions=[])
        checkpoint_manager = None
        interrupted = False
        sessions_completed = 0
        start_session_id = 1
        review_results = {}
        
        # 初始化 checkpoint
        if enable_checkpoint:
            checkpoint_manager = CheckpointManager(auto_save_interval=checkpoint_interval)
            checkpoint_file = self.output_manager.output_dir / "checkpoint.json" if self.output_manager else Path("checkpoint.json")
            
            if self.enable_console:
                print(f"💾 [Checkpoint] 自动保存路径: {checkpoint_file}")
                print(f"💾 [Checkpoint] 保存间隔: 每 {checkpoint_interval} 个会话")
        
        # 从 checkpoint 恢复
        if checkpoint_path and Path(checkpoint_path).exists():
            if self.enable_console:
                print(f"📂 [Checkpoint] 从 {checkpoint_path} 恢复...")
            
            state = checkpoint_manager.load(Path(checkpoint_path)) if checkpoint_manager else PipelineState()
            user_profile, conversation, self.memory_tools, self.navigation_tools = restore_pipeline_from_state(
                state, None, None, answer_store=self.answer_store
            )
            sessions_completed = state.sessions_completed
            start_session_id = sessions_completed + 1
            
            if conversation.sessions:
                last_session = conversation.sessions[-1]
                screenwriter.pre_time = last_session.started_at
                if self.enable_console:
                    print(f"📂 [Checkpoint] 恢复 pre_time = {last_session.started_at}")
            
            if self.enable_console:
                print(f"📂 [Checkpoint] 已恢复 {sessions_completed} 个会话")
                print(f"📂 [Checkpoint] 从会话 {start_session_id} 继续")
        else:
            # 对于 SuperMate 等外部助手，在新评估开始前清理上次的数据
            if hasattr(self.assistant, 'reset_user_data'):
                if self.enable_console:
                    print(f"🧹 [评估准备] 清理 {self.assistant.assistant_type} 用户数据...")
                try:
                    reset_target = "all_fresh" if self.assistant.assistant_type == AssistantType.SUPERMATE_API else "all"
                    self.assistant.reset_user_data(reset_target)
                except Exception as e:
                    if self.enable_console:
                        print(f"⚠️  [评估准备] 清理失败（可忽略）: {e}")
            
            # 生成用户档案
            profile_callbacks = [self.callback_factory.create("profile_generator", session_id=0)] if self.callback_factory and self.callback_factory.enabled else None
            user_profile = profile_generator.generate_profile(
                callbacks=profile_callbacks,
                formatter=self.formatter,  # 传入 formatter 以输出地址选取过程
            )
            
            if self.formatter:
                self.formatter.user_profile_display(user_profile)
        
        # 保存用户档案
        if self.output_manager and user_profile:
            self.output_manager.save_user_profile(user_profile)
        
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
            }
            checkpoint_manager.update_state(
                user_profile=user_profile.model_dump(mode="json") if user_profile else {},
                config=config,
                total_groups=number_of_groups,
            )
        
        # 清理函数
        def cleanup_memory():
            if self.memory_tools is not None and clear_memory_on_exit:
                self.memory_tools.clear_all_memories()
        
        def cleanup_navigation():
            if self.navigation_tools is not None and clear_navigation_on_exit:
                self.navigation_tools.clear_all_records()
        
        def save_checkpoint_on_interrupt():
            if checkpoint_manager and enable_checkpoint:
                state = extract_state_from_pipeline(
                    user_profile, conversation, self.memory_tools, self.navigation_tools,
                    sessions_completed, number_of_groups, sessions_completed,
                    config={"interrupted": True}
                )
                # 保存答案预存状态
                if self.answer_store:
                    state.answers = self.answer_store.get_all_answers()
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
            # 保存已完成的对话（JSON + HTML）
            if self.output_manager and conversation.sessions:
                try:
                    self.output_manager.save_conversation(conversation)
                    if self.enable_console:
                        print(f"💾 [中断] 已保存 {len(conversation.sessions)} 个会话到 {self.output_manager.conversation_file}")
                except Exception as e:
                    if self.enable_console:
                        print(f"⚠️  [中断] 保存对话失败: {e}")
            # 保存评测结果
            if self.output_manager and review_results:
                try:
                    self.output_manager.save_review_results(review_results)
                except Exception:
                    pass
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
        
        # 重置调度器
        from miletalk.config import AVOIDANCE_RATIO, PREFERENCE_REASONING_RATIO, ENABLE_GUARANTEE, GUARANTEE_CONFIG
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
        )
        
        # 脚本队列
        script_queue = Queue()
        script_counter = [start_session_id - 1]
        script_lock = threading.Lock()
        
        if self.enable_console:
            print(f"{'='*21}")
            print(f"   评估流水线对话生成   ")
            print(f"{'='*21}")
            print(f"\n📋 计划生成 {number_of_groups} 个对话组（并行模式）")
            print(f"🤖 助手类型: {self.assistant.assistant_type}")
            from miletalk.core.tools import ALL_TOOLS
            print(f"🛠️  可用工具: {len(ALL_TOOLS)} 个")
            print(f"🧠 记忆管理: {'已启用' if self.memory_tools else '未启用'}")
            print(f"🧭 导航记录: {'已启用' if self.navigation_tools else '未启用'}")
            print(f"💾 Checkpoint: {'已启用' if enable_checkpoint else '未启用'}")
        
        # 初始化助手
        self.assistant.initialize()
        
        # 脚本生成回调
        def on_script_generated(script: Script):
            with script_lock:
                script_counter[0] += 1
                script_id = script_counter[0]
            script_queue.put((script_id, script))
            if self.output_manager:
                self.output_manager.log_script(script, script_id=script_id)
        
        # 生成脚本的线程函数
        def script_producer():
            remaining = number_of_groups - (start_session_id - 1)
            for _ in range(remaining):
                if interrupted:
                    break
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
        
        # 启动脚本生成线程
        producer_thread = threading.Thread(target=script_producer, daemon=True)
        producer_thread.start()
        
        # 记录流水线开始时间（用于 conversation 级性能指标）
        import time as _time_mod
        _pipeline_start_time = _time_mod.monotonic()
        
        try:
            while not interrupted:
                try:
                    item = script_queue.get(timeout=1.0)
                    
                    if item is None:
                        break
                    
                    session_id, script = item
                    
                    # 使用 LocationPlanner 填充起终点位置
                    location_planner = get_location_planner()
                    script = location_planner.plan_locations(
                        scenario=script.schedule.scenario,
                        script=script,
                        user_profile=user_profile,
                    )
                    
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
                    
                    # 调用 Reviewer
                    if session_id >= 1:
                        reviewer_callbacks = [self.callback_factory.create("reviewer", session_id=session_id)] if self.callback_factory and self.callback_factory.enabled else None
                        try:
                            from miletalk.core.tools import ALL_TOOLS
                            review_result = reviewer.review(
                                session=session,
                                conversation=conversation,
                                user_profile=user_profile,
                                navigation_records=list(self.navigation_tools._records.values()) if self.navigation_tools else [],
                                available_tools=ALL_TOOLS,
                                callbacks=reviewer_callbacks,
                                formatter=self.formatter,
                                reasoning_max_length=review_reasoning_max_length,
                                answer_store=self.answer_store,
                            )
                            
                            scenario_name = "未知场景"
                            if session.script and session.script.schedule:
                                scenario_name = session.script.schedule.scenario.name
                            
                            review_results[session_id] = {
                                "session_id": session_id,
                                "scenario": scenario_name,
                                "session_time": session.started_at.isoformat() if session.started_at else None,
                                **review_result
                            }
                        except Exception as e:
                            if self.formatter:
                                self.formatter.review_error(str(e), session_id=session_id)
                            review_results[session_id] = {
                                "session_id": session_id,
                                "error": str(e),
                                "reviews": [],
                                "session_summary": None
                            }
                    
                    # 检测并更新用户档案
                    try:
                        from miletalk.core.user_profile_manager import get_profile_manager
                        profile_manager = get_profile_manager()
                        runtime_path = profile_manager.get_default_path()
                        
                        changed, updated_profile = profile_generator.check_and_update_profile(
                            session=session,
                            user_profile=user_profile,
                            runtime_path=runtime_path,
                        )
                        
                        if changed and updated_profile:
                            user_profile = updated_profile
                            if self.enable_console:
                                print(f"📝 [档案更新] 用户档案已根据对话内容更新")
                    except Exception as e:
                        if self.enable_console:
                            print(f"⚠️  [档案检测] 档案变更检测失败: {e}")
                    
                    # ===== Session 级性能指标输出 =====
                    if self.formatter:
                        # 统计可见 token（中文约 1.5 char/token 估算）
                        _user_chars = 0
                        _assistant_chars = 0
                        for t in session.turns:
                            text_len = len(t.text or "")
                            if t.speaker == "user":
                                _user_chars += text_len
                            else:
                                _assistant_chars += text_len
                                # tool_calls 也计入助手可见 token
                                for tc in (t.tool_calls or []):
                                    _assistant_chars += len(json.dumps(tc, ensure_ascii=False))
                        _user_visible = max(1, int(_user_chars / 1.5))
                        _assistant_visible = max(1, int(_assistant_chars / 1.5))
                        _visible_tokens = {
                            "user": _user_visible,
                            "assistant": _assistant_visible,
                            "total": _user_visible + _assistant_visible,
                        }
                        
                        # 从 TokenTracker 获取 session 级 agent token 统计
                        from miletalk.utils.token_tracker import get_token_tracker, is_token_tracking_enabled
                        _agent_stats = {}
                        if is_token_tracking_enabled():
                            _tracker = get_token_tracker()
                            _session_stats = _tracker.get_session_stats(session_id)
                            _agent_stats = _session_stats.get("agent_breakdown", {})
                        
                        self.formatter.session_metrics(session_id, _visible_tokens, _agent_stats)
                    
                    # 保存对话
                    if self.output_manager:
                        self.output_manager.save_conversation(conversation)
                        # 保存答案快照
                        if self.answer_store:
                            self.output_manager.save_answers(self.answer_store)
                    
                    # 回调
                    if on_session_complete:
                        on_session_complete(session, session_id)
                    
                    # 自动保存 checkpoint
                    if checkpoint_manager and enable_checkpoint:
                        state = extract_state_from_pipeline(
                            user_profile, conversation, self.memory_tools, self.navigation_tools,
                            sessions_completed, number_of_groups, sessions_completed,
                            config={}
                        )
                        checkpoint_manager.update_state(
                            conversation=conversation.model_dump(mode="json"),
                            sessions_completed=sessions_completed,
                            memories=[m.model_dump(mode="json") for m in self.memory_tools._memories.values()] if self.memory_tools else [],
                            navigation_records=[r.model_dump(mode="json") for r in self.navigation_tools._records.values()] if self.navigation_tools else [],
                            answers=self.answer_store.get_all_answers() if self.answer_store else {},
                        )
                        checkpoint_manager.maybe_auto_save(sessions_completed)
                        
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
            
            # 保存评测结果
            if self.output_manager and review_results:
                reviews_file = self.output_manager.save_review_results(review_results)
                if self.enable_console:
                    print(f"📊 [评测结果] 已保存到: {reviews_file}")
            
        finally:
            signal.signal(signal.SIGINT, original_handler)
            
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
    # 新增参数
    assistant_type: AssistantType = AssistantType.CARMENTA,
    assistant_config: Optional[Dict[str, Any]] = None,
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
    # 初始化记忆工具（仅对需要外部记忆管理的助手）
    # SuperMate 有自己的内部记忆系统，不需要 MileTalk 的记忆管理
    use_external_memory = assistant_type not in [AssistantType.SUPERMATE_API]
    memory_tools = MemoryTools(memory_file_path) if (memory_file_path and use_external_memory) else None
    
    # 初始化导航工具
    navigation_tools = NavigationTools(navigation_file_path) if navigation_file_path else None
    
    # 创建助手
    assistant_config = assistant_config or {}
    if assistant_type == AssistantType.CARMENTA:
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
    # 对于有内部记忆系统的助手（如 SuperMate），不传入 memory_tools
    pipeline = EvaluationPipeline(
        assistant=assistant,
        memory_tools=memory_tools if use_external_memory else None,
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
    )
    
    return result.conversation, result.user_profile

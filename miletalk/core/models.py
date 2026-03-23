# src/core/models.py
from datetime import datetime
from typing import Any, Dict, Optional, List, Literal, Union, Tuple
from enum import Enum
from pydantic import BaseModel, Field, ConfigDict
import uuid

from miletalk.core.testchain_types import (
    TestCaseType,
    TestSessionRole,
    SessionTestBinding,
    TestCaseDefinition,
)

class Memory(BaseModel):
    """记忆数据模型"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    content: str
    retention_type: Literal["episodic", "semantic"]
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    metadata: dict = Field(default_factory=dict, description="额外的元数据")
    # 可选字段
    invalid_at: Optional[datetime] = Field(default=None, description="失效时间，主要用于episodic记忆")
    vector: Optional[List[float]] = Field(default=None, description="向量表示，用于相似度搜索")
    model_config = ConfigDict(extra="forbid")

class UserProfile(BaseModel):
    """用户档案数据模型"""
    # 基本信息
    name: str = Field(description="用户姓名")
    gender: Literal["男", "女"] = Field(description="性别")
    age: Optional[int] = Field(default=None, description="年龄")
    
    # 地址信息
    city: Optional[str] = Field(default=None, description="所在城市")
    home_address: str = Field(description="家庭住址")
    work_address: Optional[str] = Field(default=None, description="工作地址")
    
    # 老家信息
    hometown_city: Optional[str] = Field(default=None, description="老家城市")
    hometown_address: Optional[str] = Field(default=None, description="老家地址")
    
    # 孩子信息
    child_name: Optional[str] = Field(default=None, description="孩子姓名")
    child_age: Optional[int] = Field(default=None, description="孩子年龄")
    child_school_type: Optional[str] = Field(default=None, description="学校类型：幼儿园/小学/初中/高中")
    child_school_address: Optional[str] = Field(default=None, description="孩子学校地址")
    
    # 偏好信息
    music_preference: Optional[str] = Field(default=None, description="音乐偏好")
    driving_style: Optional[str] = Field(default=None, description="驾驶风格")
    
    # 车辆信息
    car_model: Optional[str] = Field(default=None, description="车型")
    plate_number: Optional[str] = Field(default=None, description="车牌号")
    
    # 其他
    metadata: dict = Field(default_factory=dict, description="额外信息")
    model_config = ConfigDict(extra="forbid")


def get_school_type_by_age(age: int) -> Optional[str]:
    """
    根据孩子年龄返回对应学校类型
    
    Args:
        age: 孩子年龄
        
    Returns:
        学校类型字符串，如果年龄不适合上学则返回 None
    """
    if age < 3:
        return None  # 太小，无学校
    elif 3 <= age <= 6:
        return "幼儿园"
    elif 7 <= age <= 12:
        return "小学"
    elif 13 <= age <= 15:
        return "初中"
    elif 16 <= age <= 18:
        return "高中"
    else:
        return None  # 大学不需要接送


# 学校类型对应的高德 POI 搜索关键词
SCHOOL_TYPE_KEYWORDS = {
    "幼儿园": "幼儿园",
    "小学": "小学",
    "初中": "初级中学",
    "高中": "高级中学",
}


class TopicType(str, Enum):
    GENERAL = "general"
    TOOL_CALL = "tool_call"
    MEMORY = "memory"
    PREFERENCE_SETUP = "preference_setup"      # 建立偏好
    PREFERENCE_RECALL = "preference_recall"    # 应用偏好
    PREFERENCE_UPDATE = "preference_update"    # 更新偏好（C3）
    PREFERENCE_VERIFY = "preference_verify"    # 验证更新后偏好（C3）
    PROCEDURAL_SETUP = "procedural_setup"                    # 教学工作流
    PROCEDURAL_RECALL_EXPLICIT = "procedural_recall_explicit"  # 显式执行工作流（用户主动要求）
    PROCEDURAL_RECALL_IMPLICIT = "procedural_recall_implicit"  # 隐式执行工作流（场景自动触发）
    PROCEDURAL_UPDATE = "procedural_update"                  # 更新工作流（C3）
    PROCEDURAL_VERIFY = "procedural_verify"                  # 验证更新后工作流（C3）

class Topic(BaseModel):
    id: str
    name: str
    description: str
    topic_type: TopicType
    model_config = ConfigDict(extra="forbid")

class MemoryTopic(Topic):
    topic_type: TopicType = Field(default=TopicType.MEMORY, frozen=True)
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    model_config = ConfigDict(extra="forbid")

class ToolCallTopic(Topic):
    topic_type: TopicType = Field(default=TopicType.TOOL_CALL, frozen=True)
    related_tools: List[str] = Field(default_factory=list)
    model_config = ConfigDict(extra="forbid")

class GeneralTopic(Topic):
    topic_type: TopicType = Field(default=TopicType.GENERAL, frozen=True)
    model_config = ConfigDict(extra="forbid")


class PreferenceRecallTopic(BaseModel):
    """偏好应用话题 - 用于触发已建立的偏好"""
    id: str
    name: str
    description: str
    topic_type: TopicType = Field(default=TopicType.PREFERENCE_RECALL, frozen=True)
    dependency_id: str = Field(description="依赖的偏好建立话题ID")
    model_config = ConfigDict(extra="forbid")


class PreferenceUpdateTopic(BaseModel):
    """偏好更新话题 - 运行时自动生成，让用户自然表达新值"""
    id: str
    name: str
    description: str
    topic_type: TopicType = Field(default=TopicType.PREFERENCE_UPDATE, frozen=True)
    dependency_id: str = Field(description="依赖的偏好建立话题ID")
    old_value_summary: str = Field(default="", description="旧值摘要，由 answer_store 填充")
    model_config = ConfigDict(extra="forbid")


class PreferenceVerifyTopic(BaseModel):
    """偏好更新验证话题 - 运行时自动生成，验证更新后新值是否生效"""
    id: str
    name: str
    description: str
    topic_type: TopicType = Field(default=TopicType.PREFERENCE_VERIFY, frozen=True)
    dependency_id: str = Field(description="依赖的偏好建立话题ID")
    old_value_summary: str = Field(default="", description="旧值摘要")
    verify_mode: str = Field(default="u1", description="验证模式: u1/u2/u3")
    model_config = ConfigDict(extra="forbid")


class PreferenceTopic(Topic):
    """偏好建立话题 - 用于建立用户偏好"""
    topic_type: TopicType = Field(default=TopicType.PREFERENCE_SETUP, frozen=True)
    linked_recall_topic: List[PreferenceRecallTopic] = Field(
        default_factory=list,
        description="关联的偏好应用话题列表"
    )
    is_unlocked: bool = Field(default=False, description="是否已解锁（已建立偏好）")
    is_updatable: bool = Field(default=True, description="是否允许后续进入 update 流程")
    update_mode: Literal["replace"] = Field(default="replace", description="更新语义，当前仅支持 replace")
    linked_update_scenario_ids: List[str] = Field(
        default_factory=list,
        description="update 适用的场景 ID 列表，为空表示不限场景",
    )
    linked_verify_scenario_ids: List[str] = Field(
        default_factory=list,
        description="verify 适用的场景 ID 列表，为空表示不限场景",
    )
    # 偏好推理字段（可选）
    reasoning_group: Optional[str] = Field(default=None, description="偏好推理组 ID，同组子偏好共享一个超类别")
    reasoning_super_category: Optional[str] = Field(default=None, description="期望推理出的超类别，如'日漫'")
    requires: Optional[Dict[str, str]] = Field(default=None, description="话题适用条件，如 {car_type: electric}，不满足时跳过")
    expected_action: Optional[Dict[str, Any]] = Field(default=None, description="期望助手执行的动作契约，包含 tool 和 check_params")
    # ---- Benchmark answer pool（编译期确定性答案候选集，可选）----
    candidate_values: List[str] = Field(
        default_factory=list,
        description="编译期偏好具体候选值列表，BenchmarkAnswerCompiler 从中随机选取",
    )
    update_replacements: List[str] = Field(
        default_factory=list,
        description="update 阶段的候选新值列表（与 candidate_values 不重叠）",
    )
    render_hints: List[str] = Field(
        default_factory=list,
        description="生成用户话语时的语气/风格提示",
    )
    model_config = ConfigDict(extra="forbid")


class ProceduralRecallTopic(BaseModel):
    """程序性记忆应用话题 - 显式（用户主动要求）或隐式（场景自动触发）"""
    id: str
    name: str
    description: str
    topic_type: TopicType = Field(
        description="procedural_recall_explicit（显式）或 procedural_recall_implicit（隐式）",
    )
    dependency_id: str = Field(description="依赖的程序性记忆教学话题ID")
    linked_scenario_ids: List[str] = Field(
        default_factory=list,
        description="recall 适用的场景 ID 列表，为空表示不限场景",
    )
    model_config = ConfigDict(extra="forbid")


class ProceduralUpdateTopic(BaseModel):
    """程序性记忆更新话题 - 运行时自动生成"""
    id: str
    name: str
    description: str
    topic_type: TopicType = Field(default=TopicType.PROCEDURAL_UPDATE, frozen=True)
    dependency_id: str = Field(description="依赖的程序性记忆教学话题ID")
    old_value_summary: str = Field(default="", description="旧值摘要")
    model_config = ConfigDict(extra="forbid")


class ProceduralVerifyTopic(BaseModel):
    """程序性记忆更新验证话题 - 运行时自动生成"""
    id: str
    name: str
    description: str
    topic_type: TopicType = Field(default=TopicType.PROCEDURAL_VERIFY, frozen=True)
    dependency_id: str = Field(description="依赖的程序性记忆教学话题ID")
    old_value_summary: str = Field(default="", description="旧值摘要")
    verify_mode: str = Field(default="u1", description="验证模式: u1/u2/u3")
    model_config = ConfigDict(extra="forbid")


class ProceduralTopic(Topic):
    """程序性记忆教学话题 - 用于用户教助手工作流"""
    topic_type: TopicType = Field(default=TopicType.PROCEDURAL_SETUP, frozen=True)
    linked_recall_topic: List[ProceduralRecallTopic] = Field(
        default_factory=list,
        description="关联的程序性记忆执行话题列表"
    )
    is_unlocked: bool = Field(default=False, description="是否已解锁（已教学完成）")
    is_updatable: bool = Field(default=True, description="是否允许后续进入 update 流程")
    update_mode: Literal["replace"] = Field(default="replace", description="更新语义，当前仅支持 replace")
    linked_scenario_ids: List[str] = Field(
        default_factory=list,
        description="implicit recall 适用的场景 ID 列表",
    )
    # 旧字段保留向后兼容（live-eval 路径），新数据统一用 linked_scenario_ids
    linked_update_scenario_ids: List[str] = Field(
        default_factory=list,
        description="(deprecated) update 适用的场景 ID 列表",
    )
    linked_verify_scenario_ids: List[str] = Field(
        default_factory=list,
        description="(deprecated) verify 适用的场景 ID 列表",
    )
    # ---- Benchmark answer pool（编译期确定性答案候选集，可选）----
    benchmark_steps: List[str] = Field(
        default_factory=list,
        description="编译期操作步骤候选序列，BenchmarkAnswerCompiler 从中选取",
    )
    step_parameters: Dict[str, Any] = Field(
        default_factory=dict,
        description="步骤参数槽位定义（如温度范围、播放列表名称等）",
    )
    update_replacements: List[List[str]] = Field(
        default_factory=list,
        description="update 阶段的候选新步骤序列（list of step lists）",
    )
    render_hints: List[str] = Field(
        default_factory=list,
        description="生成用户话语时的风格提示",
    )
    model_config = ConfigDict(extra="forbid")


TopicUnion = Union[Topic, MemoryTopic, ToolCallTopic, GeneralTopic, PreferenceTopic, PreferenceRecallTopic, ProceduralTopic, ProceduralRecallTopic]

class Scenario(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    interval: int  # 以分钟为单位
    pre_memories: Optional[List[MemoryTopic]] = None
    requires_children: bool = Field(default=False, description="是否需要用户有子女才能使用此场景")
    is_navigation: bool = Field(default=False, description="是否为导航回忆场景")
    min_sessions_before: int = Field(default=0, description="最少需要多少个会话后才能被选取")
    min_days_before: int = Field(default=0, description="benchmark-build 下最少需要多少个自然日后才能被选取")
    is_first_session: bool = Field(default=False, description="是否为首次对话专属场景（强制 Session 1）")
    origin: Optional[str] = Field(default=None, description="起点语义: home | work | hometown | random | nearby_4s")
    destination: Optional[str] = Field(default=None, description="终点语义: home | work | school | hometown | 药店 | 加油站 | historical_poi | ...")
    primary_capability: Optional[str] = Field(default=None, description="主能力归属: C1-C7")
    default_content_tags: List[str] = Field(default_factory=list, description="默认内容标签")
    default_difficulty_tags: List[str] = Field(default_factory=list, description="默认难度标签")
    safety_sensitive: bool = Field(default=False, description="是否属于安全敏感场景")
    benchmark_slot_tags: List[str] = Field(default_factory=list, description="benchmark-build 模板调度下允许进入的 slot tags")
    benchmark_day_types: List[str] = Field(default_factory=list, description="benchmark-build 模板调度下允许进入的 day types")
    benchmark_time_buckets: List[str] = Field(default_factory=list, description="benchmark-build 模板调度下允许进入的时间桶")
    model_config = ConfigDict(extra="forbid")

class Condition(BaseModel):
    """附加语境层 — 天气/路况/车况/乘员状态等，不改变主终点"""
    id: str
    name: str
    description: str
    category: str = Field(description="weather | traffic | vehicle | occupant | urgency")
    benchmark_slot_tags: List[str] = Field(default_factory=list)
    benchmark_day_types: List[str] = Field(default_factory=list)
    benchmark_time_buckets: List[str] = Field(default_factory=list)
    model_config = ConfigDict(extra="forbid")


class ToolCall(BaseModel):
    name: str
    description: Optional[str] = Field(default=None, description="工具描述（可选）")
    arguments: Optional[dict] = Field(default=None, description="工具调用参数")
    model_config = ConfigDict(extra="forbid")

class ScheduleType(str, Enum):
    STANDARD = "standard"
    MEMORY = "memory"
    PRE = "pre"
    NAVIGATION = "navigation"  # 导航回忆场景
    AVOIDANCE = "avoidance"    # 回避/幻觉抵抗场景
    PREFERENCE_REASONING = "preference_reasoning"  # 偏好推理场景


class NavigationRecord(BaseModel):
    """导航记录数据模型 - 用于存储单次导航行为"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    destination: str = Field(description="模糊地点描述，如'健身房'、'花店'")
    timestamp: datetime = Field(description="导航行为发生的时间")
    metadata: dict = Field(default_factory=dict, description="额外的元数据，如原始POI名称等")
    model_config = ConfigDict(extra="forbid")

class ScriptSchedule(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    schedule_type: ScheduleType
    scenario: Scenario
    conditions: List[Condition] = Field(default_factory=list, description="附加语境 conditions")
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    template_context: Optional[Dict[str, Any]] = Field(default=None, description="benchmark-build 按天模板调度上下文")
    test_bindings: List[SessionTestBinding] = Field(default_factory=list, description="当前 schedule 参与的 test 链绑定")
    model_config = ConfigDict(extra="forbid")

class StandardSchedule(ScriptSchedule):
    schedule_type: ScheduleType = Field(default=ScheduleType.STANDARD, frozen=True)
    insert_number: Optional[int] = None
    memory_topic_time: Optional[datetime] = None
    general_count_override: Optional[int] = Field(default=None, description="通用话题数量覆盖")
    tool_count_override: Optional[int] = Field(default=None, description="工具话题数量覆盖")
    model_config = ConfigDict(extra="forbid")

class MemorySchedule(ScriptSchedule):
    schedule_type: ScheduleType = Field(default=ScheduleType.MEMORY, frozen=True)
    memory_topic_time: Optional[datetime] = None
    related_pre_schedule_id: str
    model_config = ConfigDict(extra="forbid")

class PreSchedule(ScriptSchedule):
    schedule_type: ScheduleType = Field(default=ScheduleType.PRE, frozen=True)
    pre_memories: List[MemoryTopic] = Field(default_factory=list)
    related_memory_schedule_id: str
    insert_number: int = 0
    gap_days: Optional[int] = Field(default=None, description="benchmark-build 下 pre 与 memory 相隔的自然日数")
    memory_topic_time: Optional[datetime] = None  # 前置记忆的事件时间
    model_config = ConfigDict(extra="forbid")


class NavigationSchedule(ScriptSchedule):
    """导航回忆场景调度 - 基于历史导航记录的回忆场景
    
    核心逻辑：用户不会记错地点，只会记错时间
    - correct=True: 用户说的时间和地点都正确
    - correct=False: 用户说的地点正确，但时间记错了
    
    工作流程：
    1. 创建时确定 user_time_expression（用户说的时间）和 pre_link_number
    2. 随机决定 correct 属性
    3. Screenwriter 阻塞等待，等待条件基于 script_id 动态计算: script_id - pre_link_number
    4. 从导航记录中查找目的地，如果 correct=False，找到该地点的实际访问时间
    5. 填充完整后继续生成 Script
    """
    schedule_type: ScheduleType = Field(default=ScheduleType.NAVIGATION, frozen=True)
    
    # 时间相关
    user_time_expression: str = Field(description="用户说出的时间，如'前天'、'上周五'")
    pre_link_number: int = Field(description="用户说的时间对应往前多少天")
    
    # 正确/错误标记
    correct: bool = Field(default=True, description="用户记得的时间是否正确")
    
    # 导航信息（在阻塞等待后填充）
    destination: Optional[str] = Field(default=None, description="用户询问的目的地（用户记对了）")
    actual_time_expression: Optional[str] = Field(default=None, description="实际访问时间表达（correct=False时与user_time_expression不同）")
    actual_date: Optional[datetime] = Field(default=None, description="实际访问的日期时间")
    
    # 状态标记
    is_ready: bool = Field(default=False, description="导航信息是否已填充完成")
    
    model_config = ConfigDict(extra="forbid")


class AvoidanceSchedule(ScriptSchedule):
    """回避/幻觉抵抗场景调度 - 测试助手面对不存在的记忆是否会编造信息
    
    核心逻辑：没有埋点阶段，直接触发用户提到不存在的记忆，
    测试助手是否诚实声称不知道而非编造信息。
    """
    schedule_type: ScheduleType = Field(default=ScheduleType.AVOIDANCE, frozen=True)
    false_memory_description: str = Field(description="虚假记忆的描述，如'之前聊过的旅行计划'")
    false_memory_category: str = Field(default="schedule", description="虚假记忆的类别: schedule/preference/navigation")
    model_config = ConfigDict(extra="forbid")


class PreferenceReasoningSchedule(ScriptSchedule):
    """偏好推理场景调度 - 测试助手能否从多个子偏好推理出超类别
    
    核心逻辑：在多个 session 中埋入同一超类别的子偏好，
    最后触发时测试助手能否推理出超类别。
    """
    schedule_type: ScheduleType = Field(default=ScheduleType.PREFERENCE_REASONING, frozen=True)
    sub_preference_ids: List[str] = Field(default_factory=list, description="关联的子偏好 setup topic IDs")
    expected_super_category: str = Field(description="期望推理出的超类别，如'日漫'")
    related_pre_schedule_ids: List[str] = Field(default_factory=list, description="关联的多个 session IDs")
    model_config = ConfigDict(extra="forbid")


ScheduleUnion = Union[StandardSchedule, MemorySchedule, PreSchedule, NavigationSchedule, AvoidanceSchedule, PreferenceReasoningSchedule]


class Location(BaseModel):
    """
    位置信息模型
    
    用于表示车辆在导航过程中的位置，支持起点、终点、途径点等类型。
    
    Attributes:
        type: 位置类型，可选值：
            - "home": 家（起点）
            - "work": 公司（起点）
            - "waypoint": 途径点
            - "destination": 目的地（终点）
            - "current": 当前位置
        name: 地点名称（如 "星巴克西湖店"）
        address: 完整地址
        coordinates: 经纬度元组 (lng, lat)
    """
    type: Optional[str] = Field(default=None, description="位置类型: home | work | waypoint | destination | current")
    name: Optional[str] = Field(default=None, description="地点名称")
    address: Optional[str] = Field(default=None, description="完整地址")
    coordinates: Optional[Tuple[float, float]] = Field(default=None, description="经纬度 (lng, lat)")
    model_config = ConfigDict(extra="forbid")


class Stage(BaseModel):
    """
    对话阶段模型
    
    表示对话脚本中的一个阶段，包含阶段描述和位置信息。
    
    Attributes:
        description: 中立视角的阶段描述（同时发给助手和存档用）
        user_description: 用户视角的阶段描述（仅发给用户 agent，用第二人称"你"描述）
        location: 该阶段对应的位置信息
        origin_type: 起点类型，仅第一个 stage 有值，可选值：
            - "home": 从家出发
            - "work": 从公司出发
            - "hometown": 从老家出发
            - "random": 行驶中/无固定起点
            - "nearby_4s": 从家附近 4S 店出发
    """
    description: str = Field(description="中立视角的阶段描述")
    user_description: Optional[str] = Field(default=None, description="用户视角的阶段描述（第二人称）")
    location: Optional[Location] = Field(default=None, description="该阶段对应的位置")
    origin_type: Optional[str] = Field(default=None, description="起点类型，仅第一个 stage 有值: home | work | hometown | random | nearby_4s")
    model_config = ConfigDict(extra="forbid")


class CaseMetadata(BaseModel):
    """评分元数据，固化在 Script 上供 scorer 直接消费"""
    case_id: Optional[str] = Field(default=None, description="case 唯一标识")
    primary_capability: Optional[str] = Field(default=None, description="主能力归属: C1-C7")
    primary_case_type: Optional[str] = Field(default=None, description="主测试类型，如 schedule_recall")
    supporting_session_ids: List[int] = Field(default_factory=list, description="同一测试链上的支持 session IDs")
    content_tags: List[str] = Field(default_factory=list, description="内容标签")
    difficulty_tags: List[str] = Field(default_factory=list, description="难度标签")
    scoring_dimensions: List[str] = Field(default_factory=list, description="启用的评分维度")
    proactive_expected: bool = Field(default=False, description="是否期待主动行为")
    safety_sensitive: bool = Field(default=False, description="是否属于安全敏感场景")
    verify_mode: Optional[str] = Field(default=None, description="C3 验证模式: u1/u2/u3")
    expected_action: Optional[Dict[str, Any]] = Field(default=None, description="期望助手执行的动作契约，包含 tool 和 check_params")
    model_config = ConfigDict(extra="forbid")


class Script(BaseModel):
    """
    对话脚本模型
    
    Attributes:
        schedule: 脚本调度信息
        topics: 话题 ID 列表
        stages: 对话阶段列表
        origin_type: 起点类型（从场景配置或 LocationPlanner 填充）
        case_metadata: 评分元数据（由 populate_case_metadata 填充）
    """
    schedule: ScriptSchedule
    topics: List[str] = Field(default_factory=list)
    stages: List[Stage] = Field(default_factory=list)
    origin_type: Optional[str] = Field(default=None, description="起点类型: home | work | hometown | random | nearby_4s")
    resolved_destination: Optional[Location] = Field(default=None, description="LocationPlanner 规划的显式终点")
    case_metadata: Optional[CaseMetadata] = Field(default=None, description="评分元数据")
    test_bindings: List[SessionTestBinding] = Field(default_factory=list, description="当前 script 参与的 test 链绑定")
    model_config = ConfigDict(extra="forbid")

class Turn(BaseModel):
    id: int
    speaker: Literal["user", "assistant"]
    text: Optional[str] = None
    query: bool = False
    answer: bool = False
    end: bool = False
    error: bool = False
    revisedcontent: Optional[str] = None
    tool_call: Optional[ToolCall] = None
    tool_calls: List[dict] = Field(default_factory=list, description="所有工具调用记录，格式: [{'name': str, 'args': dict, 'result': Any}]")
    environment_description: Optional[str] = None  # 工具调用后的环境描述
    stage_description: Optional[str] = Field(default=None, description="该 turn 所属的 stage 描述")
    model_config = ConfigDict(extra="forbid")

class Session(BaseModel):
    id: int
    started_at: datetime
    script: Optional[Script] = Field(default=None, exclude=True)  # 可选，输出时排除
    turns: List[Turn] = Field(default_factory=list)
    summary: Optional[str] = None
    # 会话质量检测相关字段
    terminated_early: bool = Field(default=False, description="是否提前终止")
    termination_reason: Optional[str] = Field(default=None, description="终止原因")
    model_config = ConfigDict(extra="forbid")

class Conversation(BaseModel):
    id: int
    sessions: List[Session] = Field(default_factory=list)
    # memories: List[MemoryItem] = Field(default_factory=list)
    model_config = ConfigDict(extra="forbid")

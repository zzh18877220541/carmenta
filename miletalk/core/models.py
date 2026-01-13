# src/core/models.py
from datetime import datetime
from typing import Optional, List, Literal, Union
from enum import Enum
from pydantic import BaseModel, Field, ConfigDict
import uuid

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
    home_address: str = Field(description="家庭住址")
    work_address: Optional[str] = Field(default=None, description="工作地址")
    frequent_places: List[dict] = Field(default_factory=list, description="常去地点，格式: [{'name': '地点名', 'address': '地址'}]")
    
    # 偏好信息
    music_preference: Optional[str] = Field(default=None, description="音乐偏好")
    driving_style: Optional[str] = Field(default=None, description="驾驶风格")
    
    # 车辆信息
    car_model: Optional[str] = Field(default=None, description="车型")
    plate_number: Optional[str] = Field(default=None, description="车牌号")
    
    # 其他
    metadata: dict = Field(default_factory=dict, description="额外信息")
    model_config = ConfigDict(extra="forbid")

class TopicType(str, Enum):
    GENERAL = "general"
    TOOL_CALL = "tool_call"
    MEMORY = "memory"
    PREFERENCE_SETUP = "preference_setup"      # 建立偏好
    PREFERENCE_RECALL = "preference_recall"    # 应用偏好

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


class PreferenceTopic(Topic):
    """偏好建立话题 - 用于建立用户偏好"""
    topic_type: TopicType = Field(default=TopicType.PREFERENCE_SETUP, frozen=True)
    linked_recall_topic: List[PreferenceRecallTopic] = Field(
        default_factory=list,
        description="关联的偏好应用话题列表"
    )
    is_unlocked: bool = Field(default=False, description="是否已解锁（已建立偏好）")
    model_config = ConfigDict(extra="forbid")


TopicUnion = Union[Topic, MemoryTopic, ToolCallTopic, GeneralTopic, PreferenceTopic, PreferenceRecallTopic]

class Scenario(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    interval: int  # 以分钟为单位
    pre_memories: Optional[List[MemoryTopic]] = None
    requires_children: bool = Field(default=False, description="是否需要用户有子女才能使用此场景")
    is_navigation: bool = Field(default=False, description="是否为导航回忆场景")
    min_sessions_before: int = Field(default=0, description="最少需要多少个会话后才能被选取")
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
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    model_config = ConfigDict(extra="forbid")

class StandardSchedule(ScriptSchedule):
    schedule_type: ScheduleType = Field(default=ScheduleType.STANDARD, frozen=True)
    insert_number: Optional[int] = None
    memory_topic_time: Optional[datetime] = None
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
    insert_number: int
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


ScheduleUnion = Union[StandardSchedule, MemorySchedule, PreSchedule, NavigationSchedule]

class Script(BaseModel):
    schedule: ScriptSchedule
    topics: List[str] = Field(default_factory=list)
    stages: List[str] = Field(default_factory=list)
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
    model_config = ConfigDict(extra="forbid")

class Session(BaseModel):
    id: int
    started_at: datetime
    script: Optional[Script] = Field(default=None, exclude=True)  # 可选，输出时排除
    turns: List[Turn] = Field(default_factory=list)
    summary: Optional[str] = None
    model_config = ConfigDict(extra="forbid")

class Conversation(BaseModel):
    id: int
    sessions: List[Session] = Field(default_factory=list)
    # memories: List[MemoryItem] = Field(default_factory=list)
    model_config = ConfigDict(extra="forbid")
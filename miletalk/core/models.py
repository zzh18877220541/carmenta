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

TopicUnion = Union[Topic, MemoryTopic, ToolCallTopic, GeneralTopic]

class Scenario(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    interval: int  # 以分钟为单位
    pre_memories: Optional[List[MemoryTopic]] = None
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

ScheduleUnion = Union[StandardSchedule, MemorySchedule, PreSchedule]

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
    model_config = ConfigDict(extra="forbid")

class Session(BaseModel):
    id: int
    started_at: datetime
    script: Script = Field(exclude=True) # 不需要输出
    turns: List[Turn] = Field(default_factory=list)
    summary: Optional[str] = None
    model_config = ConfigDict(extra="forbid")

class Conversation(BaseModel):
    id: int
    sessions: List[Session] = Field(default_factory=list)
    # memories: List[MemoryItem] = Field(default_factory=list)
    model_config = ConfigDict(extra="forbid")
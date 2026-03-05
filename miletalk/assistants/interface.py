# miletalk/assistants/interface.py
"""
助手抽象接口 - 所有被评估助手系统的统一接口

设计原则：
1. 最小化接口：只定义必要的方法
2. 类型安全：使用 dataclass 定义输入输出
3. 可扩展性：通过 metadata 支持额外信息
"""

from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
from dataclasses import dataclass, field
from datetime import datetime

from miletalk.core.models import Turn, Memory, ToolCall, UserProfile


@dataclass
class AssistantContext:
    """
    助手上下文 - 评估框架传递给助手的所有信息
    
    这是评估框架与助手之间的数据契约，
    包含助手生成回复所需的全部上下文信息。
    """
    # ========== 场景信息 ==========
    scenario: Dict[str, Any] = field(default_factory=dict)
    """场景信息，包含 name 和 description"""
    
    current_stage: str = ""
    """当前阶段描述"""
    
    stage_index: int = 0
    """当前阶段索引（从 0 开始）"""
    
    total_stages: int = 1
    """总阶段数"""
    
    # ========== 时间信息 ==========
    current_time: Optional[datetime] = None
    """当前时间（用于工具调用和时间相关判断）"""
    
    end_time: Optional[datetime] = None
    """会话结束时间"""
    
    # ========== 对话历史 ==========
    turns: List[Turn] = field(default_factory=list)
    """当前会话的对话历史"""
    
    # ========== 记忆信息 ==========
    memories: List[Memory] = field(default_factory=list)
    """所有记忆（仅对 Carmenta 和 SuperMate 有意义）"""
    
    recalled_memories: List[Memory] = field(default_factory=list)
    """召回的相关记忆（由评估框架的 recaller 生成）"""
    
    # ========== 记忆召回提示 ==========
    needs_user_info: bool = False
    """是否需要向用户询问信息"""
    
    missing_info: str = ""
    """缺失的信息描述"""
    
    has_reminder: bool = False
    """是否有需要提醒的记忆"""
    
    reminder_content: str = ""
    """需要提醒的内容"""
    
    # ========== 用户档案 ==========
    user_profile: Optional[UserProfile] = None
    """用户档案（可选，用于个性化）"""
    
    # ========== 调度信息 ==========
    schedule_type: str = "standard"
    """调度类型: standard, memory, pre, navigation"""
    
    # ========== 位置信息 ==========
    current_location: Optional[Dict[str, Any]] = None
    """当前位置 {"name": "xx", "coordinates": [lng, lat]}，供外部助手初始化导航状态"""
    
    # ========== 扩展字段 ==========
    metadata: Dict[str, Any] = field(default_factory=dict)
    """额外的元数据（用于特定助手类型）"""


@dataclass
class AssistantResponse:
    """
    助手响应 - 助手返回给评估框架的结果
    
    这是助手返回的标准化响应，
    评估框架基于此进行后续处理和评估。
    """
    # ========== 必需字段 ==========
    text: str = ""
    """助手回复文本"""
    
    # ========== 工具调用记录 ==========
    tool_calls: List[Dict[str, Any]] = field(default_factory=list)
    """
    所有工具调用记录，格式:
    [{'name': str, 'args': dict, 'result': Any}]
    用于评估助手的工具使用情况
    """
    
    primary_tool_call: Optional[ToolCall] = None
    """
    主要工具调用（如 start_navigation）
    用于记录导航等关键行为
    """
    
    # ========== 记忆操作 ==========
    memory_operations: Optional[List[Dict]] = None
    """
    记忆增删改操作（仅 Carmenta 和 SuperMate 返回）
    格式: [{'type': 'add'|'update'|'delete', ...}]
    """
    
    # ========== 导航操作 ==========
    navigation_destination: Optional[str] = None
    """如果触发了导航，记录目的地"""
    
    navigation_tool_results: List[Dict] = field(default_factory=list)
    """导航相关工具的调用结果（用于 answer_checker）"""
    
    # ========== 元数据 ==========
    metadata: Dict[str, Any] = field(default_factory=dict)
    """额外的元数据（用于调试和分析）"""


class AssistantInterface(ABC):
    """
    助手抽象接口
    
    所有被评估的助手系统都必须实现此接口。
    这是评估框架与助手之间的唯一契约。
    
    实现类型：
    - Carmenta: 自研白盒助手，完全可控
    - EverMemOS: 专用记忆系统，黑盒 API
    - SuperMate: 通用记忆系统，使用我们的工具
    """
    
    @abstractmethod
    def respond(
        self,
        user_input: str,
        context: AssistantContext,
        callbacks: list = None,
        formatter = None,
    ) -> AssistantResponse:
        """
        生成助手回复
        
        这是助手的核心方法，接收用户输入和上下文，
        返回标准化的响应。
        
        Args:
            user_input: 用户输入文本
            context: 助手上下文（场景、历史、记忆等）
            callbacks: LangChain 回调（用于日志记录）
            formatter: 输出格式化器（用于控制台输出）
        
        Returns:
            AssistantResponse 包含回复文本、工具调用记录等
        """
        pass
    
    @property
    @abstractmethod
    def assistant_type(self) -> str:
        """
        助手类型标识
        
        Returns:
            'carmenta' | 'evermemos' | 'supermate'
        """
        pass
    
    @property
    def supports_memory_operations(self) -> bool:
        """
        是否支持返回记忆操作
        
        - Carmenta: True（内置记忆管理）
        - EverMemOS: False（黑盒，无法获取）
        - SuperMate: True（使用我们的工具）
        
        Returns:
            bool
        """
        return True
    
    @property
    def has_internal_tools(self) -> bool:
        """
        是否有内部工具系统
        
        - Carmenta: False（使用我们的工具）
        - EverMemOS: True（有自己的工具系统）
        - SuperMate: False（使用我们的工具）
        
        Returns:
            bool
        """
        return False
    
    @property
    def has_internal_memory(self) -> bool:
        """
        是否有内部记忆管理
        
        - Carmenta: True（内置 manager/recaller）
        - EverMemOS: True（有自己的记忆系统）
        - SuperMate: False（依赖外部记忆管理）
        
        Returns:
            bool
        """
        return False
    
    @property
    def supports_memory_snapshot(self) -> bool:
        """是否支持记忆快照（导出/导入），用于 Bad Case 重放"""
        return False
    
    def export_memories(self, user_id: str = "miletalk_eval") -> List[Dict[str, Any]]:
        """
        导出当前所有记忆（用于快照）
        
        默认返回空列表。外部助手（mem0, Letta 等）应覆盖此方法，
        通过 API 获取助手当前的全部记忆状态。
        
        Returns:
            记忆条目列表，格式由各助手自行定义
        """
        return []
    
    def import_memories(self, memories: List[Dict[str, Any]], user_id: str = "miletalk_eval") -> bool:
        """
        导入记忆（用于恢复快照）
        
        会先清空现有记忆，再写入传入的记忆条目。
        
        Returns:
            是否成功
        """
        return False
    
    def initialize(self, **kwargs) -> None:
        """
        初始化助手（可选）
        
        某些助手可能需要在首次使用前进行初始化，
        例如建立 API 连接、加载模型等。
        
        Args:
            **kwargs: 初始化参数
        """
        pass
    
    def cleanup(self) -> None:
        """
        清理资源（可选）
        
        在助手不再使用时调用，
        用于释放资源、关闭连接等。
        """
        pass

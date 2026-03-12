# miletalk/utils/checkpoint.py
"""
Checkpoint 模块 - 状态保存与恢复

用途：
    - 保存 Pipeline 中间状态
    - 从 checkpoint 恢复继续执行
    - 支持调试长时间运行的 Pipeline（如导航功能需要 7+ 会话）

使用方式：
    # 保存
    checkpoint_manager.save(state, output_dir / "checkpoint.json")
    
    # 恢复
    state = checkpoint_manager.load(output_dir / "checkpoint.json")
"""
import json
import threading
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field, asdict


# ============================================================
# 状态数据结构
# ============================================================

@dataclass
class PipelineState:
    """
    可序列化的 Pipeline 状态
    
    包含恢复 Pipeline 所需的所有状态信息
    """
    # ===== 用户档案 =====
    user_profile: Dict[str, Any] = field(default_factory=dict)
    
    # ===== 对话状态 =====
    conversation: Dict[str, Any] = field(default_factory=dict)  # 已完成的会话
    sessions_completed: int = 0                                  # 已完成会话数
    history_scripts_ready: int = 0                               # 已物化脚本数（供 navigation recall 等待）

    # ===== 记忆状态 =====
    memories: List[Dict[str, Any]] = field(default_factory=list)

    # ===== 导航状态 =====
    navigation_records: List[Dict[str, Any]] = field(default_factory=list)
    canonical_navigation_facts: List[Dict[str, Any]] = field(default_factory=list)
    """从已物化脚本提取的 canonical nav facts，格式同 WorkloadBundle.navigation_facts"""
    
    # ===== 答案预存状态 =====
    answers: Dict[str, Any] = field(default_factory=dict)
    answer_specs: List[Dict[str, Any]] = field(default_factory=list)
    """CompiledAnswerSpec 序列化列表（benchmark canonical truth model）"""

    # ===== 话题管理器运行态 =====
    preference_manager_state: Dict[str, Any] = field(default_factory=dict)
    procedural_manager_state: Dict[str, Any] = field(default_factory=dict)
    
    # ===== 调度状态 =====
    # 注：调度队列不保存，恢复时重新生成（用户要求）
    total_groups: int = 0                   # 总组数
    groups_started: int = 0                 # 已开始的组数
    
    # ===== 配置参数 =====
    config: Dict[str, Any] = field(default_factory=dict)
    
    # ===== 脚本存档（Bad Case 重放） =====
    scripts: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    """session_id(str) -> Script JSON，用于回溯时重建 SessionContext"""

    # ===== 显式测试链运行态 =====
    test_cases: List[Dict[str, Any]] = field(default_factory=list)
    
    # ===== 外部助手记忆快照索引 =====
    memory_snapshots_index: Dict[str, str] = field(default_factory=dict)
    """'s{S}_t{T}' -> 快照文件相对路径"""
    
    # ===== 会话内暂停/恢复位置 =====
    current_session_id: Optional[int] = None
    current_turn_id: Optional[int] = None
    current_script: Optional[Dict[str, Any]] = None
    
    # ===== 元信息 =====
    created_at: str = ""
    updated_at: str = ""
    version: str = "2.0"
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "PipelineState":
        """从字典创建（兼容旧版 checkpoint）"""
        import dataclasses
        known_fields = {f.name for f in dataclasses.fields(cls)}
        filtered = {k: v for k, v in data.items() if k in known_fields}
        return cls(**filtered)


# ============================================================
# Checkpoint 管理器
# ============================================================

class CheckpointManager:
    """
    Checkpoint 管理器
    
    提供状态保存、恢复和自动检查点功能
    """
    
    def __init__(self, auto_save_interval: int = 5):
        """
        初始化
        
        Args:
            auto_save_interval: 自动保存间隔（每 N 个会话保存一次）
        """
        self.auto_save_interval = auto_save_interval
        self._lock = threading.Lock()
        self._current_state: Optional[PipelineState] = None
        self._checkpoint_path: Optional[Path] = None
    
    # ===== 核心功能 =====
    
    def save(self, state: PipelineState, path: Path) -> Path:
        """
        保存状态到文件
        
        Args:
            state: Pipeline 状态
            path: 保存路径
            
        Returns:
            保存的文件路径
        """
        path = Path(path)
        
        # 更新时间戳
        state.updated_at = datetime.now().isoformat()
        if not state.created_at:
            state.created_at = state.updated_at
        
        # 原子写入（先写临时文件再重命名）
        temp_path = path.with_suffix(".tmp")
        with open(temp_path, 'w', encoding='utf-8') as f:
            json.dump(state.to_dict(), f, ensure_ascii=False, indent=2)
        temp_path.rename(path)
        
        return path
    
    def load(self, path: Path) -> PipelineState:
        """
        从文件恢复状态
        
        Args:
            path: checkpoint 文件路径
            
        Returns:
            恢复的 PipelineState
        """
        path = Path(path)
        
        if not path.exists():
            raise FileNotFoundError(f"Checkpoint 文件不存在: {path}")
        
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        return PipelineState.from_dict(data)
    
    def exists(self, path: Path) -> bool:
        """检查 checkpoint 是否存在"""
        return Path(path).exists()
    
    # ===== 自动保存 =====
    
    def setup_auto_save(self, checkpoint_path: Path, initial_state: Optional[PipelineState] = None):
        """
        设置自动保存路径
        
        Args:
            checkpoint_path: checkpoint 文件路径
            initial_state: 初始状态（从 checkpoint 恢复时传入）
        """
        self._checkpoint_path = Path(checkpoint_path)
        # 如果提供了初始状态（从恢复），使用它；否则创建空状态
        self._current_state = initial_state if initial_state is not None else PipelineState()
    
    def update_state(
        self,
        user_profile: Dict[str, Any] = None,
        conversation: Dict[str, Any] = None,
        sessions_completed: int = None,
        history_scripts_ready: int = None,
        memories: List[Dict[str, Any]] = None,
        navigation_records: List[Dict[str, Any]] = None,
        canonical_navigation_facts: List[Dict[str, Any]] = None,
        answers: Dict[str, Any] = None,
        preference_manager_state: Dict[str, Any] = None,
        procedural_manager_state: Dict[str, Any] = None,
        total_groups: int = None,
        groups_started: int = None,
        config: Dict[str, Any] = None,
        scripts: Dict[str, Dict[str, Any]] = None,
        test_cases: List[Dict[str, Any]] = None,
        memory_snapshots_index: Dict[str, str] = None,
        current_session_id: int = None,
        current_turn_id: int = None,
        current_script: Dict[str, Any] = None,
    ):
        """
        更新当前状态（增量更新）
        
        只更新传入的非 None 字段
        """
        if self._current_state is None:
            return
        
        with self._lock:
            if user_profile is not None:
                self._current_state.user_profile = user_profile
            if conversation is not None:
                self._current_state.conversation = conversation
            if sessions_completed is not None:
                self._current_state.sessions_completed = sessions_completed
            if history_scripts_ready is not None:
                self._current_state.history_scripts_ready = history_scripts_ready
            if memories is not None:
                self._current_state.memories = memories
            if navigation_records is not None:
                self._current_state.navigation_records = navigation_records
            if canonical_navigation_facts is not None:
                self._current_state.canonical_navigation_facts = canonical_navigation_facts
            if answers is not None:
                self._current_state.answers = answers
            if preference_manager_state is not None:
                self._current_state.preference_manager_state = preference_manager_state
            if procedural_manager_state is not None:
                self._current_state.procedural_manager_state = procedural_manager_state
            if total_groups is not None:
                self._current_state.total_groups = total_groups
            if groups_started is not None:
                self._current_state.groups_started = groups_started
            if config is not None:
                self._current_state.config = config
            if scripts is not None:
                self._current_state.scripts = scripts
            if test_cases is not None:
                self._current_state.test_cases = test_cases
            if memory_snapshots_index is not None:
                self._current_state.memory_snapshots_index = memory_snapshots_index
            if current_session_id is not None:
                self._current_state.current_session_id = current_session_id
            if current_turn_id is not None:
                self._current_state.current_turn_id = current_turn_id
            if current_script is not None:
                self._current_state.current_script = current_script

    def replace_state(self, state: PipelineState) -> None:
        """使用完整快照替换当前状态。"""
        with self._lock:
            self._current_state = state
    
    def maybe_auto_save(self, sessions_completed: int) -> bool:
        """
        如果满足条件则自动保存
        
        Args:
            sessions_completed: 当前已完成的会话数
            
        Returns:
            是否执行了保存
        """
        if self._current_state is None or self._checkpoint_path is None:
            return False
        
        if sessions_completed > 0 and sessions_completed % self.auto_save_interval == 0:
            with self._lock:
                self._current_state.sessions_completed = sessions_completed
                self.save(self._current_state, self._checkpoint_path)
                print(f"💾 [Checkpoint] 自动保存: 已完成 {sessions_completed} 个会话")
            return True
        
        return False
    
    def get_current_state(self) -> Optional[PipelineState]:
        """获取当前状态（线程安全）"""
        with self._lock:
            return self._current_state


# ============================================================
# 状态提取工具函数
# ============================================================

def snapshot_pipeline_state(
    user_profile,
    conversation,
    memory_tools,
    navigation_tools,
    sessions_completed: int,
    total_groups: int,
    groups_started: int,
    config: Dict[str, Any],
    answers: Dict[str, Any] = None,
    preference_manager_state: Dict[str, Any] = None,
    procedural_manager_state: Dict[str, Any] = None,
    scripts: Dict[str, Dict[str, Any]] = None,
    test_cases: List[Any] = None,
    memory_snapshots_index: Dict[str, str] = None,
    current_session_id: int = None,
    current_turn_id: int = None,
    current_script=None,
    history_scripts_ready: int = 0,
    canonical_navigation_facts: List[Dict[str, Any]] = None,
    answer_specs: List[Dict[str, Any]] = None,
) -> PipelineState:
    """
    从 Pipeline 运行时对象提取完整快照
    
    Args:
        user_profile: UserProfile 对象
        conversation: Conversation 对象
        memory_tools: MemoryTools 实例
        navigation_tools: NavigationTools 实例
        sessions_completed: 已完成会话数
        total_groups: 总组数
        groups_started: 已开始的组数
        config: 配置参数
        scripts: session_id(str) -> Script JSON
        test_cases: 显式 test case 运行态
        memory_snapshots_index: 记忆快照索引
        current_session_id: 暂停时的 session id
        current_turn_id: 暂停时的 turn id
        current_script: 暂停时的 Script 对象或字典
        
    Returns:
        PipelineState 对象
    """
    # 序列化 user_profile
    user_profile_dict = _serialize_modelish(user_profile, default={})
    
    # 序列化 conversation
    conversation_dict = _serialize_modelish(conversation, default={})
    
    # 提取 memories
    memories_list = []
    if memory_tools is not None:
        memories_list = [m.model_dump(mode="json") for m in memory_tools._memories.values()]
    
    # 提取 navigation_records
    navigation_list = []
    if navigation_tools is not None:
        navigation_list = [r.model_dump(mode="json") for r in navigation_tools._records.values()]
    
    # 序列化 current_script
    current_script_dict = _serialize_modelish(
        current_script,
        default=None,
        serialize_as_any=True,
    )
    test_case_list = []
    for test_case in (test_cases or []):
        serialized = _serialize_modelish(test_case, default=None, serialize_as_any=True)
        if serialized is not None:
            test_case_list.append(serialized)
    
    return PipelineState(
        user_profile=user_profile_dict,
        conversation=conversation_dict,
        sessions_completed=sessions_completed,
        history_scripts_ready=history_scripts_ready,
        memories=memories_list,
        navigation_records=navigation_list,
        canonical_navigation_facts=canonical_navigation_facts or [],
        answers=answers or {},
        answer_specs=answer_specs or [],
        preference_manager_state=preference_manager_state or {},
        procedural_manager_state=procedural_manager_state or {},
        total_groups=total_groups,
        groups_started=groups_started,
        config=config,
        scripts=scripts or {},
        test_cases=test_case_list,
        memory_snapshots_index=memory_snapshots_index or {},
        current_session_id=current_session_id,
        current_turn_id=current_turn_id,
        current_script=current_script_dict,
    )


def _serialize_modelish(value: Any, default: Any = None, *, serialize_as_any: bool = False):
    if value is None:
        return default
    if isinstance(value, dict):
        return value
    model_dump = getattr(value, "model_dump", None)
    if callable(model_dump):
        kwargs = {"mode": "json"}
        if serialize_as_any:
            kwargs["serialize_as_any"] = True
        return model_dump(**kwargs)
    return default


def extract_state_from_pipeline(
    user_profile,
    conversation,
    memory_tools,
    navigation_tools,
    sessions_completed: int,
    total_groups: int,
    groups_started: int,
    config: Dict[str, Any],
    answers: Dict[str, Any] = None,
    preference_manager_state: Dict[str, Any] = None,
    procedural_manager_state: Dict[str, Any] = None,
    scripts: Dict[str, Dict[str, Any]] = None,
    test_cases: List[Any] = None,
    memory_snapshots_index: Dict[str, str] = None,
    current_session_id: int = None,
    current_turn_id: int = None,
    current_script=None,
    history_scripts_ready: int = 0,
    canonical_navigation_facts: List[Dict[str, Any]] = None,
    answer_specs: List[Dict[str, Any]] = None,
) -> PipelineState:
    """向后兼容别名，统一委托给 snapshot_pipeline_state。"""
    return snapshot_pipeline_state(
        user_profile=user_profile,
        conversation=conversation,
        memory_tools=memory_tools,
        navigation_tools=navigation_tools,
        sessions_completed=sessions_completed,
        total_groups=total_groups,
        groups_started=groups_started,
        config=config,
        answers=answers,
        preference_manager_state=preference_manager_state,
        procedural_manager_state=procedural_manager_state,
        scripts=scripts,
        test_cases=test_cases,
        memory_snapshots_index=memory_snapshots_index,
        current_session_id=current_session_id,
        current_turn_id=current_turn_id,
        current_script=current_script,
        history_scripts_ready=history_scripts_ready,
        canonical_navigation_facts=canonical_navigation_facts,
        answer_specs=answer_specs,
    )


def restore_pipeline_from_state(
    state: PipelineState,
    memory_file_path: Optional[str] = None,
    navigation_file_path: Optional[str] = None,
    answer_store=None,
    memory_tools=None,
    navigation_tools=None,
):
    """
    从状态恢复 Pipeline 对象
    
    Args:
        state: PipelineState 对象
        memory_file_path: 记忆文件路径
        navigation_file_path: 导航记录文件路径
        answer_store: AnswerStore 实例（可选，用于恢复预存答案）
        memory_tools: 已存在的 MemoryTools 实例（可选，提供时原地恢复）
        navigation_tools: 已存在的 NavigationTools 实例（可选，提供时原地恢复）
        
    Returns:
        元组 (user_profile, conversation, memory_tools, navigation_tools)
    """
    from miletalk.core.models import UserProfile, Conversation, Memory
    from miletalk.core.memorytools import MemoryTools
    from miletalk.core.navigationtools import NavigationTools, NavigationRecord
    
    # 恢复 user_profile
    user_profile = None
    if state.user_profile:
        user_profile = UserProfile.model_validate(state.user_profile)
    
    # 恢复 conversation
    conversation = Conversation(id=1, sessions=[])
    if state.conversation:
        conversation = Conversation.model_validate(state.conversation)
    
    # 恢复 memory_tools
    if memory_tools is None and memory_file_path:
        memory_tools = MemoryTools(memory_file_path)
    if memory_tools is not None:
        memory_tools.clear_all_memories()
        for mem_dict in state.memories:
            memory = Memory.model_validate(mem_dict)
            memory_tools._memories[memory.id] = memory
        memory_tools.save_memories()
    
    # 恢复 navigation_tools
    if navigation_tools is None and navigation_file_path:
        navigation_tools = NavigationTools(navigation_file_path)
    if navigation_tools is not None:
        navigation_tools._records.clear()
        for nav_dict in state.navigation_records:
            record = NavigationRecord.model_validate(nav_dict)
            navigation_tools._records[record.id] = record
        navigation_tools.save_records()
    
    # 恢复 answer_store
    if answer_store is not None and state.answers:
        answer_store.clear_all()
        answer_store.restore_from_dict(state.answers)

    if state.preference_manager_state:
        from miletalk.evaluation.testchain.topic_lifecycle import get_preference_topic_manager
        get_preference_topic_manager().restore_runtime_state(state.preference_manager_state)

    if state.procedural_manager_state:
        from miletalk.evaluation.testchain.topic_lifecycle import get_procedural_topic_manager
        get_procedural_topic_manager().restore_runtime_state(state.procedural_manager_state)
    
    return user_profile, conversation, memory_tools, navigation_tools


# ============================================================
# 全局单例（可选）
# ============================================================

_checkpoint_manager: Optional[CheckpointManager] = None


def get_checkpoint_manager() -> CheckpointManager:
    """获取 CheckpointManager 单例"""
    global _checkpoint_manager
    if _checkpoint_manager is None:
        _checkpoint_manager = CheckpointManager()
    return _checkpoint_manager


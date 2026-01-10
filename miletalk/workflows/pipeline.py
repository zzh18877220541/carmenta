"""
并行流水线 - 对话生成核心模块

架构概述：
- Producer-Consumer 模式：脚本生成与对话生成并行
- 支持 checkpoint 断点恢复
- 集成 answer_checker 和 reviewer 智能体
- 支持记忆管理和导航记录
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
from typing import List, Dict, Any, Optional, Tuple, Callable

from miletalk.agents.screenwriter import screenwriter
from miletalk.agents.director import director
from miletalk.agents.assistant import assistant
from miletalk.agents.user import user
from miletalk.agents.manager import memagent
from miletalk.agents.recaller import recaller
from miletalk.agents.profile_generator import profile_generator
from miletalk.agents.answer_checker import answer_checker
from miletalk.agents.reviewer import reviewer
from miletalk.resgistry import SCENARIOS, TOPICS, TOOL_TOPICS
from miletalk.workflows.scheduler import script_schedule_factory
from miletalk.core.models import (
    Script, ToolCall, Session, Conversation, UserProfile, Turn,
    ScheduleType, NavigationSchedule
)
from miletalk.core.memorytools import MemoryTools
from miletalk.core.navigationtools import NavigationTools
from miletalk.presentation.output_manager import OutputManager, PromptLoggingCallbackFactory
from miletalk.utils.checkpoint import (
    CheckpointManager, PipelineState,
    extract_state_from_pipeline, restore_pipeline_from_state
)
from miletalk.presentation.formatters.console import ConsoleOutputFormatter


# =================================================
# = ANSI 颜色代码
# =================================================
RESET = "\033[0m"
COLOR_USER = "\033[96m"        # 青色 - 用户
COLOR_ASSISTANT = "\033[92m"   # 绿色 - 助手
COLOR_SESSION = "\033[95m"     # 紫色 - 会话标题
COLOR_TURN = "\033[94m"        # 蓝色 - 轮次标记
COLOR_DETAIL = "\033[90m"      # 灰色 - 详细信息
COLOR_TOOL = "\033[93m"        # 黄色 - 工具调用
COLOR_FLAG = "\033[33m"        # 橙黄色 - 标记
COLOR_MEMORY = "\033[35m"      # 紫色 - 记忆操作
COLOR_STAGE = "\033[36m"       # 青色 - 阶段信息
COLOR_WARNING = "\033[93m"     # 黄色 - 警告
COLOR_ERROR = "\033[91m"       # 红色 - 错误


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
# = 导航同步状态
# =================================================

@dataclass
class NavigationSyncState:
    """导航调度的同步状态，用于跨线程通信"""
    navigation_tools: Optional[NavigationTools] = None
    completed_sessions: Dict[int, Session] = None  # session_id -> Session
    lock: threading.Lock = None
    
    def __post_init__(self):
        if self.completed_sessions is None:
            self.completed_sessions = {}
        if self.lock is None:
            self.lock = threading.Lock()
    
    def add_completed_session(self, session_id: int, session: Session):
        """添加已完成的会话"""
        with self.lock:
            self.completed_sessions[session_id] = session
    
    def get_session(self, session_id: int) -> Optional[Session]:
        """获取已完成的会话"""
        with self.lock:
            return self.completed_sessions.get(session_id)
    
    def wait_for_session(self, target_session_id: int, timeout: float = 300) -> Optional[Session]:
        """等待指定会话完成"""
        import time
        start_time = time.time()
        while time.time() - start_time < timeout:
            session = self.get_session(target_session_id)
            if session is not None:
                return session
            time.sleep(0.5)
        return None


# =================================================
# = 辅助函数
# =================================================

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
    enable_console: bool = True,
    callbacks: list = None,
) -> None:
    """处理单轮对话的记忆管理"""
    try:
        current_memories = list(memory_tools._memories.values())
        
        if enable_console:
            print(f"      🧠 [记忆管理] 分析对话...")
            print(f"        用户: {(user_turn.text or '')[:80]}...")
            print(f"        助手: {(assistant_turn.text or '')[:80]}...")
            print(f"        当前记忆数: {len(current_memories)}")
        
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
        
        if enable_console:
            output_str = json.dumps(manager_output, ensure_ascii=False, indent=0) if isinstance(manager_output, dict) else str(manager_output)
            print(f"      🧠 [记忆管理] 管理器输出:\n        {output_str[:500]}")
        
        # 执行记忆操作
        operations = manager_output.get("operations", []) if isinstance(manager_output, dict) else []
        success, failure, details = memory_tools.execute_operations(operations, reference_date=timestamp)
        
        if enable_console:
            print(f"      🧠 [记忆管理] 执行结果: {len(details)} 个操作 (成功: {success}, 失败: {failure})")
            for detail in details:
                action = detail.get('action', 'unknown')
                if action == 'add':
                    print(f"        ✓ 添加记忆: {detail.get('content', '')[:60]} ({detail.get('retention_type', '')})")
                    print(f"          原因: {detail.get('reason', '')[:80]}")
                elif action == 'update':
                    print(f"        ✓ 更新记忆: {detail.get('memory_id', '')[:20]} - {detail.get('content', '')[:40]}...")
                    print(f"          原因: {detail.get('reason', '')[:80]}")
                elif action == 'delete':
                    print(f"        ✓ 删除记忆: {detail.get('memory_id', '')}")
                    print(f"          原因: {detail.get('reason', '')[:80]}")
                elif action == 'noop':
                    print(f"        - 无操作: {detail.get('reason', '')[:100]}")
                elif action == 'error':
                    print(f"        ✗ 错误: {detail.get('error', '')}")
        
    except Exception as e:
        if enable_console:
            print(f"      ⚠️ [记忆管理] 处理失败: {e}")
        traceback.print_exc()


def generate_session_from_script(
    script: Script,
    session_id: int,
    tools: List[ToolCall],
    memory_tools: Optional[MemoryTools],
    navigation_tools: Optional[NavigationTools],
    user_profile: UserProfile,
    callback_factory: Optional[PromptLoggingCallbackFactory],
    enable_console: bool = True,
    enable_navigation_recording: bool = True,
) -> Session:
    """从脚本生成会话"""
    
    schedule = script.schedule
    scenario = schedule.scenario
    scenario_name = scenario.name if scenario else "未知场景"
    start_time = getattr(schedule, "start_time", None)
    end_time = getattr(schedule, "end_time", None)
    schedule_type = schedule.schedule_type.value
    
    if enable_console:
        print(f"\n{'='*60}")
        print(f"  📋 会话 {session_id}: {scenario_name}")
        print(f"  ⏰ 时间: {start_time} → {end_time}" if start_time else "")
        print(f"  📝 类型: {schedule_type}")
        print(f"{'='*60}")
    
    # 创建会话对象
    session = Session(
        id=session_id,
        started_at=start_time,
        script=script,
        turns=[]
    )
    
    # 获取场景信息
    scenario_info = {
        "name": scenario.name,
        "description": scenario.description or "",
    }
    
    # 获取前置记忆信息
    pre_memories = []
    memory_topic = ""
    if hasattr(schedule, 'pre_memories') and schedule.pre_memories:
        pre_memories = [{"name": m.name, "description": m.description} for m in schedule.pre_memories]
    if schedule_type == "memory" and scenario.pre_memories:
        memory_topic = ", ".join([m.description for m in scenario.pre_memories])
    
    # 构建导航上下文（如果是导航场景）
    navigation_context = ""
    if schedule_type == "navigation" and isinstance(schedule, NavigationSchedule):
        navigation_context = f"""
目的地: {schedule.destination or '未知'}
用户说的时间: {schedule.user_time_expression}
用户记忆是否正确: {'是' if schedule.correct else '否'}
"""
        if not schedule.correct:
            navigation_context += f"实际时间: {schedule.actual_time_expression}\n"
    
    # 对话生成循环
    turn_id = 1
    stage_start_turn_index = 0
    prev_user_turn = None
    prev_assistant_turn = None
    
    while True:
        # 获取当前记忆
        memories = list(memory_tools._memories.values()) if memory_tools else []
        
        # 获取当前阶段
        current_stage, stage_index = director.get_current_stage(script)
        
        # 创建 callbacks
        user_callbacks = [callback_factory.create("user", session_id=session_id, turn_id=turn_id)] if callback_factory and callback_factory.enabled else None
        assistant_callbacks = [callback_factory.create("assistant", session_id=session_id, turn_id=turn_id)] if callback_factory and callback_factory.enabled else None
        recaller_callbacks = [callback_factory.create("recaller", session_id=session_id, turn_id=turn_id)] if callback_factory and callback_factory.enabled else None
        director_callbacks = [callback_factory.create("director", session_id=session_id, turn_id=turn_id)] if callback_factory and callback_factory.enabled else None
        manager_callbacks = [callback_factory.create("manager", session_id=session_id, turn_id=turn_id)] if callback_factory and callback_factory.enabled else None
        answer_checker_callbacks = [callback_factory.create("answer_checker", session_id=session_id, turn_id=turn_id)] if callback_factory and callback_factory.enabled else None
        
        # 生成用户轮次
        if enable_console:
            print(f"{COLOR_USER}👤 [{datetime.now().strftime('%H:%M:%S')}] 用户演绎阶段 [{stage_index + 1}/{len(script.stages)}]: \"{current_stage[:60]}...\"{RESET}")
        
        user_turn = user.generate_turn(
            script, session, memories, user_profile, turn_id,
            current_stage=current_stage,
            stage_index=stage_index,
            start_time=start_time,
            end_time=end_time,
            scenario=scenario_info,
            schedule_type=schedule_type,
            memory_topic_time=getattr(schedule, 'memory_topic_time', None),
            pre_memories=pre_memories,
            callbacks=user_callbacks
        )
        session.turns.append(user_turn)
        
        if enable_console:
            print(f"\n  {COLOR_USER}[👤 用户] Turn {turn_id}{RESET}")
            print(f"    {COLOR_USER}{user_turn.text}{RESET}")
        
        # 回忆检索
        relevant_memories, needs_user_info, missing_info, has_reminder = recaller.recall(
            user_text=user_turn.text or "",
            current_stage=current_stage,
            memories=memories,
            conversation_history=session.turns,
            current_time=start_time or datetime.now(),
            callbacks=recaller_callbacks
        )
        
        if enable_console and relevant_memories:
            print(f"{COLOR_MEMORY}🧠 [{datetime.now().strftime('%H:%M:%S')}] 回忆检索: {len(memories)} → {len(relevant_memories)} 条相关记忆{RESET}")
            for i, mem in enumerate(relevant_memories[:3], 1):
                print(f"{COLOR_MEMORY}🧠 [{datetime.now().strftime('%H:%M:%S')}]   [{i}] {mem.content[:60]}...{RESET}")
            if has_reminder:
                print(f"{COLOR_MEMORY}🧠 [{datetime.now().strftime('%H:%M:%S')}] ⏰ 有需要提醒用户的记忆{RESET}")
        
        # 生成助手轮次
        if enable_console:
            print(f"{COLOR_ASSISTANT}🤖 [{datetime.now().strftime('%H:%M:%S')}] 助手响应阶段 [{stage_index + 1}/{len(script.stages)}]: \"{current_stage[:60]}...\"{RESET}")
        
        assistant_turn = assistant.generate_turn(
            script, session, tools, relevant_memories, user_profile, turn_id,
            current_stage=current_stage,
            stage_index=stage_index,
            start_time=start_time,
            end_time=end_time,
            scenario=scenario_info,
            needs_user_info=needs_user_info,
            missing_info=missing_info,
            has_reminder=has_reminder,
            callbacks=assistant_callbacks
        )
        
        # Answer Checker - 判断是否使用了记忆
        session_context = [{"speaker": t.speaker, "text": t.text} for t in session.turns]
        is_answer = answer_checker.check(
            recalled_memories=relevant_memories,
            user_text=user_turn.text or "",
            assistant_text=assistant_turn.text or "",
            session_context=session_context,
            navigation_context=navigation_context,
            callbacks=answer_checker_callbacks,
        )
        assistant_turn.answer = is_answer
        
        session.turns.append(assistant_turn)
        
        if enable_console:
            print(f"\n  {COLOR_ASSISTANT}[🤖 助手] Turn {turn_id}{RESET}")
            print(f"    {COLOR_ASSISTANT}{assistant_turn.text}{RESET}")
            if assistant_turn.tool_call:
                print(f"    {COLOR_TOOL}🔧 工具: {assistant_turn.tool_call.name}{RESET}")
            if assistant_turn.answer:
                print(f"    {COLOR_FLAG}[💬 回答]{RESET}")
        
        # 记录导航行为
        if enable_navigation_recording and navigation_tools and assistant_turn.tool_call:
            if assistant_turn.tool_call.name == "start_navigation":
                args = assistant_turn.tool_call.arguments or {}
                destination = args.get("destination", "")
                if destination and start_time:
                    navigation_tools.add_record(
                        destination=destination,
                        timestamp=start_time,
                        metadata={"session_id": session_id, "turn_id": turn_id}
                    )
        
        # 导演判断下一阶段
        stage_turns = session.turns[stage_start_turn_index:]
        next_stage, next_stage_index, is_end = director.judge_next_stage(
            script, user_turn, assistant_turn, stage_turns=stage_turns, callbacks=director_callbacks
        )
        
        if enable_console:
            reason = getattr(director, '_last_reason', '')[:80] if hasattr(director, '_last_reason') else ''
            if is_end:
                print(f"{COLOR_STAGE}🎬 [{datetime.now().strftime('%H:%M:%S')}] 导演判断: [{stage_index + 1}] → [{next_stage_index + 1}] 🏁 对话结束{RESET}")
            else:
                print(f"{COLOR_STAGE}🎬 [{datetime.now().strftime('%H:%M:%S')}] 导演判断: [{stage_index + 1}] → [{next_stage_index + 1}]{RESET}")
            if reason:
                print(f"{COLOR_STAGE}🎬 [{datetime.now().strftime('%H:%M:%S')}] 理由: {reason}...{RESET}")
        
        # 如果阶段变化，更新索引
        if next_stage_index != stage_index:
            stage_start_turn_index = len(session.turns)
        
        # 记忆管理
        if memory_tools is not None:
            current_timestamp = start_time if start_time is not None else datetime.now()
            process_memory_for_turn(
                memory_tools, user_turn, assistant_turn, current_timestamp,
                prev_user_turn=prev_user_turn,
                prev_assistant_turn=prev_assistant_turn,
                enable_console=enable_console,
                callbacks=manager_callbacks,
            )
        
        # 更新上一轮
        prev_user_turn = user_turn
        prev_assistant_turn = assistant_turn
        turn_id += 1
        
        # 检查是否结束
        if is_end:
            if enable_console:
                print(f"\n  ✓ 会话结束")
            break
    
    # 清除过期记忆
    if memory_tools is not None and end_time is not None:
        expired_count, expired_details = memory_tools.clear_expired_memories(end_time)
        if expired_count > 0 and enable_console:
            print(f"\n      🗑️  [记忆清理] 清除 {expired_count} 条过期记忆 (当前日期: {end_time.date()})")
            for detail in expired_details[:3]:
                print(f"        ✗ 已删除: {detail.get('content', '')[:60]}")
                print(f"          过期日期: {detail.get('invalid_at', '')}")
    
    return session


# =================================================
# = 主入口函数
# =================================================

def generate_pipeline(
    number_of_groups: int,
    tools: List[ToolCall],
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
) -> Tuple[Conversation, UserProfile]:
    """
    并行流水线主入口
    
    Args:
        number_of_groups: 要生成的对话组数量
        tools: 可用工具列表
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
    
    Returns:
        (Conversation, UserProfile) 元组
    """
    
    # 初始化变量
    user_profile = None
    conversation = Conversation(id=1, sessions=[])
    memory_tools = None
    navigation_tools = None
    checkpoint_manager = None
    interrupted = False
    sessions_completed = 0
    start_session_id = 1
    
    # 创建回调工厂
    callback_factory = PromptLoggingCallbackFactory(output_manager) if output_manager else None
    
    # 初始化 checkpoint
    if enable_checkpoint:
        checkpoint_manager = CheckpointManager(auto_save_interval=checkpoint_interval)
        checkpoint_file = output_manager.output_dir / "checkpoint.json" if output_manager else Path("checkpoint.json")
        
        if enable_console:
            print(f"💾 [Checkpoint] 自动保存路径: {checkpoint_file}")
            print(f"💾 [Checkpoint] 保存间隔: 每 {checkpoint_interval} 个会话")
    
    # 从 checkpoint 恢复
    if checkpoint_path and Path(checkpoint_path).exists():
        if enable_console:
            print(f"📂 [Checkpoint] 从 {checkpoint_path} 恢复...")
        
        state = checkpoint_manager.load(Path(checkpoint_path)) if checkpoint_manager else PipelineState()
        user_profile, conversation, memory_tools, navigation_tools = restore_pipeline_from_state(
            state, memory_file_path, navigation_file_path
        )
        sessions_completed = state.sessions_completed
        start_session_id = sessions_completed + 1
        
        if enable_console:
            print(f"📂 [Checkpoint] 已恢复 {sessions_completed} 个会话")
            print(f"📂 [Checkpoint] 从会话 {start_session_id} 继续")
    else:
        # 生成用户档案
        if enable_console:
            print(f"\n[步骤 1] 生成用户档案...")
        
        profile_callbacks = [callback_factory.create("profile_generator", session_id=0)] if callback_factory and callback_factory.enabled else None
        user_profile = profile_generator.generate_profile(callbacks=profile_callbacks)
        
        if enable_console:
            print(f"👤 用户档案: {user_profile.name}, {user_profile.age}岁, {user_profile.gender}")
        
        # 初始化记忆工具
        if memory_file_path:
            memory_tools = MemoryTools(memory_file_path)
            if enable_console:
                print(f"🧠 [初始化] 记忆管理已启用")
        
        # 初始化导航工具
        if navigation_file_path:
            navigation_tools = NavigationTools(navigation_file_path)
            if enable_console:
                print(f"🧭 [初始化] 导航记录已启用")
    
    # 保存用户档案
    if output_manager and user_profile:
        output_manager.save_user_profile(user_profile)
    
    # 设置 checkpoint 初始状态
    if checkpoint_manager and enable_checkpoint:
        checkpoint_file = output_manager.output_dir / "checkpoint.json" if output_manager else Path("checkpoint.json")
        checkpoint_manager.setup_auto_save(checkpoint_file)
        
        config = {
            "number_of_groups": number_of_groups,
            "memory_ratio": memory_ratio,
            "navigation_ratio": navigation_ratio,
            "insert_range": insert_range,
            "topic_counts": topic_counts,
        }
        checkpoint_manager.update_state(
            user_profile=user_profile.model_dump(mode="json") if user_profile else {},
            config=config,
            total_groups=number_of_groups,
        )
    
    # 清理函数
    def cleanup_memory():
        if memory_tools is not None and clear_memory_on_exit:
            count = memory_tools.clear_all_memories()
            if enable_console:
                print(f"\n🧹 [清理] 已清空 {count} 条记忆")
    
    def cleanup_navigation():
        if navigation_tools is not None and clear_navigation_on_exit:
            count = navigation_tools.clear_all_records()
            if enable_console:
                print(f"🧹 [清理] 已清空 {count} 条导航记录")
    
    def save_checkpoint_on_interrupt():
        if checkpoint_manager and enable_checkpoint:
            state = extract_state_from_pipeline(
                user_profile, conversation, memory_tools, navigation_tools,
                sessions_completed, number_of_groups, sessions_completed,
                config={"interrupted": True}
            )
            checkpoint_file = output_manager.output_dir / "checkpoint.json" if output_manager else Path("checkpoint.json")
            checkpoint_manager.save(state, checkpoint_file)
            if enable_console:
                print(f"💾 [Checkpoint] 已保存中断点: {checkpoint_file}")
    
    # 信号处理
    def signal_handler(signum, frame):
        nonlocal interrupted
        interrupted = True
        if enable_console:
            print(f"\n\n⚠️  [中断] 检测到 Ctrl+C，正在清理...")
        save_checkpoint_on_interrupt()
        cleanup_memory()
        cleanup_navigation()
        if enable_console:
            print("👋 [退出] 对话已中断")
        sys.exit(0)
    
    original_handler = signal.signal(signal.SIGINT, signal_handler)
    
    # 导航同步状态
    navigation_sync_state = NavigationSyncState(
        navigation_tools=navigation_tools,
    )
    
    # 重置调度器
    script_schedule_factory.reset(
        memory_ratio=memory_ratio,
        navigation_ratio=navigation_ratio,
        insert_range=insert_range,
        user_profile=user_profile,
    )
    
    # 脚本队列
    script_queue = Queue()
    script_counter = [start_session_id - 1]  # 使用列表以便在闭包中修改
    script_lock = threading.Lock()
    
    if enable_console:
        print(f"{'='*21}")
        print(f"   并行流水线对话生成   ")
        print(f"{'='*21}")
        print(f"\n📋 计划生成 {number_of_groups} 个对话组（并行模式）")
        print(f"🛠️  可用工具: {len(tools)} 个")
        print(f"🧠 记忆管理: {'已启用' if memory_tools else '未启用'}")
        print(f"🧭 导航记录: {'已启用' if navigation_tools else '未启用'}")
        print(f"💾 Checkpoint: {'已启用' if enable_checkpoint else '未启用'}")
    
    # 脚本生成回调
    def on_script_generated(script: Script):
        with script_lock:
            script_counter[0] += 1
            script_id = script_counter[0]
        script_queue.put((script_id, script))
        if output_manager:
            output_manager.log_script(script, script_id=script_id)
    
    # 生成脚本的线程函数
    def script_producer():
        remaining = number_of_groups - (start_session_id - 1)
        for _ in range(remaining):
            if interrupted:
                break
            try:
                script_schedule_factory.create_schedule()
                schedule = script_schedule_factory.schedule_queue.get_nowait()
                
                # 根据类型调用不同的方法
                schedule_type = schedule.schedule_type
                
                if schedule_type == ScheduleType.STANDARD:
                    screenwriter.run(
                        TOPICS, TOOL_TOPICS,
                        callback_factory=callback_factory,
                        script_id=script_counter[0] + 1,
                        on_script_generated=on_script_generated,
                        user_profile=user_profile,
                        navigation_sync_state=navigation_sync_state,
                        topic_counts=topic_counts,
                    )
                elif schedule_type == ScheduleType.PRE:
                    screenwriter.run_memory_schedule(
                        schedule, TOPICS, TOOL_TOPICS,
                        callback_factory=callback_factory,
                        script_id=script_counter[0] + 1,
                        on_script_generated=on_script_generated,
                        user_profile=user_profile,
                        navigation_sync_state=navigation_sync_state,
                        topic_counts=topic_counts,
                    )
                elif schedule_type == ScheduleType.MEMORY:
                    # Memory schedule 由 pre schedule 组驱动
                    pass
                elif schedule_type == ScheduleType.NAVIGATION:
                    screenwriter.run_navigation_schedule(
                        schedule, TOPICS, TOOL_TOPICS,
                        callback_factory=callback_factory,
                        script_id=script_counter[0] + 1,
                        on_script_generated=on_script_generated,
                        user_profile=user_profile,
                        navigation_sync_state=navigation_sync_state,
                        topic_counts=topic_counts,
                    )
                    
            except Empty:
                pass
            except Exception as e:
                if enable_console:
                    print(f"⚠️  [脚本生成] 错误: {e}")
                traceback.print_exc()
        
        # 发送结束信号
        script_queue.put(None)
    
    # 启动脚本生成线程
    producer_thread = threading.Thread(target=script_producer, daemon=True)
    producer_thread.start()
    
    try:
        # 消费脚本，生成会话
        while not interrupted:
            try:
                item = script_queue.get(timeout=1.0)
                
                if item is None:
                    # 结束信号
                    break
                
                session_id, script = item
                
                # 生成会话
                session = generate_session_from_script(
                    script=script,
                    session_id=session_id,
                    tools=tools,
                    memory_tools=memory_tools,
                    navigation_tools=navigation_tools,
                    user_profile=user_profile,
                    callback_factory=callback_factory,
                    enable_console=enable_console,
                    enable_navigation_recording=enable_navigation_recording,
                )
                
                conversation.sessions.append(session)
                sessions_completed = session_id
                
                # 更新导航同步状态
                navigation_sync_state.add_completed_session(session_id, session)
                
                # 调用 Reviewer
                if session_id >= 1:
                    reviewer_callbacks = [callback_factory.create("reviewer", session_id=session_id)] if callback_factory and callback_factory.enabled else None
                    try:
                        review_result = reviewer.review(
                            session=session,
                            conversation=conversation,
                            user_profile=user_profile,
                            memories=list(memory_tools._memories.values()) if memory_tools else [],
                            navigation_records=list(navigation_tools._records.values()) if navigation_tools else [],
                            callbacks=reviewer_callbacks,
                        )
                    except Exception as e:
                        if enable_console:
                            print(f"📋 [审核] 调用失败: {e}")
                
                if enable_console:
                    print(f"\n✅ 会话 {session_id} 完成: {len(session.turns)} 轮对话")
                
                # 保存对话
                if output_manager:
                    output_manager.save_conversation(conversation)
                
                # 回调
                if on_session_complete:
                    on_session_complete(session, session_id)
                
                # 自动保存 checkpoint
                if checkpoint_manager and enable_checkpoint:
                    state = extract_state_from_pipeline(
                        user_profile, conversation, memory_tools, navigation_tools,
                        sessions_completed, number_of_groups, sessions_completed,
                        config={}
                    )
                    checkpoint_manager.update_state(
                        conversation=conversation.model_dump(mode="json"),
                        sessions_completed=sessions_completed,
                        memories=[m.model_dump(mode="json") for m in memory_tools._memories.values()] if memory_tools else [],
                        navigation_records=[r.model_dump(mode="json") for r in navigation_tools._records.values()] if navigation_tools else [],
                    )
                    checkpoint_manager.maybe_auto_save(sessions_completed)
                    
            except Empty:
                continue
            except Exception as e:
                if enable_console:
                    print(f"⚠️  [会话生成] 错误: {e}")
                traceback.print_exc()
                continue
        
        if enable_console:
            print(f"\n{'='*60}")
            print(f"  ✨ 流水线完成！共生成 {sessions_completed} 个会话")
            print(f"{'='*60}")
        
    finally:
        # 恢复信号处理
        signal.signal(signal.SIGINT, original_handler)
        
        # 清理
        if not interrupted:
            cleanup_memory()
            cleanup_navigation()
        
        # 等待生产者线程
        producer_thread.join(timeout=5.0)
    
    return conversation, user_profile

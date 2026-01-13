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

from miletalk.agents.screenwriter import screenwriter, NavigationSyncState
from miletalk.agents.director import director
from miletalk.agents.assistant import assistant
from miletalk.agents.user import user
from miletalk.agents.manager import memagent
from miletalk.agents.recaller import recaller
from miletalk.agents.profile_generator import profile_generator
from miletalk.agents.answer_checker import answer_checker
from miletalk.agents.reviewer import reviewer
from miletalk.agents.navigator import navigator
from miletalk.resgistry import SCENARIOS, TOPICS, TOOL_TOPICS
from miletalk.workflows.scheduler import script_schedule_factory
from miletalk.core.models import (
    Script, ToolCall, Session, Conversation, UserProfile, Turn,
    ScheduleType, NavigationSchedule
)
from miletalk.core.memorytools import MemoryTools
from miletalk.core.navigationtools import NavigationTools
from miletalk.core.tools import set_navigation_tools, set_current_time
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
    formatter: Optional[ConsoleOutputFormatter] = None,
    callbacks: list = None,
) -> None:
    """处理单轮对话的记忆管理"""
    try:
        current_memories = list(memory_tools._memories.values())
        
        # 使用 formatter 输出记忆管理开始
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
        
        # 使用 formatter 输出管理器结果
        if formatter:
            output_str = json.dumps(manager_output, ensure_ascii=False, indent=0) if isinstance(manager_output, dict) else str(manager_output)
            formatter.memory_operation('manager_output', {'output': output_str[:500]})
        
        # 执行记忆操作
        operations = manager_output.get("operations", []) if isinstance(manager_output, dict) else []
        success, failure, details = memory_tools.execute_operations(operations, reference_date=timestamp)
        
        # 使用 formatter 输出执行结果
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


def generate_session_from_script(
    script: Script,
    session_id: int,
    total_sessions: int,
    memory_tools: Optional[MemoryTools],
    navigation_tools: Optional[NavigationTools],
    user_profile: UserProfile,
    callback_factory: Optional[PromptLoggingCallbackFactory],
    formatter: Optional[ConsoleOutputFormatter] = None,
    enable_navigation_recording: bool = True,
) -> Session:
    """从脚本生成会话"""
    
    # 注入 NavigationTools 到 tools 模块（支持真实工具调用）
    if navigation_tools:
        set_navigation_tools(navigation_tools)
    
    schedule = script.schedule
    scenario = schedule.scenario
    scenario_name = scenario.name if scenario else "未知场景"
    start_time = getattr(schedule, "start_time", None)
    
    # 设置当前时间（用于工具调用）
    if start_time:
        set_current_time(start_time)
    end_time = getattr(schedule, "end_time", None)
    schedule_type = schedule.schedule_type.value
    memory_topic_time = getattr(schedule, 'memory_topic_time', None)
    
    # 使用 formatter 输出会话开始
    if formatter:
        formatter.session_start(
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
        
        # 使用 formatter 输出用户轮次
        if formatter:
            formatter.turn_output(user_turn, turn_id)
        
        # 回忆检索
        relevant_memories, needs_user_info, missing_info, has_reminder, reminder_content = recaller.recall(
            user_text=user_turn.text or "",
            current_stage=current_stage,
            memories=memories,
            conversation_history=session.turns,
            current_time=start_time or datetime.now(),
            session_start_time=start_time,  # 用于判断是否是当前 session 创建的记忆
            callbacks=recaller_callbacks
        )
        
        # 生成助手轮次
        # turn_start 在 generate_turn 内部调用（在阶段信息之后）
        assistant_turn, navigation_tool_results, all_tool_calls = assistant.generate_turn(
            script, session, relevant_memories, user_profile, turn_id,
            current_stage=current_stage,
            stage_index=stage_index,
            start_time=start_time,
            end_time=end_time,
            scenario=scenario_info,
            needs_user_info=needs_user_info,
            missing_info=missing_info,
            has_reminder=has_reminder,
            reminder_content=reminder_content,
            callbacks=assistant_callbacks,
            formatter=formatter,
        )
        
        # 保存所有工具调用到 Turn（供 Reviewer 审核）
        assistant_turn.tool_calls = all_tool_calls
        
        # 输出助手轮次内容（文本和标记）
        if formatter:
            formatter.turn_content(assistant_turn)
        
        # 生成环境描述（仅在 take_picture 或 car_control 调用后）
        ENV_DESCRIPTION_TOOLS = {"take_picture", "car_control", "control_seat"}
        relevant_tool_calls = [tc for tc in all_tool_calls if tc.get("name") in ENV_DESCRIPTION_TOOLS]
        
        if relevant_tool_calls:
            from miletalk.agents.world_knowledge import get_world_knowledge_agent
            world_knowledge = get_world_knowledge_agent()
            world_knowledge_callbacks = [callback_factory.create("world_knowledge", session_id=session_id, turn_id=turn_id)] if callback_factory and callback_factory.enabled else None
            env_description = world_knowledge.generate_environment_description(
                scenario=scenario_info,
                user_profile=user_profile.model_dump() if user_profile else {},
                current_stage=current_stage,
                current_time=start_time or datetime.now(),
                user_text=user_turn.text or "",
                assistant_text=assistant_turn.text or "",
                tool_calls=relevant_tool_calls,  # 只传递相关工具调用
                callbacks=world_knowledge_callbacks,
            )
            # 将环境描述添加到助手轮次
            if env_description and not env_description.startswith("（"):
                assistant_turn.environment_description = env_description
                if formatter:
                    formatter.environment_output(env_description)
        
        # Answer Checker - 判断是否使用了记忆或导航工具结果
        session_context = [{"speaker": t.speaker, "text": t.text} for t in session.turns]
        is_answer = answer_checker.check(
            recalled_memories=relevant_memories,
            user_text=user_turn.text or "",
            assistant_text=assistant_turn.text or "",
            session_context=session_context,
            navigation_tool_results=navigation_tool_results,
            callbacks=answer_checker_callbacks,
        )
        assistant_turn.answer = is_answer
        
        session.turns.append(assistant_turn)
        
        # 记录导航行为
        if enable_navigation_recording and navigation_tools and assistant_turn.tool_call:
            if assistant_turn.tool_call.name == "start_navigation":
                args = assistant_turn.tool_call.arguments or {}
                original_destination = args.get("destination", "")
                if original_destination and start_time:
                    # 调用 Navigator 提取模糊地点
                    try:
                        extract_result = navigator.extract_destination(
                            user_text=user_turn.text or "",
                            assistant_text=assistant_turn.text or "",
                            tool_call_args=args,
                            callbacks=None  # 可选：添加回调记录日志
                        )
                        fuzzy_destination = extract_result.get("destination", original_destination)
                    except Exception as e:
                        # 提取失败时回退到原始名称
                        fuzzy_destination = original_destination
                        if formatter:
                            formatter.error_output(f"导航地点提取失败: {e}")
                    
                    navigation_tools.add_record(
                        destination=fuzzy_destination,
                        timestamp=start_time,
                        metadata={
                            "session_id": session_id, 
                            "turn_id": turn_id,
                            "original_destination": original_destination  # 保存原始具体名称
                        }
                    )
        
        # 导演判断下一阶段
        stage_turns = session.turns[stage_start_turn_index:]
        next_stage, next_stage_index, is_end = director.judge_next_stage(
            script, user_turn, assistant_turn, stage_turns=stage_turns, callbacks=director_callbacks
        )
        
        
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
                formatter=formatter,
                callbacks=manager_callbacks,
            )
        
        # 更新上一轮
        prev_user_turn = user_turn
        prev_assistant_turn = assistant_turn
        turn_id += 1
        
        # 检查是否结束
        if is_end:
            break
    
    # 会话结束
    if formatter:
        formatter.session_end()
    
    # 清除过期记忆
    if memory_tools is not None and end_time is not None:
        expired_count, expired_details = memory_tools.clear_expired_memories(end_time)
        if expired_count > 0 and formatter:
            formatter.memory_operation('expired_cleanup', {
                'count': expired_count,
                'current_time': end_time,
                'details': expired_details[:3],
            })
    
    return session


# =================================================
# = 主入口函数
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
) -> Tuple[Conversation, UserProfile]:
    """
    并行流水线主入口
    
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
    review_results = {}  # 存储每个 session 的评测结果
    
    # 创建控制台格式化器
    formatter = ConsoleOutputFormatter() if enable_console else None
    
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
        
        # 恢复 screenwriter 的时间状态
        if conversation.sessions:
            last_session = conversation.sessions[-1]
            screenwriter.pre_time = last_session.started_at
            if enable_console:
                print(f"📂 [Checkpoint] 恢复 pre_time = {last_session.started_at}")
        
        if enable_console:
            print(f"📂 [Checkpoint] 已恢复 {sessions_completed} 个会话")
            print(f"📂 [Checkpoint] 从会话 {start_session_id} 继续")
    else:
        # 生成用户档案
        profile_callbacks = [callback_factory.create("profile_generator", session_id=0)] if callback_factory and callback_factory.enabled else None
        user_profile = profile_generator.generate_profile(callbacks=profile_callbacks)
        
        # 使用 formatter 显示用户档案
        if formatter:
            formatter.user_profile_display(user_profile)
        
        # 初始化记忆工具
        if memory_file_path:
            memory_tools = MemoryTools(memory_file_path)
        
        # 初始化导航工具
        if navigation_file_path:
            navigation_tools = NavigationTools(navigation_file_path)
    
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
            memory_tools.clear_all_memories()
    
    def cleanup_navigation():
        if navigation_tools is not None and clear_navigation_on_exit:
            navigation_tools.clear_all_records()
    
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
    
    # 如果从 checkpoint 恢复，设置已完成的 session 数
    if sessions_completed > 0:
        navigation_sync_state.sessions_completed = sessions_completed
        if enable_console:
            print(f"📂 [Checkpoint] 恢复 sessions_completed = {sessions_completed}")
    
    # 重置调度器
    # - navigation_sync_state: 用于 session 完成时的通知
    # - initial_schedule_count: checkpoint 恢复时用 sessions_completed 初始化
    #   这样调度器知道已经生成了多少个 schedule，可以正确判断是否允许导航
    script_schedule_factory.reset(
        memory_ratio=memory_ratio,
        navigation_ratio=navigation_ratio,
        insert_range=insert_range,
        user_profile=user_profile,
        navigation_sync_state=navigation_sync_state,
        initial_schedule_count=sessions_completed,  # checkpoint 恢复时传入已完成数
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
        from miletalk.core.tools import ALL_TOOLS
        print(f"🛠️  可用工具: {len(ALL_TOOLS)} 个")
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
                # 创建调度
                script_schedule_factory.create_schedule()
                
                # 让 screenwriter.run() 自己从队列取调度
                # screenwriter.run() 内部会调用 schedule_queue.get() 并根据类型分发
                screenwriter.run(
                    TOPICS, TOOL_TOPICS,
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
                    total_sessions=number_of_groups,
                    memory_tools=memory_tools,
                    navigation_tools=navigation_tools,
                    user_profile=user_profile,
                    callback_factory=callback_factory,
                    formatter=formatter,
                    enable_navigation_recording=enable_navigation_recording,
                )
                
                conversation.sessions.append(session)
                sessions_completed = session_id
                
                # 通知导航同步状态会话已完成
                navigation_sync_state.notify_session_complete()
                
                # 调用 Reviewer
                if session_id >= 1:
                    reviewer_callbacks = [callback_factory.create("reviewer", session_id=session_id)] if callback_factory and callback_factory.enabled else None
                    try:
                        from miletalk.core.tools import ALL_TOOLS
                        review_result = reviewer.review(
                            session=session,
                            conversation=conversation,
                            user_profile=user_profile,
                            navigation_records=list(navigation_tools._records.values()) if navigation_tools else [],
                            available_tools=ALL_TOOLS,
                            callbacks=reviewer_callbacks,
                            formatter=formatter,
                            reasoning_max_length=review_reasoning_max_length,
                        )
                        
                        # 收集评测结果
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
                        if formatter:
                            formatter.review_error(str(e), session_id=session_id)
                        # 记录错误
                        review_results[session_id] = {
                            "session_id": session_id,
                            "error": str(e),
                            "reviews": [],
                            "session_summary": None
                        }
                
                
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
        
        # 使用 formatter 输出完成信息
        if formatter:
            formatter.conversation_complete(sessions_completed)
        
        # 保存评测结果
        if output_manager and review_results:
            reviews_file = output_manager.save_review_results(review_results)
            if enable_console:
                print(f"📊 [评测结果] 已保存到: {reviews_file}")
        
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

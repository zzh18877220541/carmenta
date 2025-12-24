from miletalk.agents.screenwriter import screenwriter  # 编剧：生成脚本
from miletalk.agents.director import director  # 导演：判断阶段进度
from miletalk.agents.assistant import assistant
from miletalk.agents.user import user
from miletalk.agents.manager import memagent
from miletalk.agents.recaller import recaller  # 回忆：筛选相关记忆
from miletalk.agents.profile_generator import profile_generator
from miletalk.resgistry import SCENARIOS, TOPICS, TOOL_TOPICS
from miletalk.workflows.scheduler import script_schedule_factory
from miletalk.core.models import Script, ToolCall, Session, Conversation, UserProfile
from miletalk.core.memorytools import MemoryTools
from miletalk.presentation.formatters import (
    OutputFormatter,
    MultiOutputFormatter,
    ConsoleOutputFormatter,
)
from typing import List, Optional
from datetime import datetime
from pathlib import Path
import traceback
import signal
import sys

# =================================================
# = 生成脚本
# =================================================
schedule_queue = script_schedule_factory.schedule_queue
srcipt_queue = script_schedule_factory.schedule_queue


def generate_scripts(number_of_scripts: int):
    """生成指定数量的脚本计划，放入脚本队列中
    
    Args:
        number_of_scripts: 要生成的脚本数量
    """
    for _ in range(number_of_scripts):
        script_schedule_factory.create_schedule()
    
    while not schedule_queue.empty():
        screenwriter.run(TOPICS, TOOL_TOPICS)  # 使用编剧生成脚本

# =================================================
# = 记忆管理辅助函数
# =================================================
def process_memory_for_turn(
    memory_tools: MemoryTools, 
    user_turn, 
    assistant_turn, 
    output_formatter: OutputFormatter, 
    timestamp: datetime,
    prev_user_turn=None,
    prev_assistant_turn=None
) -> None:
    """处理单轮对话的记忆管理
    
    Args:
        memory_tools: 记忆工具实例
        user_turn: 用户轮次
        assistant_turn: 助手轮次
        output_formatter: 输出格式化器
        timestamp: 当前时间戳
        prev_user_turn: 上一轮用户对话（可选）
        prev_assistant_turn: 上一轮助手对话（可选）
    """
    try:
        # 获取当前记忆列表
        current_memories = list(memory_tools._memories.values())
        
        # 输出记忆管理开始
        output_formatter.memory_operation('start', {
            'user_text': user_turn.text or '',
            'assistant_text': assistant_turn.text or '',
            'memory_count': len(current_memories)
        })
        
        # 调用ManagerAgent分析（传入上一轮对话作为上下文）
        manager_output = memagent.run(
            user_turn=user_turn,
            assistant_turn=assistant_turn,
            memories=current_memories,
            timestamp=timestamp,
            prev_user_turn=prev_user_turn,
            prev_assistant_turn=prev_assistant_turn
        )
        
        # 显示管理器输出
        output_formatter.memory_operation('manager_output', {
            'output': manager_output
        })
        
        # 执行记忆操作（传入时间戳用于规范化相对时间表达）
        success, failure, details = memory_tools.execute_operations(manager_output, reference_date=timestamp)
        
        # 输出执行结果
        output_formatter.memory_operation('result', {
            'success': success,
            'failure': failure,
            'total': len(details)
        })
        
        # 输出每个操作的详情
        if details:
            for detail in details:
                action = detail.get('action', 'unknown')
                if action in ['add', 'update', 'delete', 'noop']:
                    output_formatter.memory_operation(action, detail)
                else:
                    output_formatter.memory_operation('unknown', detail)
        else:
            output_formatter.memory_operation('empty', {})
        
        # 记忆部分结束
        output_formatter.memory_operation('end', {})
    
    except Exception as e:
        # 输出错误信息
        output_formatter.memory_operation('error', {
            'error': str(e),
            'traceback': traceback.format_exc()
        })

# =================================================
# = 生成对话
# =================================================
def generate_conversation(
    scripts: List[Script],
    tools: List[ToolCall],
    output_formatter: Optional[OutputFormatter] = None,
    enable_console: bool = True,
    memory_file_path: Optional[str] = None,
    user_profile: Optional[UserProfile] = None,
    clear_memory_on_exit: bool = True,
) -> Conversation:
    """生成对话，使用指定的输出格式化器
    
    这个函数负责核心的对话生成逻辑，输出格式完全由格式化器控制。
    这样实现了业务逻辑与输出展示的完全解耦。
    
    Args:
        scripts: 脚本列表
        tools: 工具列表
        output_formatter: 自定义输出格式化器。如果为None，则使用控制台格式化器
        enable_console: 是否启用控制台输出（默认True）
        memory_file_path: 记忆文件路径。如果指定，会启用记忆管理功能
        user_profile: 用户档案。如果为None，会自动生成新的用户档案
        clear_memory_on_exit: 对话结束或中断时是否清空记忆（默认True）
    
    Returns:
        生成的对话对象
    
    Examples:
        # 只输出到控制台（默认）
        conversation = generate_conversation(scripts, tools)
        
        # 启用记忆管理（结束时自动清空记忆）
        conversation = generate_conversation(
            scripts, tools, 
            memory_file_path="/path/to/memories.json"
        )
        
        # 保留记忆不清空
        conversation = generate_conversation(
            scripts, tools, 
            memory_file_path="/path/to/memories.json",
            clear_memory_on_exit=False
        )
        
        # 使用自定义用户档案
        custom_profile = UserProfile(name="张三", gender="男", home_address="北京市朝阳区xxx")
        conversation = generate_conversation(scripts, tools, user_profile=custom_profile)
        
        # 使用自定义格式化器
        custom_formatter = MyCustomFormatter()
        conversation = generate_conversation(scripts, tools, output_formatter=custom_formatter)
    """
    # 生成或使用用户档案
    if user_profile is None:
        print("👤 [初始化] 正在生成用户档案...")
        user_profile = profile_generator.generate_profile()
        print(f"👤 [初始化] 用户档案已生成: {user_profile.name}")
    else:
        print(f"👤 [初始化] 使用指定的用户档案: {user_profile.name}")
    
    # 初始化记忆工具（如果指定了记忆文件路径）
    memory_tools = None
    if memory_file_path:
        memory_tools = MemoryTools(memory_file_path)
        print(f"🧠 [初始化] 记忆管理已启用，文件: {memory_file_path}")
        if clear_memory_on_exit:
            print("🧠 [初始化] 对话结束或中断时将自动清空记忆")
    
    # 用于标记是否被中断
    interrupted = False
    
    # 定义清理函数
    def cleanup_memories():
        """清理记忆的内部函数"""
        if memory_tools is not None and clear_memory_on_exit:
            count = memory_tools.clear_all_memories()
            print(f"\n🧹 [清理] 已清空 {count} 条记忆")
    
    # 定义信号处理器
    def signal_handler(signum, frame):
        nonlocal interrupted
        interrupted = True
        print("\n\n⚠️  [中断] 检测到 Ctrl+C，正在清理...")
        cleanup_memories()
        print("👋 [退出] 对话已中断，记忆已清空")
        sys.exit(0)
    
    # 注册信号处理器（仅在启用清理时）
    original_handler = None
    if clear_memory_on_exit and memory_tools is not None:
        original_handler = signal.signal(signal.SIGINT, signal_handler)
    
    # 如果没有指定输出格式化器，创建默认格式化器
    if output_formatter is None:
        if enable_console:
            output_formatter = ConsoleOutputFormatter()
        else:
            # 即使禁用控制台输出，也需要一个格式化器
            output_formatter = ConsoleOutputFormatter()
    
    # 创建对话对象
    conversation = Conversation(
        id=1,
        sessions=[]
    )
    
    total_sessions = len(scripts)
    
    # 显示用户档案（如果格式化器支持）
    if hasattr(output_formatter, 'user_profile_display'):
        output_formatter.user_profile_display(user_profile)
    
    try:
        # 遍历每个脚本生成会话
        for idx, script in enumerate(scripts):
            # 获取场景名称和时间信息
            scenario_name = getattr(script.schedule.scenario, "name", "未知场景")
            start_time = getattr(script.schedule, "start_time", None)
            end_time = getattr(script.schedule, "end_time", None)
            memory_topic_time = getattr(script.schedule, "memory_topic_time", None)
            
            # 通知格式化器：会话开始（包含时间信息）
            output_formatter.session_start(
                idx + 1, 
                total_sessions, 
                scenario_name,
                start_time=start_time,
                end_time=end_time,
                memory_topic_time=memory_topic_time
            )
            
            # 创建会话对象
            session = Session(
                id=idx + 1,
                started_at=script.schedule.start_time,
                script=script,
                turns=[]
            )
            turn_id = 1
            
            # 获取场景类型信息
            schedule_type = script.schedule.schedule_type.value
            
            # 获取场景信息
            scenario = {
                "name": script.schedule.scenario.name,
                "description": script.schedule.scenario.description or "",
            }
            
            # 获取前置记忆（pre 场景）和记忆话题（memory 场景）
            pre_memories = []
            memory_topic = ""
            if hasattr(script.schedule, 'pre_memories') and script.schedule.pre_memories:
                # PreSchedule 场景：获取需要产生的前置记忆
                pre_memories = [
                    {"name": m.name, "description": m.description}
                    for m in script.schedule.pre_memories
                ]
            if schedule_type == "memory" and script.schedule.scenario.pre_memories:
                # MemorySchedule 场景：获取需要触发的记忆话题
                memory_topic = ", ".join([
                    m.description for m in script.schedule.scenario.pre_memories
                ])
            
            # 生成对话轮次
            prev_user_turn = None
            prev_assistant_turn = None
            stage_start_turn_index = 0  # 当前阶段开始时的 turn 索引
            
            while True:
                # 获取当前记忆列表（如果启用了记忆管理）
                memories = list(memory_tools._memories.values()) if memory_tools is not None else []
                
                # 获取当前阶段（由导演管理）
                current_stage, stage_index = director.get_current_stage(script)
                
                # 生成用户轮次（传入用户档案、记忆、当前阶段和场景信息）
                user_turn = user.generate_turn(
                    script, session, tools, memories, user_profile, turn_id,
                    current_stage=current_stage,
                    stage_index=stage_index,
                    start_time=start_time,
                    end_time=end_time,
                    scenario=scenario,
                    schedule_type=schedule_type,
                    memory_topic_time=memory_topic_time,
                    pre_memories=pre_memories
                )
                session.turns.append(user_turn)
                output_formatter.turn_output(user_turn, turn_id)
                
                # 回忆智能体筛选相关记忆并判断是否需要追问
                # 传入完整的 session 对话历史和当前时间作为上下文
                relevant_memories, needs_user_info, missing_info, has_reminder = recaller.recall(
                    user_text=user_turn.text or "",
                    current_stage=current_stage,
                    memories=memories,
                    conversation_history=session.turns,  # 包含当前 user_turn
                    current_time=start_time or datetime.now()  # 当前剧本时间
                )
                
                # 生成助手轮次（传入筛选后的相关记忆和追问标记）
                assistant_turn = assistant.generate_turn(
                    script, session, tools, relevant_memories, user_profile, turn_id,
                    current_stage=current_stage,
                    stage_index=stage_index,
                    start_time=start_time,
                    end_time=end_time,
                    scenario=scenario,
                    needs_user_info=needs_user_info,
                    missing_info=missing_info,
                    has_reminder=has_reminder
                )
                session.turns.append(assistant_turn)
                output_formatter.turn_output(assistant_turn, turn_id)
                
                # 导演判断下一阶段
                # 获取当前阶段的所有轮次（从 stage_start_turn_index 到当前）
                stage_turns = session.turns[stage_start_turn_index:]
                
                next_stage, next_stage_index, is_end = director.judge_next_stage(
                    script, user_turn, assistant_turn, stage_turns=stage_turns
                )
                
                # 如果阶段发生变化，更新阶段开始的 turn 索引
                if next_stage_index != stage_index:
                    stage_start_turn_index = len(session.turns)
                
                # 处理记忆管理（如果启用）
                if memory_tools is not None:
                    current_timestamp = start_time if start_time is not None else datetime.now()
                    process_memory_for_turn(
                        memory_tools, user_turn, assistant_turn, output_formatter, current_timestamp,
                        prev_user_turn=prev_user_turn,
                        prev_assistant_turn=prev_assistant_turn
                    )
                
                # 更新上一轮对话（为下一轮记忆管理提供上下文）
                prev_user_turn = user_turn
                prev_assistant_turn = assistant_turn
                
                turn_id += 1
                
                # 检查是否结束（由导演判断）
                if is_end:
                    output_formatter.session_end()
                    break
            
            # 会话结束后，清除当天过期的记忆
            if memory_tools is not None and end_time is not None:
                expired_count, expired_details = memory_tools.clear_expired_memories(end_time)
                if expired_count > 0:
                    output_formatter.memory_operation('expired_cleanup', {
                        'count': expired_count,
                        'details': expired_details,
                        'current_time': end_time
                    })
            
            conversation.sessions.append(session)
        
        # 通知格式化器：对话完成
        output_formatter.conversation_complete(total_sessions)
        
    finally:
        # 确保完成输出（如关闭文件等）
        output_formatter.finalize()
        
        # 恢复原始信号处理器
        if original_handler is not None:
            signal.signal(signal.SIGINT, original_handler)
        
        # 对话正常结束时清理记忆（如果未被中断）
        if not interrupted:
            cleanup_memories()
    
    return conversation
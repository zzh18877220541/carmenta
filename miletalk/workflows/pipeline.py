from miletalk.agents.director import director
from miletalk.agents.assistant import assistant
from miletalk.agents.user import user
from miletalk.agents.manager import memagent
from miletalk.agents.profile_generator import profile_generator
from miletalk.resgistry import SCENARIOS, TOPICS, TOOL_TOPICS
from miletalk.workflows.scheduler import script_schedule_factory
from miletalk.core.models import Script, ToolCall, Session, Conversation, UserProfile
from miletalk.core.tools import MemoryTools
from miletalk.presentation.formatters import (
    OutputFormatter,
    ConsoleOutputFormatter,
    HTMLOutputFormatter,
)
from miletalk.presentation.formatters.base import MultiOutputFormatter
from typing import List, Optional
from datetime import datetime
from pathlib import Path
import traceback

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
        director.run(TOPICS, TOOL_TOPICS)

# =================================================
# = 记忆管理辅助函数
# =================================================
def process_memory_for_turn(memory_tools: MemoryTools, user_turn, assistant_turn, output_formatter: OutputFormatter, timestamp: datetime) -> None:
    """处理单轮对话的记忆管理
    
    Args:
        memory_tools: 记忆工具实例
        user_turn: 用户轮次
        assistant_turn: 助手轮次
        output_formatter: 输出格式化器
        timestamp: 当前时间戳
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
        
        # 调用ManagerAgent分析
        manager_output = memagent.run(
            user_turn=user_turn,
            assistant_turn=assistant_turn,
            memories=current_memories,
            timestamp=timestamp
        )
        
        # 显示管理器输出
        output_formatter.memory_operation('manager_output', {
            'output': manager_output
        })
        
        # 执行记忆操作
        success, failure, details = memory_tools.execute_operations(manager_output)
        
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
    html_output_dir: Optional[Path] = None,
    enable_console: bool = True,
    memory_file_path: Optional[str] = None,
    user_profile: Optional[UserProfile] = None,
) -> Conversation:
    """生成对话，使用指定的输出格式化器
    
    这个函数负责核心的对话生成逻辑，输出格式完全由格式化器控制。
    这样实现了业务逻辑与输出展示的完全解耦。
    
    Args:
        scripts: 脚本列表
        tools: 工具列表
        output_formatter: 自定义输出格式化器。如果为None，则根据其他参数创建默认格式化器
        html_output_dir: HTML输出目录。如果指定，会同时输出HTML文件
        enable_console: 是否启用控制台输出（默认True）
        memory_file_path: 记忆文件路径。如果指定，会启用记忆管理功能
        user_profile: 用户档案。如果为None，会自动生成新的用户档案
    
    Returns:
        生成的对话对象
    
    Examples:
        # 只输出到控制台（默认）
        conversation = generate_conversation(scripts, tools)
        
        # 同时输出到控制台和HTML
        conversation = generate_conversation(scripts, tools, html_output_dir=Path("./output"))
        
        # 启用记忆管理
        conversation = generate_conversation(
            scripts, tools, 
            memory_file_path="/path/to/memories.json"
        )
        
        # 使用自定义用户档案
        custom_profile = UserProfile(name="张三", gender="男", home_address="北京市朝阳区xxx")
        conversation = generate_conversation(scripts, tools, user_profile=custom_profile)
        
        # 只输出到HTML
        conversation = generate_conversation(
            scripts, tools, 
            html_output_dir=Path("./output"),
            enable_console=False
        )
        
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
    
    # 如果没有指定输出格式化器，创建默认格式化器
    if output_formatter is None:
        formatters = []
        
        # 添加控制台格式化器
        if enable_console:
            formatters.append(ConsoleOutputFormatter())
        
        # 添加HTML格式化器
        if html_output_dir is not None:
            formatters.append(HTMLOutputFormatter(html_output_dir))
        
        # 如果没有任何格式化器，默认使用控制台
        if not formatters:
            formatters.append(ConsoleOutputFormatter())
        
        # 如果有多个格式化器，使用MultiOutputFormatter
        if len(formatters) > 1:
            output_formatter = MultiOutputFormatter(formatters)
        else:
            output_formatter = formatters[0]
    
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
            
            # 生成对话轮次
            while True:
                # 获取当前记忆列表（如果启用了记忆管理）
                memories = list(memory_tools._memories.values()) if memory_tools is not None else []
                
                # 生成用户轮次（传入用户档案和记忆）
                user_turn = user.generate_turn(script, session, tools, memories, user_profile, turn_id)
                session.turns.append(user_turn)
                output_formatter.turn_output(user_turn, turn_id)
                
                # 生成助手轮次（传入用户档案和记忆）
                assistant_turn = assistant.generate_turn(script, session, tools, memories, user_profile, turn_id)
                session.turns.append(assistant_turn)
                output_formatter.turn_output(assistant_turn, turn_id)
                
                # 处理记忆管理（如果启用）
                if memory_tools is not None:
                    current_timestamp = start_time if start_time is not None else datetime.now()
                    process_memory_for_turn(memory_tools, user_turn, assistant_turn, output_formatter, current_timestamp)
                
                turn_id += 1
                
                # 检查是否结束
                if user_turn.end or assistant_turn.end:
                    output_formatter.session_end()
                    break
            
            conversation.sessions.append(session)
        
        # 通知格式化器：对话完成
        output_formatter.conversation_complete(total_sessions)
        
    finally:
        # 确保完成输出（如关闭文件等）
        output_formatter.finalize()
    
    return conversation
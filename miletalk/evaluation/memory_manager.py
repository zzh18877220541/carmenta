# miletalk/evaluation/memory_manager.py
"""
记忆管理模块 - 处理 Carmenta 助手的记忆增删改操作

从 pipeline.py 中提取，仅在使用 Carmenta 助手时被调用。
"""
from __future__ import annotations

import json
import traceback
from datetime import datetime
from typing import Optional, TYPE_CHECKING

from miletalk.core.memorytools import MemoryTools
from miletalk.core.models import Turn

if TYPE_CHECKING:
    from miletalk.presentation.formatters.console import ConsoleOutputFormatter


# =================================================
# = Carmenta 组件延迟加载
# =================================================

# 缓存 Carmenta 组件（模块级别）
_carmenta_components = None

def get_carmenta_components():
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
# = 记忆管理
# =================================================

def process_memory_for_turn(
    memory_tools: MemoryTools,
    user_turn: Turn,
    assistant_turn: Turn,
    timestamp: datetime,
    prev_user_turn: Turn = None,
    prev_assistant_turn: Turn = None,
    formatter: Optional["ConsoleOutputFormatter"] = None,
    callbacks: list = None,
) -> None:
    """处理单轮对话的记忆管理（仅用于 Carmenta 助手）"""
    try:
        # 延迟加载 Carmenta 的 ManagerAgent
        memagent, _, _ = get_carmenta_components()
        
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

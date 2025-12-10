"""
Streaming Output Formatter - 流式输出格式化器

用于WebSocket实时推送对话生成进度
（未来实现）
"""

from .base import OutputFormatter
from miletalk.core.models import Turn


class StreamingFormatter(OutputFormatter):
    """流式/WebSocket格式化器
    
    通过WebSocket实时推送对话生成进度到前端
    前端可以实时显示对话生成过程
    
    TODO: 未来实现
    """
    
    def __init__(self, websocket=None):
        """初始化流式格式化器
        
        Args:
            websocket: WebSocket连接对象
        """
        self.websocket = websocket
    
    def session_start(self, session_id: int, total_sessions: int, scenario_name: str,
                      start_time=None, end_time=None, memory_topic_time=None):
        """会话开始"""
        # TODO: 实现WebSocket推送
        pass
    
    def turn_output(self, turn: Turn, turn_id: int):
        """输出单个对话轮次"""
        # TODO: 实现WebSocket推送
        pass
    
    def session_end(self):
        """会话结束"""
        # TODO: 实现WebSocket推送
        pass
    
    def conversation_complete(self, total_sessions: int):
        """对话完成"""
        # TODO: 实现WebSocket推送
        pass
    
    def finalize(self):
        """完成所有输出"""
        # TODO: 实现WebSocket推送
        pass


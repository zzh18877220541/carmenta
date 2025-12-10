"""
JSON API Output Formatter - JSON API输出格式化器

用于Web API，返回结构化的JSON数据
（未来实现）
"""

from .base import OutputFormatter
from miletalk.core.models import Turn


class JSONAPIFormatter(OutputFormatter):
    """JSON API格式化器
    
    用于Web API，将对话数据格式化为JSON结构
    前端可以通过API获取这些数据并实时渲染
    
    TODO: 未来实现
    """
    
    def __init__(self):
        self.data = {
            "sessions": [],
            "progress": 0,
            "status": "running"
        }
    
    def session_start(self, session_id: int, total_sessions: int, scenario_name: str,
                      start_time=None, end_time=None, memory_topic_time=None):
        """会话开始"""
        # TODO: 实现
        pass
    
    def turn_output(self, turn: Turn, turn_id: int):
        """输出单个对话轮次"""
        # TODO: 实现
        pass
    
    def session_end(self):
        """会话结束"""
        # TODO: 实现
        pass
    
    def conversation_complete(self, total_sessions: int):
        """对话完成"""
        # TODO: 实现
        pass
    
    def finalize(self):
        """完成所有输出"""
        # TODO: 实现
        pass
    
    def get_response(self):
        """获取API响应数据
        
        Returns:
            dict: 格式化后的JSON数据
        """
        return self.data


"""
Base Output Formatter - 输出格式化器基类

定义输出格式化器的统一接口
"""

from abc import ABC, abstractmethod
from typing import Optional, Dict
from miletalk.core.models import Turn, UserProfile


class OutputFormatter(ABC):
    """输出格式化器基类
    
    所有输出格式化器都应该继承此类并实现其抽象方法。
    这样可以确保业务逻辑与输出格式完全解耦。
    """
    
    @abstractmethod
    def user_profile_display(self, user_profile: UserProfile):
        """显示用户档案
        
        Args:
            user_profile: 用户档案对象
        """
        pass
    
    @abstractmethod
    def session_start(self, session_id: int, total_sessions: int, scenario_name: str,
                      start_time=None, end_time=None, memory_topic_time=None):
        """会话开始时调用
        
        Args:
            session_id: 当前会话ID
            total_sessions: 总会话数
            scenario_name: 场景名称
            start_time: 会话开始时间
            end_time: 会话结束时间
            memory_topic_time: 记忆话题时间
        """
        pass
    
    @abstractmethod
    def turn_output(self, turn: Turn, turn_id: int):
        """输出单个对话轮次
        
        Args:
            turn: 对话轮次对象
            turn_id: 轮次ID
        """
        pass
    
    def turn_start(self, speaker: str, turn_id: int):
        """输出轮次开始标题（可选实现）
        
        用于在工具调用之前输出轮次标题
        
        Args:
            speaker: "user" 或 "assistant"
            turn_id: 轮次 ID
        """
        pass
    
    def turn_content(self, turn: Turn):
        """输出轮次内容（可选实现）
        
        用于在工具调用之后输出轮次的文本内容和标记
        
        Args:
            turn: 对话轮次对象
        """
        pass
    
    @abstractmethod
    def session_end(self):
        """会话结束时调用"""
        pass
    
    @abstractmethod
    def conversation_complete(self, total_sessions: int):
        """所有对话完成时调用
        
        Args:
            total_sessions: 总会话数
        """
        pass
    
    @abstractmethod
    def memory_operation(self, operation_type: str, details: dict):
        """输出记忆操作
        
        Args:
            operation_type: 操作类型 ('add', 'update', 'delete', 'noop')
            details: 操作详情字典
        """
        pass
    
    @abstractmethod
    def finalize(self):
        """完成所有输出操作
        
        用于执行清理工作，如关闭文件、刷新缓冲区等
        """
        pass
    
    def thought_output(self, text: str, prefix: str = ""):
        """输出 AI 预告文本（可选实现）
        
        在调用工具之前输出 AI 说的话
        
        Args:
            text: AI 的预告文本
            prefix: 前缀
        """
        pass
    
    def tool_call_output(self, tool_call: dict, prefix: str = ""):
        """输出工具调用信息（可选实现）
        
        Args:
            tool_call: 工具调用字典（任意格式，直接 JSON 输出）
            prefix: 前缀（如 "[Router]" 或 "[SuperMate]"）
        """
        pass
    
    def tool_result_output(self, result: dict | str, prefix: str = "", max_length: int = 100):
        """输出工具结果信息（可选实现）
        
        Args:
            result: 工具执行结果（dict 或 str）
            prefix: 前缀
            max_length: 结果预览最大长度
        """
        pass
    
    def environment_output(self, description: str):
        """输出环境描述（可选实现）
        
        Args:
            description: 环境描述文本
        """
        pass
    
    def session_warning(self, message: str):
        """输出会话警告信息（可选实现）
        
        Args:
            message: 警告信息
        """
        pass
    
    def error_output(self, message: str):
        """输出错误信息（可选实现）
        
        Args:
            message: 错误信息
        """
        pass
    
    # ============================================================
    # 性能指标输出（可选实现）
    # ============================================================
    
    def assistant_latency(self, turn_id: int, latency_seconds: float):
        """输出助手回复延迟（可选实现）
        
        Args:
            turn_id: 轮次 ID
            latency_seconds: 延迟秒数
        """
        pass
    
    def session_metrics(self, session_id: int, visible_tokens: Dict[str, int], agent_stats: Dict[str, Dict]):
        """输出 session 级性能指标（可选实现）
        
        Args:
            session_id: 会话 ID
            visible_tokens: 可见 token 统计 {"user": N, "assistant": N, "total": N}
            agent_stats: 各 agent 的 token 统计 {"agent_name": {"input": N, "output": N, "cost": F}}
        """
        pass
    
    def conversation_metrics(self, total_time: float, total_input_tokens: int,
                             total_output_tokens: int, total_cost_usd: float):
        """输出 conversation 级性能汇总（可选实现）
        
        Args:
            total_time: 总耗时（秒）
            total_input_tokens: 总输入 token 数
            total_output_tokens: 总输出 token 数
            total_cost_usd: 总花费（美元）
        """
        pass


class MultiOutputFormatter(OutputFormatter):
    """多输出格式化器
    
    允许同时使用多个格式化器，例如同时输出到控制台和HTML文件
    """
    
    def __init__(self, formatters: list[OutputFormatter]):
        """初始化多输出格式化器
        
        Args:
            formatters: 格式化器列表
        """
        self.formatters = formatters
    
    def user_profile_display(self, user_profile: UserProfile):
        """所有格式化器的用户档案显示"""
        for formatter in self.formatters:
            formatter.user_profile_display(user_profile)
    
    def session_start(self, session_id: int, total_sessions: int, scenario_name: str,
                      start_time=None, end_time=None, memory_topic_time=None):
        """所有格式化器的会话开始"""
        for formatter in self.formatters:
            formatter.session_start(session_id, total_sessions, scenario_name,
                                   start_time, end_time, memory_topic_time)
    
    def turn_output(self, turn: Turn, turn_id: int):
        """所有格式化器的轮次输出"""
        for formatter in self.formatters:
            formatter.turn_output(turn, turn_id)
    
    def turn_start(self, speaker: str, turn_id: int):
        """所有格式化器的轮次开始"""
        for formatter in self.formatters:
            formatter.turn_start(speaker, turn_id)
    
    def turn_content(self, turn: Turn):
        """所有格式化器的轮次内容"""
        for formatter in self.formatters:
            formatter.turn_content(turn)
    
    def session_end(self):
        """所有格式化器的会话结束"""
        for formatter in self.formatters:
            formatter.session_end()
    
    def conversation_complete(self, total_sessions: int):
        """所有格式化器的对话完成"""
        for formatter in self.formatters:
            formatter.conversation_complete(total_sessions)
    
    def memory_operation(self, operation_type: str, details: dict):
        """所有格式化器的记忆操作"""
        for formatter in self.formatters:
            formatter.memory_operation(operation_type, details)
    
    def thought_output(self, text: str, prefix: str = ""):
        """所有格式化器的 AI 预告输出"""
        for formatter in self.formatters:
            formatter.thought_output(text, prefix)
    
    def tool_call_output(self, tool_call: dict, prefix: str = ""):
        """所有格式化器的工具调用输出"""
        for formatter in self.formatters:
            formatter.tool_call_output(tool_call, prefix)
    
    def tool_result_output(self, result: dict | str, prefix: str = "", max_length: int = 100):
        """所有格式化器的工具结果输出"""
        for formatter in self.formatters:
            formatter.tool_result_output(result, prefix, max_length)
    
    def environment_output(self, description: str):
        """所有格式化器的环境描述输出"""
        for formatter in self.formatters:
            formatter.environment_output(description)
    
    def session_warning(self, message: str):
        """所有格式化器的会话警告输出"""
        for formatter in self.formatters:
            formatter.session_warning(message)
    
    def error_output(self, message: str):
        """所有格式化器的错误输出"""
        for formatter in self.formatters:
            formatter.error_output(message)
    
    def finalize(self):
        """所有格式化器的最终化"""
        for formatter in self.formatters:
            formatter.finalize()
    
    def assistant_latency(self, turn_id: int, latency_seconds: float):
        """所有格式化器的助手延迟输出"""
        for formatter in self.formatters:
            formatter.assistant_latency(turn_id, latency_seconds)
    
    def session_metrics(self, session_id: int, visible_tokens: Dict[str, int], agent_stats: Dict[str, Dict]):
        """所有格式化器的 session 指标输出"""
        for formatter in self.formatters:
            formatter.session_metrics(session_id, visible_tokens, agent_stats)
    
    def conversation_metrics(self, total_time: float, total_input_tokens: int,
                             total_output_tokens: int, total_cost_usd: float):
        """所有格式化器的 conversation 指标输出"""
        for formatter in self.formatters:
            formatter.conversation_metrics(total_time, total_input_tokens,
                                          total_output_tokens, total_cost_usd)


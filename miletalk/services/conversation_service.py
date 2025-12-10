"""
Conversation Service - 对话生成服务

封装对话生成的业务逻辑，提供统一的服务接口
（未来实现）
"""

from typing import List, Optional
from pathlib import Path
from miletalk.core.models import Script, ToolCall, Conversation
from miletalk.presentation.formatters.base import OutputFormatter


class ConversationService:
    """对话生成服务
    
    封装对话生成的完整流程，包括：
    - 脚本管理
    - 对话生成
    - 输出格式化
    - 数据持久化
    
    TODO: 未来实现
    """
    
    def __init__(self):
        pass
    
    def generate(
        self,
        scripts: List[Script],
        tools: List[ToolCall],
        output_formatter: Optional[OutputFormatter] = None
    ) -> Conversation:
        """生成对话
        
        Args:
            scripts: 脚本列表
            tools: 工具列表
            output_formatter: 输出格式化器
            
        Returns:
            生成的对话对象
        """
        # TODO: 实现
        pass
    
    def save(self, conversation: Conversation, output_dir: Path):
        """保存对话到文件
        
        Args:
            conversation: 对话对象
            output_dir: 输出目录
        """
        # TODO: 实现
        pass


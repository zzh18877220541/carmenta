"""
Presentation Layer - 表示层

负责数据的展示和输出格式化
"""

from .formatters.console import ConsoleOutputFormatter
from .formatters.html import HTMLOutputFormatter

__all__ = [
    "ConsoleOutputFormatter",
    "HTMLOutputFormatter",
]


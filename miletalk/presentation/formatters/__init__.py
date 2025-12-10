"""
Formatters - 输出格式化器

提供多种输出格式的适配器
"""

from .base import OutputFormatter
from .console import ConsoleOutputFormatter
from .html import HTMLOutputFormatter

__all__ = [
    "OutputFormatter",
    "ConsoleOutputFormatter",
    "HTMLOutputFormatter",
]


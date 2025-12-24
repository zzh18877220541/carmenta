"""
Formatters - 输出格式化器

提供多种输出格式的适配器
"""

from .base import OutputFormatter, MultiOutputFormatter
from .console import ConsoleOutputFormatter

__all__ = [
    "OutputFormatter",
    "MultiOutputFormatter",
    "ConsoleOutputFormatter",
]


"""
输出修复模块 (Output Patches)
用于修复 LLM 输出中的常见格式问题
"""

import re
import json
from typing import Any, Dict


def fix_json_markdown_wrapper(raw_output: str) -> str:
    """
    修复 LLM 输出中多余的 markdown 代码块包装
    
    LLM 经常会输出如下格式：
    ```json
    {"key": "value"}
    ```
    
    这个函数会检测并移除多余的 ```json 和 ``` 标记
    
    Args:
        raw_output: LLM 的原始输出字符串
    
    Returns:
        修复后的字符串（如果没有问题则返回原始字符串）
    
    Examples:
        >>> fix_json_markdown_wrapper('```json\\n{"key": "value"}\\n```')
        '{"key": "value"}'
        
        >>> fix_json_markdown_wrapper('{"key": "value"}')
        '{"key": "value"}'
    """
    if not isinstance(raw_output, str):
        return raw_output
    
    # 去除首尾空白
    output = raw_output.strip()
    
    # 检测是否以 ```json 或 ``` 开头
    if output.startswith('```json'):
        # 移除开头的 ```json
        output = output[7:].lstrip('\n')
        
        # 移除结尾的 ```
        if output.endswith('```'):
            output = output[:-3].rstrip('\n')
    
    elif output.startswith('```'):
        # 移除开头的 ```
        output = output[3:].lstrip('\n')
        
        # 移除结尾的 ```
        if output.endswith('```'):
            output = output[:-3].rstrip('\n')
    
    return output.strip()


def fix_json_output(raw_output) -> str:
    """
    综合修复 JSON 输出的各种问题
    
    这是一个综合方法，会依次应用所有修复补丁
    支持接收 AIMessage 对象或字符串
    
    Args:
        raw_output: LLM 的原始输出（可以是 AIMessage 对象或字符串）
    
    Returns:
        修复后的字符串
    """
    # 从 AIMessage 中提取内容（如果是 AIMessage 对象）
    if hasattr(raw_output, 'content'):
        output = raw_output.content
    else:
        output = raw_output
    
    # 确保是字符串
    if not isinstance(output, str):
        output = str(output)
    
    # 1. 修复 markdown 代码块包装
    output = fix_json_markdown_wrapper(output)
    
    # 2. 修复中文引号问题（"" → ""）
    # 这可能导致 JSON 解析错误
    output = fix_chinese_quotes_in_json(output)
    
    return output


def fix_chinese_quotes_in_json(text: str) -> str:
    """
    修复 JSON 中的中文引号问题
    
    LLM 有时会在 JSON 字符串值中使用中文引号 "" 或 ''，
    这会导致 JSON 解析错误。
    
    这个函数会尝试将字符串值内部的中文引号转换为转义的英文引号。
    
    Args:
        text: JSON 字符串
    
    Returns:
        修复后的 JSON 字符串
    """
    # 简单处理：将中文引号替换为转义的英文引号
    # 注意：这是一个简化的处理，可能在某些边缘情况下不完美
    
    # 先尝试直接解析，如果成功就不需要修复
    try:
        json.loads(text)
        return text
    except:
        pass
    
    # 替换中文引号为转义的英文引号
    result = []
    in_string = False
    i = 0
    
    # 中文双引号和单引号字符
    chinese_double_quotes = '""'
    chinese_single_quotes = "''''"
    
    while i < len(text):
        char = text[i]
        
        # 检测字符串边界（英文双引号）
        if char == '"' and (i == 0 or text[i-1] != '\\'):
            in_string = not in_string
            result.append(char)
        # 在字符串内部，替换中文引号
        elif in_string and char in chinese_double_quotes:
            result.append('\\"')
        elif in_string and char in chinese_single_quotes:
            result.append("\\'")
        else:
            result.append(char)
        
        i += 1
    
    return ''.join(result)


def validate_and_fix_json(raw_output: str) -> Dict[str, Any]:
    """
    验证并修复 JSON 输出，返回解析后的字典
    
    Args:
        raw_output: LLM 的原始输出字符串
    
    Returns:
        解析后的 JSON 字典
    
    Raises:
        json.JSONDecodeError: 如果修复后仍然无法解析
    """
    # 先应用修复
    fixed_output = fix_json_output(raw_output)
    
    # 尝试解析
    try:
        return json.loads(fixed_output)
    except json.JSONDecodeError as e:
        # 如果还是失败，提供更详细的错误信息
        raise json.JSONDecodeError(
            f"修复后仍无法解析 JSON: {e.msg}\n原始输出: {raw_output[:200]}...",
            e.doc,
            e.pos
        )


# 导出的公共 API
__all__ = [
    'fix_json_markdown_wrapper',
    'fix_json_output',
    'validate_and_fix_json',
]


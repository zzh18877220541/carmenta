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


def fix_missing_comma(text: str) -> str:
    """
    修复 JSON 中缺少逗号的问题
    
    LLM 有时会输出缺少逗号的 JSON，例如：
    {
        "text": "..."
        "answer": false
    }
    
    应该是：
    {
        "text": "...",
        "answer": false
    }
    
    Args:
        text: JSON 字符串
    
    Returns:
        修复后的 JSON 字符串
    """
    # 先尝试直接解析，如果成功就不需要修复
    try:
        json.loads(text)
        return text
    except:
        pass
    
    # 修复模式：在 "value" 后面、下一个 "key" 前面添加逗号
    # 匹配：结尾引号/数字/布尔值/null/右括号 + 空白 + 开头引号
    patterns = [
        # "value"\n    "key" -> "value",\n    "key"
        (r'(")\s*\n(\s*")', r'\1,\n\2'),
        # "value"    "key" (同一行) -> "value", "key"
        (r'(")\s+(")', r'\1, \2'),
        # false/true/null\n    "key" -> false/true/null,\n    "key"
        (r'(false|true|null)\s*\n(\s*")', r'\1,\n\2'),
        # }\n    "key" -> },\n    "key"
        (r'(\})\s*\n(\s*")', r'\1,\n\2'),
        # ]\n    "key" -> ],\n    "key"
        (r'(\])\s*\n(\s*")', r'\1,\n\2'),
        # 数字\n    "key" -> 数字,\n    "key"
        (r'(\d)\s*\n(\s*")', r'\1,\n\2'),
    ]
    
    result = text
    for pattern, replacement in patterns:
        result = re.sub(pattern, replacement, result)
    
    return result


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
    
    # 2. 修复字符串值内部的引号（中文引号 "" → 「」）
    output = fix_quotes_in_json_values(output)
    
    # 3. 修复字符串值内部未转义的英文引号（后备方案）
    output = fix_unescaped_quotes_in_json(output)
    
    # 4. 修复缺少逗号的问题
    output = fix_missing_comma(output)
    
    return output


def fix_quotes_in_json_values(text: str) -> str:
    """
    修复 JSON 字符串值内部的引号问题（中文引号和未转义的英文引号）
    
    LLM 有时会在 JSON 字符串值中使用中文引号 "" 或未转义的英文引号，
    这会导致 JSON 解析错误。
    
    这个函数会：
    1. 先尝试直接解析，成功则返回
    2. 如果失败，逐行处理 JSON，只修复字符串值内部的引号
    
    Args:
        text: JSON 字符串
    
    Returns:
        修复后的 JSON 字符串
    """
    # 先尝试直接解析，如果成功就不需要修复
    try:
        json.loads(text)
        return text
    except:
        pass
    
    # 逐行处理，只修复字符串值内部的引号
    lines = text.split('\n')
    fixed_lines = []
    
    for line in lines:
        # 匹配 "key": "value" 或 "key": "value", 格式的行
        # 注意：value 可能包含中文引号或未转义的英文引号
        match = re.match(r'^(\s*"[^"]+"\s*:\s*")(.*)(",?\s*)$', line)
        if match:
            prefix = match.group(1)   # 如: '    "text": "'
            content = match.group(2)  # 字符串值内容
            suffix = match.group(3)   # 如: '",' 或 '"'
            
            # 只替换内容中的中文引号为书名号
            content = content.replace('"', '「')
            content = content.replace('"', '」')
            content = content.replace(''', '『')
            content = content.replace(''', '』')
            
            fixed_lines.append(prefix + content + suffix)
        else:
            fixed_lines.append(line)
    
    result = '\n'.join(fixed_lines)
    
    # 再次尝试解析
    try:
        json.loads(result)
        return result
    except:
        pass
    
    # 如果还是失败，返回原始文本（让后续处理尝试）
    return result


# 保持旧函数名的兼容性
def fix_chinese_quotes_in_json(text: str) -> str:
    """兼容旧版本，调用新函数"""
    return fix_quotes_in_json_values(text)


def fix_unescaped_quotes_in_json(text: str) -> str:
    """
    修复 JSON 字符串值内部未转义的英文引号（使用更激进的策略）
    
    这是一个后备方案，当 fix_quotes_in_json_values 无法修复时使用
    """
    # 先尝试直接解析，如果成功就不需要修复
    try:
        json.loads(text)
        return text
    except:
        pass
    
    # 更激进的策略：在 JSON 值内部，将看起来像引用的模式替换为书名号
    # 匹配模式：在已知的 JSON 结构内，找到 "内容" 这样的子串
    
    lines = text.split('\n')
    fixed_lines = []
    
    for line in lines:
        # 匹配 "key": "value" 格式
        match = re.match(r'^(\s*"[^"]+"\s*:\s*")(.*)(",?\s*)$', line)
        if match:
            prefix = match.group(1)
            content = match.group(2)
            suffix = match.group(3)
            
            # 在内容中，将 "xxx" 模式（短引用）替换为 「xxx」
            # 限制长度避免误匹配整个字符串
            content = re.sub(r'"([^"]{1,30})"', r'「\1」', content)
            
            fixed_lines.append(prefix + content + suffix)
        else:
            fixed_lines.append(line)
    
    return '\n'.join(fixed_lines)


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
    'fix_missing_comma',
    'fix_quotes_in_json_values',
    'fix_chinese_quotes_in_json',  # 兼容旧版
    'fix_unescaped_quotes_in_json',
    'fix_json_output',
    'validate_and_fix_json',
]


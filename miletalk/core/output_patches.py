"""
输出修复模块 (Output Patches)
用于修复 LLM 输出中的常见格式问题

设计原则：
1. 只做必要的修复，不做过度处理
2. 能解析就不修复（先尝试 json.loads）
3. 修复顺序：先处理结构问题，再处理内容问题
"""

import re
import json
from typing import Any, Dict


def extract_json_from_text(text: str) -> str:
    """
    从混合文本中提取 JSON 对象或数组
    
    处理情况：
    - LLM 输出了大段思考过程后才输出 JSON
    - JSON 前后有多余文本
    
    提取策略：
    1. 找到第一个 { 或 [
    2. 用括号匹配找到对应的 } 或 ]
    3. 返回完整的 JSON 字符串
    """
    if not isinstance(text, str):
        return text
    
    text = text.strip()
    
    # 先检查是否已经是有效 JSON
    try:
        json.loads(text)
        return text
    except:
        pass
    
    # 找第一个 { 或 [
    obj_start = text.find('{')
    arr_start = text.find('[')
    
    if obj_start == -1 and arr_start == -1:
        return text
    
    # 确定起始位置和对应的括号类型
    if obj_start == -1:
        start = arr_start
        open_char, close_char = '[', ']'
    elif arr_start == -1:
        start = obj_start
        open_char, close_char = '{', '}'
    else:
        if obj_start < arr_start:
            start = obj_start
            open_char, close_char = '{', '}'
        else:
            start = arr_start
            open_char, close_char = '[', ']'
    
    # 用括号匹配找到结束位置
    depth = 0
    in_string = False
    escape = False
    end = start
    
    for i, char in enumerate(text[start:], start):
        if escape:
            escape = False
            continue
        
        if char == '\\':
            escape = True
            continue
        
        if char == '"':
            in_string = not in_string
            continue
        
        if in_string:
            continue
        
        if char == open_char:
            depth += 1
        elif char == close_char:
            depth -= 1
            if depth == 0:
                end = i + 1
                break
    
    if depth == 0 and end > start:
        extracted = text[start:end]
        # 验证提取的是否是有效 JSON
        try:
            json.loads(extracted)
            return extracted
        except:
            pass
    
    return text


def fix_json_markdown_wrapper(raw_output: str) -> str:
    """
    修复 LLM 输出中多余的 markdown 代码块包装
    
    处理情况：
    - ```json\n{...}\n```
    - ```\n{...}\n```
    """
    if not isinstance(raw_output, str):
        return raw_output
    
    output = raw_output.strip()
    
    # 处理 ```json 开头
    if output.startswith('```json'):
        output = output[7:].lstrip('\n')
        if output.endswith('```'):
            output = output[:-3].rstrip('\n')
    # 处理 ``` 开头
    elif output.startswith('```'):
        output = output[3:].lstrip('\n')
        if output.endswith('```'):
            output = output[:-3].rstrip('\n')
    
    return output.strip()


def fix_missing_comma(text: str) -> str:
    """
    修复 JSON 中缺少逗号的问题
    
    处理情况：
    {
        "text": "..."
        "answer": false    <- 这里缺少逗号
    }
    """
    try:
        json.loads(text)
        return text
    except:
        pass
    
    patterns = [
        # "value"\n    "key" -> "value",\n    "key"
        (r'(")\s*\n(\s*")', r'\1,\n\2'),
        # "value"    "key" (同一行) -> "value", "key"
        (r'(")\s+(")', r'\1, \2'),
        # false/true/null\n    "key"
        (r'(false|true|null)\s*\n(\s*")', r'\1,\n\2'),
        # }\n    "key"
        (r'(\})\s*\n(\s*")', r'\1,\n\2'),
        # ]\n    "key"
        (r'(\])\s*\n(\s*")', r'\1,\n\2'),
        # 数字\n    "key"
        (r'(\d)\s*\n(\s*")', r'\1,\n\2'),
    ]
    
    result = text
    for pattern, replacement in patterns:
        result = re.sub(pattern, replacement, result)
    
    return result


def normalize_quotes_in_string_values(text: str) -> str:
    """
    规范化 JSON 字符串值内部的引号
    
    核心思路：
    1. 用正则精确定位每个 JSON 字符串值的内容
    2. 只在字符串内容中进行替换，不动 JSON 结构
    
    处理情况：
    - 中文引号 "" → 英文引号 ""（然后转义）
    - 未转义的英文引号 → 转义
    - 无效的转义序列 \「 → 「
    """
    try:
        json.loads(text)
        return text
    except:
        pass
    
    def process_string_content(content: str) -> str:
        """处理字符串值的内容（不包括外层引号）"""
        result = content
        
        # Step 1: 先移除所有无效的转义（\后跟非法字符）
        # JSON 合法转义: \" \\ \/ \b \f \n \r \t \uXXXX
        # 移除 \ 后跟中文字符的情况
        result = re.sub(r'\\([^\\"\/bfnrtu])', r'\1', result)
        
        # Step 2: 将中文引号转为英文引号
        result = result.replace('"', '"')
        result = result.replace('"', '"')
        result = result.replace(''', "'")
        result = result.replace(''', "'")
        
        # Step 3: 转义未转义的英文双引号
        # 匹配前面不是 \ 的 "
        result = re.sub(r'(?<!\\)"', r'\\"', result)
        
        return result
    
    # 逐行处理
    lines = text.split('\n')
    fixed_lines = []
    
    for line in lines:
        # 匹配 "key": "value" 或 "key": "value", 格式
        # 使用非贪婪匹配获取 value 内容
        match = re.match(r'^(\s*"[^"]+"\s*:\s*")(.*)(",?\s*)$', line)
        if match:
            prefix = match.group(1)   # '    "text": "'
            content = match.group(2)  # 字符串值内容
            suffix = match.group(3)   # '",' 或 '"'
            
            # 处理内容
            fixed_content = process_string_content(content)
            fixed_lines.append(prefix + fixed_content + suffix)
        else:
            fixed_lines.append(line)
    
    return '\n'.join(fixed_lines)
    

def fix_json_output(raw_output) -> str:
    """
    综合修复 JSON 输出的各种问题
    
    处理顺序：
    1. 提取 AIMessage 内容
    2. 移除 markdown 包装
    3. 从混合文本中提取 JSON（处理思考过程）
    4. 规范化字符串值中的引号
    5. 修复缺少的逗号
    """
    # 从 AIMessage 中提取内容
    if hasattr(raw_output, 'content'):
        output = raw_output.content
    else:
        output = raw_output
    
    if not isinstance(output, str):
        output = str(output)
    
    # 如果已经是有效 JSON，直接返回
    try:
        json.loads(output.strip())
        return output
    except:
        pass
    
    # Step 1: 移除 markdown 包装
    output = fix_json_markdown_wrapper(output)
    
    # 再次尝试
    try:
        json.loads(output)
        return output
    except:
        pass
    
    # Step 2: 从混合文本中提取 JSON（处理 LLM 输出思考过程的情况）
    output = extract_json_from_text(output)
    
    # 再次尝试
    try:
        json.loads(output)
        return output
    except:
        pass
    
    # Step 3: 规范化引号
    output = normalize_quotes_in_string_values(output)
            
    # 再次尝试
    try:
        json.loads(output)
        return output
    except:
        pass
    
    # Step 4: 修复缺少的逗号
    output = fix_missing_comma(output)
    
    return output


def validate_and_fix_json(raw_output: str) -> Dict[str, Any]:
    """
    验证并修复 JSON 输出，返回解析后的字典
    """
    fixed_output = fix_json_output(raw_output)
    
    try:
        return json.loads(fixed_output)
    except json.JSONDecodeError as e:
        raise json.JSONDecodeError(
            f"修复后仍无法解析 JSON: {e.msg}\n原始输出: {raw_output[:200]}...",
            e.doc,
            e.pos
        )


# 兼容旧 API
fix_quotes_in_json_values = normalize_quotes_in_string_values
fix_chinese_quotes_in_json = normalize_quotes_in_string_values
fix_invalid_escape_sequences = lambda x: x  # 已整合到 normalize_quotes_in_string_values
fix_unescaped_quotes_in_json = lambda x: x  # 已整合到 normalize_quotes_in_string_values


# 导出的公共 API
__all__ = [
    'extract_json_from_text',
    'fix_json_markdown_wrapper',
    'fix_missing_comma',
    'normalize_quotes_in_string_values',
    'fix_json_output',
    'validate_and_fix_json',
    # 兼容旧 API
    'fix_quotes_in_json_values',
    'fix_chinese_quotes_in_json',
    'fix_invalid_escape_sequences',
    'fix_unescaped_quotes_in_json',
]

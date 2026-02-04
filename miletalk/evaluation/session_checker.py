# miletalk/evaluation/session_checker.py
"""
会话质量检测入口模块

提供统一的会话质量检测接口，包含：
1. 重复内容检测（算法实现）- 使用 SequenceMatcher
2. 角色互换检测（LLM Agent 实现）- 使用 SessionQualityAgent
"""
from __future__ import annotations
from typing import List, Tuple, Optional
from difflib import SequenceMatcher

from miletalk.core.models import Turn


# 配置常量
REPETITION_THRESHOLD = 0.85  # 重复检测相似度阈值
CONSECUTIVE_REPETITIONS = 2  # 连续重复次数阈值
MIN_TURNS_FOR_CHECK = 4      # 开始检测所需的最小轮次数


def _detect_repetition(turns: List[Turn], threshold: float = REPETITION_THRESHOLD) -> Tuple[bool, str]:
    """
    检测重复内容
    
    算法：比较同一角色的相邻发言，如果连续 CONSECUTIVE_REPETITIONS 次
    相似度超过阈值，则判定为重复。
    
    Args:
        turns: 对话轮次列表
        threshold: 相似度阈值
        
    Returns:
        (is_repetitive, reason) 元组
    """
    if len(turns) < 4:
        return False, ""
    
    # 分别检测用户和助手的发言
    user_turns = [t for t in turns if t.speaker == "user" and t.text]
    assistant_turns = [t for t in turns if t.speaker == "assistant" and t.text]
    
    # 检测用户发言重复
    user_repetition_count = 0
    for i in range(1, len(user_turns)):
        text1 = user_turns[i-1].text or ""
        text2 = user_turns[i].text or ""
        if text1 and text2:
            similarity = SequenceMatcher(None, text1, text2).ratio()
            if similarity >= threshold:
                user_repetition_count += 1
                if user_repetition_count >= CONSECUTIVE_REPETITIONS:
                    return True, f"用户发言连续重复 ({similarity:.2%} 相似度)"
            else:
                user_repetition_count = 0
    
    # 检测助手发言重复
    assistant_repetition_count = 0
    for i in range(1, len(assistant_turns)):
        text1 = assistant_turns[i-1].text or ""
        text2 = assistant_turns[i].text or ""
        if text1 and text2:
            similarity = SequenceMatcher(None, text1, text2).ratio()
            if similarity >= threshold:
                assistant_repetition_count += 1
                if assistant_repetition_count >= CONSECUTIVE_REPETITIONS:
                    return True, f"助手发言连续重复 ({similarity:.2%} 相似度)"
            else:
                assistant_repetition_count = 0
    
    return False, ""


def should_terminate_session(
    turns: List[Turn],
    callbacks: Optional[list] = None,
    enable_repetition_check: bool = True,
    enable_role_swap_check: bool = True,
) -> Tuple[bool, str]:
    """
    检测是否应该终止会话
    
    检测项：
    1. 重复内容（算法，快速）
    2. 角色互换（LLM Agent）
    
    Args:
        turns: 会话中的所有轮次
        callbacks: LangChain 回调列表（用于角色互换检测）
        enable_repetition_check: 是否启用重复检测
        enable_role_swap_check: 是否启用角色互换检测
        
    Returns:
        (should_terminate, reason) 元组：
        - should_terminate: 是否应该终止会话
        - reason: 终止原因（空字符串表示不需要终止）
    """
    # 轮次不足，不检测
    if len(turns) < MIN_TURNS_FOR_CHECK:
        return False, ""
    
    # 取最近的轮次进行检测
    recent_turns = turns[-6:]
    
    # 1. 重复内容检测（算法，快速，优先执行）
    if enable_repetition_check:
        is_repetitive, repetition_reason = _detect_repetition(recent_turns)
        if is_repetitive:
            return True, f"检测到重复内容: {repetition_reason}"
    
    # 2. 角色互换检测（LLM Agent）
    if enable_role_swap_check:
        # 延迟导入，避免循环依赖
        from miletalk.evaluation.agents.session_quality import session_quality_agent
        
        has_swap, swap_reasoning = session_quality_agent.check_role_swap(
            recent_turns, 
            callbacks=callbacks
        )
        if has_swap:
            return True, f"检测到角色互换: {swap_reasoning}"
    
    return False, ""


def check_session_quality(
    turns: List[Turn],
    callbacks: Optional[list] = None,
) -> dict:
    """
    全面检查会话质量（不触发终止，仅返回检测结果）
    
    Args:
        turns: 会话中的所有轮次
        callbacks: LangChain 回调列表
        
    Returns:
        包含各项检测结果的字典：
        {
            "repetition": {"detected": bool, "reason": str},
            "role_swap": {"detected": bool, "reason": str},
            "should_terminate": bool,
            "termination_reason": str,
        }
    """
    result = {
        "repetition": {"detected": False, "reason": ""},
        "role_swap": {"detected": False, "reason": ""},
        "should_terminate": False,
        "termination_reason": "",
    }
    
    if len(turns) < MIN_TURNS_FOR_CHECK:
        return result
    
    recent_turns = turns[-6:]
    
    # 重复检测
    is_repetitive, repetition_reason = _detect_repetition(recent_turns)
    result["repetition"] = {"detected": is_repetitive, "reason": repetition_reason}
    
    # 角色互换检测
    from miletalk.evaluation.agents.session_quality import session_quality_agent
    has_swap, swap_reasoning = session_quality_agent.check_role_swap(
        recent_turns, 
        callbacks=callbacks
    )
    result["role_swap"] = {"detected": has_swap, "reason": swap_reasoning}
    
    # 汇总
    if is_repetitive:
        result["should_terminate"] = True
        result["termination_reason"] = f"检测到重复内容: {repetition_reason}"
    elif has_swap:
        result["should_terminate"] = True
        result["termination_reason"] = f"检测到角色互换: {swap_reasoning}"
    
    return result

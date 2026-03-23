"""
会话质量检测入口模块

提供统一的会话质量检测接口：
- 重复内容检测（算法实现）- 使用 SequenceMatcher
"""
from __future__ import annotations
from typing import List, Tuple
from difflib import SequenceMatcher

from miletalk.core.models import Turn

from miletalk.configs import (
    REPETITION_THRESHOLD,
    CONSECUTIVE_REPETITIONS,
    MIN_TURNS_FOR_CHECK,
)


def _detect_repetition(turns: List[Turn], threshold: float = REPETITION_THRESHOLD) -> Tuple[bool, str]:
    """检测重复内容。

    比较同一角色的相邻发言，如果连续 CONSECUTIVE_REPETITIONS 次
    相似度超过阈值，则判定为重复。
    """
    if len(turns) < 4:
        return False, ""

    user_turns = [t for t in turns if t.speaker == "user" and t.text]
    assistant_turns = [t for t in turns if t.speaker == "assistant" and t.text]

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
    callbacks=None,
    enable_repetition_check: bool = True,
    **_kwargs,
) -> Tuple[bool, str]:
    """检测是否应该终止会话（仅重复内容检测）。"""
    if len(turns) < MIN_TURNS_FOR_CHECK:
        return False, ""

    recent_turns = turns[-6:]

    if enable_repetition_check:
        is_repetitive, repetition_reason = _detect_repetition(recent_turns)
        if is_repetitive:
            return True, f"检测到重复内容: {repetition_reason}"

    return False, ""

"""
分块策略模块

支持三种策略 (RAG_CHUNK_STRATEGY):
- turn:        每个 user+assistant turn pair 作为一个 chunk（论文主流：LoCoMo, LongMemEval, BEAM）
- session:     整个会话作为一个 chunk（论文参考：MemoryBench, MemoryArena）
- fixed_token: 固定 token 大小分块 + overlap（论文参考：MemoryAgentBench 512/4096, LongBench 200/500 words）
"""

import os
import logging
from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


class ChunkStrategy(Enum):
    TURN = "turn"
    SESSION = "session"
    FIXED_TOKEN = "fixed_token"


@dataclass
class Chunk:
    text: str
    metadata: Dict = field(default_factory=dict)


# ============================================================
# Turn 级分块
# ============================================================


def chunk_turn(
    user_msg: str,
    assistant_msg: str,
    metadata: Optional[Dict] = None,
) -> List[Chunk]:
    """
    将一个 user+assistant 轮次合并为一个 chunk

    论文参考：BEAM 按 user-assistant turn pair 作为 retrieval 单元
    """
    text = f"用户: {user_msg}\n助手: {assistant_msg}"
    meta = dict(metadata or {})
    meta["chunk_strategy"] = "turn"
    return [Chunk(text=text, metadata=meta)]


# ============================================================
# Session 级分块
# ============================================================


def chunk_session(
    session_history: List[Dict],
    metadata: Optional[Dict] = None,
) -> List[Chunk]:
    """
    将整个会话合并为一个 chunk

    session_history: [{"role": "user"/"assistant", "content": "..."}]
    """
    if not session_history:
        return []
    parts = []
    for msg in session_history:
        role = "用户" if msg["role"] == "user" else "助手"
        parts.append(f"{role}: {msg['content']}")
    text = "\n".join(parts)
    meta = dict(metadata or {})
    meta["chunk_strategy"] = "session"
    meta["turn_count"] = len(session_history) // 2
    return [Chunk(text=text, metadata=meta)]


# ============================================================
# Fixed-Token 分块
# ============================================================


def _estimate_tokens(text: str) -> int:
    """粗略估算 token 数（中文约 1 字 = 1.5 token，英文约 1 词 = 1.3 token）"""
    cn_chars = sum(1 for c in text if "\u4e00" <= c <= "\u9fff")
    remaining = len(text) - cn_chars
    words = remaining / 5
    return int(cn_chars * 1.5 + words * 1.3)


def chunk_fixed_token(
    session_history: List[Dict],
    metadata: Optional[Dict] = None,
    chunk_size: int = 512,
    chunk_overlap: int = 64,
) -> List[Chunk]:
    """
    将会话按固定 token 大小分块

    论文参考：
    - MemoryAgentBench: 512 / 4096 tokens
    - LongBench: 200 / 500 words
    - AMA-Bench (MemoRAG): 512 tokens
    """
    if not session_history:
        return []

    parts = []
    for msg in session_history:
        role = "用户" if msg["role"] == "user" else "助手"
        parts.append(f"{role}: {msg['content']}")
    full_text = "\n".join(parts)

    sentences = full_text.split("\n")
    chunks: List[Chunk] = []
    current_lines: List[str] = []
    current_tokens = 0

    for line in sentences:
        line_tokens = _estimate_tokens(line)
        if current_tokens + line_tokens > chunk_size and current_lines:
            chunk_text = "\n".join(current_lines)
            meta = dict(metadata or {})
            meta["chunk_strategy"] = "fixed_token"
            meta["chunk_index"] = len(chunks)
            chunks.append(Chunk(text=chunk_text, metadata=meta))

            # overlap: 保留最后几行
            overlap_lines: List[str] = []
            overlap_tokens = 0
            for prev_line in reversed(current_lines):
                prev_tokens = _estimate_tokens(prev_line)
                if overlap_tokens + prev_tokens > chunk_overlap:
                    break
                overlap_lines.insert(0, prev_line)
                overlap_tokens += prev_tokens
            current_lines = overlap_lines
            current_tokens = overlap_tokens

        current_lines.append(line)
        current_tokens += line_tokens

    if current_lines:
        chunk_text = "\n".join(current_lines)
        meta = dict(metadata or {})
        meta["chunk_strategy"] = "fixed_token"
        meta["chunk_index"] = len(chunks)
        chunks.append(Chunk(text=chunk_text, metadata=meta))

    return chunks


# ============================================================
# 统一入口
# ============================================================


def get_chunk_strategy() -> ChunkStrategy:
    raw = os.getenv("RAG_CHUNK_STRATEGY", "turn").lower()
    try:
        return ChunkStrategy(raw)
    except ValueError:
        logger.warning(f"未知分块策略 '{raw}'，回退到 turn")
        return ChunkStrategy.TURN


def get_chunk_size() -> int:
    return int(os.getenv("RAG_CHUNK_SIZE", "512"))


def get_chunk_overlap() -> int:
    return int(os.getenv("RAG_CHUNK_OVERLAP", "64"))

"""
Persona-Hub Provider — 从 HuggingFace PersonaHub 数据集采样 persona 文本。

PersonaHub 包含 200k 通用 persona 和 370M elite persona，每条记录是一个纯文本
persona 描述（如 "A financial analyst who specializes in..."）。

本模块提供轻量级 streaming 采样：首次调用时从 HF 拉取一个本地缓存子集，
后续直接从缓存随机抽取，避免每次都走网络。

依赖：datasets (HuggingFace)
    pip install datasets
若未安装则 raise ImportError，不影响其它模块。

用法：
    from miletalk.core.persona_hub_provider import get_persona_hub_provider

    provider = get_persona_hub_provider()
    persona_text = provider.sample()  # 随机一条 persona 描述
    personas = provider.sample_batch(10)  # 10 条不重复 persona
"""

from __future__ import annotations

import json
import logging
import random
from pathlib import Path
from typing import List, Optional

logger = logging.getLogger(__name__)

_DEFAULT_CACHE_SIZE = 2000
_DEFAULT_CACHE_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "runtime" / "persona_hub_cache.jsonl"
_DATASET_ID = "proj-persona/PersonaHub"
_DATASET_CONFIG = "persona"  # 200k 通用 persona 子集
_PERSONA_FIELD = "persona"


class PersonaHubProvider:
    """从 PersonaHub 数据集采样 persona 文本，带本地 JSONL 缓存。"""

    def __init__(
        self,
        cache_path: Optional[Path] = None,
        cache_size: int = _DEFAULT_CACHE_SIZE,
        english_only: bool = True,
        seed: Optional[int] = None,
    ):
        self.cache_path = Path(cache_path) if cache_path else _DEFAULT_CACHE_PATH
        self.cache_size = cache_size
        self.english_only = english_only
        self._rng = random.Random(seed)
        self._pool: Optional[List[str]] = None

    def _is_english(self, text: str) -> bool:
        """粗略判断 persona 文本是否为英文（排除中文/日文为主的条目）。"""
        if not text:
            return False
        cjk_count = sum(1 for c in text if '\u4e00' <= c <= '\u9fff' or '\u3040' <= c <= '\u30ff')
        return cjk_count < len(text) * 0.1

    def _load_cache(self) -> List[str]:
        if self._pool is not None:
            return self._pool

        if self.cache_path.exists():
            self._pool = self._read_jsonl(self.cache_path)
            logger.info("PersonaHub cache loaded: %d personas from %s", len(self._pool), self.cache_path)
            return self._pool

        self._pool = self._fetch_and_cache()
        return self._pool

    def _read_jsonl(self, path: Path) -> List[str]:
        personas: List[str] = []
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                    persona = obj.get(_PERSONA_FIELD) or obj.get("text") or ""
                    if persona:
                        personas.append(persona)
                except json.JSONDecodeError:
                    continue
        return personas

    def _fetch_and_cache(self) -> List[str]:
        """从 HuggingFace streaming 拉取 persona 并写入本地缓存。"""
        try:
            from datasets import load_dataset
        except ImportError as e:
            raise ImportError(
                "需要安装 datasets 库来拉取 PersonaHub：pip install datasets"
            ) from e

        logger.info("Fetching PersonaHub from HuggingFace (streaming, target=%d)...", self.cache_size)
        ds = load_dataset(_DATASET_ID, _DATASET_CONFIG, split="train", streaming=True)

        personas: List[str] = []
        for row in ds:
            persona = row.get(_PERSONA_FIELD, "")
            if not persona:
                continue
            if self.english_only and not self._is_english(persona):
                continue
            personas.append(persona.strip())
            if len(personas) >= self.cache_size:
                break

        self.cache_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.cache_path, "w", encoding="utf-8") as f:
            for p in personas:
                f.write(json.dumps({_PERSONA_FIELD: p}, ensure_ascii=False) + "\n")

        logger.info("PersonaHub cache written: %d personas → %s", len(personas), self.cache_path)
        return personas

    def sample(self) -> str:
        """随机返回一条 persona 描述文本。"""
        pool = self._load_cache()
        return self._rng.choice(pool)

    def sample_batch(self, n: int) -> List[str]:
        """返回 n 条不重复的 persona 描述（若池子不足则允许重复）。"""
        pool = self._load_cache()
        if n > len(pool):
            return self._rng.sample(pool, len(pool)) + [self._rng.choice(pool) for _ in range(n - len(pool))]
        return self._rng.sample(pool, n)

    @property
    def pool_size(self) -> int:
        if self._pool is None:
            self._load_cache()
        return len(self._pool or [])


_provider_instance: Optional[PersonaHubProvider] = None


def get_persona_hub_provider(
    cache_path: Optional[Path] = None,
    cache_size: int = _DEFAULT_CACHE_SIZE,
    english_only: bool = True,
    seed: Optional[int] = None,
) -> PersonaHubProvider:
    global _provider_instance
    if _provider_instance is None:
        _provider_instance = PersonaHubProvider(
            cache_path=cache_path,
            cache_size=cache_size,
            english_only=english_only,
            seed=seed,
        )
    return _provider_instance

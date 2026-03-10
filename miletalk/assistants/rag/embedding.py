"""
多后端 Embedding 模块

支持的后端：
- openai: text-embedding-3-small (1536维, 通过 OpenAI API)
- bge:    BAAI/bge-base-en-v1.5 (768维, 本地 sentence-transformers)

通过环境变量 RAG_EMBEDDING_BACKEND 切换。
"""

import os
import logging
from abc import ABC, abstractmethod
from typing import List

logger = logging.getLogger(__name__)


class EmbeddingBackend(ABC):
    """Embedding 后端抽象基类"""

    @abstractmethod
    def embed(self, text: str) -> List[float]:
        ...

    @abstractmethod
    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        ...

    @property
    @abstractmethod
    def dimension(self) -> int:
        ...

    @property
    @abstractmethod
    def name(self) -> str:
        ...


class OpenAIEmbedding(EmbeddingBackend):
    """
    OpenAI text-embedding-3-small (1536维)

    论文中最常见的选择：CloneMem, MemoryAgentBench, MemoryArena, RealMem, Vending-Bench
    """

    MODEL = "text-embedding-3-small"
    DIM = 1536

    def __init__(self):
        from openai import OpenAI

        base_url = os.getenv("EMBEDDING_BASE_URL") or os.getenv("BASE_URL", "https://api.openai.com/v1")
        api_key = os.getenv("EMBEDDING_API_KEY") or os.getenv("API_KEY")
        self._client = OpenAI(base_url=base_url, api_key=api_key)
        logger.info(f"OpenAI Embedding 初始化: model={self.MODEL}, endpoint={base_url}")

    def embed(self, text: str) -> List[float]:
        try:
            resp = self._client.embeddings.create(input=[text], model=self.MODEL)
            return resp.data[0].embedding
        except Exception as e:
            logger.error(f"OpenAI embedding 失败: {e}")
            return []

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        if not texts:
            return []
        try:
            resp = self._client.embeddings.create(input=texts, model=self.MODEL)
            return [d.embedding for d in sorted(resp.data, key=lambda x: x.index)]
        except Exception as e:
            logger.error(f"OpenAI batch embedding 失败: {e}")
            return [[] for _ in texts]

    @property
    def dimension(self) -> int:
        return self.DIM

    @property
    def name(self) -> str:
        return f"openai/{self.MODEL}"


class BGEEmbedding(EmbeddingBackend):
    """
    BAAI/bge-base-en-v1.5 (768维, 本地推理)

    论文参考：Evo-Memory 使用 bge-base-en-v1.5, BEAM 使用 bge-small-en-v1.5
    """

    MODEL = "BAAI/bge-base-en-v1.5"
    DIM = 768

    def __init__(self):
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError:
            raise ImportError(
                "BGE 后端需要 sentence-transformers: pip install sentence-transformers"
            )
        self._model = SentenceTransformer(self.MODEL)
        logger.info(f"BGE Embedding 初始化: {self.MODEL}")

    def embed(self, text: str) -> List[float]:
        try:
            return self._model.encode(text, normalize_embeddings=True).tolist()
        except Exception as e:
            logger.error(f"BGE embedding 失败: {e}")
            return []

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        if not texts:
            return []
        try:
            return self._model.encode(texts, normalize_embeddings=True).tolist()
        except Exception as e:
            logger.error(f"BGE batch embedding 失败: {e}")
            return [[] for _ in texts]

    @property
    def dimension(self) -> int:
        return self.DIM

    @property
    def name(self) -> str:
        return self.MODEL


# ============================================================
# 工厂
# ============================================================

_embedding_instance: EmbeddingBackend | None = None


def get_embedding_backend() -> EmbeddingBackend:
    """根据 RAG_EMBEDDING_BACKEND 环境变量获取 embedding 后端（单例）"""
    global _embedding_instance
    if _embedding_instance is not None:
        return _embedding_instance

    backend = os.getenv("RAG_EMBEDDING_BACKEND", "openai").lower()
    if backend == "openai":
        _embedding_instance = OpenAIEmbedding()
    elif backend == "bge":
        _embedding_instance = BGEEmbedding()
    else:
        raise ValueError(
            f"未知 embedding 后端: {backend}，支持: openai, bge"
        )
    return _embedding_instance

"""
检索模块 — FAISS 向量存储 + BM25 稀疏检索 + RRF 混合

支持三种检索模式 (RAG_RETRIEVAL_MODE):
- dense:  仅 FAISS 向量检索
- sparse: 仅 BM25
- hybrid: Dense + BM25 + Reciprocal Rank Fusion (默认)
"""

import os
import re
import json
import logging
import numpy as np
import faiss
from pathlib import Path
from typing import Dict, List, Tuple, Optional

logger = logging.getLogger(__name__)

# ============================================================
# FAISS 向量存储（带持久化）
# ============================================================


class FAISSStore:
    """
    FAISS 向量存储

    论文参考：BEAM 使用 FAISS, StructMemEval 使用 Qdrant
    """

    def __init__(self, dimension: int, persist_dir: Optional[str] = None):
        self._dim = dimension
        self._index = faiss.IndexFlatIP(dimension)  # inner product (对归一化向量 = cosine)
        self._documents: List[str] = []
        self._metadata: List[Dict] = []
        self._persist_dir = Path(persist_dir) if persist_dir else None

    def add(self, text: str, embedding: List[float], metadata: Dict = None):
        vec = np.array([embedding], dtype=np.float32)
        faiss.normalize_L2(vec)
        self._index.add(vec)
        self._documents.append(text)
        self._metadata.append(metadata or {})

    def add_batch(self, texts: List[str], embeddings: List[List[float]], metadata_list: List[Dict] = None):
        if not texts:
            return
        vecs = np.array(embeddings, dtype=np.float32)
        faiss.normalize_L2(vecs)
        self._index.add(vecs)
        self._documents.extend(texts)
        metas = metadata_list or [{} for _ in texts]
        self._metadata.extend(metas)

    def search(self, query_embedding: List[float], top_k: int = 5) -> List[Tuple[str, float, Dict]]:
        if self._index.ntotal == 0:
            return []
        vec = np.array([query_embedding], dtype=np.float32)
        faiss.normalize_L2(vec)
        k = min(top_k, self._index.ntotal)
        scores, indices = self._index.search(vec, k)
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < 0:
                continue
            results.append((self._documents[idx], float(score), self._metadata[idx]))
        return results

    def clear(self):
        self._index = faiss.IndexFlatIP(self._dim)
        self._documents = []
        self._metadata = []
        if self._persist_dir:
            for f in ("index.faiss", "store.json"):
                p = self._persist_dir / f
                if p.exists():
                    p.unlink()

    def save(self):
        if not self._persist_dir:
            return
        self._persist_dir.mkdir(parents=True, exist_ok=True)
        faiss.write_index(self._index, str(self._persist_dir / "index.faiss"))
        with open(self._persist_dir / "store.json", "w", encoding="utf-8") as f:
            json.dump({"documents": self._documents, "metadata": self._metadata}, f, ensure_ascii=False)
        logger.info(f"FAISS 存储已保存: {self._persist_dir} ({self._index.ntotal} 向量)")

    def load(self) -> bool:
        if not self._persist_dir:
            return False
        index_path = self._persist_dir / "index.faiss"
        store_path = self._persist_dir / "store.json"
        if not index_path.exists() or not store_path.exists():
            return False
        self._index = faiss.read_index(str(index_path))
        with open(store_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self._documents = data["documents"]
        self._metadata = data["metadata"]
        logger.info(f"FAISS 存储已加载: {self._persist_dir} ({self._index.ntotal} 向量)")
        return True

    def __len__(self):
        return self._index.ntotal


# ============================================================
# BM25 稀疏检索
# ============================================================

# CJK Unicode 范围，用于中文分词
_CJK_RE = re.compile(
    r"([\u4e00-\u9fff\u3400-\u4dbf\uf900-\ufaff])"
)


def _tokenize(text: str) -> List[str]:
    """简易中英混合分词：CJK 字符逐字切分，其余按空格/标点切分"""
    text = text.lower()
    text = _CJK_RE.sub(r" \1 ", text)
    tokens = re.findall(r"\w+", text)
    return [t for t in tokens if len(t) > 0]


class BM25Store:
    """
    BM25 稀疏检索

    论文参考：LongBench, MemoryAgentBench, MemoryArena, MemoryBench 都用 BM25 作为对比
    """

    def __init__(self):
        self._documents: List[str] = []
        self._metadata: List[Dict] = []
        self._tokenized_corpus: List[List[str]] = []
        self._bm25 = None

    def add(self, text: str, metadata: Dict = None):
        self._documents.append(text)
        self._metadata.append(metadata or {})
        tokens = _tokenize(text)
        self._tokenized_corpus.append(tokens)
        self._rebuild_index()

    def add_batch(self, texts: List[str], metadata_list: List[Dict] = None):
        if not texts:
            return
        metas = metadata_list or [{} for _ in texts]
        for text, meta in zip(texts, metas):
            self._documents.append(text)
            self._metadata.append(meta)
            self._tokenized_corpus.append(_tokenize(text))
        self._rebuild_index()

    def _rebuild_index(self):
        from rank_bm25 import BM25Plus

        if self._tokenized_corpus:
            self._bm25 = BM25Plus(self._tokenized_corpus)

    def search(self, query: str, top_k: int = 5) -> List[Tuple[str, float, Dict]]:
        if not self._bm25 or not self._documents:
            return []
        tokens = _tokenize(query)
        scores = self._bm25.get_scores(tokens)
        top_indices = np.argsort(scores)[::-1][:top_k]
        results = []
        for idx in top_indices:
            if scores[idx] > 0:
                results.append((self._documents[idx], float(scores[idx]), self._metadata[idx]))
        return results

    def clear(self):
        self._documents = []
        self._metadata = []
        self._tokenized_corpus = []
        self._bm25 = None

    def __len__(self):
        return len(self._documents)


# ============================================================
# 混合检索器 (Dense + BM25 + RRF)
# ============================================================


def _rrf_fuse(
    dense_results: List[Tuple[str, float, Dict]],
    sparse_results: List[Tuple[str, float, Dict]],
    top_k: int = 5,
    rrf_k: int = 60,
) -> List[Tuple[str, float, Dict]]:
    """
    Reciprocal Rank Fusion

    RRF_score(d) = Σ 1/(k + rank_i(d))
    k=60 是论文中的标准值
    """
    score_map: Dict[str, float] = {}
    meta_map: Dict[str, Dict] = {}

    for rank, (doc, _score, meta) in enumerate(dense_results):
        score_map[doc] = score_map.get(doc, 0.0) + 1.0 / (rrf_k + rank + 1)
        meta_map.setdefault(doc, meta)

    for rank, (doc, _score, meta) in enumerate(sparse_results):
        score_map[doc] = score_map.get(doc, 0.0) + 1.0 / (rrf_k + rank + 1)
        meta_map.setdefault(doc, meta)

    sorted_docs = sorted(score_map.items(), key=lambda x: x[1], reverse=True)
    return [(doc, score, meta_map[doc]) for doc, score in sorted_docs[:top_k]]


class HybridRetriever:
    """
    混合检索器：FAISS (Dense) + BM25 (Sparse) + RRF 融合

    检索模式由 RAG_RETRIEVAL_MODE 控制：
    - dense:  仅 FAISS
    - sparse: 仅 BM25
    - hybrid: Dense + BM25 + RRF (默认)
    """

    def __init__(self, dimension: int, persist_dir: Optional[str] = None):
        self.mode = os.getenv("RAG_RETRIEVAL_MODE", "hybrid").lower()
        self._dense = FAISSStore(dimension, persist_dir)
        self._sparse = BM25Store()
        logger.info(f"HybridRetriever 初始化: mode={self.mode}, dim={dimension}")

    def add(self, text: str, embedding: List[float], metadata: Dict = None):
        if self.mode in ("dense", "hybrid"):
            self._dense.add(text, embedding, metadata)
        if self.mode in ("sparse", "hybrid"):
            self._sparse.add(text, metadata)

    def add_batch(self, texts: List[str], embeddings: List[List[float]], metadata_list: List[Dict] = None):
        if self.mode in ("dense", "hybrid"):
            self._dense.add_batch(texts, embeddings, metadata_list)
        if self.mode in ("sparse", "hybrid"):
            self._sparse.add_batch(texts, metadata_list)

    def search(
        self,
        query: str,
        query_embedding: List[float],
        top_k: int = 5,
    ) -> List[Tuple[str, float, Dict]]:
        if self.mode == "dense":
            return self._dense.search(query_embedding, top_k)
        elif self.mode == "sparse":
            return self._sparse.search(query, top_k)
        else:
            dense_results = self._dense.search(query_embedding, top_k * 2)
            sparse_results = self._sparse.search(query, top_k * 2)
            return _rrf_fuse(dense_results, sparse_results, top_k)

    def clear(self):
        self._dense.clear()
        self._sparse.clear()

    def save(self):
        self._dense.save()

    def load(self) -> bool:
        return self._dense.load()

    def __len__(self):
        return len(self._dense)

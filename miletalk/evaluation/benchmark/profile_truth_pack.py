"""
profile_truth_pack.py

统一加载 per-profile benchmark truth pack 与 reasoning taxonomy。
"""
from __future__ import annotations

import hashlib
import logging
from pathlib import Path
from random import Random
from typing import Dict, List, Optional

import yaml

from miletalk.evaluation.benchmark.schema import (
    PreferenceCanonicalAnswer,
    ProceduralCanonicalAnswer,
    ProfileTruthPackEntry,
    ReasoningDomainDefinition,
    ReasoningEvidenceItem,
    ReasoningLabelDefinition,
    ReasoningProfileAnswer,
)

logger = logging.getLogger(__name__)

_DATA_DIR = Path(__file__).resolve().parents[3] / "data" / "benchmark"
_TRUTH_PACK_PATH = _DATA_DIR / "profile_truth_pack.yaml"
_REASONING_TAXONOMY_PATH = _DATA_DIR / "reasoning_taxonomy.yaml"

_default_truth_pack: Optional["ProfileTruthPack"] = None
_default_reasoning_taxonomy: Optional["ReasoningTaxonomy"] = None


class ProfileTruthPack:
    """加载 per-profile canonical truth。"""

    def __init__(self, path: Path = _TRUTH_PACK_PATH):
        self._path = path
        self._profiles: Dict[str, ProfileTruthPackEntry] = {}
        self._load(path)

    def _load(self, path: Path) -> None:
        if not path.exists():
            logger.warning("[ProfileTruthPack] profile_truth_pack.yaml not found: %s", path)
            return
        with path.open(encoding="utf-8") as f:
            raw = yaml.safe_load(f) or {}
        if not isinstance(raw, dict):
            logger.warning("[ProfileTruthPack] invalid root type in %s", path)
            return
        for profile_id, entry in raw.items():
            if not isinstance(entry, dict):
                continue
            try:
                self._profiles[profile_id] = ProfileTruthPackEntry.model_validate(entry)
            except Exception as exc:
                logger.warning("[ProfileTruthPack] skip profile %s: %s", profile_id, exc)

    def get(self, profile_id: str) -> Optional[ProfileTruthPackEntry]:
        return self._profiles.get(profile_id)

    def lookup_preference(
        self,
        profile_id: str,
        topic_id: str,
    ) -> Optional[PreferenceCanonicalAnswer]:
        entry = self.get(profile_id)
        if entry is None:
            return None
        return entry.preferences.get(topic_id)

    def lookup_procedural(
        self,
        profile_id: str,
        topic_id: str,
    ) -> Optional[ProceduralCanonicalAnswer]:
        entry = self.get(profile_id)
        if entry is None:
            return None
        return entry.procedurals.get(topic_id)

    def lookup_reasoning(
        self,
        profile_id: str,
        domain_id: str,
    ) -> Optional[ReasoningProfileAnswer]:
        entry = self.get(profile_id)
        if entry is None:
            return None
        return entry.reasoning.get(domain_id)

    def list_reasoning_domains(self, profile_id: str) -> List[str]:
        entry = self.get(profile_id)
        if entry is None:
            return []
        return list(entry.reasoning.keys())

    @property
    def profiles(self) -> Dict[str, ProfileTruthPackEntry]:
        return dict(self._profiles)


class ReasoningTaxonomy:
    """加载 `domain -> label -> evidence_pool` taxonomy。"""

    def __init__(self, path: Path = _REASONING_TAXONOMY_PATH):
        self._path = path
        self._domains: Dict[str, ReasoningDomainDefinition] = {}
        self._load(path)

    def _load(self, path: Path) -> None:
        if not path.exists():
            logger.warning("[ReasoningTaxonomy] reasoning_taxonomy.yaml not found: %s", path)
            return
        with path.open(encoding="utf-8") as f:
            raw = yaml.safe_load(f) or {}
        if not isinstance(raw, dict):
            logger.warning("[ReasoningTaxonomy] invalid root type in %s", path)
            return
        for domain_id, entry in raw.items():
            if not isinstance(entry, dict):
                continue
            try:
                self._domains[domain_id] = ReasoningDomainDefinition.model_validate(entry)
            except Exception as exc:
                logger.warning("[ReasoningTaxonomy] skip domain %s: %s", domain_id, exc)

    def get_domain(self, domain_id: str) -> Optional[ReasoningDomainDefinition]:
        return self._domains.get(domain_id)

    def get_label(
        self,
        domain_id: str,
        label_id: str,
    ) -> Optional[ReasoningLabelDefinition]:
        domain = self.get_domain(domain_id)
        if domain is None:
            return None
        return domain.labels.get(label_id)

    def get_evidence(
        self,
        domain_id: str,
        label_id: str,
        evidence_id: str,
    ) -> Optional[ReasoningEvidenceItem]:
        label = self.get_label(domain_id, label_id)
        if label is None:
            return None
        return next((item for item in label.evidence_pool if item.id == evidence_id), None)

    def list_domain_ids(self) -> List[str]:
        return list(self._domains.keys())

    def sample_evidence(
        self,
        domain_id: str,
        label_id: str,
        *,
        rng: Random,
        count: int,
    ) -> List[ReasoningEvidenceItem]:
        label = self.get_label(domain_id, label_id)
        if label is None or not label.evidence_pool:
            return []
        sample_size = min(count, len(label.evidence_pool))
        return rng.sample(label.evidence_pool, sample_size)

    @property
    def domains(self) -> Dict[str, ReasoningDomainDefinition]:
        return dict(self._domains)


def get_profile_truth_pack() -> ProfileTruthPack:
    global _default_truth_pack
    if _default_truth_pack is None:
        _default_truth_pack = ProfileTruthPack()
    return _default_truth_pack


def get_reasoning_taxonomy() -> ReasoningTaxonomy:
    global _default_reasoning_taxonomy
    if _default_reasoning_taxonomy is None:
        _default_reasoning_taxonomy = ReasoningTaxonomy()
    return _default_reasoning_taxonomy


def get_profile_truth_pack_version() -> str:
    digest = hashlib.sha256()
    for path in (_TRUTH_PACK_PATH, _REASONING_TAXONOMY_PATH):
        digest.update(path.name.encode("utf-8"))
        if not path.exists():
            digest.update(b"<missing>")
            continue
        digest.update(path.read_bytes())
    return digest.hexdigest()[:12]

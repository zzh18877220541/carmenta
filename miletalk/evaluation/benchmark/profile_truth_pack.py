"""
profile_truth_pack.py

统一加载 per-profile benchmark truth pack、reasoning taxonomy 与 reasoning topic catalog。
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
    ScheduleAnswer,
)

logger = logging.getLogger(__name__)

_DATA_ROOT = Path(__file__).resolve().parents[3] / "data"
_BENCHMARK_DIR = _DATA_ROOT / "benchmark"
_TRUTH_PACK_PATH = _BENCHMARK_DIR / "profile_truth_pack.yaml"
_REASONING_ANSWERS_PATH = _BENCHMARK_DIR / "reasoning_answers.yaml"
_REASONING_TOPIC_PATH = _DATA_ROOT / "reasoning_topic.yaml"

_default_truth_pack: Optional["ProfileTruthPack"] = None
_default_reasoning_taxonomy: Optional["ReasoningTaxonomy"] = None
_default_reasoning_topic_catalog: Optional["ReasoningTopicCatalog"] = None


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

    def lookup_schedule(
        self,
        profile_id: str,
        topic_id: str,
    ) -> Optional[ScheduleAnswer]:
        entry = self.get(profile_id)
        if entry is None:
            return None
        return entry.schedules.get(topic_id)

    def list_reasoning_domains(self, profile_id: str) -> List[str]:
        entry = self.get(profile_id)
        if entry is None:
            return []
        return list(entry.reasoning.keys())

    @property
    def profiles(self) -> Dict[str, ProfileTruthPackEntry]:
        return dict(self._profiles)


class ReasoningTaxonomy:
    """加载 `domain -> labels` taxonomy。"""

    def __init__(self, path: Path = _REASONING_ANSWERS_PATH):
        self._path = path
        self._domains: Dict[str, ReasoningDomainDefinition] = {}
        self._load(path)

    def _load(self, path: Path) -> None:
        if not path.exists():
            logger.warning("[ReasoningTaxonomy] reasoning_answers.yaml not found: %s", path)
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

    def list_domain_ids(self) -> List[str]:
        return list(self._domains.keys())

    @property
    def domains(self) -> Dict[str, ReasoningDomainDefinition]:
        return dict(self._domains)


class ReasoningTopicCatalog:
    """加载 reasoning setup evidence topic 蓝图。"""

    def __init__(self, path: Path = _REASONING_TOPIC_PATH):
        self._path = path
        self._topics_by_id: Dict[str, ReasoningEvidenceItem] = {}
        self._topic_ids_by_label: Dict[tuple[str, str], List[str]] = {}
        self._load(path)

    def _load(self, path: Path) -> None:
        if not path.exists():
            logger.warning("[ReasoningTopicCatalog] reasoning_topic.yaml not found: %s", path)
            return
        with path.open(encoding="utf-8") as f:
            raw = yaml.safe_load(f) or []
        if not isinstance(raw, list):
            logger.warning("[ReasoningTopicCatalog] invalid root type in %s", path)
            return
        for entry in raw:
            if not isinstance(entry, dict):
                continue
            try:
                topic = ReasoningEvidenceItem.model_validate(entry)
            except Exception as exc:
                logger.warning("[ReasoningTopicCatalog] skip topic %s: %s", entry.get("id"), exc)
                continue
            self._topics_by_id[topic.id] = topic
            self._topic_ids_by_label.setdefault((topic.domain_id, topic.label_id), []).append(topic.id)

    def get(self, topic_id: str) -> Optional[ReasoningEvidenceItem]:
        return self._topics_by_id.get(topic_id)

    def get_evidence(
        self,
        domain_id: str,
        label_id: str,
        evidence_id: str,
    ) -> Optional[ReasoningEvidenceItem]:
        topic = self.get(evidence_id)
        if topic is None:
            return None
        if topic.domain_id != domain_id or topic.label_id != label_id:
            return None
        return topic

    def list_for_label(self, domain_id: str, label_id: str) -> List[ReasoningEvidenceItem]:
        ids = self._topic_ids_by_label.get((domain_id, label_id), [])
        return [self._topics_by_id[topic_id] for topic_id in ids if topic_id in self._topics_by_id]

    def sample_evidence(
        self,
        domain_id: str,
        label_id: str,
        *,
        rng: Random,
        count: int,
    ) -> List[ReasoningEvidenceItem]:
        topics = self.list_for_label(domain_id, label_id)
        if not topics:
            return []
        sample_size = min(count, len(topics))
        return rng.sample(topics, sample_size)

    @property
    def topics(self) -> Dict[str, ReasoningEvidenceItem]:
        return dict(self._topics_by_id)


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


def get_reasoning_topic_catalog() -> ReasoningTopicCatalog:
    global _default_reasoning_topic_catalog
    if _default_reasoning_topic_catalog is None:
        _default_reasoning_topic_catalog = ReasoningTopicCatalog()
    return _default_reasoning_topic_catalog


def build_reasoning_evidence_topic(evidence: ReasoningEvidenceItem):
    """Convert catalog evidence into a setup topic that the screenwriter can render."""
    from miletalk.core.models import PreferenceTopic

    return PreferenceTopic(
        id=evidence.id,
        name=evidence.name,
        description=evidence.description,
        user_line=evidence.user_line,
        category="reasoning",
        answer_kind="text",
        is_updatable=False,
    )


def get_profile_truth_pack_version() -> str:
    digest = hashlib.sha256()
    for path in (_TRUTH_PACK_PATH, _REASONING_ANSWERS_PATH, _REASONING_TOPIC_PATH):
        digest.update(path.name.encode("utf-8"))
        if not path.exists():
            digest.update(b"<missing>")
            continue
        digest.update(path.read_bytes())
    return digest.hexdigest()[:12]

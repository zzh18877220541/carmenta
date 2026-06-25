"""
benchmark/answer_bank.py
topic_id + profile_id -> canonical answer 查找器。

加载 benchmark 专用 answer bank（preference / procedural / schedule override），
供 BenchmarkAnswerCompiler 在 benchmark profile build 阶段查询 per-profile truth。
"""
from __future__ import annotations

import hashlib
import logging
from pathlib import Path
from typing import Any, Dict, Optional

import yaml

from miletalk.evaluation.benchmark.schema import (
    PreferenceCanonicalAnswer,
    ProceduralCanonicalAnswer,
    ScheduleOverrideAnswer,
)
from miletalk.evaluation.benchmark.profile_truth_pack import (
    ProfileTruthPack,
)

logger = logging.getLogger(__name__)

_DATA_DIR = Path(__file__).resolve().parents[3] / "data" / "benchmark"
_PREF_PATH = _DATA_DIR / "preference_answers.yaml"
_PROC_PATH = _DATA_DIR / "procedural_answers.yaml"
_SCHED_PATH = _DATA_DIR / "schedule_answer_overrides.yaml"
_PROFILES_PATH = _DATA_DIR / "profiles.yaml"
_TRUTH_PACK_PATH = _DATA_DIR / "profile_truth_pack.yaml"
_REASONING_TAXONOMY_PATH = _DATA_DIR / "reasoning_taxonomy.yaml"

_default_bank: Optional["BenchmarkAnswerBank"] = None


class BenchmarkAnswerBank:
    """
    benchmark 专用 answer bank。

    数据结构（内存）：
      _pref[topic_id][profile_id] -> PreferenceCanonicalAnswer
      _proc[topic_id][profile_id] -> ProceduralCanonicalAnswer
      _sched[memory_topic_id][profile_id] -> ScheduleOverrideAnswer
    """

    def __init__(
        self,
        pref_path: Path = _PREF_PATH,
        proc_path: Path = _PROC_PATH,
        sched_path: Path = _SCHED_PATH,
        truth_pack_path: Path = _TRUTH_PACK_PATH,
    ):
        self._pref: Dict[str, Dict[str, PreferenceCanonicalAnswer]] = {}
        self._proc: Dict[str, Dict[str, ProceduralCanonicalAnswer]] = {}
        self._sched: Dict[str, Dict[str, ScheduleOverrideAnswer]] = {}
        self._truth_pack_path = truth_pack_path
        if self._should_load_truth_pack(pref_path, proc_path, truth_pack_path):
            self._load_profile_truth_pack(truth_pack_path)
        else:
            self._load_preference(pref_path)
            self._load_procedural(proc_path)
        self._load_schedule(sched_path)

    # ---- 加载 ----

    @staticmethod
    def _should_load_truth_pack(pref_path: Path, proc_path: Path, truth_pack_path: Path) -> bool:
        return (
            pref_path == _PREF_PATH
            and proc_path == _PROC_PATH
            and truth_pack_path.exists()
        )

    def _load_profile_truth_pack(self, path: Path) -> None:
        pack = ProfileTruthPack(path=path)
        for profile_id, entry in pack.profiles.items():
            for topic_id, answer in entry.preferences.items():
                self._pref.setdefault(topic_id, {})[profile_id] = answer
            for topic_id, answer in entry.procedurals.items():
                self._proc.setdefault(topic_id, {})[profile_id] = answer

    def _load_preference(self, path: Path) -> None:
        if not path.exists():
            logger.warning("[BenchmarkAnswerBank] preference_answers.yaml not found: %s", path)
            return
        with path.open(encoding="utf-8") as f:
            raw: Dict[str, Any] = yaml.safe_load(f) or {}
        for topic_id, by_profile in raw.items():
            if not isinstance(by_profile, dict):
                continue
            self._pref[topic_id] = {}
            for profile_id, entry in by_profile.items():
                if not isinstance(entry, dict):
                    continue
                try:
                    self._pref[topic_id][profile_id] = PreferenceCanonicalAnswer.model_validate(entry)
                except Exception as e:
                    logger.warning(
                        "[BenchmarkAnswerBank] skip pref %s/%s: %s", topic_id, profile_id, e
                    )

    def _load_procedural(self, path: Path) -> None:
        if not path.exists():
            logger.warning("[BenchmarkAnswerBank] procedural_answers.yaml not found: %s", path)
            return
        with path.open(encoding="utf-8") as f:
            raw: Dict[str, Any] = yaml.safe_load(f) or {}
        for topic_id, by_profile in raw.items():
            if not isinstance(by_profile, dict):
                continue
            self._proc[topic_id] = {}
            for profile_id, entry in by_profile.items():
                if not isinstance(entry, dict):
                    continue
                try:
                    self._proc[topic_id][profile_id] = ProceduralCanonicalAnswer.model_validate(entry)
                except Exception as e:
                    logger.warning(
                        "[BenchmarkAnswerBank] skip proc %s/%s: %s", topic_id, profile_id, e
                    )

    def _load_schedule(self, path: Path) -> None:
        if not path.exists():
            logger.warning("[BenchmarkAnswerBank] schedule_answer_overrides.yaml not found: %s", path)
            return
        with path.open(encoding="utf-8") as f:
            raw: Dict[str, Any] = yaml.safe_load(f) or {}
        for topic_id, by_profile in raw.items():
            if not isinstance(by_profile, dict):
                continue
            self._sched[topic_id] = {}
            for profile_id, entry in by_profile.items():
                if not isinstance(entry, dict):
                    continue
                try:
                    self._sched[topic_id][profile_id] = ScheduleOverrideAnswer.model_validate(entry)
                except Exception as e:
                    logger.warning(
                        "[BenchmarkAnswerBank] skip sched %s/%s: %s", topic_id, profile_id, e
                    )

    # ---- 查找接口 ----

    def lookup_preference(
        self, profile_id: str, topic_id: str
    ) -> Optional[PreferenceCanonicalAnswer]:
        """按 (topic_id, profile_id) 查找偏好 canonical answer。"""
        return self._pref.get(topic_id, {}).get(profile_id)

    def lookup_procedural(
        self, profile_id: str, topic_id: str
    ) -> Optional[ProceduralCanonicalAnswer]:
        """按 (topic_id, profile_id) 查找程序性记忆 canonical answer。"""
        return self._proc.get(topic_id, {}).get(profile_id)

    def lookup_schedule_override(
        self, profile_id: str, memory_topic_id: str
    ) -> Optional[ScheduleOverrideAnswer]:
        """按 (memory_topic_id, profile_id) 查找 schedule canonical override。"""
        return self._sched.get(memory_topic_id, {}).get(profile_id)

    # ---- 统计辅助 ----

    def list_preference_topics(self) -> list:
        return list(self._pref.keys())

    def list_procedural_topics(self) -> list:
        return list(self._proc.keys())

    def list_schedule_overrides(self) -> list:
        return list(self._sched.keys())

    def has_preference(self, profile_id: str, topic_id: str) -> bool:
        return self.lookup_preference(profile_id, topic_id) is not None

    def has_procedural(self, profile_id: str, topic_id: str) -> bool:
        return self.lookup_procedural(profile_id, topic_id) is not None


def get_answer_bank() -> BenchmarkAnswerBank:
    """获取模块级 answer bank 单例。"""
    global _default_bank
    if _default_bank is None:
        _default_bank = BenchmarkAnswerBank()
    return _default_bank


def get_answer_bank_version() -> str:
    """对 benchmark 静态数据做内容哈希，作为 answer bank/provenance 版本号。"""
    digest = hashlib.sha256()
    for path in (
        _PROFILES_PATH,
        _TRUTH_PACK_PATH,
        _REASONING_TAXONOMY_PATH,
        _SCHED_PATH,
    ):
        digest.update(path.name.encode("utf-8"))
        if not path.exists():
            digest.update(b"<missing>")
            continue
        digest.update(path.read_bytes())
    return digest.hexdigest()[:12]

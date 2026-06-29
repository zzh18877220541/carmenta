"""
benchmark/answer_bank.py
topic_id + profile_id -> canonical answer 查找器。

从 profile_truth_pack.yaml 加载所有 per-profile benchmark truth。
"""
from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Dict, Optional

from miletalk.evaluation.benchmark.schema import (
    PreferenceCanonicalAnswer,
    ProceduralCanonicalAnswer,
    ScheduleAnswer,
)
from miletalk.evaluation.benchmark.profile_truth_pack import (
    ProfileTruthPack,
)

_DATA_DIR = Path(__file__).resolve().parents[3] / "data" / "benchmark"
_PROFILES_PATH = _DATA_DIR / "profiles.yaml"
_TRUTH_PACK_PATH = _DATA_DIR / "profile_truth_pack.yaml"
_REASONING_ANSWERS_PATH = _DATA_DIR / "reasoning_answers.yaml"
_REASONING_TOPIC_PATH = _DATA_DIR.parent / "reasoning_topic.yaml"

_default_bank: Optional["BenchmarkAnswerBank"] = None


class BenchmarkAnswerBank:
    """
    benchmark 专用 answer bank。

    数据结构（内存）：
      _pref[topic_id][profile_id] -> PreferenceCanonicalAnswer
      _proc[topic_id][profile_id] -> ProceduralCanonicalAnswer
      _sched[memory_topic_id][profile_id] -> ScheduleAnswer
    """

    def __init__(
        self,
        truth_pack_path: Path = _TRUTH_PACK_PATH,
    ):
        self._pref: Dict[str, Dict[str, PreferenceCanonicalAnswer]] = {}
        self._proc: Dict[str, Dict[str, ProceduralCanonicalAnswer]] = {}
        self._sched: Dict[str, Dict[str, ScheduleAnswer]] = {}
        self._truth_pack_path = truth_pack_path
        self._load_profile_truth_pack(truth_pack_path)

    # ---- 加载 ----

    def _load_profile_truth_pack(self, path: Path) -> None:
        pack = ProfileTruthPack(path=path)
        for profile_id, entry in pack.profiles.items():
            for topic_id, answer in entry.preferences.items():
                self._pref.setdefault(topic_id, {})[profile_id] = answer
            for topic_id, answer in entry.procedurals.items():
                self._proc.setdefault(topic_id, {})[profile_id] = answer
            for topic_id, answer in entry.schedules.items():
                self._sched.setdefault(topic_id, {})[profile_id] = answer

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

    def lookup_schedule_answer(
        self, profile_id: str, memory_topic_id: str
    ) -> Optional[ScheduleAnswer]:
        """按 (memory_topic_id, profile_id) 查找 schedule canonical answer。"""
        return self._sched.get(memory_topic_id, {}).get(profile_id)

    # ---- 统计辅助 ----

    def list_preference_topics(self) -> list:
        return list(self._pref.keys())

    def list_procedural_topics(self) -> list:
        return list(self._proc.keys())

    def list_schedule_topics(self) -> list:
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
        _REASONING_ANSWERS_PATH,
        _REASONING_TOPIC_PATH,
    ):
        digest.update(path.name.encode("utf-8"))
        if not path.exists():
            digest.update(b"<missing>")
            continue
        digest.update(path.read_bytes())
    return digest.hexdigest()[:12]

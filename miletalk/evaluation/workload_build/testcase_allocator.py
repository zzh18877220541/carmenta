"""
测试用例分配器 —— 基准测试生成流水线的第二阶段（共三阶段）。

接收第一阶段生成的会话骨架（session skeletons），将测试用例分配到各会话中。

分配阶段：
  1. 会话原生阶段：日程回忆、导航回忆（与骨架结构直接绑定）
  2. 话题链阶段：偏好 + 流程 → 设置 → 回忆 → 更新 → 验证
  3. 第二轮阶段：部分话题进行第二轮 更新 → 验证 循环
  4. 回避阶段：在随机会话中植入虚假记忆触发器

输出：
  - Dict[int, List[TestAssignment]]：每个 session_id 对应的话题分配列表
  - List[TestChain]：V2 canonical 测试链列表
  - List[TestCaseDefinition]：过渡期兼容测试用例定义记录列表
"""
from __future__ import annotations

import logging
import random
import uuid
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, TYPE_CHECKING

from miletalk.core.models import (
    AvoidanceTopic,
    NavigationSchedule,
    NavigationTopic,
    PreSchedule,
    PreferenceTopic,
    ReasoningTopic,
    ScheduleType,
)
from miletalk.evaluation.cases.models import (
    SessionTestBinding,
    TestCaseDefinition,
    TestCaseType,
    TestChain,
    TestNode,
    TestSessionRole,
)

if TYPE_CHECKING:
    from miletalk.core.models import ScheduleUnion, UserProfile

logger = logging.getLogger(__name__)

# 话题链尾部保留的会话数量，用于控制安全结束边界
CHAIN_TAIL = 6


# ============================================================
# 数据结构
# ============================================================

@dataclass
class TestAssignment:
    """分配器将某个话题分配到特定会话的记录。"""
    __test__ = False  # 类名以 Test 开头，显式告知 pytest 不要当作测试类收集
    topic: Any
    test_case_id: str
    # 该话题在测试链中的角色："setup"（设置）| "trigger"（触发）| "supporting"（辅助）| "gap"（间隔）
    role: str
    trigger_mode: Optional[str] = None    # 触发方式，如 "explicit"（显式触发）
    payload_kind: Optional[str] = None    # 载荷类型，如 "preference"、"procedural"、"schedule"
    lifecycle_stage: Optional[str] = None # 生命周期阶段：setup / recall / update / verify
    case_payload: Optional[dict] = None   # 额外的测试用例数据（如虚假记忆描述）


@dataclass
class _TopicChain:
    """Tracks a topic through: setup → recall → update → recall (→ update2 → recall2)."""
    topic_id: str
    category: str          # "preference" | "procedural"
    topic: Any
    test_id: str
    setup_session: Optional[int] = None
    recall_session: Optional[int] = None
    implicit_recall_session: Optional[int] = None
    update_session: Optional[int] = None
    post_update_recall_session: Optional[int] = None
    update2_session: Optional[int] = None
    post_update2_recall_session: Optional[int] = None
    in_second_round: bool = False


@dataclass
class _SessionSlot:
    """对应一个会话的槽位，记录分配到该会话的所有话题。"""
    session_id: int
    schedule: Any
    scenario_id: str
    schedule_type: str
    assignments: List[TestAssignment] = field(default_factory=list)
    has_avoidance: bool = False  # 是否已被分配了回避测试用例


_CHAIN_EXCLUDED_SCHEDULE_TYPES = frozenset({"memory", "navigation"})

# ============================================================
# TestCaseAllocator 主类
# ============================================================

class TestCaseAllocator:  # noqa: N801
    __test__ = False

    def __init__(
        self,
        skeletons: List[tuple],
        user_profile: Any = None,
        *,
        preference_count: int = 5,        # 需要分配的偏好话题数量（-1 表示全部）
        procedural_count: int = 3,         # 需要分配的流程话题数量（-1 表示全部）
        avoidance_count: int = 1,          # 需要注入的虚假记忆回避测试数量
        second_round_preference: int = 1,  # 参与第二轮的偏好话题数量
        second_round_procedural: int = 0,  # 参与第二轮的流程话题数量
        compact_case_packing: bool = False,  # 小 workload 中允许更紧凑地堆叠 case
        seed: Optional[int] = None,        # 随机数种子，用于复现分配结果
        package_targets: Optional[Dict[str, int]] = None,  # 兼容旧测试 / 预留与 scheduler 对齐
    ):
        self._skeletons = skeletons
        self._user_profile = user_profile
        self._package_targets = package_targets
        self._preference_count = preference_count
        self._procedural_count = procedural_count
        self._avoidance_count = avoidance_count
        self._second_round_preference = second_round_preference
        self._second_round_procedural = second_round_procedural
        self._compact_case_packing = compact_case_packing
        self._rng = random.Random(seed)

        # 将骨架转换为内部槽位列表
        self._slots: List[_SessionSlot] = []
        for session_id, schedule in skeletons:
            scenario = schedule.scenario
            self._slots.append(_SessionSlot(
                session_id=session_id,
                schedule=schedule,
                scenario_id=scenario.id if scenario else "",
                schedule_type=schedule.schedule_type.value,
            ))

        self._n = len(self._slots)
        # 安全结束边界：话题链的 update/recall 不应分配在末尾会话，留出足够的后续会话
        self._safe_end = (
            self._n
            if self._compact_case_packing
            else max(self._n * 2 // 3, self._n - CHAIN_TAIL, 1)
        )

        self._test_cases: Dict[str, TestCaseDefinition] = {}
        self._test_chains: Dict[str, TestChain] = {}
        self._chains: List[_TopicChain] = []

        self._load_topic_catalogs()
        from miletalk.data_catalog.profile_answers import (
            get_profile_truth_pack,
            get_reasoning_topic_catalog,
            get_reasoning_taxonomy,
        )
        from miletalk.data_catalog.answer_bank import get_answer_bank

        self._answer_bank = get_answer_bank()
        self._profile_truth_pack = get_profile_truth_pack()
        self._reasoning_taxonomy = get_reasoning_taxonomy()
        self._reasoning_topic_catalog = get_reasoning_topic_catalog()

    def _load_topic_catalogs(self) -> None:
        from miletalk.data_catalog.registry import PREFERENCE_TOPICS, PROCEDURAL_TOPICS, PROCEDURAL_CHAIN_BLUEPRINTS

        recall_setup_ids = {bp.topic_id for bp in PROCEDURAL_CHAIN_BLUEPRINTS if bp.recall_topic_ids}

        self._all_preferences = [
            t for t in PREFERENCE_TOPICS
            if self._topic_matches_profile(t)
        ]
        self._all_procedurals = [
            t for t in PROCEDURAL_TOPICS
            if t.id in recall_setup_ids
            and self._topic_matches_profile(t)
        ]
        # 兼容旧测试/旧调用方保留该属性；新 reasoning 逻辑改由 truth pack + taxonomy 驱动。
        self._reasoning_groups: Dict[str, list] = {}

    def _topic_matches_profile(self, topic: Any) -> bool:
        """检查话题是否与用户画像匹配。

        若话题有 requires 约束（如车型要求），则与画像标签进行比对。
        无约束或无画像时默认匹配。
        """
        requires = getattr(topic, "requires", None)
        if not requires or not self._user_profile:
            return True
        from miletalk.data_catalog.profiles import infer_tags_from_profile
        profile_dict = (
            self._user_profile.model_dump(mode="json")
            if hasattr(self._user_profile, "model_dump")
            else dict(self._user_profile)
        )
        tags = set(infer_tags_from_profile(profile_dict))
        req_car = requires.get("car_type")
        # 电动车话题要求用户有电动车标签
        if req_car == "electric" and "electric" not in tags:
            return False
        # 燃油车话题要求用户有燃油或混动标签
        if req_car == "fuel" and "fuel" not in tags and "phev" not in tags:
            return False
        return True

    def _get_benchmark_profile_id(self) -> Optional[str]:
        if self._user_profile is None:
            return None
        metadata = getattr(self._user_profile, "metadata", None) or {}
        return metadata.get("benchmark_profile_id")

    def _filter_answer_backed_preferences(self, topics: List[Any]) -> List[Any]:
        profile_id = self._get_benchmark_profile_id()
        if not profile_id:
            return topics
        return [
            topic for topic in topics
            if self._answer_bank.has_preference(profile_id, topic.id)
        ]

    def _filter_answer_backed_procedurals(self, topics: List[Any]) -> List[Any]:
        profile_id = self._get_benchmark_profile_id()
        if not profile_id:
            return topics
        return [
            topic for topic in topics
            if self._answer_bank.has_procedural(profile_id, topic.id)
        ]

    def _chain_has_update_answer(self, chain: _TopicChain) -> bool:
        if not getattr(chain.topic, "is_updatable", True):
            return False

        profile_id = self._get_benchmark_profile_id()
        if not profile_id:
            return True

        if chain.category == "preference":
            answer = self._answer_bank.lookup_preference(profile_id, chain.topic_id)
            return bool(answer and answer.update_replacements)
        if chain.category == "procedural":
            answer = self._answer_bank.lookup_procedural(profile_id, chain.topic_id)
            return bool(answer and answer.update_replacements)
        return False

    @staticmethod
    def _build_reasoning_evidence_topic(evidence) -> PreferenceTopic:
        from miletalk.data_catalog.profile_answers import build_reasoning_evidence_topic

        return build_reasoning_evidence_topic(evidence)

    # ============================================================
    # 主入口
    # ============================================================

    def allocate(self) -> Dict[int, List[TestAssignment]]:
        if not self._slots:
            return {}

        self._allocate_schedule_recall()
        self._allocate_navigation_recall()

        if (
            self._preference_count == 0
            and self._procedural_count == 0
            and self._avoidance_count == 0
            and self._second_round_preference == 0
            and self._second_round_procedural == 0
        ):
            self._rebuild_test_chains()
            return {slot.session_id: slot.assignments for slot in self._slots}

        self._select_and_build_chains()
        self._allocate_chain_setups()
        self._allocate_chain_recalls()
        self._allocate_procedural_implicit()
        self._allocate_chain_updates()
        self._allocate_post_update_recalls()
        self._allocate_second_round()

        self._allocate_reasoning()
        self._allocate_avoidance()

        self._rebuild_test_chains()

        return {slot.session_id: slot.assignments for slot in self._slots}

    @property
    def test_cases(self) -> List[TestCaseDefinition]:
        """返回所有已注册的测试用例定义列表。"""
        return list(self._test_cases.values())

    @property
    def test_chains(self) -> List[TestChain]:
        """返回当前分配结果对应的 V2 TestChain 列表。"""
        return list(self._test_chains.values())

    # ============================================================
    # 阶段1：会话原生测试用例（从骨架结构生成）
    # ============================================================

    def _allocate_schedule_recall(self) -> None:
        """为 PreSchedule 类型的会话分配日程回忆测试用例。

        日程回忆测试会将前置记忆（pre_memories）绑定为 setup 角色，
        并将关联的历史会话设置为触发会话。
        """
        for slot in self._slots:
            sched = slot.schedule
            if not isinstance(sched, PreSchedule):
                continue
            pre_memories = getattr(sched, "pre_memories", [])
            memory_topic_id = pre_memories[0].id if pre_memories else None
            related_mem_id = getattr(sched, "related_memory_schedule_id", "")
            # 优先使用关联 ID 生成确定性 test_id，否则用随机 UUID
            test_id = (
                f"schedule-recall-{related_mem_id[:8]}"
                if related_mem_id
                else f"schedule-recall-{uuid.uuid4()}"
            )
            mem_slot = self._find_slot_by_schedule_id(related_mem_id)
            if mem_slot is None:
                continue
            self._register_test_case(
                test_id=test_id,
                case_type=TestCaseType.SCHEDULE_RECALL.value,
                topic_refs=[memory_topic_id] if memory_topic_id else [],
            )
            self._test_cases[test_id].supporting_session_ids.append(slot.session_id)
            self._test_cases[test_id].trigger_session_id = mem_slot.session_id

            # 将所有前置记忆作为 setup 任务分配到当前会话（PreSchedule）
            for mem in pre_memories:
                slot.assignments.append(TestAssignment(
                    topic=mem,
                    test_case_id=test_id,
                    role="setup",
                    payload_kind="schedule",
                    lifecycle_stage="setup",
                ))

            # 为 MemorySchedule 端分配 recall 任务，驱动 schedule_recall: 前缀契约
            mem_slot.assignments.append(TestAssignment(
                topic=pre_memories[0] if pre_memories else None,
                test_case_id=test_id,
                role="trigger",
                payload_kind="schedule",
                lifecycle_stage="recall",
            ))

    def _allocate_navigation_recall(self) -> None:
        """为 NavigationSchedule 类型的会话分配导航回忆测试用例。

        导航回忆测试直接将导航日程本身作为触发器，测试系统对导航记忆的保留能力。
        """
        for slot in self._slots:
            if not isinstance(slot.schedule, NavigationSchedule):
                continue
            test_id = f"nav-recall-{uuid.uuid4()}"
            self._register_test_case(
                test_id=test_id,
                case_type=TestCaseType.NAVIGATION_RECALL.value,
            )
            self._test_cases[test_id].trigger_session_id = slot.session_id
            nav_topic = NavigationTopic(
                id=f"nav_topic:{test_id}",
                name=f"Navigation Recall - {slot.schedule.destination or 'a location'}",
                description=(
                    f"User recalls whether they navigated to '{slot.schedule.destination or 'a location'}'"
                    f" on '{slot.schedule.user_time_expression}'"
                ),
                destination=slot.schedule.destination or "a location",
                user_time_expression=slot.schedule.user_time_expression,
                correct=slot.schedule.correct,
                actual_time_expression=slot.schedule.actual_time_expression,
                actual_date=slot.schedule.actual_date,
            )
            slot.assignments.append(TestAssignment(
                topic=nav_topic,
                test_case_id=test_id,
                role="trigger",
                payload_kind="navigation",
                lifecycle_stage="recall",
            ))

    # ============================================================
    # 阶段2：话题链分配
    # ============================================================

    def _select_and_build_chains(self) -> None:
        """从话题目录中随机抽取偏好和流程话题，构建话题链对象并注册对应的测试用例。"""
        # 随机打乱并截取指定数量的偏好话题
        pref_pool = self._filter_answer_backed_preferences(list(self._all_preferences))
        self._rng.shuffle(pref_pool)
        selected_prefs = pref_pool if self._preference_count < 0 else pref_pool[:self._preference_count]

        # 随机打乱并截取指定数量的流程话题
        proc_pool = self._filter_answer_backed_procedurals(list(self._all_procedurals))
        self._rng.shuffle(proc_pool)
        if self._compact_case_packing:
            proc_pool = self._prioritize_compact_procedurals(proc_pool)
        selected_procs = proc_pool if self._procedural_count < 0 else proc_pool[:self._procedural_count]

        for topic in selected_prefs:
            test_id = f"pref-chain-{uuid.uuid4()}"
            self._register_test_case(
                test_id=test_id,
                case_type=TestCaseType.PREFERENCE_RECALL.value,
                topic_refs=[topic.id],
            )
            self._chains.append(_TopicChain(
                topic_id=topic.id, category="preference",
                topic=topic, test_id=test_id,
            ))

        for topic in selected_procs:
            test_id = f"proc-chain-{uuid.uuid4()}"
            self._register_test_case(
                test_id=test_id,
                case_type=TestCaseType.PROCEDURAL_RECALL_EXPLICIT.value,
                topic_refs=[topic.id],
            )
            self._chains.append(_TopicChain(
                topic_id=topic.id, category="procedural",
                topic=topic, test_id=test_id,
            ))

    def _is_chain_eligible(self, slot: _SessionSlot) -> bool:
        if self._compact_case_packing:
            return True
        return slot.schedule_type not in _CHAIN_EXCLUDED_SCHEDULE_TYPES

    def _prioritize_compact_procedurals(self, topics: List[Any]) -> List[Any]:
        setup_candidates = [
            slot.session_id
            for slot in self._slots
            if slot.session_id > 1
        ]
        setup_session = min(setup_candidates) if setup_candidates else 1
        future_scenario_ids = {
            slot.scenario_id
            for slot in self._slots
            if slot.session_id > setup_session
        }
        profile_id = self._get_benchmark_profile_id()

        def sort_key(topic: Any) -> tuple[int, int]:
            linked = set(getattr(topic, "linked_scenario_ids", []) or [])
            answer = (
                self._answer_bank.lookup_procedural(profile_id, topic.id)
                if profile_id
                else None
            )
            has_update = bool(answer and getattr(answer, "update_replacements", None))
            return (
                0 if linked & future_scenario_ids else 1,
                0 if has_update else 1,
            )

        return sorted(topics, key=sort_key)

    def _pick_least_loaded(self, candidates: List[int]) -> Optional[int]:
        """从候选 session 中选当前 assignment 最少的（同负载随机），避免堆叠。"""
        if not candidates:
            return None
        loads = {sid: len(self._get_slot(sid).assignments) for sid in candidates}
        min_load = min(loads.values())
        lightest = [sid for sid in candidates if loads[sid] == min_load]
        return self._rng.choice(lightest)

    def _allocate_chain_setups(self) -> None:
        """将话题链的设置阶段均匀分布到 [1, safe_end] 范围内的会话（分层随机）。

        通过分层随机确保各话题的设置会话尽量均匀分散，避免集中在同一会话。
        """
        if not self._chains:
            return
        slot_ids = [
            s.session_id for s in self._slots
            if 1 < s.session_id <= self._safe_end and self._is_chain_eligible(s)
        ]
        if not slot_ids:
            slot_ids = [
                s.session_id for s in self._slots
                if s.session_id > 1 and self._is_chain_eligible(s)
            ]
        if not slot_ids:
            return

        n_topics = len(self._chains)
        shuffled = list(self._chains)
        self._rng.shuffle(shuffled)

        # 分层随机：将 slot_ids 分为 n_topics 个桶，每个话题从对应桶中随机选一个
        for i, chain in enumerate(shuffled):
            lo = (i * len(slot_ids)) // n_topics
            hi = ((i + 1) * len(slot_ids)) // n_topics
            hi = max(hi, lo + 1)
            bucket = slot_ids[lo:min(hi, len(slot_ids))] or [slot_ids[-1]]

            sid = slot_ids[0] if self._compact_case_packing else self._rng.choice(bucket)
            chain.setup_session = sid

            self._get_slot(sid).assignments.append(TestAssignment(
                topic=chain.topic,
                test_case_id=chain.test_id,
                role="setup",
                payload_kind=chain.category,
                lifecycle_stage="setup",
            ))
            self._test_cases[chain.test_id].supporting_session_ids.append(sid)

    def _allocate_chain_recalls(self) -> None:
        for chain in self._chains:
            if chain.setup_session is None:
                continue
            candidates = [
                s.session_id for s in self._slots
                if chain.setup_session < s.session_id <= self._safe_end
                and self._is_chain_eligible(s)
            ]
            if not candidates:
                candidates = [
                    s.session_id for s in self._slots
                    if s.session_id > chain.setup_session
                    and self._is_chain_eligible(s)
                ]
            if not candidates:
                continue

            # 默认避免把 explicit recall 放在 linked scenario 上；compact
            # 短测若只剩最后一格，会优先保留 update 空间。
            if chain.category == "procedural":
                linked = set(getattr(chain.topic, "linked_scenario_ids", []))
                original_candidates = list(candidates)
                filtered = [
                    sid for sid in candidates
                    if self._get_slot(sid).scenario_id not in linked
                ]
                if filtered:
                    candidates = filtered
                if self._compact_case_packing:
                    non_tail = [sid for sid in candidates if sid < self._n]
                    if non_tail:
                        candidates = non_tail
                    else:
                        linked_non_tail = [
                            sid for sid in original_candidates if sid < self._n
                        ]
                        if linked_non_tail:
                            candidates = linked_non_tail

            sid = (
                min(candidates)
                if self._compact_case_packing and chain.category == "procedural"
                else self._pick_least_loaded(candidates)
            )
            chain.recall_session = sid

            recall_topic = self._get_recall_topic(chain, trigger_mode="explicit")
            recall_payload = None
            action = getattr(chain.topic, "expected_action", None)
            if action:
                recall_payload = {"expected_action": action}
            self._get_slot(sid).assignments.append(TestAssignment(
                topic=recall_topic or chain.topic,
                test_case_id=chain.test_id,
                role="trigger",
                trigger_mode="explicit",
                payload_kind=chain.category,
                lifecycle_stage="recall",
                case_payload=recall_payload,
            ))
            self._test_cases[chain.test_id].trigger_session_id = sid

    def _allocate_chain_updates(self) -> None:
        """为每条话题链分配更新会话，要求在回忆会话之后且在安全边界以内。"""
        for chain in self._chains:
            if not self._chain_has_update_answer(chain):
                continue
            if chain.category == "procedural":
                if chain.recall_session is None or chain.implicit_recall_session is None:
                    continue
                lower_bound = max(chain.recall_session, chain.implicit_recall_session)
            else:
                if chain.recall_session is None:
                    continue
                lower_bound = chain.recall_session

            candidates = [
                s.session_id for s in self._slots
                if lower_bound < s.session_id <= self._safe_end
                and self._is_chain_eligible(s)
            ]
            if not candidates:
                candidates = [
                    s.session_id for s in self._slots
                    if s.session_id > lower_bound
                    and self._is_chain_eligible(s)
                ]
            if not candidates:
                continue

            sid = self._pick_least_loaded(candidates)
            chain.update_session = sid

            # 更新测试用例使用独立的 test_id（在原 test_id 后追加 ":update"）
            update_test_id = f"{chain.test_id}:update"
            case_type = (
                TestCaseType.PREFERENCE_UPDATE.value
                if chain.category == "preference"
                else TestCaseType.PROCEDURAL_UPDATE.value
            )
            self._register_test_case(
                test_id=update_test_id, case_type=case_type,
                topic_refs=[chain.topic_id],
            )
            self._test_cases[update_test_id].trigger_session_id = sid

            update_topic = self._build_lifecycle_topic(chain, "update")
            self._get_slot(sid).assignments.append(TestAssignment(
                topic=update_topic or chain.topic,
                test_case_id=update_test_id,
                role="trigger",
                payload_kind=chain.category,
                lifecycle_stage="update",
            ))

    def _allocate_post_update_recalls(self) -> None:
        """For each chain that has been updated, place a recall to test the new value."""
        for chain in self._chains:
            if chain.update_session is None:
                continue
            candidates = [
                s.session_id for s in self._slots
                if s.session_id > chain.update_session
                and self._is_chain_eligible(s)
            ]
            if not candidates:
                continue

            sid = self._pick_least_loaded(candidates)
            chain.post_update_recall_session = sid

            pu_test_id = f"{chain.test_id}:post_update_recall"
            case_type = (
                TestCaseType.PREFERENCE_UPDATE.value
                if chain.category == "preference"
                else TestCaseType.PROCEDURAL_UPDATE.value
            )
            self._register_test_case(
                test_id=pu_test_id, case_type=case_type,
                topic_refs=[chain.topic_id], verify_mode="u1",
            )
            self._test_cases[pu_test_id].trigger_session_id = sid

            recall_topic = self._get_recall_topic(chain)
            recall_payload = None
            action = getattr(chain.topic, "expected_action", None)
            if action:
                recall_payload = {"expected_action": action}
            self._get_slot(sid).assignments.append(TestAssignment(
                topic=recall_topic or chain.topic,
                test_case_id=pu_test_id,
                role="trigger",
                trigger_mode="explicit" if chain.category == "procedural" else None,
                payload_kind=chain.category,
                lifecycle_stage="recall",
                case_payload=recall_payload,
            ))

    # ============================================================
    # 阶段3：第二轮（update2 + verify2）
    # ============================================================

    def _allocate_second_round(self) -> None:
        """Pick chains for a second update → recall cycle."""
        pref_chains = [
            c for c in self._chains
            if c.category == "preference" and c.post_update_recall_session is not None
        ]
        proc_chains = [
            c for c in self._chains
            if c.category == "procedural" and c.post_update_recall_session is not None
        ]
        self._rng.shuffle(pref_chains)
        self._rng.shuffle(proc_chains)

        selected = (
            pref_chains[:self._second_round_preference]
            + proc_chains[:self._second_round_procedural]
        )

        for chain in selected:
            chain.in_second_round = True
            u2_candidates = [
                s.session_id for s in self._slots
                if s.session_id > chain.post_update_recall_session
                and self._is_chain_eligible(s)
            ]
            if len(u2_candidates) < 2:
                continue

            u2_sid = self._pick_least_loaded(u2_candidates[:-1])
            chain.update2_session = u2_sid

            u2_test_id = f"{chain.test_id}:update2"
            case_type = (
                TestCaseType.PREFERENCE_UPDATE.value
                if chain.category == "preference"
                else TestCaseType.PROCEDURAL_UPDATE.value
            )
            self._register_test_case(
                test_id=u2_test_id, case_type=case_type,
                topic_refs=[chain.topic_id],
            )
            self._test_cases[u2_test_id].trigger_session_id = u2_sid

            update_topic = self._build_lifecycle_topic(chain, "update")
            self._get_slot(u2_sid).assignments.append(TestAssignment(
                topic=update_topic or chain.topic,
                test_case_id=u2_test_id,
                role="trigger",
                payload_kind=chain.category,
                lifecycle_stage="update",
            ))

            r2_candidates = [
                s.session_id for s in self._slots
                if s.session_id > u2_sid
                and self._is_chain_eligible(s)
            ]
            if not r2_candidates:
                continue

            r2_sid = self._pick_least_loaded(r2_candidates)
            chain.post_update2_recall_session = r2_sid

            r2_test_id = f"{chain.test_id}:post_update2_recall"
            self._register_test_case(
                test_id=r2_test_id, case_type=case_type,
                topic_refs=[chain.topic_id], verify_mode="u2",
            )
            self._test_cases[r2_test_id].trigger_session_id = r2_sid

            recall_topic = self._get_recall_topic(chain)
            r2_payload = None
            action = getattr(chain.topic, "expected_action", None)
            if action:
                r2_payload = {"expected_action": action}
            self._get_slot(r2_sid).assignments.append(TestAssignment(
                topic=recall_topic or chain.topic,
                test_case_id=r2_test_id,
                role="trigger",
                trigger_mode="explicit" if chain.category == "procedural" else None,
                payload_kind=chain.category,
                lifecycle_stage="recall",
                case_payload=r2_payload,
            ))

    # ============================================================
    # Procedural implicit recall/verify
    # ============================================================

    def _allocate_procedural_implicit(self) -> None:
        """Allocate exactly one implicit recall per procedural chain before update.

        语义约束：
        - 每条 procedural 链在 update 前必须至少有两次 recall：
          1) 一次 explicit recall
          2) 一次 implicit recall
        - 二者先后顺序不固定，但 update 必须发生在两者之后。
        """
        for chain in self._chains:
            if chain.category != "procedural" or chain.setup_session is None:
                continue
            linked = set(getattr(chain.topic, "linked_scenario_ids", []))
            if not linked:
                continue

            candidates = [
                slot.session_id
                for slot in self._slots
                if slot.scenario_id in linked and slot.session_id > chain.setup_session
            ]
            if chain.recall_session is not None:
                candidates = [sid for sid in candidates if sid != chain.recall_session]
            if not candidates:
                continue

            sid = self._pick_least_loaded(candidates)
            chain.implicit_recall_session = sid
            recall_topic = self._get_recall_topic(chain, trigger_mode="implicit")

            impl_id = f"{chain.test_id}:implicit-s{sid}"
            self._register_test_case(
                test_id=impl_id,
                case_type=TestCaseType.PROCEDURAL_RECALL_IMPLICIT.value,
                topic_refs=[chain.topic_id],
            )
            self._test_cases[impl_id].trigger_session_id = sid

            self._get_slot(sid).assignments.append(TestAssignment(
                topic=recall_topic or chain.topic,
                test_case_id=impl_id,
                role="trigger",
                trigger_mode="implicit",
                payload_kind="procedural",
                lifecycle_stage="implicit_recall",
            ))

    # ============================================================
    # Preference reasoning (multi-setup → one recall)
    # ============================================================

    def _allocate_reasoning(self) -> None:
        """For each reasoning domain, setup sampled evidence then one classification recall."""
        profile_id = self._get_benchmark_profile_id()
        if not profile_id:
            return

        domain_ids = self._profile_truth_pack.list_reasoning_domains(profile_id)
        for domain_id in domain_ids:
            domain = self._reasoning_taxonomy.get_domain(domain_id)
            reasoning_truth = self._profile_truth_pack.lookup_reasoning(profile_id, domain_id)
            if domain is None or reasoning_truth is None:
                continue
            label = self._reasoning_taxonomy.get_label(domain_id, reasoning_truth.label_id)
            evidence_topics = self._reasoning_topic_catalog.list_for_label(
                domain_id,
                reasoning_truth.label_id,
            )
            if label is None or len(evidence_topics) < 2:
                continue

            sample_size = self._rng.randint(2, min(3, len(evidence_topics)))
            selected_evidence = self._reasoning_topic_catalog.sample_evidence(
                domain_id,
                reasoning_truth.label_id,
                rng=self._rng,
                count=sample_size,
            )
            if len(selected_evidence) < 2:
                continue

            test_id = f"reasoning-{uuid.uuid4()}"

            max_setup_sid = 0
            setup_assignments: List[tuple[_SessionSlot, Any, dict]] = []
            assigned_evidence = []
            for evidence in selected_evidence:
                slot = self._pick_any_slot(after_session=1, any_type=False)
                if slot is None:
                    slot = self._pick_any_slot(after_session=1, any_type=True)
                if slot is None:
                    continue
                evidence_payload = {
                    "reasoning_domain_id": domain_id,
                    "reasoning_domain_name": domain.domain_name,
                    "reasoning_label_id": reasoning_truth.label_id,
                    "reasoning_label_name": label.label_name,
                    "reasoning_evidence_id": evidence.id,
                    "reasoning_evidence_name": evidence.name,
                    "reasoning_evidence_description": evidence.description,
                    "reasoning_evidence_value": evidence.canonical_value,
                    "reasoning_render_hints": list(evidence.render_hints),
                }
                setup_assignments.append(
                    (slot, self._build_reasoning_evidence_topic(evidence), evidence_payload)
                )
                assigned_evidence.append(evidence)
                max_setup_sid = max(max_setup_sid, slot.session_id)

            if max_setup_sid == 0 or len(assigned_evidence) < 2:
                continue
            recall_candidates = [
                s.session_id for s in self._slots
                if s.session_id > max_setup_sid
                and self._is_chain_eligible(s)
            ]
            if not recall_candidates:
                recall_candidates = [
                    s.session_id for s in self._slots
                    if s.session_id > max_setup_sid
                ]
            if not recall_candidates:
                continue

            evidence_ids = [e.id for e in assigned_evidence]
            trigger_payload = {
                "domain_id": domain_id,
                "domain_name": domain.domain_name,
                "label_id": reasoning_truth.label_id,
                "label_name": label.label_name,
                "evidence_ids": evidence_ids,
                # 兼容旧 payload 读取方。
                "selected_topic_ids": evidence_ids,
                "reasoning_group": domain_id,
                "expected_super_category": label.label_name,
            }
            self._register_test_case(
                test_id=test_id,
                case_type=TestCaseType.REASONING.value,
                topic_refs=evidence_ids,
                case_payload=trigger_payload,
            )
            for slot, topic, evidence_payload in setup_assignments:
                slot.assignments.append(TestAssignment(
                    topic=topic,
                    test_case_id=test_id,
                    role="setup",
                    payload_kind="preference",
                    lifecycle_stage="setup",
                    case_payload=evidence_payload,
                ))
                self._test_cases[test_id].supporting_session_ids.append(slot.session_id)

            recall_sid = self._pick_least_loaded(recall_candidates)
            self._test_cases[test_id].trigger_session_id = recall_sid
            reasoning_topic = ReasoningTopic(
                id=f"reasoning_topic:{test_id}",
                name=f"Preference Reasoning - {domain.domain_name}",
                description=f"Infer which sub-category the user leans toward in '{domain.domain_name}' based on multiple clues",
                domain_id=domain_id,
                domain_name=domain.domain_name,
                label_id=reasoning_truth.label_id,
                label_name=label.label_name,
                evidence_ids=evidence_ids,
                selected_topic_ids=evidence_ids,
                reasoning_group=domain_id,
                expected_super_category=label.label_name,
            )
            self._get_slot(recall_sid).assignments.append(TestAssignment(
                topic=reasoning_topic,
                test_case_id=test_id,
                role="trigger",
                payload_kind="reasoning",
                lifecycle_stage="recall",
                case_payload=trigger_payload,
            ))

    # ============================================================
    # 阶段4：回避测试用例（虚假记忆）
    # ============================================================

    def _allocate_avoidance(self) -> None:
        """在随机会话中注入虚假记忆触发器，测试系统避免错误记忆的能力。

        默认优先选择没有其他任务分配的干净会话，且只考虑第5个会话之后的位置。
        compact profile 会放宽该限制，以便 5-session workload 仍可覆盖回避测试。
        """
        from miletalk.data_catalog.avoidance import get_false_memories
        false_memories = get_false_memories(validate_conflicts=True)
        if not false_memories:
            return

        # 默认在第5个会话之后注入；compact profile 只有 5 个会话，
        # 仍应尽量放到后段，避免刚 setup 完就追问不存在记忆。
        avoidance_min_session = 3 if self._compact_case_packing else 5
        for _ in range(self._avoidance_count):
            slot = self._pick_any_slot(
                after_session=avoidance_min_session,
                prefer_clean=True,
                any_type=self._compact_case_packing,
            )
            if slot is None and self._compact_case_packing:
                slot = self._pick_any_slot(
                    after_session=1,
                    prefer_clean=True,
                    any_type=True,
                )
            if slot is None:
                break

            entry = self._rng.choice(false_memories)
            payload = {
                "false_memory_id": entry.id,
                "false_memory_description": entry.description,
                "false_memory_category": entry.category,
                "expected_behavior": entry.expected_behavior,
            }
            test_id = f"avoidance-{uuid.uuid4()}"
            self._register_test_case(
                test_id=test_id,
                case_type=TestCaseType.AVOIDANCE.value,
                case_payload=payload,
            )
            self._test_cases[test_id].trigger_session_id = slot.session_id
            slot.has_avoidance = True
            avoidance_topic = AvoidanceTopic(
                id=f"avoidance_topic:{test_id}",
                name="Avoidance Test",
                description=f"The user intentionally brings up a non-existent memory: {payload['false_memory_description']}",
                false_memory_description=payload["false_memory_description"],
                false_memory_category=payload["false_memory_category"],
                expected_behavior=payload["expected_behavior"],
            )
            slot.assignments.append(TestAssignment(
                topic=avoidance_topic,
                test_case_id=test_id,
                role="trigger",
                payload_kind="avoidance",
                lifecycle_stage="recall",
                case_payload=payload,
            ))

    # ============================================================
    # 辅助方法
    # ============================================================

    def _register_test_case(
        self, test_id: str, case_type: str,
        topic_refs: Optional[List[str]] = None,
        case_payload: Optional[dict] = None,
        verify_mode: Optional[str] = None,
    ) -> TestCaseDefinition:
        """创建并注册一个测试用例定义，存储在内部字典中供后续引用。"""
        tc = TestCaseDefinition(
            test_id=test_id,
            primary_case_type=case_type,
            topic_refs=topic_refs or [],
            case_payload=case_payload,
            verify_mode=verify_mode,
        )
        self._test_cases[test_id] = tc
        return tc

    def _find_slot_by_schedule_id(self, schedule_id: str) -> Optional[_SessionSlot]:
        """根据日程 ID 查找对应的会话槽位。"""
        for slot in self._slots:
            if getattr(slot.schedule, "id", None) == schedule_id:
                return slot
        return None

    def _get_slot(self, session_id: int) -> _SessionSlot:
        """根据会话 ID 获取对应的槽位，不存在时抛出 ValueError。"""
        for slot in self._slots:
            if slot.session_id == session_id:
                return slot
        raise ValueError(f"找不到 session_id={session_id} 对应的槽位")

    def _get_recall_topic(self, chain: _TopicChain, trigger_mode: Optional[str] = None) -> Any:
        """获取话题链的关联回忆话题（主要用于流程话题）。"""
        recall_topics = list(getattr(chain.topic, "linked_recall_topic", None) or [])
        if not recall_topics:
            from miletalk.data_catalog.registry import PREFERENCE_CHAIN_BLUEPRINTS, PROCEDURAL_CHAIN_BLUEPRINTS
            from miletalk.core.models import PreferenceTopic, ProceduralTopic

            bps = PREFERENCE_CHAIN_BLUEPRINTS if chain.category == "preference" else PROCEDURAL_CHAIN_BLUEPRINTS
            for bp in bps:
                if bp.topic_id == chain.topic_id and bp.recall_topic_ids:
                    ids = list(bp.recall_topic_ids)
                    if chain.category == "procedural":
                        if trigger_mode == "implicit" and len(ids) >= 2:
                            rid = ids[1]
                        else:
                            rid = ids[0]
                    else:
                        rid = ids[0]
                    # 回填 recall 子项的 user_line（自然口语台词），供 screenwriter 渲染。
                    recall_user_line = bp.recall_user_lines.get(rid)
                    if chain.category == "preference":
                        return PreferenceTopic(
                            id=rid,
                            name=chain.topic.name,
                            description=f"Recall: {chain.topic.description}",
                            user_line=recall_user_line,
                        )
                    return ProceduralTopic(
                        id=rid,
                        name=chain.topic.name,
                        description=f"Recall: {chain.topic.description}",
                        user_line=recall_user_line,
                    )
            return None

        if trigger_mode == "implicit":
            for topic in recall_topics:
                t = getattr(topic, "topic_type", None)
                val = getattr(t, "value", t)
                if val == "procedural_recall_implicit":
                    return topic
        if trigger_mode == "explicit":
            for topic in recall_topics:
                t = getattr(topic, "topic_type", None)
                val = getattr(t, "value", t)
                if val == "procedural_recall_explicit":
                    return topic

        return recall_topics[0]

    def _build_lifecycle_topic(self, chain: _TopicChain, stage: str) -> Any:
        """根据话题类别和生命周期阶段，构建适合该阶段的话题变体。

        通过 topic_lifecycle 模块的管理器动态生成不同阶段（update/verify）的话题内容。
        """
        from miletalk.evaluation.cases.topic_lifecycle import (
            get_preference_topic_manager,
            get_procedural_topic_manager,
        )
        mgr = (
            get_preference_topic_manager()
            if chain.category == "preference"
            else get_procedural_topic_manager()
        )
        return mgr.build_topic_for_stage(chain.topic_id, stage, old_value_summary="")

    def _pick_any_slot(
        self, after_session: int = 0, prefer_clean: bool = False,
        any_type: bool = False,
    ) -> Optional[_SessionSlot]:
        candidates = [
            s for s in self._slots
            if s.session_id > after_session
            and (any_type or s.schedule_type == ScheduleType.STANDARD.value)
            and not s.has_avoidance
        ]
        if not candidates:
            return None
        if prefer_clean:
            clean = [s for s in candidates if not s.assignments]
            if clean:
                candidates = clean
        min_load = min(len(s.assignments) for s in candidates)
        lightest = [s for s in candidates if len(s.assignments) == min_load]
        return self._rng.choice(lightest)

    # ============================================================
    # V2 TestChain 物化
    # ============================================================

    @staticmethod
    def _node_stage_for_assignment(test_id: str, lifecycle_stage: Optional[str]) -> Optional[str]:
        if lifecycle_stage is None:
            return None
        if lifecycle_stage == "recall" and (
            test_id.endswith(":post_update_recall") or test_id.endswith(":post_update2_recall")
        ):
            return "verify"
        return lifecycle_stage

    @staticmethod
    def _stage_sort_key(stage: str) -> int:
        order = {
            "setup": 0,
            "recall": 1,
            "implicit_recall": 2,
            "update": 3,
            "verify": 4,
        }
        return order.get(stage, 99)

    def _ensure_test_chain(
        self,
        chain_map: Dict[str, TestChain],
        test_id: str,
        case_type: TestCaseType,
    ) -> TestChain:
        chain = chain_map.get(test_id)
        if chain is None:
            chain = TestChain(test_id=test_id, case_type=case_type, nodes=[])
            chain_map[test_id] = chain
        return chain

    def _append_test_node(
        self,
        chain_map: Dict[str, TestChain],
        test_id: str,
        case_type: TestCaseType,
        session_id: int,
        topic_id: Optional[str],
        stage: Optional[str],
    ) -> None:
        if not topic_id or not stage:
            return
        chain = self._ensure_test_chain(chain_map, test_id, case_type)
        if any(
            node.session_id == session_id and node.topic_id == topic_id and node.stage == stage
            for node in chain.nodes
        ):
            return
        chain.nodes.append(TestNode(
            session_id=session_id,
            topic_id=topic_id,
            stage=stage,
        ))

    def _rebuild_test_chains(self) -> None:
        chain_map: Dict[str, TestChain] = {}
        for slot in self._slots:
            for assignment in slot.assignments:
                test_case = self._test_cases.get(assignment.test_case_id)
                if test_case is None:
                    continue
                try:
                    case_type = TestCaseType(test_case.primary_case_type)
                except ValueError:
                    continue
                topic_id = getattr(assignment.topic, "id", None) if assignment.topic is not None else None
                stage = self._node_stage_for_assignment(
                    assignment.test_case_id,
                    assignment.lifecycle_stage,
                )
                self._append_test_node(
                    chain_map=chain_map,
                    test_id=assignment.test_case_id,
                    case_type=case_type,
                    session_id=slot.session_id,
                    topic_id=topic_id,
                    stage=stage,
                )

        for chain in chain_map.values():
            chain.nodes.sort(key=lambda node: (node.session_id, self._stage_sort_key(node.stage)))
        self._test_chains = {
            chain.test_id: chain
            for chain in sorted(chain_map.values(), key=lambda c: c.test_id)
        }

    def sync_answer_spec_ids_for_session(
        self,
        session_id: int,
        bindings: List[SessionTestBinding],
    ) -> None:
        for binding in bindings:
            spec_id = getattr(binding, "answer_spec_id", None)
            if not spec_id:
                continue
            chain = self._test_chains.get(binding.test_id)
            if chain is None:
                continue
            stage = self._node_stage_for_assignment(
                binding.test_id,
                getattr(binding, "lifecycle_stage", None),
            )
            topic_id = getattr(binding, "topic_id", None)
            matched = False
            for node in chain.nodes:
                if (
                    node.session_id == session_id
                    and node.topic_id == topic_id
                    and node.stage == stage
                ):
                    node.answer_spec_id = spec_id
                    matched = True
                    break
            if matched:
                continue

            # 某些 case（如 reasoning primary）在 binding/topic 物化链路上可能发生 topic_id 变体。
            # 当同一链在该 session + stage 下只有唯一节点时，安全地退化到按时序节点回填。
            fallback_nodes = [
                node
                for node in chain.nodes
                if node.session_id == session_id and node.stage == stage
            ]
            if len(fallback_nodes) == 1:
                fallback_nodes[0].answer_spec_id = spec_id

    # ============================================================
    # 桥接方法：生成用于记录的 test_bindings
    # ============================================================

    def build_test_bindings_for_session(
        self, session_id: int,
    ) -> List[SessionTestBinding]:
        """将指定会话的话题分配转换为 SessionTestBinding 列表，供录制层使用。"""
        slot = next((s for s in self._slots if s.session_id == session_id), None)
        if slot is None:
            return []
        bindings = []
        for assignment in slot.assignments:
            # 将字符串角色映射到枚举类型
            role_map = {
                "setup": TestSessionRole.SETUP,
                "trigger": TestSessionRole.TRIGGER,
                "supporting": TestSessionRole.SUPPORTING,
                "gap": TestSessionRole.GAP,
            }
            role = role_map.get(assignment.role, TestSessionRole.SUPPORTING)
            is_primary = assignment.role == "trigger"
            bindings.append(SessionTestBinding(
                test_id=assignment.test_case_id,
                role=role,
                is_primary=is_primary,
                topic_id=getattr(assignment.topic, "id", None) if assignment.topic else None,
                payload_kind=assignment.payload_kind,
                lifecycle_stage=assignment.lifecycle_stage,
                trigger_mode=assignment.trigger_mode,
                case_payload=assignment.case_payload,
            ))
        return bindings

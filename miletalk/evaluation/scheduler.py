# src/workflows/scheduler.py
import random
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any, Literal, Set
from queue import Queue
from miletalk.core.models import (
    ScriptSchedule, Topic, Scenario, MemoryTopic,
    ScheduleUnion, StandardSchedule, MemorySchedule, PreSchedule, NavigationSchedule,
    AvoidanceSchedule, PreferenceReasoningSchedule,
    SessionTestBinding, TestCaseDefinition, TestSessionRole, TestCaseType,
)
from miletalk.resgistry import SCENARIOS
from miletalk.i18n import t
from miletalk.evaluation.testchain.session_topics import build_session_topics_from_bindings


# 从配置读取场景验证最大重试次数
from miletalk.config import MAX_SCENARIO_VALIDATION_RETRIES


class GuaranteePlanningError(ValueError):
    """保底排程不可行。"""


@dataclass(frozen=True)
class GuaranteePackageSpec:
    """保底任务包定义。"""

    type_name: str
    count: int
    cost: int
    release: int
    deadline: int
    template_mode: str = "lean"


@dataclass(frozen=True)
class GuaranteeReservation:
    """单个保底任务包的预约结果。"""

    type_name: str
    index: int
    cost: int
    release: int
    deadline: int
    start_slot: int
    end_slot: int
    template_mode: str = "lean"


@dataclass
class PlannedTopicCase:
    """按 session 逐步推进的 topic testcase 规划单元。"""

    category: Literal["preference", "procedural"]
    case_kind: Literal["recall", "update"]
    topic_id: str
    steps: List[List[Dict[str, Any]]]
    compatibility_by_step: Dict[int, Set[str]] = field(default_factory=dict)
    current_step: int = 0
    last_assigned_schedule_id: Optional[str] = None

    def is_complete(self) -> bool:
        return self.current_step >= len(self.steps)

    def current_specs(self) -> List[Dict[str, Any]]:
        if self.is_complete():
            return []
        return self.steps[self.current_step]

    def can_attach(self, schedule: ScheduleUnion) -> bool:
        if self.is_complete():
            return False
        if self.last_assigned_schedule_id == schedule.id:
            return False
        allowed = self.compatibility_by_step.get(self.current_step)
        if allowed:
            scenario_id = schedule.scenario.id if getattr(schedule, "scenario", None) else ""
            return scenario_id in allowed
        return True

    def mark_attached(self, schedule: ScheduleUnion) -> None:
        self.last_assigned_schedule_id = schedule.id
        self.current_step += 1


class GuaranteePlanner:
    """在固定预算内为保底任务包预留不重叠的时间块。"""

    def __init__(self, total_slots: int, occupied_slots: Optional[Set[int]] = None):
        self.total_slots = total_slots
        self.occupied_slots = set(occupied_slots or set())

    def plan(self, specs: List[GuaranteePackageSpec]) -> List[GuaranteeReservation]:
        instances: List[tuple[int, GuaranteePackageSpec]] = []
        for spec in specs:
            if spec.count <= 0:
                continue
            if spec.cost <= 0:
                raise GuaranteePlanningError(f"{spec.type_name} 的 cost 必须大于 0")
            if spec.release < 1 or spec.deadline < spec.release:
                raise GuaranteePlanningError(f"{spec.type_name} 的 release/deadline 配置非法")
            for idx in range(1, spec.count + 1):
                instances.append((idx, spec))

        min_required = len(self.occupied_slots) + sum(spec.count * spec.cost for spec in specs)
        if min_required > self.total_slots:
            raise GuaranteePlanningError(
                f"保底预算不可行: 需要至少 {min_required} 个 slot，但总预算只有 {self.total_slots}"
            )

        instances.sort(key=lambda item: (item[1].deadline, item[1].release, -item[1].cost, item[1].type_name))
        placements = self._search(instances, set(self.occupied_slots), [])
        if placements is None:
            raise GuaranteePlanningError("无法在给定 release/deadline 窗口内完成保底排程")
        return sorted(placements, key=lambda r: r.start_slot)

    def _search(
        self,
        pending: List[tuple[int, GuaranteePackageSpec]],
        occupied: Set[int],
        placed: List[GuaranteeReservation],
    ) -> Optional[List[GuaranteeReservation]]:
        if not pending:
            return list(placed)

        index, spec = pending[0]
        latest_start = min(spec.deadline, self.total_slots - spec.cost + 1)
        earliest_start = spec.release

        for start in range(latest_start, earliest_start - 1, -1):
            end = start + spec.cost - 1
            if end > self.total_slots:
                continue
            slots = set(range(start, end + 1))
            if slots & occupied:
                continue

            reservation = GuaranteeReservation(
                type_name=spec.type_name,
                index=index,
                cost=spec.cost,
                release=spec.release,
                deadline=spec.deadline,
                start_slot=start,
                end_slot=end,
                template_mode=spec.template_mode,
            )
            result = self._search(pending[1:], occupied | slots, placed + [reservation])
            if result is not None:
                return result

        return None


class ScriptScheduleFactory:
    """
    负责根据场景库和话题库，创建有序的脚本执行计划。
    
    使用原地修改模式：通过 reset() 方法重置状态，而非创建新实例。
    这样无论如何导入或缓存该实例，都能获得最新状态。
    
    三种脚本类型的概率分配：
    - standard: 1 - memory_ratio - navigation_ratio
    - memory: memory_ratio
    - navigation: navigation_ratio（仅在 sessions_completed >= min_sessions_before 时可用）
    """
    def __init__(self, scenarios: List[Scenario]):
        """
        Args:
            scenarios: 场景列表（保存为原始数据，每次 reset 时重新过滤）
        """
        self._all_scenarios = scenarios  # 保存原始场景列表
        self._init_state()  # 使用默认参数初始化
    
    def _init_state(
        self,
        memory_ratio: float = 0.5,
        navigation_ratio: float = 0.1,
        avoidance_ratio: float = 0.1,
        preference_reasoning_ratio: float = 0.1,
        insert_range: tuple = (1, 1),
        user_profile: Any = None,
        navigation_sync_state: Any = None,
        initial_schedule_count: int = 0,
        total_groups: int = 0,
        enable_guarantee: bool = False,
        guarantee_config: Optional[Dict[str, Dict]] = None,
        package_targets: Optional[Dict[str, int]] = None,
    ) -> None:
        """初始化/重置内部状态
        
        Args:
            memory_ratio: 使用记忆脚本的概率（0.0-1.0），默认 0.5
            navigation_ratio: 使用导航脚本的概率（0.0-1.0），默认 0.1
            avoidance_ratio: 使用回避脚本的概率（0.0-1.0），默认 0.1
            preference_reasoning_ratio: 使用偏好推理脚本的概率（0.0-1.0），默认 0.1
            insert_range: 插入标准脚本数量的范围 (min, max)，默认 (1, 1)
            user_profile: 用户档案，用于场景验证
            navigation_sync_state: 导航同步状态，用于 checkpoint 恢复时获取已完成数
            initial_schedule_count: 初始调度计数（用于 checkpoint 恢复）
            total_groups: 总调度组数量（用于保底检查）
            enable_guarantee: 是否启用保底调度
            guarantee_config: 保底规则配置（可选覆盖默认）
        """
        # 清空队列和注册表
        self.schedule_queue = Queue()
        self.registry: Dict[str, ScheduleUnion] = {}
        
        # 保存配置
        self.memory_ratio = memory_ratio
        self.navigation_ratio = navigation_ratio
        self.avoidance_ratio = avoidance_ratio
        self.preference_reasoning_ratio = preference_reasoning_ratio
        self.insert_range = insert_range
        self.user_profile = user_profile  # 保存用户档案，用于场景验证
        self.navigation_sync_state = navigation_sync_state  # 导航同步状态
        self.answer_store = None
        self.test_cases: Dict[str, TestCaseDefinition] = {}
        self._pending_binding_batches: List[List[Dict[str, Any]]] = []
        self._topic_case_plans: List[PlannedTopicCase] = []
        
        # 调度计数器：按实际产出的 session 数递增
        # - memory_group 产出 2+ session（pre + inserts + memory），+N
        # - preference_reasoning_group 产出 N+1 session，+N+1
        # - 其他类型产出 1 session，+1
        # - checkpoint 恢复时：用 sessions_completed 初始化
        self.schedule_count = initial_schedule_count
        
        # ========== 保底调度 ==========
        self.total_groups = total_groups
        self.enable_guarantee = enable_guarantee
        self._guarantee_reservations: List[GuaranteeReservation] = []
        self._guarantee_reservations_by_start: Dict[int, GuaranteeReservation] = {}
        
        # 各类型调度已创建计数
        self._type_counts: Dict[str, int] = {
            "memory": 0,
            "avoidance": 0,
            "preference_reasoning": 0,
            "navigation": 0,
        }
        self._topic_case_targets = self._normalize_topic_case_targets(package_targets)
        self._topic_case_counts: Dict[str, int] = {
            key: 0 for key in self._topic_case_targets
        }
        self._reserved_topic_case_topics: Dict[str, Set[str]] = {
            "preference": set(),
            "procedural": set(),
        }
        
        # 保底规则：deadline_ratio 表示在进度的百分比前必须至少触发 min_count 次
        self._guarantee_config: Dict[str, Dict] = guarantee_config or {
            "memory": {"min_count": 3, "deadline_ratio": 0.5},
            "avoidance": {"min_count": 1, "deadline_ratio": 0.8},
            "preference_reasoning": {"min_count": 1, "deadline_ratio": 0.8},
            "navigation": {"min_count": 1, "deadline_ratio": 0.9},
        }

        # 预先将场景分类（使用副本，避免修改影响下次 reset）
        self.memory_scenarios: List[Scenario] = []
        self.standard_scenarios: List[Scenario] = []
        self.navigation_scenario: Optional[Scenario] = None

        # avoidance/reasoning 已迁到 planner-driven testcase；不再依赖专属 scenario。
        # 以下字段保留仅用于向后兼容（如旧 checkpoint 恢复）。
        self.avoidance_scenario: Optional[Scenario] = None
        self.preference_reasoning_scenario: Optional[Scenario] = None
        self.first_session_scenario: Optional[Scenario] = None

        for s in self._all_scenarios:
            if getattr(s, 'is_first_session', False):
                self.first_session_scenario = s
            elif getattr(s, 'is_navigation', False):
                self.navigation_scenario = s
            elif s.id == "scene_avoidance":
                # 已从 scenarios.yaml 删除，兼容旧 checkpoint 仍包含此场景的情况
                self.avoidance_scenario = s
            elif s.id == "scene_preference_reasoning":
                # 已从 scenarios.yaml 删除，兼容旧 checkpoint
                self.preference_reasoning_scenario = s
            elif s.pre_memories:
                self.memory_scenarios.append(s)
            else:
                self.standard_scenarios.append(s)
        
        # 获取 navigation 场景的最小会话数要求
        self.nav_min_sessions = getattr(self.navigation_scenario, 'min_sessions_before', 7) if self.navigation_scenario else 7
        # 获取 avoidance 场景的最小会话数要求
        self.avoidance_min_sessions = getattr(self.avoidance_scenario, 'min_sessions_before', 5) if self.avoidance_scenario else 5
        self.preference_reasoning_min_sessions = (
            getattr(self.preference_reasoning_scenario, 'min_sessions_before', 5)
            if self.preference_reasoning_scenario else 5
        )

        if self.enable_guarantee and self.total_groups > 0:
            self._plan_guarantee_reservations()
    
    def reset(
        self,
        memory_ratio: float = 0.5,
        navigation_ratio: float = 0.1,
        avoidance_ratio: float = 0.1,
        preference_reasoning_ratio: float = 0.1,
        insert_range: tuple = (1, 1),
        user_profile: Any = None,
        navigation_sync_state: Any = None,
        initial_schedule_count: int = 0,
        total_groups: int = 0,
        enable_guarantee: bool = False,
        guarantee_config: Optional[Dict[str, Dict]] = None,
        package_targets: Optional[Dict[str, int]] = None,
    ) -> "ScriptScheduleFactory":
        """原地重置工厂状态
        
        Args:
            memory_ratio: 使用记忆脚本的概率（0.0-1.0）
            navigation_ratio: 使用导航脚本的概率（0.0-1.0）
            avoidance_ratio: 使用回避脚本的概率（0.0-1.0）
            preference_reasoning_ratio: 使用偏好推理脚本的概率（0.0-1.0）
            insert_range: 插入标准脚本数量的范围 (min, max)
            user_profile: 用户档案，用于过滤不适合的场景
            navigation_sync_state: 导航同步状态
            initial_schedule_count: 初始调度计数（用于 checkpoint 恢复，设为 sessions_completed）
            total_groups: 总调度组数量（用于保底检查）
            enable_guarantee: 是否启用保底调度
            guarantee_config: 保底规则配置（可选覆盖默认）
        
        Returns:
            self，支持链式调用
        """
        self._init_state(
            memory_ratio=memory_ratio,
            navigation_ratio=navigation_ratio,
            avoidance_ratio=avoidance_ratio,
            preference_reasoning_ratio=preference_reasoning_ratio,
            insert_range=insert_range,
            user_profile=user_profile,
            navigation_sync_state=navigation_sync_state,
            initial_schedule_count=initial_schedule_count,
            total_groups=total_groups,
            enable_guarantee=enable_guarantee,
            guarantee_config=guarantee_config,
            package_targets=package_targets,
        )
        return self

    @staticmethod
    def _normalize_topic_case_targets(
        package_targets: Optional[Dict[str, int]],
    ) -> Dict[str, int]:
        defaults = {
            "preference_recall": 0,
            "procedural_recall": 1,
            "preference_update": 1,
            "procedural_update": 0,
        }
        if not package_targets:
            return defaults

        normalized = dict(defaults)
        for key, value in package_targets.items():
            if key in normalized:
                normalized[key] = max(0, int(value))
        return normalized

    def _register_test_case(
        self,
        *,
        test_id: str,
        primary_case_type: str,
        topic_refs: Optional[List[str]] = None,
        verify_mode: Optional[str] = None,
        secondary_payloads: Optional[List[dict]] = None,
    ) -> TestCaseDefinition:
        test_case = TestCaseDefinition(
            test_id=test_id,
            primary_case_type=primary_case_type,
            topic_refs=topic_refs or [],
            verify_mode=verify_mode,
            secondary_payloads=secondary_payloads or [],
        )
        self.test_cases[test_id] = test_case
        return test_case

    @staticmethod
    def _make_test_binding(
        *,
        test_id: str,
        role: TestSessionRole,
        is_primary: bool = False,
        topic_id: Optional[str] = None,
        payload_kind: Optional[str] = None,
        lifecycle_stage: Optional[Literal["setup", "recall", "update", "verify"]] = None,
        trigger_mode: Optional[Literal["explicit", "implicit"]] = None,
    ) -> SessionTestBinding:
        return SessionTestBinding(
            test_id=test_id,
            role=role,
            is_primary=is_primary,
            topic_id=topic_id,
            payload_kind=payload_kind,
            lifecycle_stage=lifecycle_stage,
            trigger_mode=trigger_mode,
        )

    @staticmethod
    def _attach_test_bindings(
        schedule: ScriptSchedule,
        bindings: List[SessionTestBinding],
    ) -> ScriptSchedule:
        schedule.test_bindings = [
            *list(getattr(schedule, "test_bindings", []) or []),
            *[binding.model_copy(deep=True) for binding in bindings],
        ]
        return schedule
    
    def _validate_scenario(self, scenario: Scenario) -> bool:
        """使用 ScenarioValidator Agent 验证场景是否适合用户
        
        Args:
            scenario: 待验证的场景
            
        Returns:
            bool: 场景是否适合用户
        """
        if self.user_profile is None:
            return True  # 没有用户档案时不验证
        
        # 延迟导入避免循环依赖
        from miletalk.evaluation.agents.scenario_validator import scenario_validator
        
        is_valid, reason = scenario_validator.validate(
            scenario=scenario,
            user_profile=self.user_profile,
        )
        
        if not is_valid:
            print(f"📋 [场景验证] 场景「{scenario.name}」不适合当前用户: {reason}")
        
        return is_valid

    def random_extract_scenario(self, use_memory: bool) -> Scenario:
        """随机抽取一个场景，并验证是否适合用户
        
        如果验证失败会重试，最多重试 MAX_SCENARIO_VALIDATION_RETRIES 次
        """
        if use_memory:
            # 记忆场景：从列表中随机选取并移除，带验证
            for _ in range(MAX_SCENARIO_VALIDATION_RETRIES):
                if not self.memory_scenarios:
                    raise ValueError("没有可用的记忆场景")
                scenario = random.choice(self.memory_scenarios)
                if self._validate_scenario(scenario):
                    self.memory_scenarios.remove(scenario)
                    return scenario
                # 验证失败，从候选列表中移除该场景，继续尝试
                self.memory_scenarios.remove(scenario)
            raise ValueError(f"找不到适合用户的记忆场景（已尝试 {MAX_SCENARIO_VALIDATION_RETRIES} 次）")
        else:
            # 标准场景：排除 navigation 场景，带验证
            available = [s for s in self.standard_scenarios if not getattr(s, 'is_navigation', False)]
            for _ in range(MAX_SCENARIO_VALIDATION_RETRIES):
                if not available:
                    raise ValueError("没有可用的标准场景")
                scenario = random.choice(available)
                if self._validate_scenario(scenario):
                    return scenario
                # 验证失败，从候选列表中移除该场景，继续尝试
                available.remove(scenario)
            raise ValueError(f"找不到适合用户的标准场景（已尝试 {MAX_SCENARIO_VALIDATION_RETRIES} 次）")
    
    def _can_use_navigation(self) -> bool:
        """检查是否可以使用 navigation 场景
        
        条件：schedule_count >= nav_min_sessions
        - 正常运行：schedule_count 从 0 开始，每创建一个 schedule 就 +1
        - checkpoint 恢复：schedule_count 用 sessions_completed 初始化
        
        这样确保生成导航调度时，已经有足够的历史会话可以被查询。
        """
        from miletalk.config import get_verbose_scheduler
        
        if self.navigation_scenario is None:
            if get_verbose_scheduler():
                print(f"🚫 [导航检查] navigation_scenario 为 None")
            return False
        
        can_use = self.schedule_count >= self.nav_min_sessions
        
        if get_verbose_scheduler():
            print(f"🧭 [导航检查] schedule_count={self.schedule_count}, nav_min_sessions={self.nav_min_sessions}, can_use={can_use}")
        
        return can_use
    
    def _can_use_type(self, type_name: str) -> bool:
        """检查指定类型是否当前可用（满足前置条件）
        
        Args:
            type_name: 类型名称 ("memory", "avoidance", "preference_reasoning", "navigation")
            
        Returns:
            bool: 是否可用
        """
        if type_name == "memory":
            return len(self.memory_scenarios) > 0
        elif type_name == "avoidance":
            return self._can_use_avoidance()
        elif type_name == "preference_reasoning":
            return self._can_use_preference_reasoning()
        elif type_name == "navigation":
            return self._can_use_navigation()
        return False

    def _memory_reserved_remaining(self, current_slot: int) -> int:
        return sum(
            1 for r in self._guarantee_reservations
            if r.type_name == "memory" and r.start_slot > current_slot
        )

    def _next_reserved_start(self, current_slot: int) -> Optional[int]:
        future = [r.start_slot for r in self._guarantee_reservations if r.start_slot > current_slot]
        return min(future) if future else None

    def _build_guarantee_specs(self) -> List[GuaranteePackageSpec]:
        if not self.enable_guarantee or self.total_groups <= 0:
            return []

        specs: List[GuaranteePackageSpec] = []
        for type_name, config in self._guarantee_config.items():
            min_count = int(config.get("min_count", 0))
            if min_count <= 0:
                continue

            deadline = int(self.total_groups * config["deadline_ratio"])
            if type_name == "memory":
                specs.append(
                    GuaranteePackageSpec(
                        type_name="memory",
                        count=min_count,
                        cost=2,
                        release=2 if self.first_session_scenario else 1,
                        deadline=deadline,
                        template_mode="lean",
                    )
                )
            elif type_name == "avoidance":
                # avoidance 已迁移到 planner-driven；保留保底 slot 但由 _plan_avoidance_case() 执行
                specs.append(
                    GuaranteePackageSpec(
                        type_name="avoidance",
                        count=min_count,
                        cost=1,
                        release=self.avoidance_min_sessions + 1,
                        deadline=deadline,
                        template_mode="lean",
                    )
                )
            elif type_name == "preference_reasoning":
                # reasoning 已迁移到 planner-driven；保留保底 slot 但由 _plan_reasoning_case() 执行
                specs.append(
                    GuaranteePackageSpec(
                        type_name="preference_reasoning",
                        count=min_count,
                        cost=3,
                        release=self.preference_reasoning_min_sessions + 1,
                        deadline=deadline,
                        template_mode="lean",
                    )
                )
            elif type_name == "navigation":
                specs.append(
                    GuaranteePackageSpec(
                        type_name="navigation",
                        count=min_count,
                        cost=1,
                        release=self.nav_min_sessions + 1,
                        deadline=deadline,
                        template_mode="lean",
                    )
                )
        return specs

    def _plan_guarantee_reservations(self) -> None:
        occupied_slots = {1} if self.first_session_scenario is not None else set()
        specs = self._build_guarantee_specs()
        if not specs:
            return

        planner = GuaranteePlanner(total_slots=self.total_groups, occupied_slots=occupied_slots)
        self._guarantee_reservations = planner.plan(specs)
        self._guarantee_reservations_by_start = {
            reservation.start_slot: reservation
            for reservation in self._guarantee_reservations
        }

    def _execute_reserved_reservation(self, reservation: GuaranteeReservation) -> None:
        if reservation.type_name == "memory":
            sessions_produced = self.create_memory_schedule_group(insert_number=0)
            self._type_counts["memory"] += 1
            self.schedule_count += sessions_produced
            return

        if reservation.type_name == "avoidance":
            sessions_produced = self._plan_avoidance_case()
            self._type_counts["avoidance"] += 1
            self.schedule_count += sessions_produced
            return

        if reservation.type_name == "preference_reasoning":
            sessions_produced = self._plan_reasoning_case(sub_pref_count=2)
            self._type_counts["preference_reasoning"] += 1
            self.schedule_count += sessions_produced
            return

        if reservation.type_name == "navigation":
            nav_schedule = self.create_navigation_schedule()
            self._enqueue_schedule(nav_schedule)
            self._type_counts["navigation"] += 1
            self.schedule_count += 1
            return

        raise GuaranteePlanningError(f"未知的保底类型: {reservation.type_name}")

    def _create_optional_schedule(self, max_cost: Optional[int] = None) -> bool:
        """在未预留的空位中创建一个可装入窗口的随机调度。"""
        if max_cost is None:
            max_cost = self.total_groups - self.schedule_count
        if max_cost <= 0:
            return False

        candidates = []
        standard_weight = max(0.0, 1.0 - self.navigation_ratio - self.avoidance_ratio - self.preference_reasoning_ratio - self.memory_ratio)
        candidates.append(("standard", max(standard_weight, 0.01)))

        if self._can_use_navigation() and max_cost >= 1:
            candidates.append(("navigation", self.navigation_ratio))
        if self._can_use_avoidance() and max_cost >= 1:
            candidates.append(("avoidance", self.avoidance_ratio))

        min_pref_cost = 3
        if self._can_use_preference_reasoning() and max_cost >= min_pref_cost:
            candidates.append(("preference_reasoning", self.preference_reasoning_ratio))

        min_memory_cost = 1 + self.insert_range[0] + 1
        remaining_memory_reserved = self._memory_reserved_remaining(self.schedule_count + 1)
        if (
            len(self.memory_scenarios) > remaining_memory_reserved
            and max_cost >= min_memory_cost
        ):
            candidates.append(("memory", self.memory_ratio))

        total_weight = sum(weight for _, weight in candidates)
        if total_weight <= 0:
            candidates = [("standard", 1.0)]
            total_weight = 1.0

        rand = random.random() * total_weight
        threshold = 0.0
        chosen = "standard"
        for type_name, weight in candidates:
            threshold += weight
            if rand <= threshold:
                chosen = type_name
                break

        if chosen == "navigation":
            nav_schedule = self.create_navigation_schedule()
            self._enqueue_schedule(nav_schedule)
            self._type_counts["navigation"] += 1
            self.schedule_count += 1
            return True

        if chosen == "avoidance":
            sessions_produced = self._plan_avoidance_case()
            self._type_counts["avoidance"] += 1
            self.schedule_count += sessions_produced
            return True

        if chosen == "preference_reasoning":
            sub_pref_count = min(2, max_cost - 1)
            if sub_pref_count >= 2:
                sessions_produced = self._plan_reasoning_case(sub_pref_count=sub_pref_count)
                self._type_counts["preference_reasoning"] += 1
                self.schedule_count += sessions_produced
                return True

        if chosen == "memory":
            max_insert = min(self.insert_range[1], max_cost - 2)
            if max_insert >= self.insert_range[0]:
                insert_number = random.randint(self.insert_range[0], max_insert)
                sessions_produced = self.create_memory_schedule_group(insert_number=insert_number)
                self._type_counts["memory"] += 1
                self.schedule_count += sessions_produced
                return True

        standard_schedule = self.create_standard_schedule()
        self._enqueue_schedule(standard_schedule)
        self.schedule_count += 1
        return True
    
    def create_schedule(self):
        """
        创建调度，根据概率选择类型
        
        概率分配逻辑：
        0. 首次对话强制使用 is_first_session 场景（如果有）
        1. 先进行保底检查（如果启用），强制触发未达标的类型
        2. 判断 navigation 是否可用（需要 sessions_completed >= min_sessions_before）
        3. 如果可用，各类型共享 100% 概率
        4. 如果不可用，memory 和 standard 共享 100% 概率
        """
        from miletalk.config import get_verbose_scheduler
        
        # ===== 首次对话强制场景 =====
        if self.schedule_count == 0 and self.first_session_scenario is not None:
            schedule = StandardSchedule(
                scenario=self.first_session_scenario,
                insert_number=0,
                start_time=None,
                end_time=None,
            )
            self._enqueue_schedule(schedule)
            self.schedule_count += 1
            if get_verbose_scheduler():
                print(f"🚗 [首次对话] 强制使用场景: {self.first_session_scenario.name}")
            return

        current_slot = self.schedule_count + 1
        reservation = self._guarantee_reservations_by_start.get(current_slot)
        if reservation is not None:
            self._execute_reserved_reservation(reservation)
            return

        next_reserved_start = self._next_reserved_start(current_slot)
        max_cost = None if next_reserved_start is None else next_reserved_start - current_slot
        if get_verbose_scheduler():
            print(f"🎲 [调度决策] current_slot={current_slot}, next_reserved_start={next_reserved_start}, max_cost={max_cost}")
        self._create_optional_schedule(max_cost=max_cost)

    def _enqueue_schedule(self, schedule: ScheduleUnion) -> None:
        self._assign_topic_cases_to_schedule(schedule)
        schedule.session_topics = build_session_topics_from_bindings(
            schedule,
            answer_store=self.answer_store,
        )
        self._validate_schedule_test_bindings(schedule)
        self.schedule_queue.put(schedule)
        self.registry[schedule.id] = schedule

    def _apply_pending_binding_batch(self, schedule: ScheduleUnion) -> None:
        """兼容旧接口：转发到新的 session-first topic allocation 逻辑。"""
        self._assign_topic_cases_to_schedule(schedule)

    def _schedule_has_topic_case_binding(self, schedule: ScheduleUnion) -> bool:
        return any(
            getattr(binding, "payload_kind", None) in {"preference", "procedural"}
            for binding in getattr(schedule, "test_bindings", []) or []
        )

    def _advance_topic_case_plan(self, schedule: ScheduleUnion) -> bool:
        """让当前 schedule 消费一个已规划 testcase 的下一步。"""
        for plan in list(self._topic_case_plans):
            if not plan.can_attach(schedule):
                continue
            bindings = [self._make_test_binding(**spec) for spec in plan.current_specs()]
            self._attach_test_bindings(schedule, bindings)
            plan.mark_attached(schedule)
            if plan.is_complete():
                self._topic_case_plans.remove(plan)
            return True
        return False

    def _pick_implicit_procedural_topic_for_schedule(self, scenario_id: str) -> Optional[str]:
        from miletalk.evaluation.testchain.topic_lifecycle import get_procedural_topic_manager

        proc_manager = get_procedural_topic_manager()
        candidates: List[str] = []
        for topic in proc_manager.topics:
            if topic.id in self._reserved_topic_case_topics["procedural"]:
                continue
            if proc_manager.is_unlocked(topic.id):
                continue
            recall_topics = getattr(topic, "linked_recall_topic", []) or []
            if not recall_topics:
                continue
            linked_ids = set(getattr(recall_topics[0], "linked_scenario_ids", []) or [])
            if scenario_id in linked_ids:
                candidates.append(topic.id)
        return random.choice(candidates) if candidates else None

    def _maybe_start_implicit_procedural_case(self, schedule: ScheduleUnion) -> bool:
        remaining_after_current = self.total_groups - self.schedule_count - 1
        if remaining_after_current <= 0:
            return False
        if self._topic_case_counts["procedural_recall"] >= self._topic_case_targets["procedural_recall"]:
            return False
        if self._schedule_has_topic_case_binding(schedule):
            return False

        scenario_id = schedule.scenario.id if getattr(schedule, "scenario", None) else ""
        topic_id = self._pick_implicit_procedural_topic_for_schedule(scenario_id)
        if not topic_id:
            return False

        self._plan_recall_overlay(
            topic_id=topic_id,
            category="procedural",
            trigger_mode="implicit",
            gap_count=1,
        )
        return self._advance_topic_case_plan(schedule)

    def _maybe_start_topic_case_for_schedule(self, schedule: ScheduleUnion) -> bool:
        """在当前 schedule 上启动一个新的 topic testcase，并立即落 setup/首步。"""
        if self._schedule_has_topic_case_binding(schedule):
            return False

        remaining = self.total_groups - self.schedule_count
        if remaining <= 0:
            return False

        if self._topic_case_counts["procedural_recall"] < self._topic_case_targets["procedural_recall"]:
            topic_id = self._pick_procedural_topic_id()
            if topic_id:
                self._plan_recall_overlay(
                    topic_id=topic_id,
                    category="procedural",
                    trigger_mode="explicit",
                    gap_count=1,
                )
                return self._advance_topic_case_plan(schedule)

        if self._topic_case_counts["preference_recall"] < self._topic_case_targets["preference_recall"]:
            topic_id = self._pick_preference_recall_topic_id()
            if topic_id:
                self._plan_recall_overlay(
                    topic_id=topic_id,
                    category="preference",
                    gap_count=1,
                )
                return self._advance_topic_case_plan(schedule)

        if self._topic_case_counts["preference_update"] < self._topic_case_targets["preference_update"] and remaining >= 7:
            topic_id = self._pick_preference_update_topic_id()
            if topic_id:
                self._plan_update_overlay(
                    topic_id=topic_id,
                    category="preference",
                    gap_count=1,
                )
                return self._advance_topic_case_plan(schedule)

        if self._topic_case_counts["procedural_update"] < self._topic_case_targets["procedural_update"] and remaining >= 7:
            topic_id = self._pick_procedural_topic_id(require_update_metadata=True)
            if topic_id:
                self._plan_update_overlay(
                    topic_id=topic_id,
                    category="procedural",
                    gap_count=1,
                )
                return self._advance_topic_case_plan(schedule)

        return False

    def _assign_topic_cases_to_schedule(self, schedule: ScheduleUnion) -> None:
        """session-first：schedule 已确定后，再决定当前 session 承载哪些 topic testcase。"""
        attached = self._advance_topic_case_plan(schedule)
        if attached:
            return
        if self._maybe_start_implicit_procedural_case(schedule):
            return
        self._maybe_start_topic_case_for_schedule(schedule)

    @staticmethod
    def _validate_schedule_test_bindings(schedule: ScheduleUnion) -> None:
        bindings = list(getattr(schedule, "test_bindings", []) or [])
        for binding in bindings:
            payload_kind = getattr(binding, "payload_kind", None)
            topic_id = getattr(binding, "topic_id", None)
            lifecycle_stage = getattr(binding, "lifecycle_stage", None)
            if payload_kind in {"preference", "procedural"}:
                if not topic_id or (
                    getattr(binding, "role", None) != TestSessionRole.GAP and not lifecycle_stage
                ):
                    raise ValueError(
                        f"{type(schedule).__name__} 上的 {payload_kind} testcase binding 缺少 topic_id 或 lifecycle_stage"
                    )

    def _preferred_standard_scenario_ids(self) -> Optional[List[str]]:
        """为等待兼容 session 的 testcase 提供优先场景候选。"""
        for plan in self._topic_case_plans:
            if plan.is_complete():
                continue
            allowed = plan.compatibility_by_step.get(plan.current_step)
            if allowed:
                return list(allowed)
        return None

    def _select_standard_scenario(self, scenario_ids: Optional[List[str]] = None) -> Scenario:
        """选择一个标准场景；给定 scenario_ids 时优先从其中选择。"""
        if not scenario_ids:
            preferred_ids = self._preferred_standard_scenario_ids()
            if preferred_ids:
                candidates = [s for s in self.standard_scenarios if s.id in preferred_ids]
                if candidates:
                    for _ in range(MAX_SCENARIO_VALIDATION_RETRIES):
                        if not candidates:
                            break
                        scenario = random.choice(candidates)
                        if self._validate_scenario(scenario):
                            return scenario
                        candidates.remove(scenario)
            return self.random_extract_scenario(use_memory=False)

        candidates = [s for s in self.standard_scenarios if s.id in scenario_ids]
        if not candidates:
            return self.random_extract_scenario(use_memory=False)

        for _ in range(MAX_SCENARIO_VALIDATION_RETRIES):
            if not candidates:
                break
            scenario = random.choice(candidates)
            if self._validate_scenario(scenario):
                return scenario
            candidates.remove(scenario)

        raise ValueError(f"找不到适合用户的标准场景（候选: {scenario_ids}）")

    def create_standard_schedule(
        self,
        insert_number: Optional[int] = None,
        scenario_ids: Optional[List[str]] = None,
        **schedule_kwargs,
    ) -> StandardSchedule:
        """
        标准脚本创建流程，创建不入队和注册
        """
        scenario = self._select_standard_scenario(scenario_ids)
        schedule = StandardSchedule(
            scenario=scenario,
            insert_number=insert_number,
            start_time=None,
            end_time=None,
            **schedule_kwargs,
        )
        return schedule

    def create_memory_schedule(self) -> MemorySchedule:
        """
        记忆脚本创建流程，创建不入队和注册
        """
        scenario = self.random_extract_scenario(use_memory=True)
        schedule = MemorySchedule(
            scenario=scenario,
            related_pre_schedule_id="",
            start_time=None,
            end_time=None
        )
        return schedule

    def create_pre_schedule(self, pre_memories: List[MemoryTopic], related_memory_schedule_id: str, insert_number: int) -> PreSchedule:
        """
        创建pre_schedule，创建后不入队和注册
        """
        scenario = self.random_extract_scenario(use_memory=False)
        schedule = PreSchedule(
            scenario=scenario,
            pre_memories=pre_memories,
            related_memory_schedule_id=related_memory_schedule_id,
            insert_number=insert_number,
            start_time=None,
            end_time=None
        )
        return schedule

    def create_memory_schedule_group(self, insert_number: Optional[int] = None) -> int:
        """
        记忆脚本创建流程，创建memory_schedule、insert_schedules、pre_schedule，并按照顺序入队和注册
        
        Returns:
            int: 实际入队的 schedule 数量（= 1 pre + insert_number inserts + 1 memory）
        """
        import uuid
        # 创建memory_schedule
        memory_schedule = self.create_memory_schedule()
        scenario = memory_schedule.scenario
        test_id = f"schedule-recall-{uuid.uuid4()}"

        # 随机决定插入的标准脚本数量
        if insert_number is None:
            insert_number = random.randint(self.insert_range[0], self.insert_range[1])

        # 创建pre_schedule
        if scenario.pre_memories:
            pre_schedule = self.create_pre_schedule(scenario.pre_memories, memory_schedule.id, insert_number)
        else:
            raise ValueError("抽取的scenario已经把user_memory设置为True，不可能没有pre_memories")
        self._register_test_case(
            test_id=test_id,
            primary_case_type=TestCaseType.SCHEDULE_RECALL.value,
            topic_refs=[memory.id for memory in (scenario.pre_memories or [])],
        )
        self._attach_test_bindings(
            pre_schedule,
            [
                self._make_test_binding(
                    test_id=test_id,
                    role=TestSessionRole.SETUP,
                    topic_id=scenario.pre_memories[0].id if scenario.pre_memories else None,
                    payload_kind="schedule",
                )
            ],
        )
        
        # 回填related_pre_schedule_id
        memory_schedule.related_pre_schedule_id = pre_schedule.id
        self._attach_test_bindings(
            memory_schedule,
            [
                self._make_test_binding(
                    test_id=test_id,
                    role=TestSessionRole.TRIGGER,
                    is_primary=True,
                    topic_id=scenario.pre_memories[0].id if scenario.pre_memories else None,
                    payload_kind="schedule",
                )
            ],
        )

        self._enqueue_schedule(pre_schedule)

        for i in range(insert_number):
            new_insert_number = insert_number - i - 1
            insert_schedule = self.create_standard_schedule(insert_number=new_insert_number)
            self._attach_test_bindings(
                insert_schedule,
                [
                    self._make_test_binding(
                        test_id=test_id,
                        role=TestSessionRole.GAP,
                        topic_id=scenario.pre_memories[0].id if scenario.pre_memories else None,
                        payload_kind="schedule",
                    )
                ],
            )
            self._enqueue_schedule(insert_schedule)

        self._enqueue_schedule(memory_schedule)
        
        # 返回实际产出的 session 数：pre + inserts + memory
        return 1 + insert_number + 1

    def _pick_preference_recall_topic_id(self) -> Optional[str]:
        from miletalk.evaluation.testchain.topic_lifecycle import get_preference_topic_manager

        pref_manager = get_preference_topic_manager()
        candidates = [
            topic.id for topic in pref_manager.topics
            if topic.id not in self._reserved_topic_case_topics["preference"]
            and not pref_manager.is_unlocked(topic.id)
            and topic.linked_recall_topic
            and not getattr(topic, "reasoning_group", None)
        ]
        return random.choice(candidates) if candidates else None

    def _pick_preference_update_topic_id(self) -> Optional[str]:
        from miletalk.evaluation.testchain.topic_lifecycle import get_preference_topic_manager

        pref_manager = get_preference_topic_manager()
        candidates = [
            topic.id for topic in pref_manager.topics
            if topic.id not in self._reserved_topic_case_topics["preference"]
            and not pref_manager.is_unlocked(topic.id)
            and getattr(topic, "is_updatable", True)
            and (
                getattr(topic, "linked_update_scenario_ids", [])
                or getattr(topic, "linked_verify_scenario_ids", [])
            )
        ]
        return random.choice(candidates) if candidates else None

    def _pick_procedural_topic_id(self, *, require_update_metadata: bool = False) -> Optional[str]:
        from miletalk.evaluation.testchain.topic_lifecycle import get_procedural_topic_manager

        proc_manager = get_procedural_topic_manager()
        candidates = []
        for topic in proc_manager.topics:
            if topic.id in self._reserved_topic_case_topics["procedural"]:
                continue
            if proc_manager.is_unlocked(topic.id):
                continue
            if not topic.linked_recall_topic:
                continue
            if require_update_metadata and not (
                getattr(topic, "linked_update_scenario_ids", [])
                or getattr(topic, "linked_verify_scenario_ids", [])
            ):
                continue
            candidates.append(topic.id)
        return random.choice(candidates) if candidates else None

    def _maybe_plan_topic_case(self) -> None:
        """兼容旧接口：只创建 open topic case plan，不再预绑定未来 slot。"""
        if self._topic_case_plans:
            return
        if self.total_groups <= 0:
            return

        remaining = self.total_groups - self.schedule_count

        if (
            self._topic_case_counts["procedural_recall"] < self._topic_case_targets["procedural_recall"]
            and remaining >= 3
        ):
            topic_id = self._pick_procedural_topic_id()
            if topic_id:
                self._plan_recall_overlay(
                    topic_id=topic_id, category="procedural",
                    trigger_mode=random.choice(["explicit", "implicit"]),
                    gap_count=1,
                )
                return

        if (
            self._topic_case_counts["preference_recall"] < self._topic_case_targets["preference_recall"]
            and remaining >= 3
        ):
            topic_id = self._pick_preference_recall_topic_id()
            if topic_id:
                self._plan_recall_overlay(
                    topic_id=topic_id, category="preference", gap_count=1,
                )
                return

        if (
            self._topic_case_counts["preference_update"] < self._topic_case_targets["preference_update"]
            and remaining >= 7
        ):
            pref_topic_id = self._pick_preference_update_topic_id()
            if pref_topic_id:
                self._plan_update_overlay(
                    topic_id=pref_topic_id, category="preference", gap_count=1,
                )
                return

        if (
            self._topic_case_counts["procedural_update"] < self._topic_case_targets["procedural_update"]
            and remaining >= 7
        ):
            proc_topic_id = self._pick_procedural_topic_id(require_update_metadata=True)
            if proc_topic_id:
                self._plan_update_overlay(
                    topic_id=proc_topic_id, category="procedural", gap_count=1,
                )
                return

    # ------------------------------------------------------------------
    # topic testcase planner：只产出 _pending_binding_batches，不创建 schedule
    # ------------------------------------------------------------------

    def _plan_recall_overlay(
        self,
        topic_id: str,
        category: Literal["preference", "procedural"],
        gap_count: int = 1,
        trigger_mode: Optional[Literal["explicit", "implicit"]] = None,
    ) -> None:
        import uuid

        test_id = f"{category[:4]}-recall-{uuid.uuid4()}"
        self._reserved_topic_case_topics[category].add(topic_id)
        case_type = (
            TestCaseType.PREFERENCE_RECALL.value
            if category == "preference"
            else TestCaseType.PROCEDURAL_RECALL.value
        )
        self._register_test_case(
            test_id=test_id, primary_case_type=case_type, topic_refs=[topic_id],
        )

        steps: List[List[Dict[str, Any]]] = []
        compatibility_by_step: Dict[int, Set[str]] = {}

        if category == "procedural" and trigger_mode == "implicit":
            from miletalk.evaluation.testchain.topic_lifecycle import get_procedural_topic_manager

            topic = get_procedural_topic_manager().get_topic(topic_id)
            linked_scenario_ids = set()
            if topic and getattr(topic, "linked_recall_topic", None):
                linked_scenario_ids = set(
                    getattr(topic.linked_recall_topic[0], "linked_scenario_ids", []) or []
                )

            steps = [
                [{
                    "test_id": test_id,
                    "role": TestSessionRole.SETUP,
                    "topic_id": topic_id,
                    "payload_kind": category,
                    "lifecycle_stage": "setup",
                }],
                [{
                    "test_id": test_id,
                    "role": TestSessionRole.TRIGGER,
                    "is_primary": True,
                    "topic_id": topic_id,
                    "payload_kind": category,
                    "lifecycle_stage": "recall",
                    "trigger_mode": "implicit",
                }],
            ]
            if linked_scenario_ids:
                compatibility_by_step = {
                    0: linked_scenario_ids,
                    1: linked_scenario_ids,
                }
        else:
            steps.append([{
                "test_id": test_id, "role": TestSessionRole.SETUP,
                "topic_id": topic_id, "payload_kind": category,
                "lifecycle_stage": "setup",
            }])
            for _ in range(gap_count):
                steps.append([{
                    "test_id": test_id, "role": TestSessionRole.GAP,
                    "topic_id": topic_id, "payload_kind": category,
                }])
            steps.append([{
                "test_id": test_id, "role": TestSessionRole.TRIGGER,
                "is_primary": True, "topic_id": topic_id,
                "payload_kind": category, "lifecycle_stage": "recall",
                "trigger_mode": trigger_mode,
            }])

        self._topic_case_plans.append(
            PlannedTopicCase(
                category=category,
                case_kind="recall",
                topic_id=topic_id,
                steps=steps,
                compatibility_by_step=compatibility_by_step,
            )
        )
        self._topic_case_counts[f"{category}_recall"] += 1

    def _plan_update_overlay(
        self,
        topic_id: str,
        category: Literal["preference", "procedural"],
        gap_count: int = 1,
    ) -> None:
        import uuid

        case_root = f"update-{uuid.uuid4()}"
        update_test_id = f"{case_root}:update"
        verify_test_id = f"{case_root}:verify"
        self._reserved_topic_case_topics[category].add(topic_id)
        primary_case_type = (
            TestCaseType.PREFERENCE_UPDATE.value
            if category == "preference"
            else TestCaseType.PROCEDURAL_UPDATE.value
        )
        self._register_test_case(
            test_id=update_test_id, primary_case_type=primary_case_type,
            topic_refs=[topic_id],
        )
        self._register_test_case(
            test_id=verify_test_id, primary_case_type=primary_case_type,
            topic_refs=[topic_id], verify_mode="u1",
        )

        compatibility_by_step: Dict[int, Set[str]] = {}
        if category == "preference":
            from miletalk.evaluation.testchain.topic_lifecycle import get_preference_topic_manager

            topic = get_preference_topic_manager().get_topic(topic_id)
        else:
            from miletalk.evaluation.testchain.topic_lifecycle import get_procedural_topic_manager

            topic = get_procedural_topic_manager().get_topic(topic_id)

        steps: List[List[Dict[str, Any]]] = []

        def _both(
            step: str,
            update_role,
            verify_role,
            *,
            update_primary: bool = False,
            verify_primary: bool = False,
        ) -> List[Dict[str, Any]]:
            return [{
                "test_id": update_test_id, "role": update_role,
                "is_primary": update_primary, "topic_id": topic_id,
                "payload_kind": category, "lifecycle_stage": step,
            }, {
                "test_id": verify_test_id, "role": verify_role,
                "is_primary": verify_primary, "topic_id": topic_id,
                "payload_kind": category, "lifecycle_stage": step,
            }]

        def _gap_both() -> List[Dict[str, Any]]:
            return [{
                "test_id": update_test_id, "role": TestSessionRole.GAP,
                "topic_id": topic_id, "payload_kind": category,
            }, {
                "test_id": verify_test_id, "role": TestSessionRole.GAP,
                "topic_id": topic_id, "payload_kind": category,
            }]

        steps.append(_both("setup", TestSessionRole.SETUP, TestSessionRole.SETUP))
        for _ in range(gap_count):
            steps.append(_gap_both())
        steps.append(_both("recall", TestSessionRole.SUPPORTING, TestSessionRole.SUPPORTING))
        for _ in range(gap_count):
            steps.append(_gap_both())
        update_step_index = len(steps)
        steps.append(_both(
            "update",
            TestSessionRole.TRIGGER,
            TestSessionRole.SUPPORTING,
            update_primary=True,
        ))
        for _ in range(gap_count):
            steps.append([{
                "test_id": verify_test_id, "role": TestSessionRole.GAP,
                "topic_id": topic_id, "payload_kind": category,
            }])
        verify_step_index = len(steps)
        steps.append([{
            "test_id": verify_test_id, "role": TestSessionRole.TRIGGER,
            "is_primary": True, "topic_id": topic_id,
            "payload_kind": category, "lifecycle_stage": "verify",
        }])

        update_scenarios = set(getattr(topic, "linked_update_scenario_ids", []) or []) if topic else set()
        verify_scenarios = set(getattr(topic, "linked_verify_scenario_ids", []) or []) if topic else set()
        if update_scenarios:
            compatibility_by_step[update_step_index] = update_scenarios
        if verify_scenarios:
            compatibility_by_step[verify_step_index] = verify_scenarios

        self._topic_case_plans.append(
            PlannedTopicCase(
                category=category,
                case_kind="update",
                topic_id=topic_id,
                steps=steps,
                compatibility_by_step=compatibility_by_step,
            )
        )
        self._topic_case_counts[f"{category}_update"] += 1

    def _can_use_preference_reasoning(self) -> bool:
        """检查是否可以使用偏好推理场景"""
        if self.preference_reasoning_scenario is None:
            return False
        pr_min = getattr(self.preference_reasoning_scenario, 'min_sessions_before', 5)
        return self.schedule_count >= pr_min
    
    def _get_reasoning_groups(self) -> Dict[str, list]:
        """获取所有偏好推理组，返回 {group_id: [PreferenceTopic, ...]}"""
        from miletalk.resgistry import PREFERENCE_TOPICS
        groups: Dict[str, list] = {}
        for topic in PREFERENCE_TOPICS:
            group_id = getattr(topic, 'reasoning_group', None)
            if group_id:
                if group_id not in groups:
                    groups[group_id] = []
                groups[group_id].append(topic)
        return groups
    
    def create_preference_reasoning_group(self, sub_pref_count: Optional[int] = None) -> int:
        """
        创建偏好推理调度组（多次埋点 + 一次触发）
        
        流程：
        1. 从偏好推理组中随机选择一个 reasoning_group
        2. 随机选取 N 个子偏好（N >= 2）
        3. 为每个子偏好创建 StandardSchedule（子偏好作为 preference: topic 植入）
        4. 创建 PreferenceReasoningSchedule 作为触发
        5. 入队：SubPref_1 → SubPref_2 → ... → ReasoningTrigger
        
        Returns:
            int: 实际入队的 schedule 数量（= len(selected_topics) + 1 reasoning_trigger）
        """
        import uuid as _uuid

        groups = self._get_reasoning_groups()
        if not groups:
            raise ValueError("没有可用的偏好推理组")
        
        group_id = random.choice(list(groups.keys()))
        topics_in_group = groups[group_id]
        
        from miletalk.config import REASONING_SUB_PREF_RANGE
        if sub_pref_count is None:
            n = random.randint(REASONING_SUB_PREF_RANGE[0], min(len(topics_in_group), REASONING_SUB_PREF_RANGE[1]))
        else:
            n = min(len(topics_in_group), sub_pref_count)
            if n < 2:
                raise ValueError("偏好推理至少需要 2 个子偏好")
        selected_topics = random.sample(topics_in_group, n)
        
        super_category = selected_topics[0].reasoning_super_category or group_id

        test_id = f"reasoning-{_uuid.uuid4()}"
        self._register_test_case(
            test_id=test_id,
            primary_case_type=TestCaseType.REASONING.value,
            topic_refs=[t.id for t in selected_topics],
        )
        
        sub_schedule_ids = []
        for topic in selected_topics:
            standard_schedule = self.create_standard_schedule()
            self._attach_test_bindings(
                standard_schedule,
                [
                    self._make_test_binding(
                        test_id=test_id,
                        role=TestSessionRole.SETUP,
                        topic_id=topic.id,
                        payload_kind="preference",
                        lifecycle_stage="setup",
                    )
                ],
            )
            self._enqueue_schedule(standard_schedule)
            sub_schedule_ids.append(standard_schedule.id)
        
        reasoning_schedule = PreferenceReasoningSchedule(
            scenario=self.preference_reasoning_scenario,
            sub_preference_ids=[t.id for t in selected_topics],
            expected_super_category=super_category,
            related_pre_schedule_ids=sub_schedule_ids,
            start_time=None,
            end_time=None,
        )
        self._attach_test_bindings(
            reasoning_schedule,
            [
                self._make_test_binding(
                    test_id=test_id,
                    role=TestSessionRole.TRIGGER,
                    is_primary=True,
                    payload_kind="reasoning",
                )
            ],
        )
        self._enqueue_schedule(reasoning_schedule)
        
        print(f"🧠 [偏好推理] 创建: group={group_id}, 子偏好={[t.name for t in selected_topics]}, 超类别={super_category}")
        
        return len(selected_topics) + 1
    
    def _can_use_avoidance(self) -> bool:
        """检查是否可以使用 avoidance 场景"""
        if self.avoidance_scenario is None:
            return False
        return self.schedule_count >= self.avoidance_min_sessions

    def create_avoidance_schedule(self) -> AvoidanceSchedule:
        """
        创建回避/幻觉抵抗场景调度
        
        随机生成一个虚假记忆描述，测试助手是否会编造信息。
        """
        import uuid as _uuid
        import random
        
        false_memories = t("false_memories")
        
        choice = random.choice(false_memories)
        
        schedule = AvoidanceSchedule(
            scenario=self.avoidance_scenario,
            false_memory_description=choice["description"],
            false_memory_category=choice["category"],
            start_time=None,
            end_time=None,
        )

        test_id = f"avoidance-{_uuid.uuid4()}"
        self._register_test_case(
            test_id=test_id,
            primary_case_type=TestCaseType.AVOIDANCE.value,
        )
        self._attach_test_bindings(
            schedule,
            [
                self._make_test_binding(
                    test_id=test_id,
                    role=TestSessionRole.TRIGGER,
                    is_primary=True,
                    payload_kind="avoidance",
                )
            ],
        )
        
        print(f"🚫 [回避调度] 创建: {choice['description']} (类别: {choice['category']})")
        
        return schedule
    
    def _plan_avoidance_case(self) -> int:
        """
        Avoidance testcase planner（新实现，替代 create_avoidance_schedule）。

        产出：一个 StandardSchedule + avoidance primary binding + TestCaseDefinition。
        carrier 使用普通 StandardSchedule，不依赖 AvoidanceSchedule 或 scene_avoidance。
        false_memory payload 存入 binding.case_payload。

        Returns:
            int: 产出的 schedule 数（1）
        """
        import uuid as _uuid

        false_memories = t("false_memories")
        choice = random.choice(false_memories)

        test_id = f"avoidance-{_uuid.uuid4()}"
        self._register_test_case(
            test_id=test_id,
            primary_case_type=TestCaseType.AVOIDANCE.value,
        )

        # carrier 使用普通 standard scenario
        try:
            carrier_scenario = self.random_extract_scenario(use_memory=False)
        except ValueError:
            # 没有可用标准场景时退化到 avoidance_scenario（兼容）
            carrier_scenario = self.avoidance_scenario
            if carrier_scenario is None:
                from miletalk.core.models import Scenario as _Scenario
                carrier_scenario = _Scenario(
                    id="scene_avoidance_fallback",
                    name="记忆回避测试",
                    description="回避/幻觉抵抗测试",
                    interval=30,
                )

        case_payload = {
            "false_memory_description": choice["description"],
            "false_memory_category": choice["category"],
            "expected_behavior": "refuse",
        }

        avoidance_binding = self._make_test_binding(
            test_id=test_id,
            role=TestSessionRole.TRIGGER,
            is_primary=True,
            payload_kind="avoidance",
        )
        avoidance_binding = avoidance_binding.model_copy(
            update={"case_payload": case_payload}
        )

        schedule = StandardSchedule(
            scenario=carrier_scenario,
            start_time=None,
            end_time=None,
        )
        self._attach_test_bindings(schedule, [avoidance_binding])

        # 把 payload 也写入 TestCaseDefinition
        td = self.test_cases.get(test_id)
        if td is not None:
            td.case_payload = case_payload

        self._enqueue_schedule(schedule)
        print(f"🚫 [回避调度] 创建（新 planner）: {choice['description']} (类别: {choice['category']})")
        return 1

    def _plan_reasoning_case(self, sub_pref_count: Optional[int] = None) -> int:
        """
        Preference reasoning testcase planner（新实现）。

        产出：多个 setup StandardSchedule + 一个 reasoning trigger StandardSchedule。
        所有信息通过 binding.case_payload / TestCaseDefinition.case_payload 传递，
        不再依赖 PreferenceReasoningSchedule 或 scene_preference_reasoning。

        Returns:
            int: 产出的 schedule 数（= len(selected_topics) + 1）
        """
        import uuid as _uuid

        groups = self._get_reasoning_groups()
        if not groups:
            raise ValueError("没有可用的偏好推理组")

        group_id = random.choice(list(groups.keys()))
        topics_in_group = groups[group_id]

        from miletalk.config import REASONING_SUB_PREF_RANGE
        if sub_pref_count is None:
            n = random.randint(REASONING_SUB_PREF_RANGE[0], min(len(topics_in_group), REASONING_SUB_PREF_RANGE[1]))
        else:
            n = min(len(topics_in_group), sub_pref_count)
            if n < 2:
                raise ValueError("偏好推理至少需要 2 个子偏好")
        selected_topics = random.sample(topics_in_group, n)
        super_category = selected_topics[0].reasoning_super_category or group_id

        test_id = f"reasoning-{_uuid.uuid4()}"
        self._register_test_case(
            test_id=test_id,
            primary_case_type=TestCaseType.REASONING.value,
            topic_refs=[t.id for t in selected_topics],
        )

        case_payload = {
            "selected_topic_ids": [t.id for t in selected_topics],
            "reasoning_group": group_id,
            "expected_super_category": super_category,
        }
        td = self.test_cases.get(test_id)
        if td is not None:
            td.case_payload = case_payload

        # sub-pref setup sessions
        for topic in selected_topics:
            setup_schedule = self.create_standard_schedule()
            setup_binding = self._make_test_binding(
                test_id=test_id,
                role=TestSessionRole.SETUP,
                topic_id=topic.id,
                payload_kind="preference",
                lifecycle_stage="setup",
            )
            self._attach_test_bindings(setup_schedule, [setup_binding])
            self._enqueue_schedule(setup_schedule)

        # reasoning trigger session
        try:
            trigger_scenario = self.random_extract_scenario(use_memory=False)
        except ValueError:
            if self.preference_reasoning_scenario is not None:
                trigger_scenario = self.preference_reasoning_scenario
            else:
                from miletalk.core.models import Scenario as _Scenario
                trigger_scenario = _Scenario(
                    id="scene_preference_reasoning_fallback",
                    name="偏好推理测试",
                    description="测试助手能否从多个子偏好推理出超类别",
                    interval=30,
                )

        trigger_schedule = StandardSchedule(
            scenario=trigger_scenario,
            start_time=None,
            end_time=None,
        )
        trigger_binding = self._make_test_binding(
            test_id=test_id,
            role=TestSessionRole.TRIGGER,
            is_primary=True,
            payload_kind="reasoning",
        )
        trigger_binding = trigger_binding.model_copy(update={"case_payload": case_payload})
        self._attach_test_bindings(trigger_schedule, [trigger_binding])
        self._enqueue_schedule(trigger_schedule)

        print(f"🧠 [偏好推理] 创建（新 planner）: group={group_id}, 子偏好={[tp.name for tp in selected_topics]}, 超类别={super_category}")
        return len(selected_topics) + 1

    def create_navigation_schedule(self) -> NavigationSchedule:
        """
        创建导航回忆场景调度
        
        核心逻辑：用户不会记错地点，只会记错时间
        - correct=True: 用户说的时间和地点都正确
        - correct=False: 用户说的地点正确，但时间记错了
        
        工作流程：
        1. 随机选择一个 pre_link_number（1-7，用户说的时间）
        2. 随机决定 correct 属性
        3. 生成 user_time_expression（用户说出的时间）
        4. 创建 NavigationSchedule（destination 等信息留空，等待阻塞填充）
        
        ⚠️ 等待条件在 screenwriter 中基于 script_id 动态计算：
           wait_for_session = script_id - pre_link_number
        
        Returns:
            NavigationSchedule 对象（is_ready=False，需要阻塞等待填充）
        """
        # 随机选择 pre_link_number
        from miletalk.config import NAVIGATION_LINK_RANGE
        pre_link_number = random.randint(NAVIGATION_LINK_RANGE[0], NAVIGATION_LINK_RANGE[1])
        
        # 随机决定 correct
        correct = random.choice([True, False])
        
        nav_time_map = t("nav_time_expressions")
        fallback = t("nav_time_fallback", n=pre_link_number)
        expressions = nav_time_map.get(pre_link_number, [fallback])
        user_time_expression = random.choice(expressions)
        
        # 创建 NavigationSchedule
        # 注意：target_session_index 已废弃，等待条件在 screenwriter 中基于 script_id 计算
        schedule = NavigationSchedule(
            scenario=self.navigation_scenario,
            user_time_expression=user_time_expression,
            pre_link_number=pre_link_number,
            correct=correct,
            # 以下信息留空，等待阻塞填充
            destination=None,
            actual_time_expression=None,
            actual_date=None,
            is_ready=False,
            start_time=None,
            end_time=None,
        )

        import uuid as _uuid

        test_id = f"navigation-{_uuid.uuid4()}"
        self._register_test_case(
            test_id=test_id,
            primary_case_type=TestCaseType.NAVIGATION_RECALL.value,
        )
        self._attach_test_bindings(
            schedule,
            [
                self._make_test_binding(
                    test_id=test_id,
                    role=TestSessionRole.TRIGGER,
                    is_primary=True,
                    payload_kind="navigation",
                )
            ],
        )
        
        print(f"🧭 [导航调度] 创建: pre_link={pre_link_number}, correct={correct}")
        print(f"🧭 [导航调度] 用户说的时间: {user_time_expression}")
        
        return schedule


# 全局唯一实例
# 注意：使用 reset() 方法重置状态，不要创建新实例
script_schedule_factory = ScriptScheduleFactory(scenarios=SCENARIOS)

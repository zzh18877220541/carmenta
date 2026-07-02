# src/workflows/scheduler.py
import random
from dataclasses import dataclass
from datetime import date as date_cls, datetime, timedelta
from typing import List, Dict, Optional, Any, Literal, Set
from queue import Queue
from miletalk.core.models import (
    Condition,
    ScriptSchedule, Topic, Scenario, ScheduleTopic,
    ScheduleUnion, StandardSchedule, MemorySchedule, PreSchedule, NavigationSchedule,
    SessionTestBinding, TestCaseDefinition, TestSessionRole, TestCaseType,
)
from miletalk.data_catalog.registry import CONDITIONS, SCENARIOS
from miletalk.data_catalog.avoidance import get_false_memories
from miletalk.i18n import t


# 从配置读取场景验证最大重试次数
from miletalk.configs import MAX_SCENARIO_VALIDATION_RETRIES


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
class TemplateSlot:
    day_index: int
    calendar_date: date_cls
    day_type: str
    slot_tag: str
    time_bucket: str
    is_optional: bool
    order_in_day: int
    slot_type: str = "standard"
    group_id: Optional[int] = None


def navigation_time_expression_for_link(pre_link_number: int, rng: Optional[Any] = None) -> str:
    nav_time_map = t("nav_time_expressions")
    fallback = t("nav_time_fallback", n=pre_link_number)
    expressions = nav_time_map.get(pre_link_number, [fallback])
    if not expressions:
        return fallback
    if rng is not None:
        return rng.choice(expressions)
    return expressions[0]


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
        self._scenario_validity_cache: Dict[str, bool] = {}
        
        # 调度计数器：按实际产出的 session 数递增
        # - memory_group 产出 2+ session（pre + inserts + memory），+N
        # - reasoning case 产出 N+1 session，+N+1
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
            "procedural_recall_explicit": 1,
            "procedural_recall_implicit": 0,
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
        lifecycle_stage: Optional[Literal["setup", "recall", "update", "implicit_recall"]] = None,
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
        from miletalk.evaluation.cases.resolver import merge_schedule_test_bindings

        merge_schedule_test_bindings(schedule.id, bindings)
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
        from miletalk.evaluation.workload_build.validators import scenario_validator
        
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
        from miletalk.configs import get_verbose_scheduler
        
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
        from miletalk.configs import get_verbose_scheduler
        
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

        self._maybe_plan_topic_case()

        next_reserved_start = self._next_reserved_start(current_slot)
        max_cost = None if next_reserved_start is None else next_reserved_start - current_slot
        if get_verbose_scheduler():
            print(f"🎲 [调度决策] current_slot={current_slot}, next_reserved_start={next_reserved_start}, max_cost={max_cost}")
        self._create_optional_schedule(max_cost=max_cost)

    # ------------------------------------------------------------------
    # Three-stage pipeline: generate all session skeletons at once
    # ------------------------------------------------------------------

    def generate_all_skeletons(
        self,
        *,
        memory_count: int,
        navigation_count: int,
        gap_range: tuple,
        user_profile: Any = None,
        day_count: Optional[int] = None,
        schedule_layout: str = "legacy_flat",
        memory_gap_day_range: Optional[tuple] = None,
        workday_optional_range: tuple = (0, 2),
        weekend_optional_range: tuple = (0, 2),
        calendar_anchor_date: Optional[str] = None,
    ) -> List[tuple]:
        """Generate benchmark skeletons.

        ``legacy_flat`` 保留旧的 session-based 平铺逻辑；
        ``weekday_template`` 使用按天模板展开为线性 session 序列。
        """
        self.reset(user_profile=user_profile)
        normalized_layout = str(schedule_layout or "legacy_flat").replace("-", "_")

        if normalized_layout == "weekday_template":
            return self._generate_weekday_template_skeletons(
                day_count=day_count or 0,
                memory_count=memory_count,
                navigation_count=navigation_count,
                memory_gap_day_range=memory_gap_day_range or gap_range,
                workday_optional_range=workday_optional_range,
                weekend_optional_range=weekend_optional_range,
                calendar_anchor_date=calendar_anchor_date,
            )

        # Replenish memory scenarios if needed (allow reuse for large memory_count)
        if memory_count > len(self.memory_scenarios):
            originals = [s for s in self._all_scenarios if s.pre_memories]
            while len(self.memory_scenarios) < memory_count and originals:
                self.memory_scenarios.extend(list(originals))

        sequence = self._plan_flat_sequence(memory_count, navigation_count, gap_range)
        flat_anchor = self._parse_calendar_anchor_date(calendar_anchor_date)
        first_offset = 1 if self.first_session_scenario is not None else 0

        # Locate pre/memory positions per group
        group_positions: Dict[int, Dict[str, int]] = {}
        for i, slot in enumerate(sequence):
            gid = slot.get("group_id")
            if gid is not None:
                group_positions.setdefault(gid, {})[slot["type"]] = i

        # Pre-create memory ↔ pre schedule pairs (cross-link IDs)
        group_schedules: Dict[int, Dict[str, ScheduleUnion]] = {}
        for gid in sorted(group_positions.keys()):
            pos = group_positions[gid]
            gap_size = pos["memory"] - pos["pre"] - 1
            mem_sched = self.create_memory_schedule()
            pre_sched = self.create_pre_schedule(
                mem_sched.scenario.pre_memories, mem_sched.id, gap_size,
            )
            mem_sched.related_pre_schedule_id = pre_sched.id
            pre_session_id = first_offset + pos["pre"] + 1
            memory_session_id = first_offset + pos["memory"] + 1
            memory_context = self._flat_session_context(
                memory_session_id, flat_anchor, slot_type="memory",
            )

            from miletalk.evaluation.workload_build.time_planner import compute_appointment_time
            from miletalk.evaluation.workload_build.answer_compiler import resolve_schedule_canonical_slots

            appointment_dt = compute_appointment_time(
                memory_context["calendar_date"],
                memory_context["slot_tag"],
                random.Random(),
            )
            mem_topic_id = (
                mem_sched.scenario.pre_memories[0].id
                if getattr(mem_sched.scenario, "pre_memories", None)
                else ""
            )
            canonical_slots = (
                resolve_schedule_canonical_slots(mem_topic_id, self.user_profile)
                if mem_topic_id
                else {}
            )
            memory_context.update({
                "appointment_time": appointment_dt.isoformat(),
                "schedule_canonical_slots": canonical_slots,
            })
            pre_sched.template_context = self._flat_session_context(
                pre_session_id,
                flat_anchor,
                slot_type="pre",
                extra={
                    "memory_target_day_index": memory_session_id,
                    "memory_target_calendar_date": memory_context["calendar_date"],
                    "memory_target_slot_tag": memory_context["slot_tag"],
                    "appointment_time": memory_context["appointment_time"],
                    "schedule_canonical_slots": canonical_slots,
                },
            )
            mem_sched.template_context = memory_context
            group_schedules[gid] = {"pre": pre_sched, "memory": mem_sched}

        # Materialise the full session list
        results: List[tuple] = []
        session_id = 0

        if self.first_session_scenario is not None:
            session_id += 1
            first_sched = StandardSchedule(
                scenario=self.first_session_scenario,
                insert_number=0,
                start_time=None,
                end_time=None,
                template_context=self._flat_session_context(
                    session_id, flat_anchor, slot_type="first_session",
                ),
            )
            self.registry[first_sched.id] = first_sched
            results.append((session_id, first_sched))

        for index, slot in enumerate(sequence):
            session_id += 1
            stype = slot["type"]
            if stype == "pre":
                sched = group_schedules[slot["group_id"]]["pre"]
            elif stype == "memory":
                sched = group_schedules[slot["group_id"]]["memory"]
            elif stype == "navigation":
                sched = self.create_navigation_schedule()
            elif stype == "standard":
                scenario_ids = (
                    self._procedural_linked_scenario_ids()
                    if self._flat_slot_after_pre(sequence, index)
                    else None
                )
                sched = self.create_standard_schedule(scenario_ids=scenario_ids)
            else:
                raise ValueError(f"Unknown slot type: {stype}")
            if not getattr(sched, "template_context", None):
                sched.template_context = self._flat_session_context(
                    session_id, flat_anchor, slot_type=stype,
                )
            self.registry[sched.id] = sched
            results.append((session_id, sched))

        return results

    def _generate_weekday_template_skeletons(
        self,
        *,
        day_count: int,
        memory_count: int,
        navigation_count: int,
        memory_gap_day_range: tuple,
        workday_optional_range: tuple,
        weekend_optional_range: tuple,
        calendar_anchor_date: Optional[str],
    ) -> List[tuple]:
        if day_count <= 0:
            raise ValueError("weekday_template 需要 day_count > 0")

        slots = self._build_weekday_template_slots(
            day_count=day_count,
            workday_optional_range=workday_optional_range,
            weekend_optional_range=weekend_optional_range,
            calendar_anchor_date=calendar_anchor_date,
        )

        memory_groups = self._assign_memory_groups_to_template_slots(
            slots,
            memory_count=memory_count,
            gap_day_range=memory_gap_day_range,
        )
        self._assign_navigation_slots(slots, navigation_count=navigation_count)

        results: List[tuple] = []
        session_id = 0
        ordered_slots = sorted(slots, key=lambda s: (s.day_index, s.order_in_day))

        for slot in ordered_slots:
            session_id += 1
            template_context = self._slot_to_context(slot)
            slot_conditions = self._select_conditions_for_slot(slot)
            if slot.slot_type == "first_session":
                schedule = StandardSchedule(
                    scenario=self.first_session_scenario,
                    conditions=slot_conditions,
                    insert_number=0,
                    start_time=None,
                    end_time=None,
                    template_context=template_context,
                )
            elif slot.slot_type == "pre":
                group = memory_groups[slot.group_id]
                schedule = group["pre_schedule"]
                schedule.conditions = slot_conditions
            elif slot.slot_type == "memory":
                group = memory_groups[slot.group_id]
                schedule = group["memory_schedule"]
                schedule.conditions = slot_conditions
            elif slot.slot_type == "navigation":
                schedule = self._create_benchmark_navigation_schedule(slot)
                schedule.conditions = slot_conditions
            else:
                scenario = self._select_benchmark_standard_scenario(slot)
                schedule = StandardSchedule(
                    scenario=scenario,
                    conditions=slot_conditions,
                    insert_number=0,
                    start_time=None,
                    end_time=None,
                    template_context=template_context,
                )
            self.registry[schedule.id] = schedule
            results.append((session_id, schedule))

        return results

    def _build_weekday_template_slots(
        self,
        *,
        day_count: int,
        workday_optional_range: tuple,
        weekend_optional_range: tuple,
        calendar_anchor_date: Optional[str],
    ) -> List[TemplateSlot]:
        anchor = self._parse_calendar_anchor_date(calendar_anchor_date)
        has_children = self._profile_has_children()
        slots: List[TemplateSlot] = []

        for day_index in range(1, day_count + 1):
            calendar_date = anchor + timedelta(days=day_index - 1)
            day_type = "workday" if calendar_date.weekday() < 5 else "weekend"

            if day_index == 1 and self.first_session_scenario is not None:
                slots.append(
                    TemplateSlot(
                        day_index=day_index,
                        calendar_date=calendar_date,
                        day_type=day_type,
                        slot_tag="first_session",
                        time_bucket="day",
                        is_optional=False,
                        order_in_day=0,
                        slot_type="first_session",
                    )
                )
                continue

            order = 0
            if day_type == "workday":
                if has_children:
                    slots.append(self._template_slot(day_index, calendar_date, day_type, "workday_school_dropoff", "morning", False, order))
                    order += 1
                slots.append(self._template_slot(day_index, calendar_date, day_type, "workday_commute_outbound", "morning", False, order))
                order += 1

                optional_slots = self._sample_optional_tags(
                    tags=["workday_optional_day", "workday_optional_night"],
                    count_range=workday_optional_range,
                )
                if "workday_optional_day" in optional_slots:
                    slots.append(self._template_slot(day_index, calendar_date, day_type, "workday_optional_day", "day", True, order))
                    order += 1

                if has_children:
                    slots.append(self._template_slot(day_index, calendar_date, day_type, "workday_school_pickup", "evening", False, order))
                    order += 1
                slots.append(self._template_slot(day_index, calendar_date, day_type, "workday_commute_return", "evening", False, order))
                order += 1

                if "workday_optional_night" in optional_slots:
                    slots.append(self._template_slot(day_index, calendar_date, day_type, "workday_optional_night", "night", True, order))
            else:
                optional_slots = self._sample_optional_tags(
                    tags=["weekend_optional_day", "weekend_optional_evening"],
                    count_range=weekend_optional_range,
                )
                for slot_tag in optional_slots:
                    time_bucket = "day" if slot_tag == "weekend_optional_day" else "evening"
                    slots.append(self._template_slot(day_index, calendar_date, day_type, slot_tag, time_bucket, True, order))
                    order += 1

        return slots

    @staticmethod
    def _template_slot(
        day_index: int,
        calendar_date: date_cls,
        day_type: str,
        slot_tag: str,
        time_bucket: str,
        is_optional: bool,
        order_in_day: int,
    ) -> TemplateSlot:
        return TemplateSlot(
            day_index=day_index,
            calendar_date=calendar_date,
            day_type=day_type,
            slot_tag=slot_tag,
            time_bucket=time_bucket,
            is_optional=is_optional,
            order_in_day=order_in_day,
        )

    @staticmethod
    def _parse_calendar_anchor_date(calendar_anchor_date: Optional[str]) -> date_cls:
        anchor_str = calendar_anchor_date or "2024-06-17"
        anchor = date_cls.fromisoformat(anchor_str)
        if anchor.weekday() != 0:
            raise ValueError(f"CALENDAR_ANCHOR_DATE 必须是周一，当前为: {anchor_str}")
        return anchor

    def _sample_optional_tags(self, *, tags: List[str], count_range: tuple) -> List[str]:
        min_count, max_count = count_range
        max_allowed = min(max_count, len(tags))
        count = random.randint(min_count, max_allowed)
        if count <= 0:
            return []
        picked = random.sample(tags, count)
        picked.sort(key=tags.index)
        return picked

    def _assign_memory_groups_to_template_slots(
        self,
        slots: List[TemplateSlot],
        *,
        memory_count: int,
        gap_day_range: tuple,
    ) -> Dict[int, Dict[str, Any]]:
        originals = [s for s in self._all_scenarios if s.pre_memories]
        available = list(originals)
        while len(available) < memory_count and originals:
            available.extend(list(originals))

        groups: Dict[int, Dict[str, Any]] = {}
        for group_id in range(memory_count):
            candidates = self._memory_group_candidates(slots, available, gap_day_range)
            if not candidates:
                raise ValueError(
                    f"weekday_template 无法为第 {group_id + 1}/{memory_count} 个 memory group 找到合法的 pre/memory 槽位"
                )
            scenario, pre_slot, mem_slot, gap_days = random.choice(candidates)
            available.remove(scenario)
            pre_slot.slot_type = "pre"
            pre_slot.group_id = group_id
            mem_slot.slot_type = "memory"
            mem_slot.group_id = group_id

            # 统一 canonical：appointment_time（告知=发生）+ schedule_canonical_slots。
            # benchmark profile 从冻结 profile truth pack 取值；非 benchmark
            # profile 不在 scheduler 临时编造 schedule 真值。
            # 用独立 Random 实例，避免污染全局 random 序列（其余配对逻辑依赖它）。
            from miletalk.evaluation.workload_build.time_planner import compute_appointment_time
            from miletalk.evaluation.workload_build.answer_compiler import resolve_schedule_canonical_slots

            _sched_rng = random.Random()
            appointment_dt = compute_appointment_time(
                mem_slot.calendar_date.isoformat(), mem_slot.slot_tag, _sched_rng
            )
            appointment_iso = appointment_dt.isoformat()
            mem_topic_id = (
                scenario.pre_memories[0].id
                if getattr(scenario, "pre_memories", None)
                else ""
            )
            canonical_slots = (
                resolve_schedule_canonical_slots(mem_topic_id, self.user_profile)
                if mem_topic_id
                else {}
            )

            pre_scenario = self._select_benchmark_standard_scenario(pre_slot)
            pre_context = self._slot_to_context(
                pre_slot,
                extra={
                    "memory_target_day_index": mem_slot.day_index,
                    "memory_target_calendar_date": mem_slot.calendar_date.isoformat(),
                    "memory_target_slot_tag": mem_slot.slot_tag,
                    "appointment_time": appointment_iso,
                    "schedule_canonical_slots": canonical_slots,
                },
            )
            memory_context = self._slot_to_context(
                mem_slot,
                extra={
                    "appointment_time": appointment_iso,
                    "schedule_canonical_slots": canonical_slots,
                },
            )
            memory_schedule = MemorySchedule(
                scenario=scenario,
                related_pre_schedule_id="",
                start_time=None,
                end_time=None,
                template_context=memory_context,
            )
            pre_schedule = PreSchedule(
                scenario=pre_scenario,
                pre_memories=scenario.pre_memories or [],
                related_memory_schedule_id=memory_schedule.id,
                insert_number=0,
                gap_days=gap_days,
                start_time=None,
                end_time=None,
                template_context=pre_context,
            )
            memory_schedule.related_pre_schedule_id = pre_schedule.id
            groups[group_id] = {
                "scenario": scenario,
                "gap_days": gap_days,
                "pre_schedule": pre_schedule,
                "memory_schedule": memory_schedule,
            }
        return groups

    def _memory_group_candidates(
        self,
        slots: List[TemplateSlot],
        available_scenarios: List[Scenario],
        gap_day_range: tuple,
    ) -> List[tuple]:
        min_gap, max_gap = gap_day_range
        candidates: List[tuple] = []
        for scenario in available_scenarios:
            for mem_slot in slots:
                if mem_slot.slot_type != "standard":
                    continue
                if not self._scenario_matches_template_slot(scenario, mem_slot):
                    continue
                for gap_days in range(min_gap, max_gap + 1):
                    pre_day_index = mem_slot.day_index - gap_days
                    if pre_day_index < 1:
                        continue
                    for pre_slot in slots:
                        if pre_slot.slot_type != "standard":
                            continue
                        if pre_slot.day_index != pre_day_index:
                            continue
                        if gap_days == 0 and pre_slot.order_in_day >= mem_slot.order_in_day:
                            continue
                        if not self._has_standard_candidate_for_slot(pre_slot):
                            continue
                        candidates.append((scenario, pre_slot, mem_slot, gap_days))
        return candidates

    def _assign_navigation_slots(
        self,
        slots: List[TemplateSlot],
        *,
        navigation_count: int,
    ) -> None:
        if navigation_count <= 0 or self.navigation_scenario is None:
            return
        min_days_before = getattr(self.navigation_scenario, "min_days_before", 0) or 0
        eligible = [
            slot for slot in slots
            if slot.slot_type == "standard"
            and slot.day_index > min_days_before
            and self._scenario_matches_template_slot(self.navigation_scenario, slot)
        ]
        if len(eligible) < navigation_count:
            raise ValueError(
                f"weekday_template 无法放置 {navigation_count} 个 navigation slot（仅 {len(eligible)} 个合法候选）"
            )
        for slot in random.sample(eligible, navigation_count):
            slot.slot_type = "navigation"

    def _select_benchmark_standard_scenario(self, slot: TemplateSlot) -> Scenario:
        candidates = [
            scenario
            for scenario in self.standard_scenarios
            if self._scenario_matches_template_slot(scenario, slot)
        ]
        if not candidates:
            raise ValueError(
                f"slot={slot.slot_tag} day_type={slot.day_type} 没有找到兼容的 standard/pre 场景"
            )
        return random.choice(candidates)

    def _has_standard_candidate_for_slot(self, slot: TemplateSlot) -> bool:
        return any(
            self._scenario_matches_template_slot(scenario, slot)
            for scenario in self.standard_scenarios
        )

    def _scenario_matches_template_slot(self, scenario: Scenario, slot: TemplateSlot) -> bool:
        if not self._is_scenario_valid_for_profile(scenario):
            return False
        slot_tags = list(getattr(scenario, "benchmark_slot_tags", []) or [])
        if not slot_tags:
            return slot.is_optional or slot.slot_tag == "first_session"
        if slot.slot_tag not in slot_tags:
            return False
        day_types = list(getattr(scenario, "benchmark_day_types", []) or [])
        if day_types and slot.day_type not in day_types:
            return False
        time_buckets = list(getattr(scenario, "benchmark_time_buckets", []) or [])
        if time_buckets and slot.time_bucket not in time_buckets:
            return False
        return True

    @staticmethod
    def _condition_matches_template_slot(condition: Condition, slot: TemplateSlot) -> bool:
        slot_tags = list(condition.benchmark_slot_tags or [])
        if slot_tags and slot.slot_tag not in slot_tags:
            return False
        day_types = list(condition.benchmark_day_types or [])
        if day_types and slot.day_type not in day_types:
            return False
        time_buckets = list(condition.benchmark_time_buckets or [])
        if time_buckets and slot.time_bucket not in time_buckets:
            return False
        return True

    def _select_conditions_for_slot(self, slot: TemplateSlot) -> list[Condition]:
        compatible = [
            c for c in CONDITIONS
            if self._condition_matches_template_slot(c, slot)
        ]
        if not compatible:
            return []
        k = random.choices([0, 1, 2], weights=[0.5, 0.35, 0.15], k=1)[0]
        k = min(k, len(compatible))
        return random.sample(compatible, k) if k else []

    def _is_scenario_valid_for_profile(self, scenario: Scenario) -> bool:
        cached = self._scenario_validity_cache.get(scenario.id)
        if cached is not None:
            return cached
        valid = self._validate_scenario(scenario)
        self._scenario_validity_cache[scenario.id] = valid
        return valid

    def _profile_has_children(self) -> bool:
        if not self.user_profile:
            return False
        return bool(
            getattr(self.user_profile, "child_name", None)
            or getattr(self.user_profile, "child_age", None)
            or getattr(self.user_profile, "child_school_type", None)
        )

    def _slot_to_context(self, slot: TemplateSlot, extra: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        context = {
            "layout": "weekday_template",
            "day_index": slot.day_index,
            "calendar_date": slot.calendar_date.isoformat(),
            "day_type": slot.day_type,
            "slot_tag": slot.slot_tag,
            "time_bucket": slot.time_bucket,
            "is_optional": slot.is_optional,
        }
        if extra:
            context.update(extra)
        return context

    def _flat_session_context(
        self,
        session_id: int,
        anchor: date_cls,
        *,
        slot_type: str,
        extra: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        calendar_date = anchor + timedelta(days=session_id - 1)
        day_type = "workday" if calendar_date.weekday() < 5 else "weekend"
        if slot_type == "first_session":
            slot_tag = "first_session"
            time_bucket = "day"
            is_optional = False
        elif slot_type == "navigation":
            slot_tag = "weekend_optional_day" if day_type == "weekend" else "workday_commute_return"
            time_bucket = "day" if day_type == "weekend" else "evening"
            is_optional = True
        elif day_type == "weekend":
            slot_tag = "weekend_optional_day"
            time_bucket = "day"
            is_optional = True
        else:
            slot_tag = "workday_optional_day"
            time_bucket = "day"
            is_optional = True

        context = {
            "layout": "legacy_flat",
            "day_index": session_id,
            "calendar_date": calendar_date.isoformat(),
            "day_type": day_type,
            "slot_tag": slot_tag,
            "time_bucket": time_bucket,
            "is_optional": is_optional,
        }
        if extra:
            context.update(extra)
        return context

    @staticmethod
    def _flat_slot_after_pre(sequence: List[dict], index: int) -> bool:
        return any(slot.get("type") == "pre" for slot in sequence[:index])

    def _procedural_linked_scenario_ids(self) -> List[str]:
        from miletalk.data_catalog.registry import PROCEDURAL_TOPICS
        from miletalk.data_catalog.answer_bank import get_answer_bank

        profile_id = None
        metadata = getattr(self.user_profile, "metadata", None) or {}
        if isinstance(metadata, dict):
            profile_id = metadata.get("benchmark_profile_id")
        answer_bank = get_answer_bank()
        preferred_seen = set()
        preferred_scenario_ids: List[str] = []
        fallback_seen = set()
        fallback_scenario_ids: List[str] = []
        topics = list(PROCEDURAL_TOPICS)
        if profile_id:
            def has_update_answer(topic) -> bool:
                answer = answer_bank.lookup_procedural(profile_id, topic.id)
                return bool(answer and getattr(answer, "update_replacements", None))

            topics.sort(
                key=lambda topic: not has_update_answer(topic)
            )
        for topic in topics:
            if profile_id and not answer_bank.has_procedural(profile_id, topic.id):
                continue
            answer = (
                answer_bank.lookup_procedural(profile_id, topic.id)
                if profile_id
                else None
            )
            target = (
                preferred_scenario_ids
                if answer and getattr(answer, "update_replacements", None)
                else fallback_scenario_ids
            )
            seen = preferred_seen if target is preferred_scenario_ids else fallback_seen
            for scenario_id in getattr(topic, "linked_scenario_ids", []) or []:
                if scenario_id in seen:
                    continue
                seen.add(scenario_id)
                target.append(scenario_id)
        return preferred_scenario_ids or fallback_scenario_ids

    def _create_benchmark_navigation_schedule(self, slot: TemplateSlot) -> NavigationSchedule:
        from miletalk.configs import NAVIGATION_LINK_RANGE

        max_link = min(NAVIGATION_LINK_RANGE[1], slot.day_index - 1)
        if max_link < NAVIGATION_LINK_RANGE[0]:
            raise ValueError(
                f"navigation slot day_index={slot.day_index} 无法满足 pre_link_number 范围 {NAVIGATION_LINK_RANGE}"
            )
        pre_link_number = random.randint(NAVIGATION_LINK_RANGE[0], max_link)
        user_time_expression = navigation_time_expression_for_link(pre_link_number, rng=random)
        schedule = NavigationSchedule(
            scenario=self.navigation_scenario,
            user_time_expression=user_time_expression,
            pre_link_number=pre_link_number,
            correct=random.choice([True, False]),
            destination=None,
            actual_time_expression=None,
            actual_date=None,
            is_ready=False,
            start_time=None,
            end_time=None,
            template_context=self._slot_to_context(slot),
        )
        return schedule

    # ------------------------------------------------------------------
    # Flat-sequence planner helpers (three-stage only)
    # ------------------------------------------------------------------

    def _plan_flat_sequence(
        self,
        memory_count: int,
        navigation_count: int,
        gap_range: tuple,
    ) -> List[dict]:
        """Build an ordered slot plan that supports nested memory groups.

        Each slot is a dict with ``type`` ('pre'|'memory'|'navigation'|'standard')
        and optionally ``group_id`` for pre/memory slots.
        """
        groups = [
            (i, random.randint(gap_range[0], gap_range[1]))
            for i in range(memory_count)
        ]
        groups.sort(key=lambda g: g[1], reverse=True)

        sequence: List[dict] = []

        for group_id, gap_size in groups:
            needed = gap_size + 2  # pre + gap + memory
            placed = False
            runs = self._find_empty_runs(sequence)
            valid = [(s, l) for s, l in runs if l >= needed]
            if valid:
                start, length = random.choice(valid)
                offset = random.randint(0, length - needed)
                pos = start + offset
                sequence[pos] = {"type": "pre", "group_id": group_id}
                sequence[pos + needed - 1] = {"type": "memory", "group_id": group_id}
                placed = True
            if not placed:
                sequence.append({"type": "pre", "group_id": group_id})
                sequence.extend({"type": "empty"} for _ in range(gap_size))
                sequence.append({"type": "memory", "group_id": group_id})

        # Fill empty slots: navigation first (respecting min-sessions), then standard
        first_offset = 1 if self.first_session_scenario is not None else 0
        nav_min = self.nav_min_sessions

        empty_indices = [i for i, s in enumerate(sequence) if s["type"] == "empty"]
        nav_eligible = [i for i in empty_indices if (i + first_offset + 1) >= nav_min]
        nav_ineligible = [i for i in empty_indices if (i + first_offset + 1) < nav_min]
        random.shuffle(nav_eligible)

        nav_placed = 0
        for idx in nav_eligible:
            if nav_placed < navigation_count:
                sequence[idx] = {"type": "navigation"}
                nav_placed += 1
            else:
                sequence[idx] = {"type": "standard"}
        for idx in nav_ineligible:
            sequence[idx] = {"type": "standard"}

        while nav_placed < navigation_count:
            sequence.append({"type": "navigation"})
            nav_placed += 1

        return sequence

    @staticmethod
    def _find_empty_runs(sequence: List[dict]) -> List[tuple]:
        """Return contiguous runs of 'empty' slots as ``[(start, length), ...]``."""
        runs: List[tuple] = []
        i = 0
        while i < len(sequence):
            if sequence[i].get("type") == "empty":
                start = i
                while i < len(sequence) and sequence[i].get("type") == "empty":
                    i += 1
                runs.append((start, i - start))
            else:
                i += 1
        return runs

    def _enqueue_schedule(self, schedule: ScheduleUnion) -> None:
        self._apply_pending_binding_batch(schedule)
        self._validate_schedule_test_bindings(schedule)
        self.schedule_queue.put(schedule)
        self.registry[schedule.id] = schedule

    def _apply_pending_binding_batch(self, schedule: ScheduleUnion) -> None:
        """从 pending binding 队列弹出一组 binding specs 并附加到 schedule 上。"""
        if not self._pending_binding_batches:
            return
        binding_specs = self._pending_binding_batches.pop(0)
        bindings = [self._make_test_binding(**spec) for spec in binding_specs]
        self._attach_test_bindings(schedule, bindings)

    @staticmethod
    def _validate_schedule_test_bindings(schedule: ScheduleUnion) -> None:
        from miletalk.evaluation.cases.resolver import get_schedule_test_bindings_for_schedule

        bindings = get_schedule_test_bindings_for_schedule(schedule)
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

    def _select_standard_scenario(self, scenario_ids: Optional[List[str]] = None) -> Scenario:
        """选择一个标准场景；给定 scenario_ids 时优先从其中选择。"""
        if not scenario_ids:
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

    def create_pre_schedule(self, pre_memories: List[ScheduleTopic], related_memory_schedule_id: str, insert_number: int) -> PreSchedule:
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

    @staticmethod
    def _setup_topic_has_recall_chain(topic_id: str, *, preference: bool) -> bool:
        from miletalk.data_catalog.registry import PREFERENCE_CHAIN_BLUEPRINTS, PROCEDURAL_CHAIN_BLUEPRINTS

        blueprints = PREFERENCE_CHAIN_BLUEPRINTS if preference else PROCEDURAL_CHAIN_BLUEPRINTS
        for bp in blueprints:
            if bp.topic_id == topic_id and bp.recall_topic_ids:
                return True
        return False

    def _pick_preference_recall_topic_id(self) -> Optional[str]:
        from miletalk.evaluation.cases.topic_lifecycle import get_preference_topic_manager

        pref_manager = get_preference_topic_manager()
        candidates = [
            topic.id for topic in pref_manager.topics
            if topic.id not in self._reserved_topic_case_topics["preference"]
            and not pref_manager.is_unlocked(topic.id)
            and self._setup_topic_has_recall_chain(topic.id, preference=True)
        ]
        return random.choice(candidates) if candidates else None

    def _pick_preference_update_topic_id(self) -> Optional[str]:
        from miletalk.evaluation.cases.topic_lifecycle import get_preference_topic_manager

        pref_manager = get_preference_topic_manager()
        candidates = [
            topic.id for topic in pref_manager.topics
            if topic.id not in self._reserved_topic_case_topics["preference"]
            and not pref_manager.is_unlocked(topic.id)
            and getattr(topic, "is_updatable", True)
        ]
        return random.choice(candidates) if candidates else None

    def _pick_procedural_topic_id(self, *, require_update_metadata: bool = False) -> Optional[str]:
        from miletalk.evaluation.cases.topic_lifecycle import get_procedural_topic_manager

        proc_manager = get_procedural_topic_manager()
        candidates = []
        for topic in proc_manager.topics:
            if topic.id in self._reserved_topic_case_topics["procedural"]:
                continue
            if proc_manager.is_unlocked(topic.id):
                continue
            if not self._setup_topic_has_recall_chain(topic.id, preference=False):
                continue
            if require_update_metadata and not getattr(topic, "is_updatable", True):
                continue
            candidates.append(topic.id)
        return random.choice(candidates) if candidates else None

    def _maybe_plan_topic_case(self) -> None:
        """规划 topic testcase——不创建 schedule、不消耗 slot，
        仅将 binding 描述压入 _pending_binding_batches 队列。
        后续每次 _enqueue_schedule() 会自动弹出并附加。
        """
        if self._pending_binding_batches:
            return
        if self.total_groups <= 0:
            return

        remaining = self.total_groups - self.schedule_count

        want_proc_explicit = (
            self._topic_case_counts["procedural_recall_explicit"]
            < self._topic_case_targets["procedural_recall_explicit"]
        )
        want_proc_implicit = (
            self._topic_case_counts["procedural_recall_implicit"]
            < self._topic_case_targets["procedural_recall_implicit"]
        )
        if (want_proc_explicit or want_proc_implicit) and remaining >= 3:
            topic_id = self._pick_procedural_topic_id()
            if topic_id:
                if want_proc_explicit and want_proc_implicit:
                    mode = random.choice(["explicit", "implicit"])
                elif want_proc_explicit:
                    mode = "explicit"
                else:
                    mode = "implicit"
                self._plan_recall_overlay(
                    topic_id=topic_id,
                    category="procedural",
                    trigger_mode=mode,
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
        if category == "preference":
            case_type = TestCaseType.PREFERENCE_RECALL.value
        else:
            case_type = (
                TestCaseType.PROCEDURAL_RECALL_IMPLICIT.value
                if trigger_mode == "implicit"
                else TestCaseType.PROCEDURAL_RECALL_EXPLICIT.value
            )
        self._register_test_case(
            test_id=test_id, primary_case_type=case_type, topic_refs=[topic_id],
        )

        self._pending_binding_batches.append([{
            "test_id": test_id, "role": TestSessionRole.SETUP,
            "topic_id": topic_id, "payload_kind": category,
            "lifecycle_stage": "setup",
        }])
        for _ in range(gap_count):
            self._pending_binding_batches.append([{
                "test_id": test_id, "role": TestSessionRole.GAP,
                "topic_id": topic_id, "payload_kind": category,
            }])
        self._pending_binding_batches.append([{
            "test_id": test_id, "role": TestSessionRole.TRIGGER,
            "is_primary": True, "topic_id": topic_id,
            "payload_kind": category, "lifecycle_stage": "recall",
            "trigger_mode": trigger_mode,
        }])
        if category == "preference":
            self._topic_case_counts["preference_recall"] += 1
        else:
            self._topic_case_counts[
                "procedural_recall_implicit" if trigger_mode == "implicit" else "procedural_recall_explicit"
            ] += 1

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

        def _both(step: str, update_role, verify_role,
                   update_primary=False, verify_primary=False):
            specs = [{
                "test_id": update_test_id, "role": update_role,
                "is_primary": update_primary, "topic_id": topic_id,
                "payload_kind": category, "lifecycle_stage": step,
            }, {
                "test_id": verify_test_id, "role": verify_role,
                "is_primary": verify_primary, "topic_id": topic_id,
                "payload_kind": category, "lifecycle_stage": step,
            }]
            self._pending_binding_batches.append(specs)

        def _gap_both():
            """GAP 绑定不携带 lifecycle_stage，防止 screenwriter 生成强制话题。"""
            self._pending_binding_batches.append([{
                "test_id": update_test_id, "role": TestSessionRole.GAP,
                "topic_id": topic_id, "payload_kind": category,
            }, {
                "test_id": verify_test_id, "role": TestSessionRole.GAP,
                "topic_id": topic_id, "payload_kind": category,
            }])

        _both("setup", TestSessionRole.SETUP, TestSessionRole.SETUP)
        for _ in range(gap_count):
            _gap_both()
        _both("recall", TestSessionRole.SUPPORTING, TestSessionRole.SUPPORTING)
        for _ in range(gap_count):
            _gap_both()
        _both("update", TestSessionRole.TRIGGER, TestSessionRole.SUPPORTING,
              update_primary=True)
        for _ in range(gap_count):
            self._pending_binding_batches.append([{
                "test_id": verify_test_id, "role": TestSessionRole.GAP,
                "topic_id": topic_id, "payload_kind": category,
            }])
        self._pending_binding_batches.append([{
            "test_id": verify_test_id, "role": TestSessionRole.TRIGGER,
            "is_primary": True, "topic_id": topic_id,
            "payload_kind": category, "lifecycle_stage": "verify",
        }])
        self._topic_case_counts[f"{category}_update"] += 1

    def _can_use_preference_reasoning(self) -> bool:
        """检查是否可以使用偏好推理场景"""
        if self.preference_reasoning_scenario is None:
            return False
        pr_min = getattr(self.preference_reasoning_scenario, 'min_sessions_before', 5)
        return self.schedule_count >= pr_min
    
    def _get_reasoning_groups(self) -> Dict[str, Dict[str, Any]]:
        """从 reasoning taxonomy 获取推理组，返回 {domain:label: group_meta}。"""
        from miletalk.data_catalog.profile_answers import (
            build_reasoning_evidence_topic,
            get_reasoning_topic_catalog,
            get_reasoning_taxonomy,
        )

        taxonomy = get_reasoning_taxonomy()
        topic_catalog = get_reasoning_topic_catalog()
        groups: Dict[str, Dict[str, Any]] = {}
        for domain_id, domain in taxonomy.domains.items():
            for label_id, label in domain.labels.items():
                evidence_topics = topic_catalog.list_for_label(domain_id, label_id)
                if len(evidence_topics) < 2:
                    continue
                group_id = f"{domain_id}:{label_id}"
                groups[group_id] = {
                    "domain_id": domain_id,
                    "domain_name": domain.domain_name,
                    "label_id": label_id,
                    "label_name": label.label_name,
                    "topics": [build_reasoning_evidence_topic(evidence) for evidence in evidence_topics],
                }
        return groups
    
    def _can_use_avoidance(self) -> bool:
        """检查是否可以使用 avoidance 场景"""
        if self.avoidance_scenario is None:
            return False
        return self.schedule_count >= self.avoidance_min_sessions

    def create_avoidance_schedule(self) -> StandardSchedule:
        """
        创建回避/幻觉抵抗场景调度（StandardSchedule + binding.case_payload）。
        """
        import uuid as _uuid
        import random

        false_memories = get_false_memories(validate_conflicts=True)
        choice = random.choice(false_memories)
        case_payload = {
            "false_memory_id": choice.id,
            "false_memory_description": choice.description,
            "false_memory_category": choice.category,
            "expected_behavior": choice.expected_behavior,
        }

        test_id = f"avoidance-{_uuid.uuid4()}"
        self._register_test_case(
            test_id=test_id,
            primary_case_type=TestCaseType.AVOIDANCE.value,
        )
        td = self.test_cases.get(test_id)
        if td is not None:
            td.case_payload = case_payload

        try:
            carrier_scenario = self.random_extract_scenario(use_memory=False)
        except ValueError:
            carrier_scenario = self.avoidance_scenario
            if carrier_scenario is None:
                from miletalk.core.models import Scenario as _Scenario
                carrier_scenario = _Scenario(
                    id="scene_avoidance_fallback",
                    name="记忆回避测试",
                    description="回避/幻觉抵抗测试",
                    interval=30,
                )

        schedule = StandardSchedule(
            scenario=carrier_scenario,
            start_time=None,
            end_time=None,
        )
        avoidance_binding = self._make_test_binding(
            test_id=test_id,
            role=TestSessionRole.TRIGGER,
            is_primary=True,
            payload_kind="avoidance",
        )
        avoidance_binding = avoidance_binding.model_copy(update={"case_payload": case_payload})
        self._attach_test_bindings(schedule, [avoidance_binding])

        print(f"🚫 [回避调度] 创建: {choice.description} (类别: {choice.category})")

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

        false_memories = get_false_memories(validate_conflicts=True)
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
            "false_memory_id": choice.id,
            "false_memory_description": choice.description,
            "false_memory_category": choice.category,
            "expected_behavior": choice.expected_behavior,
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
        print(f"🚫 [回避调度] 创建（新 planner）: {choice.description} (类别: {choice.category})")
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
        group = groups[group_id]
        topics_in_group = group["topics"]

        from miletalk.configs import REASONING_SUB_PREF_RANGE
        if sub_pref_count is None:
            n = random.randint(REASONING_SUB_PREF_RANGE[0], min(len(topics_in_group), REASONING_SUB_PREF_RANGE[1]))
        else:
            n = min(len(topics_in_group), sub_pref_count)
            if n < 2:
                raise ValueError("偏好推理至少需要 2 个子偏好")
        selected_topics = random.sample(topics_in_group, n)
        super_category = group["label_name"]

        test_id = f"reasoning-{_uuid.uuid4()}"
        self._register_test_case(
            test_id=test_id,
            primary_case_type=TestCaseType.REASONING.value,
            topic_refs=[t.id for t in selected_topics],
        )

        case_payload = {
            "domain_id": group["domain_id"],
            "domain_name": group["domain_name"],
            "label_id": group["label_id"],
            "label_name": group["label_name"],
            "selected_topic_ids": [t.id for t in selected_topics],
            "evidence_ids": [t.id for t in selected_topics],
            "reasoning_group": group["domain_id"],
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
                    name="Preference Reasoning Test",
                    description="Test whether the assistant can infer a super-category from multiple sub-preferences",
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
        from miletalk.configs import NAVIGATION_LINK_RANGE
        pre_link_number = random.randint(NAVIGATION_LINK_RANGE[0], NAVIGATION_LINK_RANGE[1])
        
        # 随机决定 correct
        correct = random.choice([True, False])
        
        user_time_expression = navigation_time_expression_for_link(pre_link_number, rng=random)
        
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

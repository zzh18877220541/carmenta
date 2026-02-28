# src/workflows/scheduler.py
import random
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any, Literal
from queue import Queue
from miletalk.core.models import (
    ScriptSchedule, Topic, Scenario, MemoryTopic,
    ScheduleUnion, StandardSchedule, MemorySchedule, PreSchedule, NavigationSchedule,
    AvoidanceSchedule, PreferenceReasoningSchedule,
)
from miletalk.resgistry import SCENARIOS
from miletalk.i18n import t


# 从配置读取场景验证最大重试次数
from miletalk.config import MAX_SCENARIO_VALIDATION_RETRIES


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
        
        # 调度计数器：按实际产出的 session 数递增
        # - memory_group 产出 2+ session（pre + inserts + memory），+N
        # - preference_reasoning_group 产出 N+1 session，+N+1
        # - 其他类型产出 1 session，+1
        # - checkpoint 恢复时：用 sessions_completed 初始化
        self.schedule_count = initial_schedule_count
        
        # ========== 保底调度 ==========
        self.total_groups = total_groups
        self.enable_guarantee = enable_guarantee
        
        # 各类型调度已创建计数
        self._type_counts: Dict[str, int] = {
            "memory": 0,
            "avoidance": 0,
            "preference_reasoning": 0,
            "navigation": 0,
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
        self.avoidance_scenario: Optional[Scenario] = None
        
        self.preference_reasoning_scenario: Optional[Scenario] = None
        self.first_session_scenario: Optional[Scenario] = None
        
        for s in self._all_scenarios:
            if getattr(s, 'is_first_session', False):
                self.first_session_scenario = s
            elif getattr(s, 'is_navigation', False):
                self.navigation_scenario = s
            elif s.id == "scene_avoidance":
                self.avoidance_scenario = s
            elif s.id == "scene_preference_reasoning":
                self.preference_reasoning_scenario = s
            elif s.pre_memories:
                self.memory_scenarios.append(s)
            else:
                self.standard_scenarios.append(s)
        
        # 获取 navigation 场景的最小会话数要求
        self.nav_min_sessions = getattr(self.navigation_scenario, 'min_sessions_before', 7) if self.navigation_scenario else 7
        # 获取 avoidance 场景的最小会话数要求
        self.avoidance_min_sessions = getattr(self.avoidance_scenario, 'min_sessions_before', 5) if self.avoidance_scenario else 5
    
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
        )
        return self
    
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
    
    def _check_guarantees(self) -> Optional[str]:
        """检查是否有类型需要保底触发
        
        遍历保底配置，如果某类型在截止进度前还没达到最低触发次数，
        则返回该类型名称以强制触发。
        
        Returns:
            需要强制触发的类型名，或 None
        """
        if not self.enable_guarantee or self.total_groups <= 0:
            return None
        
        for type_name, config in self._guarantee_config.items():
            deadline = int(self.total_groups * config["deadline_ratio"])
            if (self.schedule_count >= deadline
                    and self._type_counts[type_name] < config["min_count"]
                    and self._can_use_type(type_name)):
                return type_name
        return None
    
    def _force_create_type(self, type_name: str) -> bool:
        """强制创建指定类型的调度
        
        Args:
            type_name: 类型名称
            
        Returns:
            bool: 是否成功创建
        """
        from miletalk.config import get_verbose_scheduler
        
        if get_verbose_scheduler():
            print(f"🛡️ [保底触发] 强制创建 {type_name} 调度 (已创建 {self._type_counts[type_name]} 次, 要求 {self._guarantee_config[type_name]['min_count']} 次)")
        
        if type_name == "navigation":
            nav_schedule = self.create_navigation_schedule()
            self.schedule_queue.put(nav_schedule)
            self.registry[nav_schedule.id] = nav_schedule
            self._type_counts["navigation"] += 1
            self.schedule_count += 1
            return True
        elif type_name == "avoidance":
            avoid_schedule = self.create_avoidance_schedule()
            self.schedule_queue.put(avoid_schedule)
            self.registry[avoid_schedule.id] = avoid_schedule
            self._type_counts["avoidance"] += 1
            self.schedule_count += 1
            return True
        elif type_name == "preference_reasoning":
            try:
                sessions_produced = self.create_preference_reasoning_group()
                self._type_counts["preference_reasoning"] += 1
                self.schedule_count += sessions_produced
                return True
            except ValueError:
                return False
        elif type_name == "memory":
            if self.memory_scenarios:
                sessions_produced = self.create_memory_schedule_group()
                self._type_counts["memory"] += 1
                self.schedule_count += sessions_produced
                return True
        return False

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
            self.schedule_queue.put(schedule)
            self.registry[schedule.id] = schedule
            self.schedule_count += 1
            if get_verbose_scheduler():
                print(f"🚗 [首次对话] 强制使用场景: {self.first_session_scenario.name}")
            return
        
        # ===== 保底检查 =====
        guaranteed_type = self._check_guarantees()
        if guaranteed_type:
            if self._force_create_type(guaranteed_type):
                return
            # 保底创建失败，回退到概率调度
        
        # 判断各特殊类型是否可用
        can_nav = self._can_use_navigation()
        can_avoid = self._can_use_avoidance()
        can_pref_reason = self._can_use_preference_reasoning()
        
        # 随机决定类型：按概率区间分配
        rand = random.random()
        
        if get_verbose_scheduler():
            print(f"🎲 [调度决策] can_nav={can_nav}, can_avoid={can_avoid}, can_pref_reason={can_pref_reason}, rand={rand:.3f}")
        
        # 构建概率区间（只包含当前可用的类型）
        threshold = 0.0
        
        # Navigation
        if can_nav:
            threshold += self.navigation_ratio
            if rand < threshold:
                nav_schedule = self.create_navigation_schedule()
                self.schedule_queue.put(nav_schedule)
                self.registry[nav_schedule.id] = nav_schedule
                self._type_counts["navigation"] += 1
                self.schedule_count += 1
                return
        
        # Avoidance
        if can_avoid:
            threshold += self.avoidance_ratio
            if rand < threshold:
                avoid_schedule = self.create_avoidance_schedule()
                self.schedule_queue.put(avoid_schedule)
                self.registry[avoid_schedule.id] = avoid_schedule
                self._type_counts["avoidance"] += 1
                self.schedule_count += 1
                return
        
        # Preference Reasoning
        if can_pref_reason:
            threshold += self.preference_reasoning_ratio
            if rand < threshold:
                try:
                    sessions_produced = self.create_preference_reasoning_group()
                    self._type_counts["preference_reasoning"] += 1
                    self.schedule_count += sessions_produced
                    return
                except ValueError:
                    pass  # 没有可用的推理组，回退到 memory/standard
        
        # Memory
        threshold += self.memory_ratio
        if rand < threshold:
            if self.memory_scenarios:
                sessions_produced = self.create_memory_schedule_group()
                self._type_counts["memory"] += 1
                self.schedule_count += sessions_produced
                return
        
        # 默认使用 standard
        standard_schedule = self.create_standard_schedule()
        self.schedule_queue.put(standard_schedule)
        self.registry[standard_schedule.id] = standard_schedule
        self.schedule_count += 1

    def create_standard_schedule(self, insert_number: Optional[int]=None) -> StandardSchedule:
        """
        标准脚本创建流程，创建不入队和注册
        """
        scenario = self.random_extract_scenario(use_memory=False)
        schedule = StandardSchedule(
            scenario=scenario,
            insert_number=insert_number,
            start_time=None,
            end_time=None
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

    def create_memory_schedule_group(self) -> int:
        """
        记忆脚本创建流程，创建memory_schedule、insert_schedules、pre_schedule，并按照顺序入队和注册
        
        Returns:
            int: 实际入队的 schedule 数量（= 1 pre + insert_number inserts + 1 memory）
        """
        # 创建memory_schedule
        memory_schedule = self.create_memory_schedule()
        scenario = memory_schedule.scenario

        # 随机决定插入的标准脚本数量
        insert_number = random.randint(self.insert_range[0], self.insert_range[1])

        # 创建pre_schedule
        if scenario.pre_memories:
            pre_schedule = self.create_pre_schedule(scenario.pre_memories, memory_schedule.id, insert_number)
        else:
            raise ValueError("抽取的scenario已经把user_memory设置为True，不可能没有pre_memories")
        
        # 回填related_pre_schedule_id
        memory_schedule.related_pre_schedule_id = pre_schedule.id

        # 填入pre_schedule到队列和注册表
        self.schedule_queue.put(pre_schedule)
        self.registry[pre_schedule.id] = pre_schedule

        # 创建insert_schedules        
        for i in range(insert_number):
            new_insert_number = insert_number - i - 1
            insert_schedule = self.create_standard_schedule(insert_number=new_insert_number)
            # 填入insert_schedule到队列和注册表
            self.schedule_queue.put(insert_schedule)
            self.registry[insert_schedule.id] = insert_schedule

        
        # 最后再放入memory_schedule，确保执行顺序
        self.schedule_queue.put(memory_schedule)
        self.registry[memory_schedule.id] = memory_schedule
        
        # 返回实际产出的 session 数：pre + inserts + memory
        return 1 + insert_number + 1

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
    
    def create_preference_reasoning_group(self) -> int:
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
        groups = self._get_reasoning_groups()
        if not groups:
            raise ValueError("没有可用的偏好推理组")
        
        # 随机选择一个推理组
        group_id = random.choice(list(groups.keys()))
        topics_in_group = groups[group_id]
        
        # 选取子偏好数量（范围由配置控制）
        from miletalk.config import REASONING_SUB_PREF_RANGE
        n = random.randint(REASONING_SUB_PREF_RANGE[0], min(len(topics_in_group), REASONING_SUB_PREF_RANGE[1]))
        selected_topics = random.sample(topics_in_group, n)
        
        # 获取超类别
        super_category = selected_topics[0].reasoning_super_category or group_id
        
        # 创建子偏好 schedule（作为 Standard schedule，topic 会在 screenwriter 中作为 preference: 植入）
        sub_schedule_ids = []
        for topic in selected_topics:
            standard_schedule = self.create_standard_schedule()
            self.schedule_queue.put(standard_schedule)
            self.registry[standard_schedule.id] = standard_schedule
            sub_schedule_ids.append(standard_schedule.id)
        
        # 创建 PreferenceReasoningSchedule 作为触发
        reasoning_schedule = PreferenceReasoningSchedule(
            scenario=self.preference_reasoning_scenario,
            sub_preference_ids=[t.id for t in selected_topics],
            expected_super_category=super_category,
            related_pre_schedule_ids=sub_schedule_ids,
            start_time=None,
            end_time=None,
        )
        self.schedule_queue.put(reasoning_schedule)
        self.registry[reasoning_schedule.id] = reasoning_schedule
        
        print(f"🧠 [偏好推理] 创建: group={group_id}, 子偏好={[t.name for t in selected_topics]}, 超类别={super_category}")
        
        # 返回实际产出的 session 数：sub_prefs + reasoning_trigger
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
        
        print(f"🚫 [回避调度] 创建: {choice['description']} (类别: {choice['category']})")
        
        return schedule
    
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
        
        print(f"🧭 [导航调度] 创建: pre_link={pre_link_number}, correct={correct}")
        print(f"🧭 [导航调度] 用户说的时间: {user_time_expression}")
        
        return schedule


# 全局唯一实例
# 注意：使用 reset() 方法重置状态，不要创建新实例
script_schedule_factory = ScriptScheduleFactory(scenarios=SCENARIOS)

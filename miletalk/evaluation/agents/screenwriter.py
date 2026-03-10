# src/agents/screenwriter.py
"""
编剧智能体 - 负责生成场景脚本

重构后的流程：
1. 随机选择话题
2. 编剧根据已选话题生成对话阶段（stages）
3. 时间调度器填充时间
"""
from __future__ import annotations
from typing import List, Optional, TYPE_CHECKING, Union
from datetime import datetime, timedelta
from dataclasses import dataclass
import json
import random
from queue import Queue
import threading

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

# 导入配置和模型
from miletalk.config import (
    get_prompts_dir, LOGS_DIR, colorize, get_verbose_scheduler
)
from miletalk.llm import get_llm, load_prompt_with_kvcache
from miletalk.core.models import (
    Topic, Scenario, MemoryTopic, ScriptSchedule, Script, Stage,
    GeneralTopic, ToolCallTopic, PreSchedule, MemorySchedule, StandardSchedule,
    NavigationSchedule, TopicType, PreferenceTopic, PreferenceRecallTopic,
    PreferenceUpdateTopic, PreferenceVerifyTopic, ProceduralTopic,
    ProceduralRecallTopic, ProceduralUpdateTopic, ProceduralVerifyTopic, UserProfile,
)
from miletalk.core.output_patches import fix_json_output


# ============================================================
# 话题随机选择器
# ============================================================

@dataclass
class SelectedTopics:
    """选择的话题结果"""
    general_topics: List[GeneralTopic]
    tool_topics: List[ToolCallTopic]
    preference_topics: List[Union[PreferenceTopic, PreferenceRecallTopic, PreferenceUpdateTopic, PreferenceVerifyTopic]]
    procedural_topics: List[Union[ProceduralTopic, ProceduralRecallTopic, ProceduralUpdateTopic, ProceduralVerifyTopic]]
    raw_topic_ids: List[str]


_ELECTRIC_CAR_KEYWORDS = [
    "特斯拉", "Tesla", "Model 3", "Model Y", "Model S", "Model X",
    "蔚来", "NIO", "ES6", "ES8", "ET5", "ET7",
    "小鹏", "XPENG", "P7", "G6", "G9",
    "极氪", "ZEEKR", "极越", "智己", "IM",
    "阿维塔", "Avatr", "岚图", "Voyah",
    "哪吒", "Neta", "零跑", "Leapmotor", "飞凡",
    "smart", "极狐", "ARCFOX",
]


def _infer_car_type(car_model: Optional[str]) -> Optional[str]:
    """从车型名称推断动力类型: 'electric' / 'fuel'，无法判断时返回 None"""
    if not car_model:
        return None
    lower = car_model.lower()
    for kw in _ELECTRIC_CAR_KEYWORDS:
        if kw.lower() in lower:
            return "electric"
    return "fuel"


def _resolve_profile_attr(user_profile: Optional[UserProfile], key: str) -> Optional[str]:
    """从 UserProfile 获取属性值，支持 car_type 等派生属性"""
    if user_profile is None:
        return None
    if key == "car_type":
        return _infer_car_type(user_profile.car_model)
    return getattr(user_profile, key, None)


def _topic_matches_profile(
    topic: PreferenceTopic,
    user_profile: Optional[UserProfile],
) -> bool:
    """检查偏好话题的 requires 条件是否与用户画像兼容"""
    requires = getattr(topic, "requires", None)
    if not requires:
        return True
    if user_profile is None:
        return True
    for key, required_value in requires.items():
        actual = _resolve_profile_attr(user_profile, key)
        if actual is not None and actual != required_value:
            return False
    return True


def _scenario_matches(
    scenario_ids: List[str],
    current_scenario_id: Optional[str],
) -> bool:
    if not scenario_ids:
        return True
    if not current_scenario_id:
        return False
    return current_scenario_id in scenario_ids


def _pref_topic_available(
    topic: PreferenceTopic,
    pref_manager,
    current_scenario_id: Optional[str],
) -> bool:
    """判断一个偏好话题在当前场景下是否可用。"""
    stage = pref_manager.get_lifecycle_stage(topic.id)
    if stage in ("setup", "recall"):
        return True
    if stage == "update":
        return _scenario_matches(getattr(topic, "linked_update_scenario_ids", []), current_scenario_id)
    if stage == "verify":
        return _scenario_matches(getattr(topic, "linked_verify_scenario_ids", []), current_scenario_id)
    return True


def _proc_topic_available(
    topic: "ProceduralTopic",
    proc_manager,
    current_scenario_id: Optional[str],
) -> bool:
    """判断一个程序性话题在当前场景下是否可用。

    - 未解锁 → True（setup 可在任何场景教学）
    - 已解锁 + recall 无场景限制 → True
    - 已解锁 + recall 的 linked_scenario_ids 包含当前场景 → True
    - 已解锁 + recall 的 linked_scenario_ids 不包含当前场景 → False（跳过）
    """
    stage = proc_manager.get_lifecycle_stage(topic.id)
    if stage == "setup":
        return True
    if stage == "update":
        return _scenario_matches(getattr(topic, "linked_update_scenario_ids", []), current_scenario_id)
    if stage == "verify":
        return _scenario_matches(getattr(topic, "linked_verify_scenario_ids", []), current_scenario_id)
    if not topic.linked_recall_topic:
        return True
    recall = topic.linked_recall_topic[0]
    scenario_ids = getattr(recall, "linked_scenario_ids", [])
    return _scenario_matches(scenario_ids, current_scenario_id)


def _resolve_forced_package_topics(schedule: StandardSchedule) -> dict:
    """解析 schedule 上显式指定的 package 话题，绕过随机生命周期路由。"""
    from miletalk.core.preference_manager import (
        get_preference_topic_manager,
        get_procedural_topic_manager,
    )

    forced_preference_topics = []
    if schedule.forced_preference_topic_id and schedule.forced_preference_stage:
        pref_manager = get_preference_topic_manager()
        topic = pref_manager.build_topic_for_stage(
            schedule.forced_preference_topic_id,
            schedule.forced_preference_stage,
            old_value_summary=schedule.forced_preference_old_value_summary,
        )
        if topic is not None:
            forced_preference_topics.append(topic)

    forced_procedural_topics = []
    if schedule.forced_procedural_topic_id and schedule.forced_procedural_stage:
        proc_manager = get_procedural_topic_manager()
        topic = proc_manager.build_topic_for_stage(
            schedule.forced_procedural_topic_id,
            schedule.forced_procedural_stage,
            old_value_summary=schedule.forced_procedural_old_value_summary,
        )
        if topic is not None and (
            schedule.procedural_trigger_mode == "implicit"
            and isinstance(topic, ProceduralRecallTopic)
        ):
            topic = topic.model_copy(update={
                "description": (
                    f"{topic.description}（隐式触发：用户不会直接提起之前教过的流程，"
                    f"只会自然进入场景。）"
                )
            })
        if topic is not None:
            forced_procedural_topics.append(topic)

    return {
        "preference_topics": forced_preference_topics,
        "procedural_topics": forced_procedural_topics,
        "raw_topic_ids": (
            [topic.id for topic in forced_preference_topics]
            + [topic.id for topic in forced_procedural_topics]
        ),
    }


def random_select_topics(
    general_topics: List[GeneralTopic],
    tool_topics: List[ToolCallTopic],
    preference_topics: List[PreferenceTopic],
    procedural_topics: List[ProceduralTopic] = None,
    general_count: int = 1,
    tool_count: int = 1,
    preference_count: int = 1,
    procedural_count: int = 1,
    user_profile: Optional[UserProfile] = None,
    current_scenario_id: Optional[str] = None,
) -> SelectedTopics:
    """
    随机选择话题
    
    Args:
        general_topics: 所有通用话题
        tool_topics: 所有工具话题
        preference_topics: 所有偏好话题
        procedural_topics: 所有程序性记忆话题
        general_count: 选择的通用话题数量
        tool_count: 选择的工具话题数量
        preference_count: 选择的偏好话题数量
        procedural_count: 选择的程序性记忆话题数量
        user_profile: 用户画像，用于过滤不兼容的偏好话题
        current_scenario_id: 当前场景 ID，用于过滤不兼容的程序性 recall
        
    Returns:
        SelectedTopics 对象，包含选中的话题
    """
    from miletalk.core.preference_manager import get_preference_topic_manager, get_procedural_topic_manager
    
    procedural_topics = procedural_topics or []
    pref_manager = get_preference_topic_manager()
    
    # 基于用户画像过滤不兼容的偏好话题
    compatible_preference_topics = [
        t for t in preference_topics
        if _topic_matches_profile(t, user_profile)
        and _pref_topic_available(t, pref_manager, current_scenario_id)
    ]
    filtered_count = len(preference_topics) - len(compatible_preference_topics)
    if filtered_count > 0:
        _log(f"[话题选择] 基于用户画像过滤了 {filtered_count} 个不兼容的偏好话题", "detail")
    
    # 随机选择通用话题
    selected_general = random.sample(
        general_topics, 
        min(general_count, len(general_topics))
    )
    
    # 随机选择工具话题
    selected_tool = random.sample(
        tool_topics,
        min(tool_count, len(tool_topics))
    )
    
    # 随机选择偏好话题（概率性优先已解锁话题以触发 recall）
    from miletalk.config import RECALL_PRIORITY_PROBABILITY
    selected_preference = []
    
    # 概率性优先：有已解锁话题时，以一定概率优先选取以触发 recall
    unlocked_pref_ids = pref_manager.get_unlocked_setup_ids()
    if unlocked_pref_ids and random.random() < RECALL_PRIORITY_PROBABILITY:
        compatible_unlocked = [
            uid for uid in unlocked_pref_ids
            if _topic_matches_profile(pref_manager.get_topic(uid), user_profile)
            and _pref_topic_available(pref_manager.get_topic(uid), pref_manager, current_scenario_id)
        ]
        if compatible_unlocked:
            priority_id = random.choice(compatible_unlocked)
            processed = pref_manager.process_selected_topic(priority_id)
            if processed:
                selected_preference.append(processed)
                pref_manager.mark_assigned(priority_id)
    
    # 如果还没选够，从兼容候选中补充
    if len(selected_preference) < preference_count:
        remaining_count = preference_count - len(selected_preference)
        already_selected_ids = {t.id for t in selected_preference}
        remaining_candidates = [
            t for t in compatible_preference_topics
            if t.id not in already_selected_ids
            and not pref_manager.is_assigned(t.id)
        ]
        candidate_prefs = random.sample(
            remaining_candidates,
            min(remaining_count * 2, len(remaining_candidates))
        )
        for topic in candidate_prefs:
            if len(selected_preference) >= preference_count:
                break
            processed = pref_manager.process_selected_topic(topic.id)
            if processed:
                selected_preference.append(processed)
                pref_manager.mark_assigned(topic.id)
    
    # 随机选择程序性记忆话题（基于场景过滤 + 概率性优先已解锁话题）
    selected_procedural = []
    if procedural_topics and procedural_count > 0:
        proc_manager = get_procedural_topic_manager()
        
        # 基于当前场景过滤可用的程序性话题
        compatible_proc_topics = [
            t for t in procedural_topics
            if _proc_topic_available(t, proc_manager, current_scenario_id)
        ]
        proc_filtered = len(procedural_topics) - len(compatible_proc_topics)
        if proc_filtered > 0:
            _log(f"[话题选择] 基于场景过滤了 {proc_filtered} 个不兼容的程序性话题（场景: {current_scenario_id}）", "detail")
        
        # 概率性优先：有已解锁且场景兼容的话题时，以一定概率优先选取以触发 recall
        unlocked_proc_ids = proc_manager.get_unlocked_setup_ids()
        if unlocked_proc_ids and random.random() < RECALL_PRIORITY_PROBABILITY:
            compatible_unlocked = [
                uid for uid in unlocked_proc_ids
                if _proc_topic_available(proc_manager.get_topic(uid), proc_manager, current_scenario_id)
            ]
            if compatible_unlocked:
                priority_id = random.choice(compatible_unlocked)
                processed = proc_manager.process_selected_topic(priority_id)
                if processed:
                    selected_procedural.append(processed)
                    proc_manager.mark_assigned(priority_id)
        
        # 如果还没选够，从兼容候选中补充
        if len(selected_procedural) < procedural_count:
            remaining_count = procedural_count - len(selected_procedural)
            already_selected_ids = {t.id for t in selected_procedural}
            remaining_candidates = [
                t for t in compatible_proc_topics
                if t.id not in already_selected_ids
                and not proc_manager.is_assigned(t.id)
            ]
            candidate_procs = random.sample(
                remaining_candidates,
                min(remaining_count * 2, len(remaining_candidates))
            )
            for topic in candidate_procs:
                if len(selected_procedural) >= procedural_count:
                    break
                processed = proc_manager.process_selected_topic(topic.id)
                if processed:
                    selected_procedural.append(processed)
                    proc_manager.mark_assigned(topic.id)
    
    # 收集所有选中的话题 ID
    raw_ids = (
        [t.id for t in selected_general] +
        [t.id for t in selected_tool] +
        [t.id for t in selected_preference] +
        [t.id for t in selected_procedural]
    )
    
    _log(f"[话题选择] 随机选中: 通用={len(selected_general)}, 工具={len(selected_tool)}, 偏好={len(selected_preference)}, 程序性={len(selected_procedural)}", "detail")
    
    return SelectedTopics(
        general_topics=selected_general,
        tool_topics=selected_tool,
        preference_topics=selected_preference,
        procedural_topics=selected_procedural,
        raw_topic_ids=raw_ids,
    )
from miletalk.evaluation import scheduler
from miletalk.core.preference_manager import get_preference_topic_manager

if TYPE_CHECKING:
    from miletalk.core.navigationtools import NavigationTools

PROMPTS_DIR = get_prompts_dir("Screenwriter")
LOG_FILE = LOGS_DIR / "screenwriter.log"


def _log(message: str, tone: str = "detail") -> None:
    """输出日志（控制台受 verbose_scheduler 开关控制，日志文件始终写入）"""
    lines = message.splitlines() or [""]
    
    # 只有在 verbose 模式下才输出到控制台
    if get_verbose_scheduler():
        for line in lines:
            print(colorize(line, tone))

    # 日志文件始终写入
    with LOG_FILE.open("a", encoding="utf-8") as fp:
        for raw_line in lines:
            fp.write(f"{raw_line}\n")


class NavigationSyncState:
    """
    导航同步状态 - 用于生产者（Screenwriter）和消费者（Pipeline）之间的同步
    
    当 Screenwriter 遇到 NavigationSchedule 时，需要等待足够的会话完成后才能获取导航记录。
    """
    
    def __init__(self, navigation_tools: Optional["NavigationTools"] = None):
        self.sessions_completed = 0
        self.condition = threading.Condition()
        self.navigation_tools = navigation_tools
    
    def notify_session_complete(self):
        """通知一个会话已完成"""
        with self.condition:
            self.sessions_completed += 1
            self.condition.notify_all()


class ScreenwriterAgent:
    """
    编剧智能体，负责生成场景脚本
    
    职责：
    - 调用话题选择器选择话题
    - 根据已选话题生成对话流程（stages）
    - 时间填充由 TimeSchedulerAgent 负责
    """
    
    def __init__(self, llm):
        self.llm = llm
        self.output_parser = JsonOutputParser()
        self.script_queue = Queue()
        
        # 时间状态（由 time_scheduler 管理，这里只做传递）
        self.pre_time: Optional[datetime] = None
        self.memory_topic_time: Optional[datetime] = None

        self.prompts = {
            "standard": self._create_standard_prompt(),
            "pre": self._create_pre_prompt(),
            "memory": self._create_memory_prompt(),
        }

        _log("=" * 60, "banner")
        _log(" 编剧智能体初始化完成 ", "title")
        _log("=" * 60, "banner")
        
        self.chains = {
            schedule_type: self._create_chain(prompt)
            for schedule_type, prompt in self.prompts.items()
        }

    def _load_prompt_from_file(self, filename: str) -> str:
        """从 markdown 文件加载提示词"""
        prompt_path = PROMPTS_DIR / filename
        with open(prompt_path, 'r', encoding='utf-8') as f:
            return f.read()

    def _create_standard_prompt(self):
        """创建标准场景提示词（使用 KVCache 优化）"""
        return load_prompt_with_kvcache(PROMPTS_DIR / "screenwriter_standard.md")
    
    def _create_pre_prompt(self):
        """创建前置记忆场景提示词（使用 KVCache 优化）"""
        return load_prompt_with_kvcache(PROMPTS_DIR / "screenwriter_pre.md")

    def _create_memory_prompt(self):
        """创建记忆触发场景提示词（使用 KVCache 优化）"""
        return load_prompt_with_kvcache(PROMPTS_DIR / "screenwriter_memory.md")

    def _create_chain(self, prompt: ChatPromptTemplate):
        """创建 LangChain 链 - 接收已选择的话题"""
        return (
            {
                "scenario": lambda x: x["scenario"].model_dump_json(indent=2),
                "selected_topics": lambda x: json.dumps(
                    x["selected_topics"],
                    ensure_ascii=False,
                    indent=2
                ),
                "memory_topics": lambda x: json.dumps(
                    [topic.model_dump() for topic in x["memory_topics"]],
                    ensure_ascii=False,
                    indent=2
                ) if x.get("memory_topics") else "[]",
            }
            | prompt
            | self.llm
            | fix_json_output
            | self.output_parser
        )

    def _days_to_expression(self, days: int) -> str:
        """将天数差转换为时间表达式
        
        Args:
            days: 往前数的天数（1=昨天, 2=前天, ...）
            
        Returns:
            时间表达式字符串
        """
        expressions = {
            1: "昨天",
            2: "前天",
            3: "大前天",
            4: "四天前",
            5: "五天前",
            6: "六天前",
            7: "上周",
        }
        return expressions.get(days, f"{days}天前")

    def run(
        self, 
        all_topics: List[GeneralTopic], 
        tool_topics: List[ToolCallTopic], 
        callback_factory=None, 
        script_id: int = None, 
        on_script_generated: callable = None, 
        user_profile=None,
        navigation_sync_state: Optional["NavigationSyncState"] = None,
        topic_counts: dict = None,
    ):
        """
        执行脚本生成
        
        Args:
            all_topics: 所有通用话题列表
            tool_topics: 所有工具话题列表
            callback_factory: 回调工厂，用于为每个 agent 创建独立的回调
            script_id: 脚本ID，用于回调记录
            on_script_generated: 脚本生成后的回调函数，签名为 (script: Script) -> None
            user_profile: 用户档案，用于话题选择
            navigation_sync_state: 导航同步状态（用于 NavigationSchedule 阻塞等待）
            topic_counts: 话题选择数量配置，包含 general_count, tool_count, preference_count
        """
        # 延迟导入避免循环依赖
        from miletalk.resgistry import PREFERENCE_TOPICS
        
        schedule = scheduler.script_schedule_factory.schedule_queue.get()
        
        if isinstance(schedule, NavigationSchedule):
            # 导航回忆脚本：需要阻塞等待
            return self.run_navigation_schedule(
                schedule, all_topics, tool_topics, 
                callback_factory=callback_factory, 
                script_id=script_id, 
                on_script_generated=on_script_generated, 
                user_profile=user_profile,
                navigation_sync_state=navigation_sync_state,
                topic_counts=topic_counts,
            )
        elif isinstance(schedule, PreSchedule):
            # 记忆脚本生成流程
            return self.run_memory_schedule(
                schedule, all_topics, tool_topics, 
                callback_factory=callback_factory, 
                script_id=script_id, 
                on_script_generated=on_script_generated, 
                user_profile=user_profile,
                navigation_sync_state=navigation_sync_state,
                topic_counts=topic_counts,
            )
        else: 
            # 标准脚本生成流程
            return self._gen_script_and_put(
                schedule, all_topics, tool_topics, 
                callback_factory=callback_factory, 
                script_id=script_id, 
                on_script_generated=on_script_generated, 
                user_profile=user_profile,
                topic_counts=topic_counts,
            )

    def run_memory_schedule(
        self, 
        schedule: PreSchedule, 
        all_topics: List[GeneralTopic], 
        tool_topics: List[ToolCallTopic], 
        callback_factory=None, 
        script_id: int = None, 
        on_script_generated: callable = None, 
        user_profile=None,
        navigation_sync_state: Optional["NavigationSyncState"] = None,
        topic_counts: dict = None,
    ):
        """
        记忆脚本生成流程
        
        Args:
            schedule: PreSchedule 对象
            all_topics: 所有通用话题列表
            tool_topics: 所有工具话题列表
            user_profile: 用户档案，用于话题选择
            callback_factory: 回调工厂，用于为每个 agent 创建独立的回调
            script_id: 脚本ID，用于回调记录
            on_script_generated: 脚本生成后的回调函数，签名为 (script: Script) -> None
            navigation_sync_state: 导航同步状态（用于递归调用时传递）
            topic_counts: 话题选择数量配置，包含 general_count, tool_count, preference_count
        """
        # 先生成 pre_script
        self._gen_script_and_put(schedule, all_topics, tool_topics, callback_factory=callback_factory, script_id=script_id, on_script_generated=on_script_generated, user_profile=user_profile, topic_counts=topic_counts)

        # 创建插入的标准脚本
        insert_number = schedule.insert_number
        for _ in range(insert_number):
            self.run(all_topics, tool_topics, callback_factory=callback_factory, script_id=script_id, on_script_generated=on_script_generated, user_profile=user_profile, navigation_sync_state=navigation_sync_state, topic_counts=topic_counts)
        
        # 最后创建 memory_script
        memory_schedule = scheduler.script_schedule_factory.registry.get(schedule.related_memory_schedule_id)
        assert memory_schedule is not None, "related_id索引错误，无法找到对应的memory_schedule"
        assert memory_schedule.id == scheduler.script_schedule_factory.schedule_queue.get().id, "两种方式索引到的memory_schedule不一致"
        self._gen_script_and_put(memory_schedule, all_topics, tool_topics, callback_factory=callback_factory, script_id=script_id, on_script_generated=on_script_generated, user_profile=user_profile, topic_counts=topic_counts)

    def run_navigation_schedule(
        self,
        schedule: NavigationSchedule,
        all_topics: List[GeneralTopic],
        tool_topics: List[ToolCallTopic],
        callback_factory=None,
        script_id: int = None,
        on_script_generated: callable = None,
        user_profile=None,
        navigation_sync_state: Optional["NavigationSyncState"] = None,
        topic_counts: dict = None,
    ):
        """
        导航回忆脚本生成流程（带阻塞等待）
        
        工作流程：
        1. 阻塞等待直到 target_session_index 个会话完成
        2. 从 NavigationTools 获取导航记录填充 schedule
        3. 生成 Script
        
        Args:
            schedule: NavigationSchedule 对象
            all_topics: 所有通用话题列表
            tool_topics: 所有工具话题列表
            callback_factory: 回调工厂
            script_id: 脚本ID（用于计算等待条件）
            on_script_generated: 脚本生成后的回调函数
            user_profile: 用户档案
            navigation_sync_state: 导航同步状态（必须提供）
            topic_counts: 话题选择数量配置，包含 general_count, tool_count, preference_count
        """
        if navigation_sync_state is None:
            _log(f"[编剧] ⚠️  NavigationSchedule 需要 navigation_sync_state，跳过", "warning")
            return
        
        if script_id is None:
            _log(f"[编剧] ⚠️  NavigationSchedule 需要 script_id，跳过", "warning")
            return
        
        # ========== 动态计算等待条件 ==========
        # 当前 script 是第 script_id 个（从1开始）
        # "pre_link_number 天前"对应第 (script_id - pre_link_number) 个 session
        # 需要等待该 session 完成才能查询导航记录
        wait_for_session = script_id - schedule.pre_link_number
        
        # 安全检查：至少等待 1 个 session
        if wait_for_session < 1:
            _log(f"[编剧] ⚠️  计算的等待会话数 {wait_for_session} < 1，调整为 1", "warning")
            wait_for_session = 1
        
        current_completed = navigation_sync_state.sessions_completed
        _log(f"[编剧] 🧭 导航脚本 (script_id={script_id}, pre_link={schedule.pre_link_number})", "info")
        _log(f"[编剧] 🧭 等待条件: sessions_completed >= {wait_for_session} (当前: {current_completed})", "info")
        
        # ========== 阻塞等待 ==========
        with navigation_sync_state.condition:
            while navigation_sync_state.sessions_completed < wait_for_session:
                from miletalk.config import NAVIGATION_WAIT_TIMEOUT
                navigation_sync_state.condition.wait(timeout=NAVIGATION_WAIT_TIMEOUT)
        
        _log(f"[编剧] 🧭 等待结束，已完成 {navigation_sync_state.sessions_completed} 个会话", "success")
        
        # ========== 从导航记录获取导航信息 ==========
        # 核心逻辑：用户不会记错地点，只会记错时间
        # - correct=True: 用户说的时间和地点都正确
        # - correct=False: 用户说的地点正确，但时间记错了
        
        nav_tools = navigation_sync_state.navigation_tools
        if nav_tools is None:
            _log(f"[编剧] ⚠️  NavigationTools 未初始化，使用占位符", "warning")
            schedule.destination = "某地点"
            schedule.actual_time_expression = schedule.user_time_expression
            schedule.is_ready = True
        else:
            import random
            
            # 固定地点（用户不会记错这些地方的时间）
            from miletalk.config import FIXED_DESTINATIONS
            
            # 获取参考时间（pre_time后一天的日期）
            reference_time = self.pre_time + timedelta(days=1)
            if reference_time is None:
                all_records = list(nav_tools._records.values())
                if all_records:
                    all_records.sort(key=lambda r: r.timestamp, reverse=True)
                    reference_time = all_records[0].timestamp + timedelta(days=1)
                else:
                    reference_time = datetime.now()
            
            # 用户说的日期
            user_date = reference_time - timedelta(days=schedule.pre_link_number)
            _log(f"[编剧] 🧭 参考时间: {reference_time.strftime('%Y-%m-%d')}, 用户说的日期: {user_date.strftime('%Y-%m-%d')}", "info")
            
            # 查询用户说的日期的导航记录
            user_date_records = nav_tools.query_by_date(user_date)
            valid_records = [r for r in user_date_records if r.destination not in FIXED_DESTINATIONS]
            
            if valid_records:
                # 选择一个目的地
                target_record = random.choice(valid_records)
                destination = target_record.destination
                
                if schedule.correct:
                    # correct=True: 用户说的时间正确
                    schedule.destination = destination
                    schedule.actual_time_expression = schedule.user_time_expression
                    schedule.actual_date = target_record.timestamp
                    _log(f"[编剧] 🧭 [正确] 地点: {destination}, 时间: {schedule.user_time_expression}", "success")
                else:
                    # correct=False: 用户记错了时间
                    # 需要找到这个地点在其他时间的记录
                    schedule.destination = destination
                    
                    # 查找该地点的所有记录
                    all_records = list(nav_tools._records.values())
                    same_dest_records = [
                        r for r in all_records 
                        if r.destination == destination and r.timestamp.date() != user_date.date()
                    ]
                    
                    if same_dest_records:
                        # 找到距离用户说的时间最近的记录
                        same_dest_records.sort(key=lambda r: abs((r.timestamp - user_date).total_seconds()))
                        actual_record = same_dest_records[0]
                        schedule.actual_date = actual_record.timestamp
                        
                        # 计算实际时间表达
                        days_diff = (reference_time.date() - actual_record.timestamp.date()).days
                        schedule.actual_time_expression = self._days_to_expression(days_diff)
                        
                        _log(f"[编剧] 🧭 [错误] 地点: {destination}", "warning")
                        _log(f"[编剧] 🧭 [错误] 用户说: {schedule.user_time_expression}, 实际: {schedule.actual_time_expression}", "warning")
                    else:
                        # 没有其他时间的记录，强制 correct=True
                        schedule.correct = True
                        schedule.actual_time_expression = schedule.user_time_expression
                        schedule.actual_date = target_record.timestamp
                        _log(f"[编剧] 🧭 该地点只有一条记录，强制 correct=True", "warning")
            else:
                # 用户说的日期没有有效记录，尝试邻近日期
                _log(f"[编剧] ⚠️  {user_date.strftime('%Y-%m-%d')} 没有有效记录，尝试邻近日期", "warning")
                
                nearby_records = nav_tools.query_around_date(user_date, days_before=3, days_after=3)
                valid_nearby = [r for r in nearby_records if r.destination not in FIXED_DESTINATIONS]
                
                if valid_nearby:
                    target_record = random.choice(valid_nearby)
                    schedule.destination = target_record.destination
                    schedule.actual_date = target_record.timestamp
                    
                    # 计算实际时间表达
                    days_diff = (reference_time.date() - target_record.timestamp.date()).days
                    schedule.actual_time_expression = self._days_to_expression(days_diff)
                    
                    # 因为用户说的日期不对，强制 correct=False
                    schedule.correct = False
                    _log(f"[编剧] 🧭 使用邻近记录: {schedule.destination}, 实际: {schedule.actual_time_expression}", "success")
                else:
                    _log(f"[编剧] ⚠️  没有可用的导航记录，使用占位符", "warning")
                    schedule.destination = "某地点"
                    schedule.actual_time_expression = schedule.user_time_expression
                    schedule.correct = True
        
        schedule.is_ready = True
        
        # ========== 生成 Script ==========
        self._gen_script_and_put(
            schedule, all_topics, tool_topics,
            callback_factory=callback_factory,
            script_id=script_id,
            on_script_generated=on_script_generated,
            user_profile=user_profile,
            topic_counts=topic_counts,
        )

    def _gen_script_and_put(self, schedule: ScriptSchedule, all_topics: List[GeneralTopic], tool_topics: List[ToolCallTopic], callback_factory=None, script_id: int = None, on_script_generated: callable = None, user_profile=None, topic_counts: dict = None):
        """生成脚本并放入队列
        
        Args:
            schedule: 脚本调度对象
            all_topics: 所有通用话题列表
            tool_topics: 所有工具话题列表
            callback_factory: 回调工厂，用于为每个 agent 创建独立的回调
            script_id: 脚本ID，用于回调记录
            on_script_generated: 脚本生成后的回调函数，签名为 (script: Script) -> None
            user_profile: 用户档案，用于话题选择
            topic_counts: 话题选择数量配置，包含 general_count, tool_count, preference_count
        """
        # 延迟导入避免循环依赖
        from miletalk.evaluation.agents.time_scheduler import time_scheduler
        from miletalk.resgistry import PREFERENCE_TOPICS
        
        try:
            memory_topics = []
            insert_number = None
            schedule_type = ""
            
            # 用于传递给 LLM 的场景（可能被修改）
            scenario_for_llm = schedule.scenario

            if isinstance(schedule, NavigationSchedule):
                schedule_type = "navigation"
                # 导航脚本：替换场景描述中的占位符
                user_time = schedule.user_time_expression
                destination = schedule.destination or "某地点"
                
                # 构建三种时间表达形式，避免 user agent 产生幻觉
                # 1. 相对表达：六天前（用户主观认为的时间）
                # 2. 周表达：上周六
                # 3. 标准日期：2024年01月03日
                # 注意：这里是用户说的时间，不是实际去过的时间
                from miletalk.core.time_utils import format_relative_weekday
                # 参考日期（预计会话发生时间）
                ref_date = self.pre_time + timedelta(days=1) if self.pre_time else datetime.now()
                # 用户说的日期（基于 pre_link_number 计算）
                user_date = ref_date - timedelta(days=schedule.pre_link_number)
                week_expression = format_relative_weekday(user_date, ref_date)
                date_str = user_date.strftime("%Y年%m月%d日")
                # 三种形式：六天前（上周六，2024年01月03日）
                time_full_expression = f"{user_time}（{week_expression}，{date_str}）"
                
                # 从模板替换占位符
                # 模板格式: "用户要求去[用户说的时间]去过的[用户说的地方]，助手基于导航历史进行导航。"
                nav_description = schedule.scenario.description or ""
                nav_description = nav_description.replace("[用户说的时间]", time_full_expression)
                nav_description = nav_description.replace("[用户说的地方]", destination)
                
                # 创建修改后的场景副本
                scenario_for_llm = Scenario(
                    id=schedule.scenario.id,
                    name=schedule.scenario.name,
                    description=nav_description,
                    pre_memories=schedule.scenario.pre_memories,
                    interval=schedule.scenario.interval,
                    requires_children=getattr(schedule.scenario, 'requires_children', False),
                    is_navigation=getattr(schedule.scenario, 'is_navigation', False),
                    min_sessions_before=getattr(schedule.scenario, 'min_sessions_before', 7),
                )
                
                # ⚠️ 重要：将替换后的 scenario 更新到 schedule，确保 Script 中的 scenario 也是替换后的
                schedule.scenario = scenario_for_llm
                
                _log(f"[编剧] 🧭 导航场景描述: {nav_description}", "info")
                
            elif isinstance(schedule, StandardSchedule):
                schedule_type = "standard"
                insert_number = schedule.insert_number
            elif isinstance(schedule, PreSchedule):
                schedule_type = "pre"
                insert_number = schedule.insert_number
                memory_topics = schedule.pre_memories
            elif isinstance(schedule, MemorySchedule):
                schedule_type = "memory"
            else:
                # AvoidanceSchedule / PreferenceReasoningSchedule 等使用 standard 提示词
                schedule_type = "standard"

            scenario_name = getattr(schedule.scenario, "name", "未知场景")
            _log(f"[编剧] 准备生成 {schedule_type.upper()} 脚本 · 场景: {scenario_name}", "info")

            # ========== 第一步：随机选择话题 ==========
            _log("[编剧] 随机选择话题...", "detail")
            
            topic_counts = topic_counts or {}
            general_count = schedule.general_count_override if isinstance(schedule, StandardSchedule) and schedule.general_count_override is not None else topic_counts.get("general_count", 1)
            tool_count = schedule.tool_count_override if isinstance(schedule, StandardSchedule) and schedule.tool_count_override is not None else topic_counts.get("tool_count", 1)
            preference_count = schedule.preference_count_override if isinstance(schedule, StandardSchedule) and schedule.preference_count_override is not None else topic_counts.get("preference_count", 1)
            
            from miletalk.resgistry import PROCEDURAL_TOPICS
            procedural_count = schedule.procedural_count_override if isinstance(schedule, StandardSchedule) and schedule.procedural_count_override is not None else topic_counts.get("procedural_count", 1) if topic_counts else 1

            if isinstance(schedule, StandardSchedule):
                if schedule.forced_preference_topic_id and schedule.preference_count_override is None:
                    preference_count = 0
                if schedule.forced_procedural_topic_id and schedule.procedural_count_override is None:
                    procedural_count = 0
            
            selected = random_select_topics(
                general_topics=all_topics,
                tool_topics=tool_topics,
                preference_topics=PREFERENCE_TOPICS,
                procedural_topics=PROCEDURAL_TOPICS,
                general_count=general_count,
                tool_count=tool_count,
                preference_count=preference_count,
                procedural_count=procedural_count,
                user_profile=user_profile,
                current_scenario_id=getattr(schedule.scenario, "id", None),
            )

            if isinstance(schedule, StandardSchedule):
                forced_topics = _resolve_forced_package_topics(schedule)
                existing_ids = set(selected.raw_topic_ids)
                for topic in forced_topics["preference_topics"]:
                    if topic.id not in existing_ids:
                        selected.preference_topics.append(topic)
                        selected.raw_topic_ids.append(topic.id)
                        existing_ids.add(topic.id)
                for topic in forced_topics["procedural_topics"]:
                    if topic.id not in existing_ids:
                        selected.procedural_topics.append(topic)
                        selected.raw_topic_ids.append(topic.id)
                        existing_ids.add(topic.id)
            
            selected_topics_desc = []
            for topic in selected.general_topics:
                selected_topics_desc.append({
                    "id": topic.id,
                    "name": topic.name,
                    "description": topic.description,
                    "type": "general"
                })
            for topic in selected.tool_topics:
                selected_topics_desc.append({
                    "id": topic.id,
                    "name": topic.name,
                    "description": topic.description,
                    "type": "tool_call"
                })
            for topic in selected.preference_topics:
                topic_type = topic.topic_type.value if hasattr(topic.topic_type, 'value') else str(topic.topic_type)
                selected_topics_desc.append({
                    "id": topic.id,
                    "name": topic.name,
                    "description": topic.description,
                    "type": topic_type
                })
            for topic in selected.procedural_topics:
                topic_type = topic.topic_type.value if hasattr(topic.topic_type, 'value') else str(topic.topic_type)
                selected_topics_desc.append({
                    "id": topic.id,
                    "name": topic.name,
                    "description": topic.description,
                    "type": topic_type
                })
            
            _log(f"[编剧] 已选话题: {len(selected_topics_desc)} 个", "detail")
            topics = selected.raw_topic_ids

            # ========== 第二步：调用 LLM 生成 stages ==========
            payload = {
                "scenario": scenario_for_llm,
                "selected_topics": selected_topics_desc,
                "memory_topics": memory_topics,
            }
            
            _log("提示词输入预览(部分):", "detail")
            _log(json.dumps({
                "scenario": scenario_for_llm.model_dump(mode="json"),
                "selected_topics_count": len(selected_topics_desc),
                "memory_topics": [topic.model_dump(mode="json") for topic in memory_topics],
            }, ensure_ascii=False, indent=2), "detail")

            # 构建 config，为 screenwriter 创建独立回调
            screenwriter_callbacks = [callback_factory.create("screenwriter", script_id=script_id)] if callback_factory and callback_factory.enabled else None
            config = {}
            if screenwriter_callbacks:
                config["callbacks"] = screenwriter_callbacks
            
            chain_key = "standard" if schedule_type == "navigation" else schedule_type
            script_data = self.chains[chain_key].invoke(payload, config=config if config else None)
            
            _log("编剧返回结果:", "detail")
            _log(json.dumps(script_data, ensure_ascii=False, indent=2), "detail")
            
            topics = selected.raw_topic_ids
            raw_stages = script_data.get("stages", [])
            
            # 将 stages 转换为 List[Stage]
            # 支持两种格式：
            #   新格式: [{"description": "...", "user_description": "..."}, ...]
            #   旧格式（兼容）: ["stage_desc_str", ...]
            stages = []
            for raw_stage in raw_stages:
                if isinstance(raw_stage, dict):
                    stage = Stage(
                        description=raw_stage.get("description", ""),
                        user_description=raw_stage.get("user_description"),
                    )
                else:
                    stage = Stage(description=str(raw_stage))
                stages.append(stage)
            
            _log(f"[编剧] stages 数量: {len(stages)}", "detail")

            # NOTE: 话题解锁已移至 pipeline._post_session_processing，
            # 确保只有实际执行的 session 才解锁话题。

            # ========== 第三步：调用 TimeScheduler 填充时间 ==========
            # 为 time_scheduler 创建独立回调
            time_scheduler_callbacks = [callback_factory.create("time_scheduler", script_id=script_id)] if callback_factory and callback_factory.enabled else None
            time_schedule_type = "standard" if schedule_type == "navigation" else schedule_type
            time_result = time_scheduler.schedule_time(
                scenario=schedule.scenario,
                schedule_type=time_schedule_type,
                pre_time=self.pre_time,
                stages_count=len(stages),
                insert_number=insert_number,
                memory_topic_time=self.memory_topic_time if schedule_type == "memory" else None,
                callbacks=time_scheduler_callbacks,
            )
            
            start_time = time_result["start_time"]
            end_time = time_result["end_time"]
            result_memory_topic_time = time_result.get("memory_topic_time")

            # ========== 第五步：更新状态 ==========
            schedule.start_time = start_time
            schedule.end_time = end_time
            self.pre_time = end_time
            
            # memory_topic_time 传递逻辑
            if schedule_type == "pre" and result_memory_topic_time:
                schedule.memory_topic_time = result_memory_topic_time
                self.memory_topic_time = result_memory_topic_time
            elif schedule_type == "memory":
                schedule.memory_topic_time = self.memory_topic_time
                self.memory_topic_time = None

            # ========== 第六步：创建 Script 对象并入队 ==========
            # origin_type 由 LocationPlanner 在 Pipeline 中填充
            script = Script(
                schedule=schedule,
                topics=topics,
                stages=stages,
            )
            
            self.script_queue.put(script)
            _log(f"[编剧] 已生成脚本并入队: {scenario_name} ({schedule_type})", "success")
            
            # 调用回调函数记录脚本
            if on_script_generated:
                on_script_generated(script)
            
        except Exception as e:
            _log(f"编剧智能体生成脚本失败: {e}", "warning")
            raise e


# 创建全局实例
other_kwargs = {
    "response_format": {
        "type": "json_object"
    },
}
from miletalk.config import get_agent_model, get_agent_temperature
llm = get_llm(get_agent_model("screenwriter"), temperature=get_agent_temperature("screenwriter"), other_kwargs=other_kwargs)
screenwriter = ScreenwriterAgent(llm)

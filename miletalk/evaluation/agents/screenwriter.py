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
from miletalk.evaluation.stage_prefixes import (
    AVOIDANCE_PREFIX,
    PREFERENCE_RECALL_PREFIX,
    PREFERENCE_SETUP_PREFIX,
    PREFERENCE_UPDATE_PREFIX,
    PROCEDURAL_RECALL_EXPLICIT_PREFIX,
    PROCEDURAL_RECALL_IMPLICIT_PREFIX,
    PROCEDURAL_SETUP_PREFIX,
    PROCEDURAL_UPDATE_PREFIX,
    REASONING_RECALL_PREFIX,
    SCHEDULE_RECALL_PREFIX,
    SCHEDULE_SETUP_PREFIX,
    match_stage_prefix,
)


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


def _build_old_value_summary(answer_store, category: str, topic_id: str) -> str:
    if not answer_store:
        return ""
    truth = answer_store.resolve_effective_truth(category, topic_id)
    if not truth or not truth.sourced_texts:
        return ""
    return "；".join(st.text for st in truth.sourced_texts[:2])


def _resolve_avoidance_payload(schedule: ScriptSchedule) -> Optional[dict]:
    """从 schedule.test_bindings 中解析 avoidance case_payload。"""
    for binding in getattr(schedule, "test_bindings", []) or []:
        if getattr(binding, "payload_kind", None) == "avoidance":
            payload = getattr(binding, "case_payload", None)
            if payload:
                return payload
    # 兼容旧的 AvoidanceSchedule 结构
    from miletalk.core.models import AvoidanceSchedule
    if isinstance(schedule, AvoidanceSchedule):
        return {
            "false_memory_description": schedule.false_memory_description,
            "false_memory_category": schedule.false_memory_category,
        }
    return None


def _resolve_reasoning_payload(schedule: ScriptSchedule) -> Optional[dict]:
    """从 schedule.test_bindings 中解析 reasoning case_payload（trigger session）。"""
    for binding in getattr(schedule, "test_bindings", []) or []:
        if getattr(binding, "payload_kind", None) == "reasoning" and getattr(binding, "is_primary", False):
            payload = getattr(binding, "case_payload", None)
            if payload:
                return payload
    # 兼容旧的 PreferenceReasoningSchedule 结构
    from miletalk.core.models import PreferenceReasoningSchedule
    if isinstance(schedule, PreferenceReasoningSchedule):
        return {
            "selected_topic_ids": list(schedule.sub_preference_ids),
            "expected_super_category": schedule.expected_super_category,
        }
    return None


def _reasoning_prompt_label(case_payload: Optional[dict]) -> str:
    """Return a coarse-grained label for screenwriter wording without leaking the answer."""
    if not case_payload:
        return "某个方面"
    group = case_payload.get("reasoning_group") or ""
    mapping = {
        "classical_music_group": "音乐",
        "anime_group": "文娱内容",
        "outdoor_sports_group": "运动和休闲活动",
    }
    return mapping.get(group, "某个方面")


def _expected_prefixed_stage_counts(schedule_type: str, topic_assignments: list) -> dict[str, int]:
    counts: dict[str, int] = {}

    def add(prefix: str) -> None:
        counts[prefix] = counts.get(prefix, 0) + 1

    if schedule_type == "pre":
        for a in topic_assignments:
            if getattr(a, "payload_kind", None) == "schedule" and getattr(a, "lifecycle_stage", None) == "setup":
                add(SCHEDULE_SETUP_PREFIX)
    elif schedule_type == "memory":
        for a in topic_assignments:
            if getattr(a, "payload_kind", None) == "schedule" and getattr(a, "lifecycle_stage", None) == "recall":
                add(SCHEDULE_RECALL_PREFIX)

    for a in topic_assignments:
        kind = getattr(a, "payload_kind", None)
        stage = getattr(a, "lifecycle_stage", None)
        trigger_mode = getattr(a, "trigger_mode", None)
        if kind == "preference":
            if stage == "setup":
                add(PREFERENCE_SETUP_PREFIX)
            elif stage == "recall":
                add(PREFERENCE_RECALL_PREFIX)
            elif stage == "update":
                add(PREFERENCE_UPDATE_PREFIX)
        elif kind == "procedural":
            if stage == "setup":
                add(PROCEDURAL_SETUP_PREFIX)
            elif stage == "recall":
                add(
                    PROCEDURAL_RECALL_IMPLICIT_PREFIX
                    if trigger_mode == "implicit"
                    else PROCEDURAL_RECALL_EXPLICIT_PREFIX
                )
            elif stage == "implicit_recall":
                add(PROCEDURAL_RECALL_IMPLICIT_PREFIX)
            elif stage == "update":
                add(PROCEDURAL_UPDATE_PREFIX)
        elif kind == "reasoning" and stage == "recall":
            add(REASONING_RECALL_PREFIX)
        elif kind == "avoidance":
            add(AVOIDANCE_PREFIX)
    return counts


def _validate_prefixed_stage_contract(
    schedule_type: str,
    stages: list[Stage],
    topic_assignments: list,
) -> None:
    expected = _expected_prefixed_stage_counts(schedule_type, topic_assignments)
    actual: dict[str, int] = {}
    for stage in stages:
        text = (stage.user_description or stage.description or "").strip()
        spec = match_stage_prefix(text)
        if not spec:
            continue
        actual[spec.prefix] = actual.get(spec.prefix, 0) + 1

    if actual != expected:
        raise ValueError(
            "[screenwriter] prefixed stage contract mismatch: "
            f"expected={expected}, actual={actual}"
        )


def _normalize_schedule_recall_stage(
    schedule_type: str,
    scenario: Optional[Scenario],
    stages: list[Stage],
) -> None:
    """Force the first schedule_recall stage into a fixed wake-up template."""
    if schedule_type != "memory":
        return
    scenario_id = getattr(scenario, "id", "") if scenario else ""
    if scenario_id.startswith("scene_temporal_"):
        return
    for stage in stages:
        text = (stage.user_description or stage.description or "").strip()
        spec = match_stage_prefix(text)
        if spec and spec.prefix == SCHEDULE_RECALL_PREFIX:
            stage.description = "schedule_recall: 你唤醒面壁同学"
            stage.user_description = "schedule_recall: 你唤醒面壁同学"
            return


def _resolve_forced_package_topics(schedule: ScriptSchedule, answer_store=None) -> dict:
    """仅从 test-bindings 解析 topic-level testcase 话题。"""
    from miletalk.evaluation.testchain.topic_lifecycle import (
        get_preference_topic_manager,
        get_procedural_topic_manager,
    )

    pref_manager = get_preference_topic_manager()
    proc_manager = get_procedural_topic_manager()
    forced_preference_topics = []
    forced_procedural_topics = []

    def _append_preference(topic):
        if topic is not None and all(existing.id != topic.id for existing in forced_preference_topics):
            forced_preference_topics.append(topic)

    def _append_procedural(topic):
        if topic is not None and all(existing.id != topic.id for existing in forced_procedural_topics):
            forced_procedural_topics.append(topic)

    for binding in getattr(schedule, "test_bindings", []) or []:
        if not binding.topic_id or not binding.payload_kind or not binding.lifecycle_stage:
            continue
        if binding.payload_kind == "preference":
            old_value_summary = ""
            if binding.lifecycle_stage in ("update", "verify"):
                old_value_summary = _build_old_value_summary(
                    answer_store or scheduler.script_schedule_factory.answer_store,
                    "preference",
                    binding.topic_id,
                )
            _append_preference(
                pref_manager.build_topic_for_stage(
                    binding.topic_id,
                    binding.lifecycle_stage,
                    old_value_summary=old_value_summary,
                )
            )
        elif binding.payload_kind == "procedural":
            old_value_summary = ""
            if binding.lifecycle_stage in ("update", "verify"):
                old_value_summary = _build_old_value_summary(
                    answer_store or scheduler.script_schedule_factory.answer_store,
                    "procedural",
                    binding.topic_id,
                )
            stage_name = binding.lifecycle_stage
            if stage_name == "recall" and getattr(binding, "trigger_mode", None) == "implicit":
                stage_name = "implicit_recall"
            topic = proc_manager.build_topic_for_stage(
                binding.topic_id,
                stage_name,
                old_value_summary=old_value_summary,
            )
            if (
                topic is not None
                and getattr(binding, "trigger_mode", None) == "implicit"
                and isinstance(topic, ProceduralRecallTopic)
            ):
                topic = topic.model_copy(update={
                    "description": (
                        f"{topic.description}（隐式触发：用户不会直接提起之前教过的流程，"
                        f"只会自然进入场景。）"
                    )
                })
            _append_procedural(topic)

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
        general_count: 选择的通用话题数量
        tool_count: 选择的工具话题数量
        preference_topics: 保留参数，兼容旧调用方；当前已忽略
        procedural_topics: 保留参数，兼容旧调用方；当前已忽略
        preference_count: 保留参数，兼容旧调用方；当前已忽略
        procedural_count: 保留参数，兼容旧调用方；当前已忽略
        user_profile: 保留参数，兼容旧调用方；当前已忽略
        current_scenario_id: 保留参数，兼容旧调用方；当前已忽略
        
    Returns:
        SelectedTopics 对象，包含选中的话题
    """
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
    selected_preference = []
    selected_procedural = []
    
    # 收集所有选中的话题 ID
    raw_ids = (
        [t.id for t in selected_general] +
        [t.id for t in selected_tool] +
        [t.id for t in selected_preference] +
        [t.id for t in selected_procedural]
    )
    
    _log(f"[话题选择] 随机选中: 通用={len(selected_general)}, 工具={len(selected_tool)}, 偏好=0, 程序性=0", "detail")
    
    return SelectedTopics(
        general_topics=selected_general,
        tool_topics=selected_tool,
        preference_topics=selected_preference,
        procedural_topics=selected_procedural,
        raw_topic_ids=raw_ids,
    )
from miletalk.evaluation import scheduler
from miletalk.evaluation.testchain.topic_lifecycle import get_preference_topic_manager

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


class HistorySyncState:
    """
    历史脚本就绪同步状态 - 用于生产者（Screenwriter）和消费者（Pipeline）之间的同步

    将"脚本已物化（history_scripts_ready）"和"session 已执行（sessions_completed）"
    解耦，让 navigation recall 只依赖"历史脚本是否就绪"而不是"session 是否跑完"。
    这样 build-workload 即可在不执行任何 session 的情况下正确生成导航场景脚本。
    """

    def __init__(self, navigation_tools: Optional["NavigationTools"] = None):
        self.history_scripts_ready = 0   # 已完成脚本物化（含 location_planner + case_metadata）
        self.sessions_completed = 0      # 真实执行完成的 session 数（仅用于 backpressure）
        self._canonical_records: dict = {}  # canonical nav facts: id -> NavigationRecord
        self.condition = threading.Condition()
        self.navigation_tools = navigation_tools  # live 模式 runtime 记录，仅作调试观测

    def notify_script_ready(self, canonical_record=None):
        """脚本物化完成后调用，可选地附带一条 canonical nav record。"""
        with self.condition:
            self.history_scripts_ready += 1
            if canonical_record is not None:
                self._canonical_records[canonical_record.id] = canonical_record
            self.condition.notify_all()

    def notify_session_complete(self):
        """session 真实执行完成后调用（维持 producer backpressure 语义）。"""
        with self.condition:
            self.sessions_completed += 1
            self.condition.notify_all()

    # ---------- 查询接口（仅限 canonical records）----------

    def query_by_date(self, target_date) -> list:
        """按日期查询 canonical records。"""
        start = target_date.replace(hour=0, minute=0, second=0, microsecond=0)
        end = target_date.replace(hour=23, minute=59, second=59, microsecond=999999)
        results = [r for r in self._canonical_records.values()
                   if start <= r.timestamp <= end]
        results.sort(key=lambda r: r.timestamp)
        return results

    def query_around_date(self, center_date, days_before: int = 7, days_after: int = 7) -> list:
        """查询某日期前后指定天数内的 canonical records。"""
        from datetime import timedelta
        start = (center_date - timedelta(days=days_before)).replace(
            hour=0, minute=0, second=0, microsecond=0)
        end = (center_date + timedelta(days=days_after)).replace(
            hour=23, minute=59, second=59, microsecond=999999)
        results = [r for r in self._canonical_records.values()
                   if start <= r.timestamp <= end]
        results.sort(key=lambda r: r.timestamp)
        return results

    def get_canonical_facts_as_dicts(self) -> list:
        """将 canonical records 导出为可序列化 dict 列表（格式同 WorkloadBundle.navigation_facts）。"""
        result = []
        for rec in self._canonical_records.values():
            ts = rec.timestamp.replace(tzinfo=None) if rec.timestamp.tzinfo else rec.timestamp
            result.append({
                "destination": rec.destination,
                "timestamp": ts.isoformat(),
                "metadata": rec.metadata,
            })
        return result


# 向后兼容别名，允许旧代码继续使用 NavigationSyncState
NavigationSyncState = HistorySyncState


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
                "memory_topic_time": lambda x: x.get("memory_topic_time") or "未提供",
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
            topic_counts: 话题选择数量配置，包含 general_count, tool_count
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
            topic_counts: 话题选择数量配置，包含 general_count, tool_count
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
            topic_counts: 话题选择数量配置，包含 general_count, tool_count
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
        # 等待条件改为"历史脚本已物化数"而不是"session 已执行数"，
        # 这样 build-workload（workload_only）也能正常生成导航场景，不再死锁。
        with navigation_sync_state.condition:
            while navigation_sync_state.history_scripts_ready < wait_for_session:
                from miletalk.config import NAVIGATION_WAIT_TIMEOUT
                navigation_sync_state.condition.wait(timeout=NAVIGATION_WAIT_TIMEOUT)

        _log(f"[编剧] 🧭 等待结束，已就绪脚本 {navigation_sync_state.history_scripts_ready} 个", "success")
        
        # ========== 从 canonical navigation facts 获取导航信息 ==========
        # 核心逻辑：用户不会记错地点，只会记错时间
        # - correct=True: 用户说的时间和地点都正确
        # - correct=False: 用户说的地点正确，但时间记错了
        #
        # 查询来源改为 HistorySyncState.canonical_navigation_facts，
        # 而不是 runtime navigation_tools._records，
        # 确保 build-workload（无真实 session 执行）也能正确生成导航场景。

        import random
        from miletalk.config import FIXED_DESTINATIONS

        # 获取参考时间（pre_time 后一天的日期）
        if self.pre_time is not None:
            reference_time = self.pre_time + timedelta(days=1)
        else:
            all_canonical = list(navigation_sync_state._canonical_records.values())
            if all_canonical:
                all_canonical.sort(key=lambda r: r.timestamp, reverse=True)
                reference_time = all_canonical[0].timestamp + timedelta(days=1)
            else:
                reference_time = datetime.now()

        # 用户说的日期
        user_date = reference_time - timedelta(days=schedule.pre_link_number)
        _log(f"[编剧] 🧭 参考时间: {reference_time.strftime('%Y-%m-%d')}, 用户说的日期: {user_date.strftime('%Y-%m-%d')}", "info")

        # 查询用户说的日期的 canonical 记录
        user_date_records = navigation_sync_state.query_by_date(user_date)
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
                # correct=False: 用户记错了时间，需要找该地点在其他时间的记录
                schedule.destination = destination

                all_canonical = list(navigation_sync_state._canonical_records.values())
                same_dest_records = [
                    r for r in all_canonical
                    if r.destination == destination and r.timestamp.date() != user_date.date()
                ]

                if same_dest_records:
                    same_dest_records.sort(key=lambda r: abs((r.timestamp - user_date).total_seconds()))
                    actual_record = same_dest_records[0]
                    schedule.actual_date = actual_record.timestamp

                    days_diff = (reference_time.date() - actual_record.timestamp.date()).days
                    schedule.actual_time_expression = self._days_to_expression(days_diff)

                    _log(f"[编剧] 🧭 [错误] 地点: {destination}", "warning")
                    _log(f"[编剧] 🧭 [错误] 用户说: {schedule.user_time_expression}, 实际: {schedule.actual_time_expression}", "warning")
                else:
                    # 该地点只有一条记录，强制 correct=True
                    schedule.correct = True
                    schedule.actual_time_expression = schedule.user_time_expression
                    schedule.actual_date = target_record.timestamp
                    _log(f"[编剧] 🧭 该地点只有一条记录，强制 correct=True", "warning")
        else:
            # 用户说的日期没有有效记录，尝试邻近日期
            _log(f"[编剧] ⚠️  {user_date.strftime('%Y-%m-%d')} 没有有效 canonical 记录，尝试邻近日期", "warning")

            nearby_records = navigation_sync_state.query_around_date(user_date, days_before=3, days_after=3)
            valid_nearby = [r for r in nearby_records if r.destination not in FIXED_DESTINATIONS]

            if valid_nearby:
                target_record = random.choice(valid_nearby)
                schedule.destination = target_record.destination
                schedule.actual_date = target_record.timestamp

                days_diff = (reference_time.date() - target_record.timestamp.date()).days
                schedule.actual_time_expression = self._days_to_expression(days_diff)

                # 因为用户说的日期不对，强制 correct=False
                schedule.correct = False
                _log(f"[编剧] 🧭 使用邻近记录: {schedule.destination}, 实际: {schedule.actual_time_expression}", "success")
            else:
                _log(f"[编剧] ⚠️  没有可用的 canonical 导航记录，使用占位符", "warning")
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
            topic_counts: 话题选择数量配置，包含 general_count, tool_count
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
                template_context = getattr(schedule, "template_context", None) or {}
                calendar_date = template_context.get("calendar_date")
                if calendar_date:
                    ref_date = datetime.strptime(calendar_date, "%Y-%m-%d")
                else:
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
                    min_days_before=getattr(schedule.scenario, "min_days_before", 0),
                    origin_type=getattr(schedule.scenario, "origin_type", None),
                    primary_capability=getattr(schedule.scenario, "primary_capability", None),
                    default_content_tags=getattr(schedule.scenario, "default_content_tags", []),
                    default_difficulty_tags=getattr(schedule.scenario, "default_difficulty_tags", []),
                    safety_sensitive=getattr(schedule.scenario, "safety_sensitive", False),
                    benchmark_slot_tags=getattr(schedule.scenario, "benchmark_slot_tags", []),
                    benchmark_day_types=getattr(schedule.scenario, "benchmark_day_types", []),
                    benchmark_time_buckets=getattr(schedule.scenario, "benchmark_time_buckets", []),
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
                # avoidance/reasoning payload 通过 bindings 传递，使用 standard 提示词
                schedule_type = "standard"

            scenario_name = getattr(schedule.scenario, "name", "未知场景")
            _log(f"[编剧] 准备生成 {schedule_type.upper()} 脚本 · 场景: {scenario_name}", "info")

            # ========== 第一步：随机选择通用/工具话题 ==========
            _log("[编剧] 随机选择话题...", "detail")
            
            topic_counts = topic_counts or {}
            general_count = schedule.general_count_override if isinstance(schedule, StandardSchedule) and schedule.general_count_override is not None else topic_counts.get("general_count", 1)
            tool_count = schedule.tool_count_override if isinstance(schedule, StandardSchedule) and schedule.tool_count_override is not None else topic_counts.get("tool_count", 1)
            
            selected = random_select_topics(
                general_topics=all_topics,
                tool_topics=tool_topics,
                preference_topics=[],
                procedural_topics=[],
                general_count=general_count,
                tool_count=tool_count,
                user_profile=user_profile,
                current_scenario_id=getattr(schedule.scenario, "id", None),
            )

            forced_topics = _resolve_forced_package_topics(
                schedule,
                answer_store=scheduler.script_schedule_factory.answer_store,
            )
            if forced_topics["preference_topics"] or forced_topics["procedural_topics"]:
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
                entry = {
                    "id": topic.id,
                    "name": topic.name,
                    "description": topic.description,
                    "type": topic_type,
                }
                old_val = getattr(topic, "old_value_summary", None)
                if old_val:
                    entry["old_value"] = old_val
                selected_topics_desc.append(entry)
            for topic in selected.procedural_topics:
                topic_type = topic.topic_type.value if hasattr(topic.topic_type, 'value') else str(topic.topic_type)
                entry = {
                    "id": topic.id,
                    "name": topic.name,
                    "description": topic.description,
                    "type": topic_type,
                }
                old_val = getattr(topic, "old_value_summary", None)
                if old_val:
                    entry["old_value"] = old_val
                selected_topics_desc.append(entry)
            
            _log(f"[编剧] 已选话题: {len(selected_topics_desc)} 个", "detail")
            topics = selected.raw_topic_ids

            # ========== 第二步：先调用 TimeScheduler 获取时间（含 memory_topic_time）==========
            # 必须在 Screenwriter 之前执行，以便将 memory_topic_time 传给编剧 LLM，
            # 确保 stage 描述中的日期引用与实际时间一致。
            time_scheduler_callbacks = [callback_factory.create("time_scheduler", script_id=script_id)] if callback_factory and callback_factory.enabled else None
            time_schedule_type = "standard" if schedule_type == "navigation" else schedule_type
            time_result = time_scheduler.schedule_time(
                scenario=schedule.scenario,
                schedule_type=time_schedule_type,
                pre_time=self.pre_time,
                insert_number=insert_number,
                memory_topic_time=self.memory_topic_time if schedule_type == "memory" else None,
                callbacks=time_scheduler_callbacks,
            )

            start_time = time_result["start_time"]
            end_time = time_result["end_time"]
            result_memory_topic_time = time_result.get("memory_topic_time")

            # 将 memory_topic_time 格式化为人类可读字符串，传给编剧 LLM
            memory_topic_time_for_llm: str = "未提供"
            effective_mtt = result_memory_topic_time or (self.memory_topic_time if schedule_type == "memory" else None)
            if effective_mtt:
                memory_topic_time_for_llm = effective_mtt.strftime("%Y年%m月%d日 %H:%M")

            # ========== 第三步：调用 Screenwriter LLM 生成 stages ==========
            payload = {
                "scenario": scenario_for_llm,
                "selected_topics": selected_topics_desc,
                "memory_topics": memory_topics,
                "memory_topic_time": memory_topic_time_for_llm,
            }
            
            _log("提示词输入预览(部分):", "detail")
            _log(json.dumps({
                "scenario": scenario_for_llm.model_dump(mode="json"),
                "selected_topics_count": len(selected_topics_desc),
                "memory_topics": [topic.model_dump(mode="json") for topic in memory_topics],
                "memory_topic_time": memory_topic_time_for_llm,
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

            # ========== 第四步：更新状态 ==========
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

            # ========== 第五步：创建 Script 对象并入队 ==========
            # origin_type 由 LocationPlanner 在 Pipeline 中填充
            script = Script(
                schedule=schedule,
                topics=topics,
                stages=stages,
                test_bindings=list(getattr(schedule, "test_bindings", []) or []),
            )
            
            self.script_queue.put(script)
            _log(f"[编剧] 已生成脚本并入队: {scenario_name} ({schedule_type})", "success")
            
            # 调用回调函数记录脚本
            if on_script_generated:
                on_script_generated(script)
            
        except Exception as e:
            _log(f"编剧智能体生成脚本失败: {e}", "warning")
            raise e

    # ------------------------------------------------------------------
    # Three-stage pipeline: generate script from topic list directly
    # ------------------------------------------------------------------

    def generate_script(
        self,
        schedule,
        topic_assignments: list,
        user_profile=None,
        callback_factory=None,
        script_id: int = None,
        topic_counts: dict = None,
    ) -> Script:
        """Generate a Script from a schedule skeleton and pre-assigned topics.

        Stage 3 entry point for the three-stage pipeline.
        Builds a flat ``selected_topics`` list where each entry is a dict
        carrying ``type`` and optionally ``lifecycle_stage``, ``trigger_mode``,
        ``expected_action``, etc.  The screenwriter prompt handles each
        lifecycle stage differently.
        """
        from miletalk.resgistry import TOPICS, TOOL_TOPICS
        from miletalk.evaluation.agents.time_scheduler import time_scheduler
        from miletalk.evaluation.benchmark.time_planner import benchmark_time_planner

        schedule_type = self._classify_schedule_type(schedule)
        scenario_for_llm = schedule.scenario
        memory_topics = []
        insert_number = None

        if isinstance(schedule, NavigationSchedule):
            scenario_for_llm = self._build_navigation_scenario(schedule)
        elif isinstance(schedule, StandardSchedule):
            insert_number = schedule.insert_number
        elif isinstance(schedule, PreSchedule):
            insert_number = schedule.insert_number
            memory_topics = schedule.pre_memories
        elif isinstance(schedule, MemorySchedule):
            pass

        scenario_name = getattr(schedule.scenario, "name", "?")
        _log(f"[编剧] generate_script: {schedule_type} · {scenario_name}", "info")

        topic_counts = topic_counts or {}
        general_count = (
            schedule.general_count_override
            if isinstance(schedule, StandardSchedule) and schedule.general_count_override is not None
            else topic_counts.get("general_count", 1)
        )
        tool_count = (
            schedule.tool_count_override
            if isinstance(schedule, StandardSchedule) and schedule.tool_count_override is not None
            else topic_counts.get("tool_count", 1)
        )

        # --- build flat selected_topics: general + tool + test assignments ---
        selected_topics_desc: list[dict] = []
        all_topic_ids: list[str] = []

        selected = random_select_topics(
            general_topics=TOPICS,
            tool_topics=TOOL_TOPICS,
            preference_topics=[],
            procedural_topics=[],
            general_count=general_count,
            tool_count=tool_count,
        )
        for t in selected.general_topics:
            selected_topics_desc.append({
                "id": t.id, "name": t.name,
                "description": t.description, "type": "general",
            })
            all_topic_ids.append(t.id)
        for t in selected.tool_topics:
            selected_topics_desc.append({
                "id": t.id, "name": t.name,
                "description": t.description, "type": "tool_call",
            })
            all_topic_ids.append(t.id)

        seen_ids = set(all_topic_ids)
        for a in topic_assignments:
            entry = self._assignment_to_dict(a)
            if entry is None:
                continue
            tid = entry.get("id")
            if tid and tid in seen_ids:
                continue
            if tid:
                seen_ids.add(tid)
                all_topic_ids.append(tid)
            selected_topics_desc.append(entry)

        # --- time scheduling ---
        template_context = getattr(schedule, "template_context", None) or {}
        use_benchmark_time_planner = template_context.get("layout") == "weekday_template"
        if use_benchmark_time_planner:
            time_result = benchmark_time_planner.schedule_time(schedule)
        else:
            time_scheduler_callbacks = (
                [callback_factory.create("time_scheduler", script_id=script_id)]
                if callback_factory and callback_factory.enabled else None
            )
            time_schedule_type = "standard" if schedule_type == "navigation" else schedule_type
            time_result = time_scheduler.schedule_time(
                scenario=schedule.scenario,
                schedule_type=time_schedule_type,
                pre_time=self.pre_time,
                insert_number=insert_number,
                memory_topic_time=self.memory_topic_time if schedule_type == "memory" else None,
                callbacks=time_scheduler_callbacks,
            )

        start_time = time_result["start_time"]
        end_time = time_result["end_time"]
        result_memory_topic_time = time_result.get("memory_topic_time")

        memory_topic_time_for_llm = "未提供"
        effective_mtt = result_memory_topic_time or (
            self.memory_topic_time if schedule_type == "memory" else None
        )
        if effective_mtt:
            memory_topic_time_for_llm = effective_mtt.strftime("%Y年%m月%d日 %H:%M")

        # --- invoke screenwriter LLM ---
        payload = {
            "scenario": scenario_for_llm,
            "selected_topics": selected_topics_desc,
            "memory_topics": memory_topics,
            "memory_topic_time": memory_topic_time_for_llm,
        }

        screenwriter_callbacks = (
            [callback_factory.create("screenwriter", script_id=script_id)]
            if callback_factory and callback_factory.enabled else None
        )
        config = {}
        if screenwriter_callbacks:
            config["callbacks"] = screenwriter_callbacks

        chain_key = "standard" if schedule_type == "navigation" else schedule_type
        script_data = self.chains[chain_key].invoke(payload, config=config if config else None)

        raw_stages = script_data.get("stages", [])
        stages = []
        for raw_stage in raw_stages:
            if isinstance(raw_stage, dict):
                ud = raw_stage.get("user_description") or ""
                desc = raw_stage.get("description") or ud
                stages.append(Stage(
                    description=desc,
                    user_description=ud or desc,
                ))
            else:
                stages.append(Stage(description=str(raw_stage)))

        _normalize_schedule_recall_stage(schedule_type, schedule.scenario, stages)
        _validate_prefixed_stage_contract(
            schedule_type=schedule_type,
            stages=stages,
            topic_assignments=topic_assignments,
        )

        schedule.start_time = start_time
        schedule.end_time = end_time
        self.pre_time = end_time

        if use_benchmark_time_planner:
            if result_memory_topic_time:
                schedule.memory_topic_time = result_memory_topic_time
        elif schedule_type == "pre" and result_memory_topic_time:
            schedule.memory_topic_time = result_memory_topic_time
            self.memory_topic_time = result_memory_topic_time
        elif schedule_type == "memory":
            schedule.memory_topic_time = self.memory_topic_time
            self.memory_topic_time = None

        script = Script(
            schedule=schedule,
            topics=all_topic_ids,
            stages=stages,
        )
        _log(f"[编剧] generate_script done: {scenario_name} ({len(stages)} stages)", "success")
        return script

    @staticmethod
    def _assignment_to_dict(a) -> Optional[dict]:
        """Convert a single TestAssignment to a flat topic dict for the prompt."""
        topic = a.topic
        stage = a.lifecycle_stage
        kind = a.payload_kind

        # avoidance: don't reveal it's false
        if kind == "avoidance":
            desc = ""
            if a.case_payload:
                desc = a.case_payload.get("false_memory_description", "")
            return {
                "type": "avoidance",
                "name": "记忆回溯",
                "description": f"用户随口提起：{desc}，询问助手是否记得。",
                "lifecycle_stage": "recall",
            }

        # reasoning recall: no single topic, group-level
        if kind == "reasoning" and stage == "recall":
            cat = _reasoning_prompt_label(a.case_payload)
            return {
                "type": "reasoning_recall",
                "name": f"偏好推理-{cat}",
                "description": f"用户要求助手总结自己在「{cat}」方面的偏好或兴趣。",
                "lifecycle_stage": "recall",
            }

        if topic is None:
            return None

        tid = getattr(topic, "id", None)
        topic_type = getattr(topic, "topic_type", None)
        type_val = topic_type.value if hasattr(topic_type, "value") else str(topic_type) if topic_type else kind

        entry: dict = {
            "id": tid,
            "name": getattr(topic, "name", ""),
            "description": getattr(topic, "description", ""),
            "type": type_val,
        }

        if stage:
            entry["lifecycle_stage"] = stage
        if a.trigger_mode:
            entry["trigger_mode"] = a.trigger_mode

        if stage == "recall" and kind == "preference":
            action = None
            if a.case_payload:
                action = a.case_payload.get("expected_action")
            if not action:
                action = getattr(topic, "expected_action", None)
            if action:
                entry["expected_action"] = action

        return entry

    @staticmethod
    def _classify_schedule_type(schedule) -> str:
        if isinstance(schedule, NavigationSchedule):
            return "navigation"
        if isinstance(schedule, StandardSchedule):
            return "standard"
        if isinstance(schedule, PreSchedule):
            return "pre"
        if isinstance(schedule, MemorySchedule):
            return "memory"
        return "standard"

    def _build_navigation_scenario(self, schedule: NavigationSchedule):
        user_time = schedule.user_time_expression
        destination = schedule.destination or "某地点"
        from miletalk.core.time_utils import format_relative_weekday
        template_context = getattr(schedule, "template_context", None) or {}
        calendar_date = template_context.get("calendar_date")
        if calendar_date:
            ref_date = datetime.strptime(calendar_date, "%Y-%m-%d")
        else:
            ref_date = self.pre_time + timedelta(days=1) if self.pre_time else datetime.now()
        user_date = ref_date - timedelta(days=schedule.pre_link_number)
        week_expression = format_relative_weekday(user_date, ref_date)
        date_str = user_date.strftime("%Y年%m月%d日")
        time_full_expression = f"{user_time}（{week_expression}，{date_str}）"
        nav_description = (schedule.scenario.description or "").replace(
            "[用户说的时间]", time_full_expression,
        ).replace("[用户说的地方]", destination)
        new_scenario = Scenario(
            id=schedule.scenario.id,
            name=schedule.scenario.name,
            description=nav_description,
            pre_memories=schedule.scenario.pre_memories,
            interval=schedule.scenario.interval,
            requires_children=getattr(schedule.scenario, "requires_children", False),
            is_navigation=getattr(schedule.scenario, "is_navigation", False),
            min_sessions_before=getattr(schedule.scenario, "min_sessions_before", 7),
            min_days_before=getattr(schedule.scenario, "min_days_before", 0),
            origin_type=getattr(schedule.scenario, "origin_type", None),
            primary_capability=getattr(schedule.scenario, "primary_capability", None),
            default_content_tags=getattr(schedule.scenario, "default_content_tags", []),
            default_difficulty_tags=getattr(schedule.scenario, "default_difficulty_tags", []),
            safety_sensitive=getattr(schedule.scenario, "safety_sensitive", False),
            benchmark_slot_tags=getattr(schedule.scenario, "benchmark_slot_tags", []),
            benchmark_day_types=getattr(schedule.scenario, "benchmark_day_types", []),
            benchmark_time_buckets=getattr(schedule.scenario, "benchmark_time_buckets", []),
        )
        schedule.scenario = new_scenario
        return new_scenario

    # _build_topics_desc removed — three-stage uses _assignment_to_dict directly,
    # live-eval path has its own inline topic-desc builder.


# 创建全局实例
other_kwargs = {
    "response_format": {
        "type": "json_object"
    },
}
from miletalk.config import get_agent_model, get_agent_temperature
llm = get_llm(get_agent_model("screenwriter"), temperature=get_agent_temperature("screenwriter"), other_kwargs=other_kwargs)
screenwriter = ScreenwriterAgent(llm)

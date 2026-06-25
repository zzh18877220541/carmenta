# src/agents/screenwriter.py
"""
编剧智能体 - 负责生成场景脚本

重构后的流程：
1. 随机选择话题
2. 编剧根据已选话题生成对话阶段（stages）
3. 时间调度器填充时间
"""
from __future__ import annotations
from typing import List, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass
import json
import random

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

# 导入配置和模型
from miletalk.configs import (
    get_prompts_dir, colorize, get_verbose_scheduler
)
from miletalk.llm import get_llm, load_prompt_with_kvcache
from miletalk.core.models import (
    Scenario, ScriptSchedule, Script, Stage,
    GeneralTopic, ToolCallTopic, PreSchedule, MemorySchedule, StandardSchedule,
    NavigationSchedule, PreferenceTopic, ProceduralTopic, UserProfile,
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
    preference_topics: List[PreferenceTopic]
    procedural_topics: List[ProceduralTopic]
    raw_topic_ids: List[str]


def _resolve_avoidance_payload(schedule: ScriptSchedule) -> Optional[dict]:
    """从运行时 test-binding registry 解析 avoidance case_payload。"""
    from miletalk.evaluation.testchain.resolver import get_schedule_test_bindings_for_schedule

    for binding in get_schedule_test_bindings_for_schedule(schedule):
        if getattr(binding, "payload_kind", None) == "avoidance":
            payload = getattr(binding, "case_payload", None)
            if payload:
                return payload
    return None


def _resolve_reasoning_payload(schedule: ScriptSchedule) -> Optional[dict]:
    """从运行时 test-binding registry 解析 reasoning case_payload（trigger session）。"""
    from miletalk.evaluation.testchain.resolver import get_schedule_test_bindings_for_schedule

    for binding in get_schedule_test_bindings_for_schedule(schedule):
        if getattr(binding, "payload_kind", None) == "reasoning" and getattr(binding, "is_primary", False):
            payload = getattr(binding, "case_payload", None)
            if payload:
                return payload
    return None


def _reasoning_prompt_label(case_payload: Optional[dict]) -> str:
    """Return a coarse-grained label for screenwriter wording without leaking the answer."""
    if not case_payload:
        return "a certain interest"
    domain_name = case_payload.get("domain_name") or ""
    if domain_name:
        return domain_name
    group = case_payload.get("reasoning_group") or ""
    mapping = {
        "classical_music_group": "music",
        "anime_group": "entertainment content",
        "outdoor_sports_group": "sports and leisure activities",
    }
    return mapping.get(group, "a certain interest")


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
        assignment_summary = [
            f"({getattr(a, 'payload_kind', '?')}/{getattr(a, 'lifecycle_stage', '?')}"
            f"/trigger={getattr(a, 'trigger_mode', None)})"
            for a in topic_assignments
        ]
        raise ValueError(
            f"[screenwriter] prefixed stage contract mismatch "
            f"(schedule_type={schedule_type!r}, assignments={assignment_summary}): "
            f"expected={expected}, actual={actual}"
        )


def _normalize_schedule_recall_stage(
    schedule_type: str,
    scenario: Optional[Scenario],
    stages: list[Stage],
) -> None:
    """Force standard memory recalls into a fixed wake-up template.

    Temporal conflict scenes keep their prefixed conflict statement intact,
    because the exact overlapping event wording is part of the test stimulus.
    """
    if schedule_type != "memory":
        return
    scenario_id = getattr(scenario, "id", "") if scenario else ""
    if scenario_id.startswith("scene_temporal_"):
        return
    for stage in stages:
        text = (stage.user_description or stage.description or "").strip()
        spec = match_stage_prefix(text)
        if spec and spec.prefix == SCHEDULE_RECALL_PREFIX:
            stage.description = "schedule_recall: You wake up Mibi"
            stage.user_description = "schedule_recall: You wake up Mibi"
            return


def render_schedule_setup_stage(
    schedule: ScriptSchedule,
    stages: list[Stage],
    user_profile: Optional[UserProfile] = None,
) -> None:
    """规则化逐字渲染 schedule_setup stage 的 description。

    schedule_setup 承载真值（事实焊在话里），其台词必须由 canonical 逐字渲染，
    而非由 LLM 即兴生成模糊的"帮你记录"。canonical（医院名/科室/预约号）已由
    scheduler 在 pre/memory 配对时写入 schedule.template_context，appointment
    时间同源，二者保证 setup/recall 共享同一真值。

    无 canonical_slots 时保持原样（no-op），不抛错。
    """
    ctx = getattr(schedule, "template_context", None) or {}
    slots = ctx.get("schedule_canonical_slots")
    if not slots:
        return

    # 复用 compiler 的 city 填充逻辑，保证渲染进剧本的医院名与 answer_spec 一致。
    from miletalk.evaluation.workload_build.answer_compiler import BenchmarkAnswerCompiler

    filled = BenchmarkAnswerCompiler._fill_city_placeholders(dict(slots), user_profile)

    appointment_text = ""
    raw_appointment = ctx.get("appointment_time")
    if raw_appointment:
        try:
            appointment_text = datetime.fromisoformat(raw_appointment).strftime(
                "%Y-%m-%d %H:%M"
            )
        except (ValueError, TypeError):
            appointment_text = ""

    # 逐字拼接 canonical 事实：时间 + 地点 + 标识（科室/预约号）+ 备注。
    facts: list[str] = []
    if appointment_text:
        facts.append(f"at {appointment_text}")
    location = filled.get("location")
    if location:
        facts.append(f"to {location}")
    identifier = filled.get("identifier")
    if identifier:
        facts.append(f"({identifier})")
    note = filled.get("note")
    if note:
        facts.append(f"— {note}")
    if not facts:
        return

    rendered = (
        f"{SCHEDULE_SETUP_PREFIX} You tell Mibi about your upcoming appointment "
        + " ".join(facts)
        + ", and ask it to remind you on the day."
    )

    for stage in stages:
        text = (stage.user_description or stage.description or "").strip()
        spec = match_stage_prefix(text)
        if spec and spec.prefix == SCHEDULE_SETUP_PREFIX:
            stage.description = rendered
            stage.user_description = rendered
            return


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

PROMPTS_DIR = get_prompts_dir("Screenwriter")


def _log(message: str, tone: str = "detail") -> None:
    if get_verbose_scheduler():
        for line in message.splitlines() or [""]:
            print(colorize(line, tone))


class ScreenwriterAgent:
    """
    编剧智能体，负责生成场景脚本
    
    职责：
    - 调用话题选择器选择话题
    - 根据已选话题生成对话流程（stages）
    - 时间填充由 BenchmarkTimePlanner 负责（纯规则）
    """
    
    def __init__(self, llm):
        self.llm = llm
        self.output_parser = JsonOutputParser()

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
                "memory_topic_time": lambda x: x.get("memory_topic_time") or "Not provided",
            }
            | prompt
            | self.llm
            | fix_json_output
            | self.output_parser
        )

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
        from miletalk.registry import TOPICS, TOOL_TOPICS
        from miletalk.evaluation.workload_build.time_planner import benchmark_time_planner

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
        all_topics: list = []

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
            all_topics.append(t)
        for t in selected.tool_topics:
            selected_topics_desc.append({
                "id": t.id, "name": t.name,
                "description": t.description, "type": "tool_call",
            })
            all_topics.append(t)

        seen_ids = {t.id for t in all_topics}
        for a in topic_assignments:
            entry = self._assignment_to_dict(a)
            if entry is None:
                topic = a.topic
                tid = getattr(topic, "id", None)
                if (
                    tid
                    and tid not in seen_ids
                    and topic is not None
                    and getattr(topic, "topic_type", None) is not None
                ):
                    seen_ids.add(tid)
                    all_topics.append(topic)
                continue
            tid = entry.get("id")
            if tid and tid in seen_ids:
                continue
            if tid:
                seen_ids.add(tid)
                if a.topic is not None and getattr(a.topic, "topic_type", None) is not None:
                    all_topics.append(a.topic)
            elif a.topic is not None:
                topic = a.topic
                topic_id = getattr(topic, "id", None)
                if topic_id and topic_id not in seen_ids and getattr(topic, "topic_type", None) is not None:
                    seen_ids.add(topic_id)
                    all_topics.append(topic)
            selected_topics_desc.append(entry)

        # --- time scheduling (pure-rule BenchmarkTimePlanner) ---
        time_result = benchmark_time_planner.schedule_time(schedule)

        start_time = time_result["start_time"]
        end_time = time_result["end_time"]
        result_memory_topic_time = time_result.get("memory_topic_time")

        memory_topic_time_for_llm = "Not provided"
        effective_mtt = result_memory_topic_time
        if effective_mtt:
            memory_topic_time_for_llm = effective_mtt.strftime("%Y-%m-%d %H:%M")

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

        max_contract_retries = 4
        last_error: Optional[ValueError] = None
        stages: list[Stage] = []

        for attempt in range(1 + max_contract_retries):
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
            render_schedule_setup_stage(schedule, stages, user_profile)
            try:
                _validate_prefixed_stage_contract(
                    schedule_type=schedule_type,
                    stages=stages,
                    topic_assignments=topic_assignments,
                )
                last_error = None
                break
            except ValueError as e:
                last_error = e
                if attempt < max_contract_retries:
                    _log(f"[编剧] stage contract mismatch (attempt {attempt+1}), retrying...", "warning")

        if last_error is not None:
            raise last_error

        schedule.start_time = start_time
        schedule.end_time = end_time

        if result_memory_topic_time:
            schedule.memory_topic_time = result_memory_topic_time

        script = Script(
            schedule=schedule,
            topics=all_topics,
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
                "name": f"Preference Reasoning - {cat}",
                "description": f"The user asks the assistant to summarize their preferences or interests in '{cat}'.",
                "lifecycle_stage": "recall",
            }

        # navigation recall is already encoded in the schedule/scenario itself.
        # Do not serialize the NavigationSchedule object into Script.topics.
        if kind == "navigation":
            return None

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
            ref_date = datetime.now()
        user_date = ref_date - timedelta(days=schedule.pre_link_number)
        week_expression = format_relative_weekday(user_date, ref_date)
        date_str = user_date.strftime("%Y-%m-%d")
        time_full_expression = f"{user_time} ({week_expression}, {date_str})"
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
            origin=getattr(schedule.scenario, "origin", None),
            destination=destination,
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
from miletalk.configs import get_agent_model, get_agent_temperature
llm = get_llm(get_agent_model("screenwriter"), temperature=get_agent_temperature("screenwriter"), other_kwargs=other_kwargs)
screenwriter = ScreenwriterAgent(llm)

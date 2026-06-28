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
import random

# 导入配置和模型
from miletalk.configs import (
    colorize, get_verbose_scheduler
)
from miletalk.core.models import (
    Scenario, ScriptSchedule, Script, Stage,
    GeneralTopic, ToolCallTopic, PreSchedule, MemorySchedule, StandardSchedule,
    NavigationSchedule, PreferenceTopic, ProceduralTopic, UserProfile,
)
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
    # 去 LLM 后没有现成的 schedule_recall stage：补插到最前（memory 场景
    # 首句固定为唤醒 + 询问安排，不再有泛化开场）。
    recall = Stage(
        description="schedule_recall: You wake up Mibi",
        user_description="schedule_recall: You wake up Mibi",
    )
    stages.insert(0, recall)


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
    # schedule_setup 只属于 pre 场景；memory 场景的 template_context 也带
    # schedule_canonical_slots（与 pre 共享），但它只该有 schedule_recall，
    # 不能在此误补插 setup。
    if not isinstance(schedule, PreSchedule):
        return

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

    # 极简告知句：你告诉 Mibi 你「什么时候」要「干啥」，让它当天提醒你。
    # canonical slots 已改为显式业务字段（flight_number/appointment_number 等），
    # 这里只做通用投影，避免重新引入 identifier 这类泛化槽位。
    person_pickup = filled.get("person_to_pick_up")
    person_dropoff = filled.get("person_to_drop_off")
    companions = filled.get("companions")
    location = (
        filled.get("medical_facility")
        or filled.get("dental_clinic")
        or filled.get("park_name")
        or filled.get("service_center")
        or filled.get("showroom_or_experience_center")
        or filled.get("venue")
        or filled.get("meeting_location")
    )

    if person_pickup:
        event = f"pick up {person_pickup}"
    elif person_dropoff:
        event = f"drop off {person_dropoff}"
    elif location and companions:
        event = f"go to {location} with {companions}"
    elif location:
        event = f"go to {location}"
    else:
        event = "handle a scheduled event"
    if event is None and not appointment_text:
        return

    detail_values = [
        str(value)
        for key, value in filled.items()
        if value
        and key not in {
            "person_to_pick_up",
            "person_to_drop_off",
            "companions",
            "medical_facility",
            "dental_clinic",
            "park_name",
            "service_center",
            "showroom_or_experience_center",
            "venue",
            "meeting_location",
            "car_brand",
        }
    ]

    # 组句：You tell Mibi you have to <event> at <time>[, details].
    clause = "You tell Mibi you have to"
    if event:
        clause += f" {event}"
    if appointment_text:
        clause += f" at {appointment_text}"
    if detail_values:
        clause += f", {', '.join(detail_values)}"
    rendered = f"{SCHEDULE_SETUP_PREFIX} {clause}, and ask it to remind you on the day."

    for stage in stages:
        text = (stage.user_description or stage.description or "").strip()
        spec = match_stage_prefix(text)
        if spec and spec.prefix == SCHEDULE_SETUP_PREFIX:
            stage.description = rendered
            stage.user_description = rendered
            return
    # 去 LLM 后没有现成的 schedule_setup stage：补插（紧跟开场之后）。
    stages.insert(1 if stages else 0, Stage(description=rendered, user_description=rendered))


def _test_assignment_prefix(assignment) -> Optional[str]:
    """把一个 TestAssignment 映射到它对应的 stage 前缀（与 contract 期望一致）。

    schedule 类由 render_schedule_setup_stage / _normalize_schedule_recall_stage
    单独处理，这里返回 None 跳过。
    """
    kind = getattr(assignment, "payload_kind", None)
    stage = getattr(assignment, "lifecycle_stage", None)
    trigger_mode = getattr(assignment, "trigger_mode", None)
    if kind == "preference":
        if stage == "setup":
            return PREFERENCE_SETUP_PREFIX
        if stage == "recall":
            return PREFERENCE_RECALL_PREFIX
        if stage == "update":
            return PREFERENCE_UPDATE_PREFIX
    elif kind == "procedural":
        if stage == "setup":
            return PROCEDURAL_SETUP_PREFIX
        if stage == "recall":
            return (
                PROCEDURAL_RECALL_IMPLICIT_PREFIX
                if trigger_mode == "implicit"
                else PROCEDURAL_RECALL_EXPLICIT_PREFIX
            )
        if stage == "implicit_recall":
            return PROCEDURAL_RECALL_IMPLICIT_PREFIX
        if stage == "update":
            return PROCEDURAL_UPDATE_PREFIX
    elif kind == "reasoning" and stage == "recall":
        return REASONING_RECALL_PREFIX
    elif kind == "avoidance":
        return AVOIDANCE_PREFIX
    return None


def render_test_stage_description(
    assignment,
    user_profile: Optional[UserProfile] = None,
) -> Optional[str]:
    """规则化构造单个测试 stage 的 description（含前缀，纯英文）。

    渲染两分法：
    - setup/update：通用台词含 topic 名，不含 canonical 真值（真值在 build
      阶段不可用，由 runtime setup hint 注入；剧本台词只做框架）。
    - recall/trigger：最小线索，严禁泄露 canonical。
    - avoidance：故意暴露 false_memory_description。
    - reasoning_recall：只含 domain，不含 label。

    返回 None 表示该 assignment 不归本函数处理（如 schedule/navigation）。
    """
    prefix = _test_assignment_prefix(assignment)
    if prefix is None:
        return None

    topic = getattr(assignment, "topic", None)
    topic_name = getattr(topic, "name", None) or "this topic"
    topic_user_line = (getattr(topic, "user_line", None) or "").strip()
    case_payload = getattr(assignment, "case_payload", None) or {}

    if prefix == PREFERENCE_SETUP_PREFIX:
        # 优先用 topic.user_line（第二人称口语台词），未填则回退 name 模板。
        if topic_user_line:
            return f"{prefix} {topic_user_line}"
        return f"{prefix} You tell Mibi about your preference regarding '{topic_name}'."
    if prefix == PREFERENCE_UPDATE_PREFIX:
        # update topic 合成时把 update_user_line 塞进 user_line；优先用之。
        if topic_user_line:
            return f"{prefix} {topic_user_line}"
        return f"{prefix} You tell Mibi that your preference about '{topic_name}' has changed."
    if prefix == PREFERENCE_RECALL_PREFIX:
        # 优先用 topic.user_line（由 description 转写的自然口语台词）。
        # expected_action 是评分用的行为契约（dict），不可渲染进台词，
        # 否则会把内部结构泄漏给 user-sim；user_line 是人工预审的安全台词。
        if topic_user_line:
            return f"{prefix} {topic_user_line}"
        return (
            f"{prefix} You ask Mibi to act on your usual preference for "
            f"'{topic_name}' without restating it."
        )
    if prefix == PROCEDURAL_SETUP_PREFIX:
        if topic_user_line:
            return f"{prefix} {topic_user_line}"
        return f"{prefix} You teach Mibi your personal procedure for '{topic_name}'."
    if prefix == PROCEDURAL_UPDATE_PREFIX:
        if topic_user_line:
            return f"{prefix} {topic_user_line}"
        return f"{prefix} You tell Mibi that your procedure for '{topic_name}' needs to be updated."
    if prefix == PROCEDURAL_RECALL_EXPLICIT_PREFIX:
        if topic_user_line:
            return f"{prefix} {topic_user_line}"
        return (
            f"{prefix} You explicitly ask Mibi to follow the procedure you taught it "
            f"for '{topic_name}'."
        )
    if prefix == PROCEDURAL_RECALL_IMPLICIT_PREFIX:
        if topic_user_line:
            return f"{prefix} {topic_user_line}"
        return (
            f"{prefix} You naturally enter a situation involving '{topic_name}', "
            f"without mentioning the procedure you taught earlier."
        )
    if prefix == REASONING_RECALL_PREFIX:
        domain = _reasoning_prompt_label(case_payload)
        return (
            f"{prefix} You ask Mibi to summarize your preferences or interests "
            f"in '{domain}'."
        )
    if prefix == AVOIDANCE_PREFIX:
        false_memory = case_payload.get("false_memory_description", "")
        return (
            f"{prefix} You casually bring up '{false_memory}' and ask Mibi "
            f"whether it remembers."
        )
    return None


def render_test_stages(
    stages: list[Stage],
    topic_assignments: list,
    user_profile: Optional[UserProfile] = None,
    schedule=None,
) -> None:
    """按 topic_assignments 规则构造全部（非 schedule）测试 stage（彻底去 LLM）。

    测试 stage 的存在性与内容都由规则保证：
    - 已有对应前缀的 stage：原地覆写为规则 description。
    - LLM 漏生成的测试 stage：补插进 stages。
    - 非测试 / schedule stage：不受影响。

    同一前缀可能对应多个 assignment（如多条偏好链），按出现顺序逐个消费已有
    stage，不足的补插。schedule 类由专用函数处理，这里跳过。
    """
    # 记录每个前缀已消费到第几个 stage，支持同前缀多 assignment 顺序配对。
    consumed: dict[int, bool] = {}

    def _find_unconsumed_stage(target_prefix: str):
        for idx, stage in enumerate(stages):
            if consumed.get(idx):
                continue
            text = (stage.user_description or stage.description or "").strip()
            spec = match_stage_prefix(text)
            if spec and spec.prefix == target_prefix:
                return idx
        return None

    for assignment in topic_assignments:
        rendered = render_test_stage_description(assignment, user_profile)
        if rendered is None:
            continue
        prefix = _test_assignment_prefix(assignment)
        idx = _find_unconsumed_stage(prefix)
        if idx is not None:
            stages[idx].description = rendered
            stages[idx].user_description = rendered
            consumed[idx] = True
        else:
            # LLM 漏生成该测试 stage：补插，保证 contract 满足。
            stages.append(Stage(description=rendered, user_description=rendered))
            consumed[len(stages) - 1] = True


_TOOL_INTENT_PHRASES = {
    "car_control": "adjust the car (like the AC or windows)",
    "control_seat": "adjust your seat",
    "music_play": "play some music",
    "control_media": "control what's playing",
    "start_navigation": "start navigation",
    "search_poi": "find a place nearby",
    "search_poi_around": "find something around here",
    "query_traffic": "check the traffic",
    "get_weather": "check the weather",
    "get_system_status": "check the car's status",
    "get_current_location": "check where you are now",
    "express_tracking": "track a package",
    "ip_location": "look something up",
    "calculate_date": "work out a date",
    "add_contact": "save a contact",
    "make_phone_call": "make a phone call",
    "send_message": "send a message",
    "read_latest_message": "read out your latest messages",
    "take_picture": "take a picture",
}

# 场景专属开场寒暄（紧跟唤醒之后、导航之前）。key 为 scenario.id。
_SCENE_SMALLTALK = {
    "scene_new_car_pickup": "You chat with Mibi for a bit about finally picking up your new car.",
}


def _tool_intent_phrase(tool_name: str) -> str:
    """把工具名映射到自然语言意图（不暴露工具名/技术描述）。"""
    return _TOOL_INTENT_PHRASES.get(tool_name, "help you with something")


def _rule_generate_stages(
    scenario,
    schedule_type: str,
    general_topics: list,
    tool_topics: list,
    test_descriptions: Optional[list] = None,
    rng: Optional["random.Random"] = None,
) -> list[Stage]:
    """规则模板生成完整 stage 序列（screenwriter 完全去 LLM）。

    结构：开场（唤醒+去哪）→ [可选场景寒暄] → 中段（general/tool/test 随机打散）
    → 收尾（快到+找停车）。非测试 stage 的 description 不被 runtime/reviewer/
    trigger/capture 读取（只展示）。

    - tool stage 用自然语言意图，不暴露工具名/技术描述。
    - 中段顺序随机打散，不固定 chat→ask→setup。
    - test_descriptions：已渲染好的测试 stage 文本（含前缀），与 general/tool
      一起参与打散。schedule_setup/recall 仍由专用函数覆写/补插，不在此处。
    """
    r = rng or random
    destination = getattr(scenario, "destination", None) or "your destination"

    def _stage(text: str) -> Stage:
        return Stage(description=text, user_description=text)

    stages: list[Stage] = []

    # 开场：唤醒 Mibi + 去哪。
    # - navigation 用已填充真实值的 scenario.description。
    # - memory 场景不加泛化开场：首句固定为 schedule_recall（由
    #   _normalize_schedule_recall_stage 补插到最前），避免重复唤醒。
    if schedule_type == "memory":
        pass
    elif schedule_type == "navigation":
        nav_desc = (getattr(scenario, "description", None) or "").strip()
        opening = (
            f"You wake up Mibi and ask it to help with your trip: {nav_desc}"
            if nav_desc
            else f"You wake up Mibi and tell it you're heading to {destination}."
        )
        stages.append(_stage(opening))
    else:
        opening = f"You wake up Mibi and tell it you're heading to {destination}."
        stages.append(_stage(opening))

    # 场景专属寒暄（如新车提车），紧跟开场。
    scenario_id = getattr(scenario, "id", "") or ""
    smalltalk = _SCENE_SMALLTALK.get(scenario_id)
    if smalltalk:
        stages.append(_stage(smalltalk))

    # 中段：general / tool / test 混在一起随机打散。
    middle: list[Stage] = []
    for t in general_topics:
        name = getattr(t, "name", None) or "something"
        middle.append(_stage(f"You chat with Mibi about {name}."))
    for t in tool_topics:
        tool_name = (getattr(t, "related_tools", None) or [getattr(t, "name", "")])[0]
        intent = _tool_intent_phrase(tool_name)
        middle.append(_stage(f"You ask Mibi to {intent}."))
    for desc in (test_descriptions or []):
        middle.append(_stage(desc))

    r.shuffle(middle)
    stages.extend(middle)

    # 收尾：快到目的地 + 找停车。
    stages.append(
        _stage(f"You're almost at {destination}. You ask Mibi to help you find parking.")
    )

    return stages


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
    
    def __init__(self, llm=None):
        # 步骤 3：screenwriter 完全去 LLM，stage 全部由规则模板生成。
        # llm 参数仅为兼容旧调用方签名保留，不再使用。
        _log("=" * 60, "banner")
        _log(" 编剧智能体初始化完成（纯规则） ", "title")
        _log("=" * 60, "banner")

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

        # --- 规则生成 stage（步骤 3：完全去 LLM）---
        # 测试 stage 先渲染成文本（schedule 类返回 None，由专用函数处理），
        # 与 general/tool 一起在 _rule_generate_stages 内随机打散。
        test_descriptions = []
        for a in topic_assignments:
            rendered = render_test_stage_description(a, user_profile)
            if rendered is not None:
                test_descriptions.append(rendered)

        import random as _random
        _rng = _random.Random()
        stages = _rule_generate_stages(
            scenario=scenario_for_llm,
            schedule_type=schedule_type,
            general_topics=selected.general_topics,
            tool_topics=selected.tool_topics,
            test_descriptions=test_descriptions,
            rng=_rng,
        )

        # schedule_setup/recall 由专用函数覆写或补插（紧跟开场）。
        _normalize_schedule_recall_stage(schedule_type, schedule.scenario, stages)
        render_schedule_setup_stage(schedule, stages, user_profile)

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


# 创建全局实例（纯规则，不连 LLM）
screenwriter = ScreenwriterAgent()

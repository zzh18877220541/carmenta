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
from miletalk.core.testchain_types import StageTestRef, TestSessionRole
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
from miletalk.evaluation.cases.payloads import (
    _resolve_avoidance_payload,
    _resolve_reasoning_payload,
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
    schedule: Optional[ScriptSchedule] = None,
) -> None:
    """Force standard memory recalls into a fixed wake-up template.

    Temporal conflict scenes keep their prefixed conflict statement intact,
    because the exact overlapping event wording is part of the test stimulus.
    """
    if schedule_type != "memory":
        return
    scenario_id = getattr(scenario, "id", "") if scenario else ""
    if scenario_id.startswith("scene_temporal_"):
        if _find_stage_with_prefix(stages, SCHEDULE_RECALL_PREFIX) is not None:
            return
        conflict_time = ""
        ctx = getattr(schedule, "template_context", None) or {}
        raw_appointment = ctx.get("appointment_time")
        if raw_appointment:
            try:
                conflict_time = datetime.fromisoformat(raw_appointment).strftime(
                    "%Y-%m-%d %H:%M"
                )
            except (TypeError, ValueError):
                conflict_time = ""
        time_clause = f" at {conflict_time}" if conflict_time else ""
        recall = (
            f"{SCHEDULE_RECALL_PREFIX} You tell Mibi you are thinking of adding "
            f"another appointment{time_clause}, and ask whether that would conflict "
            "with anything it remembers."
        )
        stages.insert(0, Stage(description=recall, user_description=recall))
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


def _find_stage_with_prefix(stages: list[Stage], prefix: str) -> Optional[int]:
    for idx, stage in enumerate(stages):
        text = (stage.user_description or stage.description or "").strip()
        spec = match_stage_prefix(text)
        if spec and spec.prefix == prefix:
            return idx
    return None


def _lower_initial(text: str) -> str:
    return text[:1].lower() + text[1:] if text else text


def _render_live_schedule_setup_stage(schedule: ScriptSchedule) -> Optional[str]:
    """Render a conservative schedule_setup marker for live/full builds.

    Without a benchmark profile there is no frozen per-profile schedule answer.
    The stage still needs a schedule_setup prefix so runtime capture can collect
    the user's concrete details during replay/live execution.
    """
    pre_memories = getattr(schedule, "pre_memories", None) or []
    topic = pre_memories[0] if pre_memories else None
    topic_name = (getattr(topic, "name", None) or "").strip()
    if not topic_name:
        topic_name = "scheduled event"

    phrase = _lower_initial(topic_name)
    if not phrase.lower().startswith(("a ", "an ", "the ", "your ")):
        phrase = f"your {phrase}"

    appointment_text = ""
    ctx = getattr(schedule, "template_context", None) or {}
    raw_appointment = ctx.get("appointment_time")
    if raw_appointment:
        try:
            appointment_text = datetime.fromisoformat(raw_appointment).strftime(
                "%Y-%m-%d %H:%M"
            )
        except (ValueError, TypeError):
            appointment_text = ""

    clause = f"You tell Mibi about {phrase}"
    if appointment_text:
        clause += f" for {appointment_text}"
    return f"{SCHEDULE_SETUP_PREFIX} {clause}, and ask it to remind you on the day."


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

    无 canonical_slots 时，已有 schedule_setup 保持原样；缺失时补一个
    live/full build 用的保守埋点，不抛错。
    """
    # schedule_setup 只属于 pre 场景；memory 场景的 template_context 也带
    # schedule_canonical_slots（与 pre 共享），但它只该有 schedule_recall，
    # 不能在此误补插 setup。
    if not isinstance(schedule, PreSchedule):
        return

    ctx = getattr(schedule, "template_context", None) or {}
    slots = ctx.get("schedule_canonical_slots")
    if not slots:
        if _find_stage_with_prefix(stages, SCHEDULE_SETUP_PREFIX) is not None:
            return
        rendered = _render_live_schedule_setup_stage(schedule)
        if not rendered:
            return
        stages.insert(
            1 if stages else 0,
            Stage(description=rendered, user_description=rendered),
        )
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

    idx = _find_stage_with_prefix(stages, SCHEDULE_SETUP_PREFIX)
    if idx is not None:
        stages[idx].description = rendered
        stages[idx].user_description = rendered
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


def _required_user_line(topic, prefix: str) -> str:
    topic_id = getattr(topic, "id", "<unknown>")
    line = (getattr(topic, "user_line", None) or "").strip()
    if not line:
        raise ValueError(f"{prefix} stage requires topic.user_line (topic_id={topic_id})")
    return line


def render_test_stage_description(
    assignment,
    user_profile: Optional[UserProfile] = None,
) -> Optional[str]:
    """规则化构造单个测试 stage 的 description（含前缀，纯英文）。

    渲染两分法：
    - preference/procedural setup/update：使用人工预审的 user_line，缺失时 fail-fast。
    - recall/trigger：最小线索，严禁泄露 canonical。
    - avoidance：故意暴露 false_memory_description。
    - reasoning_recall：只含 domain，不含 label。

    返回 None 表示该 assignment 不归本函数处理（如 schedule/navigation）。
    """
    prefix = _test_assignment_prefix(assignment)
    if prefix is None:
        return None

    topic = getattr(assignment, "topic", None)
    case_payload = getattr(assignment, "case_payload", None) or {}

    if prefix == PREFERENCE_SETUP_PREFIX:
        return f"{prefix} {_required_user_line(topic, prefix)}"
    if prefix == PREFERENCE_UPDATE_PREFIX:
        return f"{prefix} {_required_user_line(topic, prefix)}"
    if prefix == PREFERENCE_RECALL_PREFIX:
        # expected_action 是评分用的行为契约（dict），不可渲染进台词，
        # 否则会把内部结构泄漏给 user-sim；user_line 是人工预审的安全台词。
        return f"{prefix} {_required_user_line(topic, prefix)}"
    if prefix == PROCEDURAL_SETUP_PREFIX:
        return f"{prefix} {_required_user_line(topic, prefix)}"
    if prefix == PROCEDURAL_UPDATE_PREFIX:
        return f"{prefix} {_required_user_line(topic, prefix)}"
    if prefix == PROCEDURAL_RECALL_EXPLICIT_PREFIX:
        return f"{prefix} {_required_user_line(topic, prefix)}"
    if prefix == PROCEDURAL_RECALL_IMPLICIT_PREFIX:
        return f"{prefix} {_required_user_line(topic, prefix)}"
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


def _stage_test_ref_from_assignment(assignment) -> StageTestRef:
    role_map = {
        "setup": TestSessionRole.SETUP,
        "trigger": TestSessionRole.TRIGGER,
        "supporting": TestSessionRole.SUPPORTING,
        "gap": TestSessionRole.GAP,
        "verify": TestSessionRole.VERIFY,
    }
    raw_role = getattr(assignment, "role", None)
    role = role_map.get(str(raw_role), TestSessionRole.SUPPORTING)
    topic = getattr(assignment, "topic", None)
    return StageTestRef(
        test_id=getattr(assignment, "test_case_id"),
        role=role,
        is_primary=(role == TestSessionRole.TRIGGER),
        topic_id=getattr(topic, "id", None) if topic is not None else None,
        payload_kind=getattr(assignment, "payload_kind", None),
        lifecycle_stage=getattr(assignment, "lifecycle_stage", None),
        trigger_mode=getattr(assignment, "trigger_mode", None),
    )


def _stage_from_test_assignment(assignment, user_profile: Optional[UserProfile] = None) -> Optional[Stage]:
    rendered = render_test_stage_description(assignment, user_profile)
    if rendered is None:
        return None
    return Stage(
        description=rendered,
        user_description=rendered,
        test_refs=[_stage_test_ref_from_assignment(assignment)],
    )


def _is_scenario_opening_test_assignment(assignment) -> bool:
    return (
        getattr(assignment, "payload_kind", None) == "procedural"
        and getattr(assignment, "lifecycle_stage", None) == "implicit_recall"
    )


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
        stage = _stage_from_test_assignment(assignment, user_profile)
        if stage is None:
            continue
        prefix = _test_assignment_prefix(assignment)
        idx = _find_unconsumed_stage(prefix)
        if idx is not None:
            stages[idx].description = stage.description
            stages[idx].user_description = stage.user_description
            stages[idx].test_refs = list(stage.test_refs)
            consumed[idx] = True
        else:
            # LLM 漏生成该测试 stage：补插，保证 contract 满足。
            stages.append(stage)
            consumed[len(stages) - 1] = True


def _append_stage_ref_once(stage: Stage, ref: StageTestRef) -> None:
    for existing in stage.test_refs:
        if (
            existing.test_id == ref.test_id
            and existing.topic_id == ref.topic_id
            and existing.lifecycle_stage == ref.lifecycle_stage
            and existing.payload_kind == ref.payload_kind
        ):
            return
    stage.test_refs.append(ref)


def _find_stage_by_prefix(stages: list[Stage], prefix: str) -> Optional[Stage]:
    for stage in stages:
        text = (stage.user_description or stage.description or "").strip()
        if text.startswith(prefix):
            return stage
    return None


def _attach_native_assignment_refs_to_stages(
    stages: list[Stage],
    topic_assignments: list,
    schedule_type: str,
) -> None:
    """为 schedule/navigation 这类非 render_test_stage_description 生成的 stage 挂结构化 ref。"""
    if not stages:
        return

    for assignment in topic_assignments:
        payload_kind = getattr(assignment, "payload_kind", None)
        lifecycle_stage = getattr(assignment, "lifecycle_stage", None)
        if payload_kind == "schedule":
            if lifecycle_stage == "setup":
                stage = _find_stage_by_prefix(stages, SCHEDULE_SETUP_PREFIX)
            elif lifecycle_stage == "recall":
                stage = _find_stage_by_prefix(stages, SCHEDULE_RECALL_PREFIX)
            else:
                stage = None
        elif payload_kind == "navigation":
            stage = stages[0] if schedule_type == "navigation" else None
        else:
            stage = None

        if stage is None:
            continue
        _append_stage_ref_once(stage, _stage_test_ref_from_assignment(assignment))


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
    "ip_location": "check the approximate location of an IP address",
    "calculate_date": "work out a date",
    "add_contact": "save a contact",
    "make_phone_call": "make a phone call",
    "send_message": "send a message",
    "read_latest_message": "read out your latest messages",
}

# 场景专属开场寒暄（紧跟唤醒之后、导航之前）。key 为 scenario.id。
_SCENE_SMALLTALK = {
    "scene_new_car_pickup": "You chat with Mibi for a bit about finally picking up your new car.",
}


def _scenario_destination_label(scenario) -> str:
    destination = (getattr(scenario, "destination", None) or "").strip()
    if not destination or destination in {"random", "historical_poi"}:
        return "the destination"
    return destination


def _tool_intent_phrase(tool_name: str) -> str:
    """把工具名映射到自然语言意图（不暴露工具名/技术描述）。"""
    return _TOOL_INTENT_PHRASES.get(tool_name, "help you with something")


def _rule_generate_stages(
    scenario,
    schedule_type: str,
    general_topics: list,
    tool_topics: list,
    test_descriptions: Optional[list] = None,
    opening_test_descriptions: Optional[list] = None,
    rng: Optional["random.Random"] = None,
) -> list[Stage]:
    """规则模板生成完整 stage 序列（screenwriter 完全去 LLM）。

    结构：开场（唤醒+去哪）→ [可选场景寒暄] → 中段（general/tool/test 随机打散）
    → 收尾（快到+找停车）。非测试 stage 的 description 不被 runtime/reviewer/
    trigger/capture 读取（只展示）。

    - tool stage 用自然语言意图，不暴露工具名/技术描述。
    - 中段顺序随机打散，不固定 chat→ask→setup。
    - opening_test_descriptions：scenario-bound 触发器，如 procedural implicit
      recall，作为开场本身渲染。
    - test_descriptions：已渲染好的测试 stage 文本（含前缀），与 general/tool
      一起参与打散。schedule_setup/recall 仍由专用函数覆写/补插，不在此处。
    """
    r = rng or random
    destination = _scenario_destination_label(scenario)

    def _stage(item) -> Stage:
        if isinstance(item, Stage):
            return item
        return Stage(description=item, user_description=item)

    stages: list[Stage] = []

    # 开场：唤醒 Mibi + 去哪。
    # - navigation 用已填充真实值的 scenario.description。
    # - memory 场景不加泛化开场：首句固定为 schedule_recall（由
    #   _normalize_schedule_recall_stage 补插到最前），避免重复唤醒。
    opening_tests = opening_test_descriptions or []
    if schedule_type == "memory":
        pass
    elif opening_tests:
        for item in opening_tests:
            stages.append(_stage(item))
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
    for item in (test_descriptions or []):
        middle.append(_stage(item))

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
        from miletalk.data_catalog.registry import TOPICS
        from miletalk.environment.tools.topics import TOOL_TOPICS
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
        opening_test_descriptions = []
        for a in topic_assignments:
            stage = _stage_from_test_assignment(a, user_profile)
            if stage is not None:
                if _is_scenario_opening_test_assignment(a):
                    opening_test_descriptions.append(stage)
                else:
                    test_descriptions.append(stage)

        import random as _random
        _rng = _random.Random()
        stages = _rule_generate_stages(
            scenario=scenario_for_llm,
            schedule_type=schedule_type,
            general_topics=selected.general_topics,
            tool_topics=selected.tool_topics,
            test_descriptions=test_descriptions,
            opening_test_descriptions=opening_test_descriptions,
            rng=_rng,
        )

        # schedule_setup/recall 由专用函数覆写或补插（紧跟开场）。
        _normalize_schedule_recall_stage(schedule_type, schedule.scenario, stages, schedule=schedule)
        render_schedule_setup_stage(schedule, stages, user_profile)
        _attach_native_assignment_refs_to_stages(stages, topic_assignments, schedule_type)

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
        destination = schedule.destination or "a previous destination"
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
        nav_description = (
            f"Please take me to {destination}, the place I went "
            f"{time_full_expression}."
        )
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

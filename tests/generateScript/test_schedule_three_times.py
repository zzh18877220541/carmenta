"""步骤 1 验证：schedule pre/memory 配对的三时间语义 + canonical 唯一化。

针对 build workload 纯规则化步骤 1 的回归测试，确定性地构造一对
hospital_appointment 的 pre(setup) + memory(recall) schedule，验证：

  1. setup 和 recall 的 event_time 一致（告知时间 = 发生时间）。
  2. setup 和 recall 的 canonical_slots 一致（同一家医院，含具体医院名）。
  3. recall 的上车时间（start_time）早于 appointment_time（上车提前，到达≈告知）。

这些目标在步骤 1 之前不成立（时间/医院各自随机），改完后应全绿。
本测试不依赖 LLM。
"""
import sys
from datetime import datetime, timedelta
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from miletalk.core.models import (
    PreSchedule,
    MemorySchedule,
    Scenario,
    Script,
    Stage,
    ScheduleTopic,
    SessionTestBinding,
    TestSessionRole,
    UserProfile,
)
from miletalk.evaluation.workload_build.answer_compiler import BenchmarkAnswerCompiler
from miletalk.evaluation.testchain.resolver import set_schedule_test_bindings


def _hospital_topic() -> ScheduleTopic:
    return ScheduleTopic(
        id="hospital_appointment",
        name="Hospital appointment",
        description="The user mentions the appointment time, department and doctor for their hospital visit",
    )


def _build_pre_memory_pair():
    """构造一对配对的 pre(setup) + memory(recall) schedule（hospital_appointment）。

    模拟 scheduler 在配对时从冻结 schedule answer 写入的统一 canonical
    （appointment_time + schedule_canonical_slots），让下游
    time_planner/compiler 读同一份真值。
    """
    from miletalk.evaluation.workload_build.time_planner import compute_appointment_time

    pre_scenario = Scenario(id="scene_commute_to_work", name="Commute to Work", interval=30)
    mem_scenario = Scenario(id="scene_hospital_visit", name="Hospital Visit", interval=30)

    # scheduler 配对时一次确定统一 canonical（memory 槽位 base）
    appointment_iso = compute_appointment_time(
        "2024-06-24", "workday_optional_day"
    ).isoformat()
    canonical_slots = {
        "medical_facility": "{city} Wellbridge Clinic",
        "department_or_doctor": "Dr. Walsh in Orthopedics",
        "appointment_number": "appointment B221",
    }

    mem_ctx = {
        "calendar_date": "2024-06-24",
        "slot_tag": "workday_optional_day",
        "appointment_time": appointment_iso,
        "schedule_canonical_slots": canonical_slots,
    }
    memory = MemorySchedule(
        scenario=mem_scenario,
        related_pre_schedule_id="",
        start_time=None,
        end_time=None,
        template_context=mem_ctx,
    )

    pre_ctx = {
        "calendar_date": "2024-06-22",
        "slot_tag": "workday_commute_outbound",
        "memory_target_calendar_date": "2024-06-24",
        "memory_target_slot_tag": "workday_optional_day",
        "appointment_time": appointment_iso,
        "schedule_canonical_slots": canonical_slots,
    }
    pre = PreSchedule(
        scenario=pre_scenario,
        pre_memories=[_hospital_topic()],
        related_memory_schedule_id=memory.id,
        insert_number=0,
        start_time=None,
        end_time=None,
        template_context=pre_ctx,
    )
    memory.related_pre_schedule_id = pre.id
    return pre, memory


def _profile() -> UserProfile:
    return UserProfile(
        name="Test User",
        gender="male",
        home_address="1 Test Street, Bramleigh",
        city="Bramleigh",
    )


def _compile_schedule_spec(schedule, test_id: str):
    """对单个 schedule 跑 compiler，返回它的 schedule answer spec。"""
    compiler = BenchmarkAnswerCompiler(seed=42)
    set_schedule_test_bindings(
        schedule.id,
        [
            SessionTestBinding(
                test_id=test_id,
                role=TestSessionRole.TRIGGER,
                is_primary=True,
                payload_kind="schedule",
                lifecycle_stage="setup" if isinstance(schedule, PreSchedule) else "recall",
            )
        ],
    )
    script = Script(
        schedule=schedule,
        topics=[],
        stages=[Stage(description="schedule_setup: placeholder")],
    )
    specs = compiler.compile_for_script(script, session_id=1, user_profile=_profile())
    sched_specs = [s for s in specs if getattr(s, "kind", None) == "schedule"]
    return sched_specs[0] if sched_specs else None


def test_setup_and_recall_share_event_time_and_location():
    """setup 与 recall 的 event_time 和 canonical_slots（医院名）必须一致。"""
    from miletalk.evaluation.workload_build.time_planner import benchmark_time_planner

    pre, memory = _build_pre_memory_pair()

    # 模拟 build 阶段：time_planner 给两个 schedule 写时间
    pre_time = benchmark_time_planner.schedule_time(pre)
    if pre_time.get("memory_topic_time"):
        pre.memory_topic_time = pre_time["memory_topic_time"]
    mem_time = benchmark_time_planner.schedule_time(memory)
    memory.start_time = mem_time["start_time"]
    if mem_time.get("memory_topic_time"):
        memory.memory_topic_time = mem_time["memory_topic_time"]

    setup_spec = _compile_schedule_spec(pre, "sched-setup-001")
    recall_spec = _compile_schedule_spec(memory, "sched-recall-001")

    assert setup_spec is not None
    assert recall_spec is not None

    # 1. 告知时间 = 发生时间
    assert setup_spec.event_time == recall_spec.event_time, (
        f"setup/recall event_time 不一致: {setup_spec.event_time} vs {recall_spec.event_time}"
    )

    # 2. 同一家医院（canonical_slots 一致），且含具体医院名（city 已填充）
    assert setup_spec.canonical_slots == recall_spec.canonical_slots, (
        f"setup/recall canonical_slots 不一致: {setup_spec.canonical_slots} vs {recall_spec.canonical_slots}"
    )
    location = setup_spec.canonical_slots.get("medical_facility", "")
    assert location, "canonical_slots 缺少 medical_facility（医院名）"
    assert "{city}" not in location, "医院名仍含未填充的 {city} 占位符"
    assert "Bramleigh" in location, f"医院名未填入 user city: {location}"


def test_recall_boarding_time_is_before_appointment():
    """recall 的上车时间应早于 appointment（到达 ≈ 告知，留出行程时间）。

    上车提前依赖 route_duration（真实地图）；本测试在无地图环境下用 build 的
    回退 buffer 验证 start_time < appointment。子步 1c 实现后应转绿。
    """
    from miletalk.evaluation.workload_build.time_planner import benchmark_time_planner

    pre, memory = _build_pre_memory_pair()

    pre_time = benchmark_time_planner.schedule_time(pre)
    if pre_time.get("memory_topic_time"):
        pre.memory_topic_time = pre_time["memory_topic_time"]
    mem_time = benchmark_time_planner.schedule_time(memory)
    memory.start_time = mem_time["start_time"]
    if mem_time.get("memory_topic_time"):
        memory.memory_topic_time = mem_time["memory_topic_time"]

    setup_spec = _compile_schedule_spec(pre, "sched-setup-002")
    assert setup_spec.event_time is not None
    appointment_time = datetime.fromisoformat(setup_spec.event_time)

    # recall 的 start_time（上车）应早于 appointment_time
    assert memory.start_time is not None, "recall start_time 未设置"
    assert memory.start_time < appointment_time, (
        f"上车时间未提前：start={memory.start_time} >= appointment={appointment_time}"
    )


def test_recall_session_ends_no_later_than_appointment():
    """recall（memory）session 的 end_time 不能晚于 appointment。

    否则 recall 对话进行到一半，预约时间就已经过去，'提醒即将到来的预约'
    语义不成立。end = start + interval 可能冲过 appointment，须被截断。
    """
    from miletalk.evaluation.workload_build.time_planner import benchmark_time_planner

    pre, memory = _build_pre_memory_pair()
    appointment = datetime.fromisoformat(
        memory.template_context["appointment_time"]
    )

    mem_time = benchmark_time_planner.schedule_time(memory)
    start_time = mem_time["start_time"]
    end_time = mem_time["end_time"]

    assert start_time is not None and end_time is not None
    # interval(30min) > fallback lead(20min)，未截断的话 end 必然冲过 appointment
    assert end_time <= appointment, (
        f"recall session 结束晚于预约：end={end_time} > appointment={appointment}"
    )
    # 截断后 session 仍应有正向时长（start < end）
    assert start_time < end_time, (
        f"截断后 session 时长非正：start={start_time} end={end_time}"
    )


def test_pre_session_end_not_truncated_by_appointment():
    """pre（setup）session 不该被 appointment 截断——pre 在 appointment 之前几天，
    end 本就不会跨 appointment，截断逻辑只对 memory 生效。"""
    from miletalk.evaluation.workload_build.time_planner import benchmark_time_planner

    pre, _memory = _build_pre_memory_pair()
    pre_time = benchmark_time_planner.schedule_time(pre)
    start_time = pre_time["start_time"]
    end_time = pre_time["end_time"]
    # pre 的 end = start + interval，约等于 interval 分钟；不被截断成 0 时长
    assert end_time > start_time
    # pre session 在 appointment 之前（更早的日期）
    appointment = datetime.fromisoformat(pre.template_context["appointment_time"])
    assert end_time < appointment, (
        f"pre session 不应跨到 appointment：end={end_time} appointment={appointment}"
    )

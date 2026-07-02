"""步骤 1b 验证：schedule_setup stage 由规则逐字渲染 canonical。

schedule_setup 承载真值（事实焊在话里），其 description 必须由规则从
schedule.template_context 里的 canonical（医院名/科室/预约号 + appointment
时间）逐字渲染出来，而非由 LLM 即兴写一句模糊的"帮你记录"。

验证：
  1. 渲染后 description 含具体医院名（{city} 已填成 user city）。
  2. 含 canonical 的具体槽位（科室/预约号）。
  3. 含 appointment 时间线索（日期）。
  4. 仍保留 schedule_setup: 前缀（runtime 双轨期靠前缀识别）。
  5. 非 schedule_setup 的 stage 不被改写。

本测试不依赖 LLM。
"""
import sys
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from miletalk.core.models import Stage, UserProfile
from miletalk.evaluation.workload_build.screenwriter import render_schedule_setup_stage

# 复用三时间测试里的确定性配对构造器
from tests.generateScript.test_schedule_three_times import _build_pre_memory_pair


def _profile() -> UserProfile:
    return UserProfile(
        name="Test User",
        gender="male",
        home_address="1 Test Street, Bramleigh",
        city="Bramleigh",
    )


def test_schedule_setup_stage_renders_canonical_location_and_slots():
    pre, _memory = _build_pre_memory_pair()
    slots = pre.template_context["schedule_canonical_slots"]
    appointment = datetime.fromisoformat(pre.template_context["appointment_time"])

    stages = [
        Stage(description="schedule_setup: placeholder vague mention"),
    ]
    render_schedule_setup_stage(pre, stages, _profile())

    desc = stages[0].description
    # 1. 前缀保留
    assert desc.startswith("schedule_setup:"), f"前缀丢失: {desc}"
    # 2. 医院名逐字出现，且 {city} 已填成 user city
    expected_location = slots["medical_facility"].replace("{city}", "Bramleigh")
    assert "{city}" not in desc, f"description 仍含未填充占位符: {desc}"
    assert expected_location in desc, f"缺少医院名 {expected_location!r}: {desc}"
    # 3. 具体槽位逐字出现
    for key in ("department_or_doctor", "appointment_number"):
        assert slots[key] in desc, f"缺少 {key} {slots[key]!r}: {desc}"
    # 4. appointment 日期线索出现
    assert appointment.strftime("%Y-%m-%d") in desc or appointment.strftime("%H:%M") in desc, (
        f"缺少 appointment 时间线索: {desc}"
    )
    # 5. user_description 与 description 同步
    assert stages[0].user_description == desc


def test_render_does_not_touch_non_setup_stage():
    pre, _memory = _build_pre_memory_pair()
    stages = [
        Stage(description="general: small talk about weather"),
    ]
    render_schedule_setup_stage(pre, stages, _profile())
    assert stages[0].description == "general: small talk about weather"


def test_render_is_noop_without_canonical_slots():
    pre, _memory = _build_pre_memory_pair()
    pre.template_context.pop("schedule_canonical_slots", None)
    original = "schedule_setup: placeholder"
    stages = [Stage(description=original)]
    render_schedule_setup_stage(pre, stages, _profile())
    # 没有 canonical 可渲染时保持原样，不抛错
    assert stages[0].description == original


def test_schedule_setup_is_inserted_for_live_pre_without_canonical_slots():
    # live/full build 没有 benchmark profile 时没有 frozen canonical slots，
    # 但 PreSchedule 仍必须保留 schedule_setup 埋点，供 runtime 捕获用户事实。
    pre, _memory = _build_pre_memory_pair()
    pre.template_context.pop("schedule_canonical_slots", None)
    stages = [
        Stage(description="You wake up Mibi and tell it you're heading to work."),
        Stage(description="You chat with Mibi about Pets."),
    ]

    render_schedule_setup_stage(pre, stages, _profile())

    descs = [s.description for s in stages]
    setup_desc = next((d for d in descs if d.startswith("schedule_setup:")), "")
    assert setup_desc, f"未补插 live schedule_setup: {descs}"
    assert any(
        marker in setup_desc.lower()
        for marker in ("appointment", "pickup", "outing")
    )


def test_schedule_setup_is_inserted_when_no_existing_stage():
    # 去 LLM 后没有现成的 schedule_setup stage，应补插一条
    pre, _memory = _build_pre_memory_pair()
    stages = [
        Stage(description="You wake up Mibi and tell it you're heading to school."),
        Stage(description="You chat with Mibi about Pets."),
    ]
    render_schedule_setup_stage(pre, stages, _profile())
    descs = [s.description for s in stages]
    assert any(d.startswith("schedule_setup:") for d in descs), f"未补插 schedule_setup: {descs}"


def test_memory_schedule_does_not_get_schedule_setup():
    # memory schedule 的 template_context 也带 canonical_slots（与 pre 共享），
    # 但它只该有 schedule_recall，不能误补插 schedule_setup。
    _pre, memory = _build_pre_memory_pair()
    assert "schedule_canonical_slots" in memory.template_context
    stages = [
        Stage(description="You chat with Mibi about Pets."),
    ]
    render_schedule_setup_stage(memory, stages, _profile())
    descs = [s.description for s in stages]
    assert not any(d.startswith("schedule_setup:") for d in descs), f"memory 误插 setup: {descs}"

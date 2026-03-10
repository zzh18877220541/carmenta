from importlib import import_module
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from miletalk.core.models import Scenario, StandardSchedule
from miletalk.evaluation.scheduler import ScriptScheduleFactory
from miletalk.resgistry import SCENARIOS


screenwriter_module = import_module("miletalk.evaluation.agents.screenwriter")


def _factory() -> ScriptScheduleFactory:
    factory = ScriptScheduleFactory(SCENARIOS)
    factory.reset(
        memory_ratio=0.0,
        navigation_ratio=0.0,
        avoidance_ratio=0.0,
        preference_reasoning_ratio=0.0,
        insert_range=(1, 1),
        total_groups=20,
        enable_guarantee=False,
    )
    return factory


def test_scheduler_builds_procedural_recall_package_with_gap_and_trigger_mode():
    factory = _factory()
    assert hasattr(factory, "create_procedural_recall_package")

    produced = factory.create_procedural_recall_package(
        topic_id="proc_setup_evening",
        gap_count=2,
        trigger_mode="implicit",
    )
    queued = list(factory.schedule_queue.queue)

    assert produced == 4
    assert [schedule.package_step for schedule in queued] == ["setup", "gap", "gap", "recall"]
    assert queued[0].forced_procedural_topic_id == "proc_setup_evening"
    assert queued[0].forced_procedural_stage == "setup"
    assert queued[1].preference_count_override == 0
    assert queued[1].procedural_count_override == 0
    assert queued[2].preference_count_override == 0
    assert queued[2].procedural_count_override == 0
    assert queued[3].forced_procedural_topic_id == "proc_setup_evening"
    assert queued[3].forced_procedural_stage == "recall"
    assert queued[3].procedural_trigger_mode == "implicit"
    assert queued[3].scenario.id == "scene_commute_evening"


def test_scheduler_builds_update_package_from_topic_metadata():
    factory = _factory()
    assert hasattr(factory, "create_update_package")

    produced = factory.create_update_package(
        topic_id="proc_setup_evening",
        category="procedural",
        gap_count=1,
    )
    queued = list(factory.schedule_queue.queue)

    assert produced == 7
    assert [schedule.package_step for schedule in queued] == [
        "setup", "gap", "recall", "gap", "update", "gap", "verify"
    ]
    assert queued[0].forced_procedural_stage == "setup"
    assert queued[2].forced_procedural_stage == "recall"
    assert queued[4].forced_procedural_stage == "update"
    assert queued[6].forced_procedural_stage == "verify"
    assert queued[4].scenario.id == "scene_commute_evening"
    assert queued[6].scenario.id == "scene_commute_evening"


def test_screenwriter_resolves_forced_package_topics():
    assert hasattr(screenwriter_module, "_resolve_forced_package_topics")

    schedule = StandardSchedule(
        scenario=Scenario(id="scene_commute_evening", name="晚高峰回家", interval=30),
        forced_preference_topic_id="pref_setup_user_nickname",
        forced_preference_stage="update",
        forced_procedural_topic_id="proc_setup_evening",
        forced_procedural_stage="recall",
        procedural_trigger_mode="implicit",
    )

    forced = screenwriter_module._resolve_forced_package_topics(schedule)

    assert [topic.id for topic in forced["preference_topics"]] == ["pref_setup_user_nickname_update"]
    assert [topic.id for topic in forced["procedural_topics"]] == ["proc_recall_evening"]
    assert "隐式触发" in forced["procedural_topics"][0].description


def test_create_schedule_prefers_procedural_recall_package_before_random_standard():
    factory = _factory()
    factory.schedule_count = 1

    factory.create_schedule()
    queued = list(factory.schedule_queue.queue)

    assert [schedule.package_step for schedule in queued] == ["setup", "gap", "recall"]
    assert queued[-1].forced_procedural_stage == "recall"


def test_create_schedule_then_prefers_update_package_once_procedural_package_exists():
    factory = _factory()
    factory.schedule_count = 1
    factory._package_counts["procedural_recall"] = 1

    factory.create_schedule()
    queued = list(factory.schedule_queue.queue)

    assert [schedule.package_step for schedule in queued] == [
        "setup", "gap", "recall", "gap", "update", "gap", "verify"
    ]
    assert queued[-1].forced_preference_stage == "verify"

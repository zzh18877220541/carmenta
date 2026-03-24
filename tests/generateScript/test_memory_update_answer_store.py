from datetime import datetime
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from miletalk.core.answer_store import (
    AnswerStore,
    MemoryUpdateAnswer,
    PreferenceAnswer,
    SourcedText,
)
from miletalk.evaluation.testchain.resolver import (
    clear_schedule_test_bindings_registry,
    clear_test_chains_registry,
    determine_trigger_type,
    is_trigger_stage,
    resolve_ground_truth_for_user,
    set_schedule_test_bindings,
    set_test_chains_registry,
)
from miletalk.core.models import (
    PreferenceTopic,
    Scenario,
    Script,
    SessionTestBinding,
    Stage,
    StandardSchedule,
    ScheduleType,
    TestSessionRole,
)
from miletalk.core.testchain_types import TestCaseType, TestChain, TestNode


def _sourced_text(text: str, session_id: int, turn_id: int = 1) -> SourcedText:
    return SourcedText(text=text, session_id=session_id, turn_id=turn_id, speaker="user")


def _preference_answer(topic_id: str, text: str, session_id: int) -> PreferenceAnswer:
    return PreferenceAnswer(
        topic_id=topic_id,
        sourced_texts=[_sourced_text(text, session_id=session_id)],
        topic_name="咖啡偏好",
        topic_description="记录默认咖啡偏好",
        session_id=session_id,
        created_at=datetime(2025, 1, 1, 8, 0, 0),
    )


def _memory_update_answer(
    update_id: str,
    target_id: str,
    old_text: str,
    new_text: str,
    session_id: int,
    update_category: str = "preference",
) -> MemoryUpdateAnswer:
    return MemoryUpdateAnswer(
        update_id=update_id,
        update_category=update_category,
        target_id=target_id,
        topic_name="咖啡偏好",
        topic_description="记录默认咖啡偏好",
        old_sourced_texts=[_sourced_text(old_text, session_id=max(session_id - 1, 1))],
        new_sourced_texts=[_sourced_text(new_text, session_id=session_id)],
        action="replace",
        session_id=session_id,
        created_at=datetime(2025, 1, 1, 8, 0, 0),
    )


def _register_update_recall_case(schedule, topic_id: str, *, test_id: str = "tc_pref:post_update_recall"):
    clear_schedule_test_bindings_registry()
    clear_test_chains_registry()
    set_test_chains_registry([
        TestChain(
            test_id=test_id,
            case_type=TestCaseType.PREFERENCE_UPDATE,
            nodes=[TestNode(session_id=1, topic_id=topic_id, stage="recall")],
        )
    ])
    set_schedule_test_bindings(
        schedule.id,
        [
            SessionTestBinding(
                test_id=test_id,
                role=TestSessionRole.TRIGGER,
                is_primary=True,
                topic_id=topic_id,
                payload_kind="preference",
                lifecycle_stage="recall",
            )
        ],
    )


def test_answer_store_uses_latest_memory_update_as_effective_truth(tmp_path):
    store = AnswerStore(tmp_path / "answers")
    store.save_preference_answer(_preference_answer("pref_setup_coffee", "以前默认拿铁", session_id=1))
    store.save_memory_update_answer(
        _memory_update_answer("update-1", "pref_setup_coffee", "以前默认拿铁", "后来改成美式", session_id=3)
    )
    store.save_memory_update_answer(
        _memory_update_answer("update-2", "pref_setup_coffee", "后来改成美式", "现在改成手冲", session_id=5)
    )

    effective = store.resolve_effective_truth("preference", "pref_setup_coffee")
    versions = store.resolve_truth_versions("preference", "pref_setup_coffee")

    assert effective is not None
    assert effective.source == "update"
    assert [item.text for item in effective.sourced_texts] == ["现在改成手冲"]
    assert versions is not None
    assert [item.text for item in versions.base.sourced_texts] == ["以前默认拿铁"]
    assert [item.text for item in versions.current.sourced_texts] == ["现在改成手冲"]


def test_answer_store_falls_back_to_base_truth_when_no_memory_update(tmp_path):
    store = AnswerStore(tmp_path / "answers")
    store.save_preference_answer(_preference_answer("proc_setup_evening", "先回家再播歌", session_id=2))

    effective = store.resolve_effective_truth("procedural", "proc_setup_evening")

    assert effective is not None
    assert effective.source == "base"
    assert [item.text for item in effective.sourced_texts] == ["先回家再播歌"]


def test_answer_store_lists_current_truths_using_latest_updates(tmp_path):
    store = AnswerStore(tmp_path / "answers")
    store.save_preference_answer(_preference_answer("pref_setup_coffee", "以前默认拿铁", session_id=1))
    store.save_preference_answer(_preference_answer("proc_setup_evening", "先回家再播歌", session_id=2))
    store.save_memory_update_answer(
        _memory_update_answer("update-1", "pref_setup_coffee", "以前默认拿铁", "现在默认美式", session_id=4)
    )
    store.save_memory_update_answer(
        _memory_update_answer(
            "update-2",
            "proc_setup_evening",
            "先回家再播歌",
            "先开空调再导航回家",
            session_id=5,
            update_category="procedural",
        )
    )

    all_truths = store.list_current_truths()
    pref_truths = store.list_current_truths("preference")
    proc_truths = store.list_current_truths("procedural")

    assert {(truth.update_category, truth.target_id) for truth in all_truths} == {
        ("preference", "pref_setup_coffee"),
        ("procedural", "proc_setup_evening"),
    }
    assert [truth.sourced_texts[0].text for truth in pref_truths] == ["现在默认美式"]
    assert [truth.sourced_texts[0].text for truth in proc_truths] == ["先开空调再导航回家"]


def test_user_ground_truth_summary_prefers_updated_value_for_recall_topics(tmp_path):
    store = AnswerStore(tmp_path / "answers")
    store.save_preference_answer(_preference_answer("pref_setup_coffee", "以前默认拿铁", session_id=1))
    store.save_memory_update_answer(
        _memory_update_answer("update-1", "pref_setup_coffee", "以前默认拿铁", "现在默认美式", session_id=4)
    )
    script = Script(
        schedule=StandardSchedule(
            scenario=Scenario(id="scene_commute_to_work", name="早高峰通勤", interval=30),
        ),
        topics=[
            PreferenceTopic(
                id="pref_recall_coffee",
                name="咖啡回忆",
                description="回忆咖啡偏好",
            )
        ],
        stages=[Stage(description="preference: 按习惯推荐咖啡")],
    )

    summary = resolve_ground_truth_for_user(store, script)

    assert summary is not None
    assert "现在默认美式" in summary
    assert "以前默认拿铁" not in summary


def test_user_ground_truth_summary_supports_post_update_recall(tmp_path):
    store = AnswerStore(tmp_path / "answers")
    store.save_preference_answer(_preference_answer("pref_setup_coffee", "以前默认拿铁", session_id=1))
    store.save_memory_update_answer(
        _memory_update_answer("update-1", "pref_setup_coffee", "以前默认拿铁", "现在默认美式", session_id=4)
    )
    sched = StandardSchedule(
        scenario=Scenario(id="scene_commute_to_work", name="早高峰通勤", interval=30),
    )
    _register_update_recall_case(sched, "pref_setup_coffee")
    script = Script(
        schedule=sched,
        topics=[
            PreferenceTopic(
                id="pref_setup_coffee",
                name="咖啡偏好",
                description="记录咖啡偏好",
            )
        ],
        stages=[Stage(description="preference_recall: 按现在偏好推荐")],
    )

    summary = resolve_ground_truth_for_user(store, script)

    assert summary is not None
    assert "以前默认拿铁" in summary
    assert "现在默认美式" in summary


def test_post_update_recall_stage_is_treated_as_trigger():
    binding = SessionTestBinding(
        test_id="tc_pref:post_update_recall",
        role=TestSessionRole.TRIGGER,
        is_primary=True,
        topic_id="pref_setup_coffee",
        payload_kind="preference",
        lifecycle_stage="recall",
    )
    clear_test_chains_registry()
    set_test_chains_registry([
        TestChain(
            test_id="tc_pref:post_update_recall",
            case_type=TestCaseType.PREFERENCE_UPDATE,
            nodes=[TestNode(session_id=1, topic_id="pref_setup_coffee", stage="recall")],
        )
    ])
    assert is_trigger_stage(
        stage_desc="preference_recall: 按现在偏好推荐",
        scenario_id="scene_commute_to_work",
        script_topics=["pref_setup_coffee"],
        schedule_type=ScheduleType.STANDARD,
        primary_binding=binding,
    ) is True


def test_determine_trigger_type_for_memory_update():
    binding = SessionTestBinding(
        test_id="tc_pref:post_update_recall",
        role=TestSessionRole.TRIGGER,
        is_primary=True,
        topic_id="pref_setup_coffee",
        payload_kind="preference",
        lifecycle_stage="recall",
    )
    clear_test_chains_registry()
    set_test_chains_registry([
        TestChain(
            test_id="tc_pref:post_update_recall",
            case_type=TestCaseType.PREFERENCE_UPDATE,
            nodes=[TestNode(session_id=1, topic_id="pref_setup_coffee", stage="recall")],
        )
    ])
    assert determine_trigger_type(
        "memory_update: 用户改了偏好",
        "scene_commute_to_work",
        ScheduleType.STANDARD,
    ) == "memory_update"
    assert determine_trigger_type(
        "preference_recall: 按现在偏好推荐",
        "scene_commute_to_work",
        ScheduleType.STANDARD,
        primary_binding=binding,
    ) == "memory_update"

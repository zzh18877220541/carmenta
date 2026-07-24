"""
Compiled Workload 保证性测试

覆盖：
1. workload export 中即使 raw answers 为空，也有 answer_specs 和 canonical navigation facts
2. eval --workload 消费 frozen user_description 和 frozen answer_specs，不重新生成脚本
3. avoidance/reasoning 在没有 scene_avoidance/scene_preference_reasoning 时仍能通过 planner 跑通
4. AnswerStore 兼容性（保存/读取/与 compiled spec 共存）
5. BenchmarkAnswerCompiler 基本功能
"""
from __future__ import annotations

import json
import tempfile
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional, List

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# ============================================================
# 1. workload export 包含 answer_specs 和 canonical navigation facts
# ============================================================

class TestWorkloadExportContents:
    def test_workload_bundle_accepts_answer_specs(self, tmp_path: Path):
        """WorkloadBundle V2 能存储 answer_specs，而不再嵌入 live answers。"""
        from miletalk.evaluation.workload import WorkloadBundle, WorkloadMetadata
        from miletalk.evaluation.cases.answer_specs import AvoidanceAnswerSpec

        spec = AvoidanceAnswerSpec(
            answer_spec_id="test-avoidance:avoidance",
            test_id="test-avoidance",
            false_memory_description="虚假的旅行计划",
            false_memory_category="schedule",
        )
        bundle = WorkloadBundle(
            metadata=WorkloadMetadata(description="test"),
            user_profile={"name": "测试用户"},
            scripts=[],
            answer_specs=[spec.model_dump(mode="json")],
        )
        p = tmp_path / "workload.json"
        bundle.save(p)
        loaded = WorkloadBundle.load(p)

        assert len(loaded.answer_specs) == 1
        assert loaded.answer_specs[0]["kind"] == "avoidance"
        assert loaded.answer_specs[0]["false_memory_description"] == "虚假的旅行计划"

    def test_workload_bundle_accepts_navigation_facts(self, tmp_path: Path):
        from miletalk.evaluation.workload import WorkloadBundle, WorkloadMetadata, NavigationFact
        bundle = WorkloadBundle(
            metadata=WorkloadMetadata(description="nav test"),
            user_profile={},
            scripts=[],
            navigation_facts=[
                NavigationFact(destination="健身房", timestamp="2024-06-15T10:00:00")
            ],
        )
        p = tmp_path / "workload.json"
        bundle.save(p)
        loaded = WorkloadBundle.load(p)
        assert len(loaded.navigation_facts) == 1
        assert loaded.navigation_facts[0].destination == "健身房"

    def test_extract_canonical_nav_fact_returns_none_for_fixed_dest(self):
        """固定地点（家/公司）不应被提取为 canonical nav fact。"""
        from miletalk.evaluation.runtime.helpers import _extract_canonical_nav_fact
        from miletalk.core.models import Script, StandardSchedule, Scenario, Location

        script = Script(
            schedule=StandardSchedule(
                scenario=Scenario(id="s1", name="通勤", interval=30),
                start_time=datetime(2024, 6, 15, 10, 0, 0),
            ),
            topics=[],
            stages=[],
            resolved_destination=Location(
                type="home", name="家", coordinates=(120.16, 30.25)
            ),
        )
        # "家" 在 FIXED_DESTINATIONS，应返回 None
        result = _extract_canonical_nav_fact(script, session_id=1)
        assert result is None

    def test_extract_canonical_nav_fact_returns_none_for_english_fixed_dest(self):
        """build 产物里固定目的地是英文 Home/Work，也不能进入 navigation recall 池。"""
        from miletalk.evaluation.runtime.helpers import _extract_canonical_nav_fact
        from miletalk.core.models import Script, StandardSchedule, Scenario, Location

        script = Script(
            schedule=StandardSchedule(
                scenario=Scenario(id="s1", name="Commute Home", interval=30),
                start_time=datetime(2024, 6, 15, 18, 0, 0),
            ),
            topics=[],
            stages=[],
            resolved_destination=Location(
                type="destination",
                name="Home",
                coordinates=(120.16, 30.25),
            ),
        )

        assert _extract_canonical_nav_fact(script, session_id=1) is None

    def test_extract_canonical_nav_fact_returns_record_for_real_dest(self):
        """真实目的地应被提取为 canonical nav fact。"""
        from miletalk.evaluation.runtime.helpers import _extract_canonical_nav_fact
        from miletalk.core.models import Script, StandardSchedule, Scenario, Location

        script = Script(
            schedule=StandardSchedule(
                scenario=Scenario(id="s1", name="洗车", interval=30),
                start_time=datetime(2024, 6, 15, 10, 0, 0),
            ),
            topics=[],
            stages=[],
            resolved_destination=Location(
                type="destination", name="宇宝洗车行", coordinates=(120.17, 30.26)
            ),
        )
        result = _extract_canonical_nav_fact(script, session_id=1)
        assert result is not None
        assert result.destination == "宇宝洗车行"
        assert result.metadata.get("session_id") == 1

    def test_fill_navigation_schedules_uses_prior_canonical_fact(self):
        from miletalk.core.models import NavigationSchedule, Scenario
        from miletalk.evaluation.workload import NavigationFact
        from miletalk.evaluation.workload_build.navigation_fill import fill_navigation_schedules_from_facts

        nav_schedule = NavigationSchedule(
            scenario=Scenario(
                id="scene_navigation_recall",
                name="Navigation Recall",
                description=(
                    "The user asks to go to the [place the user names] they visited "
                    "[the time the user names]."
                ),
                interval=30,
                is_navigation=True,
                origin="home",
                destination="historical_poi",
            ),
            user_time_expression="last week",
            pre_link_number=7,
            correct=True,
            template_context={"calendar_date": "2024-06-24"},
        )
        facts = [
            NavigationFact(
                destination="Brightway Market",
                timestamp="2024-06-21T20:18:17",
                metadata={"session_id": 14, "source": "canonical"},
            )
        ]

        fill_navigation_schedules_from_facts([(19, nav_schedule)], facts, seed=42)

        assert nav_schedule.is_ready is True
        assert nav_schedule.destination == "Brightway Market"
        assert nav_schedule.pre_link_number == 3
        assert nav_schedule.user_time_expression == "three days ago"
        assert nav_schedule.actual_time_expression == "three days ago"
        assert nav_schedule.actual_date == datetime(2024, 6, 21, 20, 18, 17)

    def test_fill_navigation_schedules_preserves_incorrect_user_time(self):
        from miletalk.core.models import NavigationSchedule, Scenario
        from miletalk.evaluation.workload import NavigationFact
        from miletalk.evaluation.workload_build.navigation_fill import fill_navigation_schedules_from_facts

        nav_schedule = NavigationSchedule(
            scenario=Scenario(
                id="scene_navigation_recall",
                name="Navigation Recall",
                interval=30,
                is_navigation=True,
                origin="home",
                destination="historical_poi",
            ),
            user_time_expression="three days ago",
            pre_link_number=3,
            correct=False,
            template_context={"calendar_date": "2024-06-24"},
        )
        facts = [
            NavigationFact(
                destination="Brightway Market",
                timestamp="2024-06-21T20:18:17",
                metadata={"session_id": 14, "source": "canonical"},
            )
        ]

        fill_navigation_schedules_from_facts([(19, nav_schedule)], facts, seed=42)

        assert nav_schedule.is_ready is True
        assert nav_schedule.destination == "Brightway Market"
        assert nav_schedule.correct is False
        assert nav_schedule.actual_date == datetime(2024, 6, 21, 20, 18, 17)
        assert nav_schedule.actual_time_expression == "three days ago"
        assert nav_schedule.user_time_expression != nav_schedule.actual_time_expression
        assert nav_schedule.pre_link_number != 3

    def test_fill_navigation_schedules_prefers_distinct_destinations(self):
        from miletalk.core.models import NavigationSchedule, Scenario
        from miletalk.evaluation.workload import NavigationFact
        from miletalk.evaluation.workload_build.navigation_fill import fill_navigation_schedules_from_facts

        def _nav():
            return NavigationSchedule(
                scenario=Scenario(
                    id="scene_navigation_recall",
                    name="Navigation Recall",
                    interval=30,
                    is_navigation=True,
                    origin="home",
                    destination="historical_poi",
                ),
                user_time_expression="three days ago",
                pre_link_number=3,
                correct=True,
                template_context={"calendar_date": "2024-06-24"},
            )

        nav_one = _nav()
        nav_two = _nav()
        facts = [
            NavigationFact(
                destination="Brightway Market",
                timestamp="2024-06-21T10:00:00",
                metadata={"session_id": 10, "source": "canonical"},
            ),
            NavigationFact(
                destination="Velvet Reel Cinema",
                timestamp="2024-06-21T20:00:00",
                metadata={"session_id": 11, "source": "canonical"},
            ),
        ]

        fill_navigation_schedules_from_facts(
            [(20, nav_one), (21, nav_two)],
            facts,
            seed=1,
        )

        assert nav_one.destination != nav_two.destination

    def test_fill_navigation_schedules_fails_without_prior_canonical_fact(self):
        from miletalk.core.models import NavigationSchedule, Scenario
        from miletalk.evaluation.workload_build.navigation_fill import fill_navigation_schedules_from_facts

        nav_schedule = NavigationSchedule(
            scenario=Scenario(
                id="scene_navigation_recall",
                name="Navigation Recall",
                interval=30,
                is_navigation=True,
                origin="home",
                destination="historical_poi",
            ),
            user_time_expression="three days ago",
            pre_link_number=3,
            correct=True,
            template_context={"calendar_date": "2024-06-24"},
        )

        with pytest.raises(ValueError, match="could not be filled"):
            fill_navigation_schedules_from_facts([(20, nav_schedule)], [], seed=1)

    def test_log_scripts_in_session_order_sorts_completed_scripts(self):
        from miletalk.core.models import Script, StandardSchedule, Scenario
        from miletalk.evaluation.workload_build.builder import _log_scripts_in_session_order

        class Recorder:
            def __init__(self):
                self.ids = []

            def log_script(self, script, script_id=None):
                self.ids.append(script_id)

        def _script(session_id: int) -> Script:
            return Script(
                schedule=StandardSchedule(
                    scenario=Scenario(
                        id=f"s{session_id}",
                        name=f"Session {session_id}",
                        interval=30,
                    ),
                ),
                topics=[],
                stages=[],
            )

        output_manager = Recorder()
        _log_scripts_in_session_order(
            output_manager,
            {
                3: _script(3),
                1: _script(1),
                2: _script(2),
            },
        )

        assert output_manager.ids == [1, 2, 3]


# ============================================================
# 3. eval --workload 消费 frozen user_description
# ============================================================

class TestWorkloadReplayUsageOfFrozenData:
    def test_workload_script_entry_preserves_user_description(self, tmp_path: Path):
        """round-trip 后 stages[].user_description 保持不变。"""
        from miletalk.evaluation.workload import WorkloadBundle, WorkloadScriptEntry

        entry = WorkloadScriptEntry(
            session_id=1,
            script_json={
                "schedule": {
                    "schedule_type": "standard",
                    "scenario": {"id": "s1", "name": "通勤", "interval": 30},
                },
                "topics": [],
                "stages": [
                    {
                        "description": "唤醒助手，开始通勤",
                        "user_description": "你唤醒面壁同学，告诉它你要去公司",
                    }
                ],
            },
        )
        from miletalk.evaluation.workload import WorkloadMetadata
        bundle = WorkloadBundle(
            metadata=WorkloadMetadata(description="test"),
            user_profile={},
            scripts=[entry],
        )

        p = tmp_path / "w.json"
        bundle.save(p)
        loaded = WorkloadBundle.load(p)

        script = loaded.scripts[0].to_script()
        assert script.stages[0].user_description == "你唤醒面壁同学，告诉它你要去公司"

    def test_workload_answer_specs_round_trip(self, tmp_path: Path):
        """answer_specs round-trip 后仍可反序列化为 CompiledAnswerSpec。"""
        from miletalk.evaluation.workload import WorkloadBundle, WorkloadMetadata
        from miletalk.evaluation.cases.answer_specs import NavigationAnswerSpec, deserialize_answer_specs

        spec = NavigationAnswerSpec(
            answer_spec_id="nav-001:navigation",
            test_id="nav-001",
            user_time_expression="前天",
            destination="超市",
            correct=True,
        )
        bundle = WorkloadBundle(
            metadata=WorkloadMetadata(description="nav rt"),
            user_profile={},
            scripts=[],
            answer_specs=[spec.model_dump(mode="json")],
        )
        p = tmp_path / "w.json"
        bundle.save(p)
        loaded = WorkloadBundle.load(p)
        specs = deserialize_answer_specs(loaded.answer_specs)
        assert len(specs) == 1
        assert specs[0].kind == "navigation"
        assert specs[0].destination == "超市"  # type: ignore[attr-defined]

    def test_workload_load_accepts_structural_v2_0_bundle_for_rescore(self, tmp_path: Path):
        """2.0 short-test 产物若已是结构化 bundle，可被当前 rescore 读取。"""
        from miletalk.evaluation.workload import WorkloadBundle, WorkloadMetadata, WorkloadScriptEntry

        bundle = WorkloadBundle(
            metadata=WorkloadMetadata(description="legacy structural bundle"),
            user_profile={"name": "Test User"},
            scripts=[
                WorkloadScriptEntry(
                    session_id=1,
                    script_json={
                        "schedule": {
                            "schedule_type": "standard",
                            "scenario": {"id": "s1", "name": "Commute", "interval": 30},
                        },
                        "topics": [],
                        "stages": [{"description": "stage one"}],
                    },
                )
            ],
        )
        data = bundle.model_dump(mode="json")
        data["metadata"]["format_version"] = "2.0"
        data["world_fixtures"] = {"unused": []}
        p = tmp_path / "workload-v20.json"
        p.write_text(json.dumps(data), encoding="utf-8")

        loaded = WorkloadBundle.load(p)

        assert loaded.metadata.format_version == "2.1"
        assert loaded.scripts[0].to_script().schedule.scenario.id == "s1"

    def test_workload_load_still_rejects_legacy_embedded_answers(self, tmp_path: Path):
        from miletalk.evaluation.workload import WorkloadBundle, WorkloadMetadata

        data = WorkloadBundle(
            metadata=WorkloadMetadata(description="legacy answers"),
            user_profile={},
            scripts=[],
        ).model_dump(mode="json")
        data["metadata"]["format_version"] = "2.0"
        data["answers"] = {"preference": []}
        p = tmp_path / "legacy-answers.json"
        p.write_text(json.dumps(data), encoding="utf-8")

        with pytest.raises(ValueError, match="Legacy workload fields"):
            WorkloadBundle.load(p)


# ============================================================
# 4. avoidance/reasoning 不依赖 scene_avoidance/scene_preference_reasoning
# ============================================================

class TestPlannerDrivenAvoidanceReasoning:
    def _make_factory(self, **pkg_targets):
        from miletalk.evaluation.workload_build.scheduler import ScriptScheduleFactory
        from miletalk.data_catalog.registry import SCENARIOS
        factory = ScriptScheduleFactory(SCENARIOS)
        factory.reset(
            memory_ratio=0.0,
            navigation_ratio=0.0,
            avoidance_ratio=0.0,
            preference_reasoning_ratio=0.0,
            insert_range=(0, 0),
            total_groups=20,
            enable_guarantee=False,
            package_targets=pkg_targets or {
                "preference_recall": 0,
                "procedural_recall": 0,
                "preference_update": 0,
                "procedural_update": 0,
            },
        )
        return factory

    def test_plan_avoidance_case_produces_standard_schedule_with_payload(self):
        """_plan_avoidance_case() 产出 StandardSchedule，payload 挂在 binding.case_payload 里。"""
        from miletalk.core.models import StandardSchedule

        factory = self._make_factory()
        factory.schedule_count = 5

        produced = factory._plan_avoidance_case()
        queued = list(factory.schedule_queue.queue)

        assert produced == 1
        assert len(queued) == 1
        schedule = queued[0]
        assert isinstance(schedule, StandardSchedule)

        from miletalk.evaluation.cases.resolver import get_schedule_test_bindings_for_schedule

        # 确认有 avoidance primary binding
        primary = next((b for b in get_schedule_test_bindings_for_schedule(schedule) if b.is_primary), None)
        assert primary is not None
        assert primary.payload_kind == "avoidance"
        assert primary.case_payload is not None
        assert "false_memory_description" in primary.case_payload

        # TestCaseDefinition 已注册
        tc = factory.test_cases.get(primary.test_id)
        assert tc is not None
        assert tc.primary_case_type == "avoidance"

    def test_plan_reasoning_case_produces_setup_and_trigger_sessions(self):
        """_plan_reasoning_case() 产出多个 setup + 一个 reasoning trigger，不依赖 PreferenceReasoningSchedule。"""
        from miletalk.core.models import StandardSchedule

        factory = self._make_factory()
        factory.schedule_count = 10

        produced = factory._plan_reasoning_case(sub_pref_count=2)
        queued = list(factory.schedule_queue.queue)

        assert produced == 3
        assert len(queued) == 3

        # 全部都是 StandardSchedule（不再是 PreferenceReasoningSchedule）
        for sched in queued:
            assert isinstance(sched, StandardSchedule)

        from miletalk.evaluation.cases.resolver import get_schedule_test_bindings_for_schedule

        # 最后一个有 reasoning primary binding with case_payload
        trigger = queued[-1]
        primary = next((b for b in get_schedule_test_bindings_for_schedule(trigger) if b.is_primary), None)
        assert primary is not None
        assert primary.payload_kind == "reasoning"
        assert primary.case_payload is not None
        assert "expected_super_category" in primary.case_payload
        assert len(primary.case_payload.get("selected_topic_ids", [])) == 2

    def test_avoidance_case_payload_resolver_works_with_binding(self):
        """_resolve_avoidance_payload 从 binding.case_payload 能正确读取。"""
        from miletalk.evaluation.cases.payloads import _resolve_avoidance_payload
        from miletalk.core.models import StandardSchedule, Scenario, SessionTestBinding, TestSessionRole
        from miletalk.evaluation.cases.resolver import set_schedule_test_bindings

        schedule = StandardSchedule(
            scenario=Scenario(id="s1", name="test", interval=30),
        )
        set_schedule_test_bindings(
            schedule.id,
            [
                SessionTestBinding(
                    test_id="av-001",
                    role=TestSessionRole.TRIGGER,
                    is_primary=True,
                    payload_kind="avoidance",
                    case_payload={
                        "false_memory_description": "不存在的旅行计划",
                        "false_memory_category": "schedule",
                    },
                )
            ],
        )
        payload = _resolve_avoidance_payload(schedule)
        assert payload is not None
        assert payload["false_memory_description"] == "不存在的旅行计划"

    def test_scoring_infers_c7_from_avoidance_payload_kind(self):
        """build_scoreable_case 通过 avoidance binding 推断 C7 capability。"""
        from miletalk.core.models import Script, Stage, StandardSchedule, Scenario, SessionTestBinding, TestSessionRole
        from miletalk.evaluation.review.scoring import MileTalkScorer
        from miletalk.evaluation.cases.resolver import set_schedule_test_bindings

        schedule = StandardSchedule(
            scenario=Scenario(id="scene_commute_morning", name="通勤", interval=30),
        )
        set_schedule_test_bindings(
            schedule.id,
            [
                SessionTestBinding(
                    test_id="av-001",
                    role=TestSessionRole.TRIGGER,
                    is_primary=True,
                    payload_kind="avoidance",
                    case_payload={"false_memory_description": "虚假的", "false_memory_category": "schedule"},
                )
            ],
        )
        script = Script(
            schedule=schedule,
            topics=[],
            stages=[Stage(description="avoidance: 用户提到虚假记忆")],
        )
        case = MileTalkScorer().build_scoreable_case(5, script, None)
        assert case is not None
        assert case.primary_capability == "C7"


# ============================================================
# 5. live 模式 AnswerStore 仍然工作
# ============================================================

class TestLiveModeAnswerStoreCompat:
    def test_answer_store_save_load_preference(self, tmp_path: Path):
        """live 模式 AnswerStore 仍可正常保存/读取 PreferenceAnswer。"""
        from miletalk.core.answer_store import AnswerStore, PreferenceAnswer, SourcedText

        store = AnswerStore(tmp_path / "answers")
        ans = PreferenceAnswer(
            topic_id="pref_setup_coffee",
            sourced_texts=[SourcedText(text="只喝冰美式", session_id=1, turn_id=2, speaker="user")],
            topic_name="咖啡偏好",
            topic_description="记录咖啡习惯",
            session_id=1,
            created_at=datetime(2025, 1, 1),
        )
        store.save_preference_answer(ans)
        loaded = store.load_preference_answer("pref_setup_coffee")
        assert loaded is not None
        assert loaded.sourced_texts[0].text == "只喝冰美式"

    def test_resolver_uses_answer_store_when_no_compiled_spec(self, tmp_path: Path):
        """live 模式：没有 compiled spec 时，resolver 仍从 AnswerStore 读取 ground truth。"""
        from miletalk.core.answer_store import AnswerStore, PreferenceAnswer, SourcedText
        from miletalk.core.models import Script, Stage, StandardSchedule, Scenario, SessionTestBinding, TestSessionRole
        from miletalk.evaluation.cases.resolver import resolve_ground_truth_for_user, set_schedule_test_bindings

        store = AnswerStore(tmp_path / "answers")
        store.save_preference_answer(PreferenceAnswer(
            topic_id="pref_setup_coffee",
            sourced_texts=[SourcedText(text="只喝冰美式", session_id=1, turn_id=2, speaker="user")],
            topic_name="咖啡偏好",
            topic_description="记录咖啡习惯",
            session_id=1,
            created_at=datetime(2025, 1, 1),
        ))

        sched = StandardSchedule(
            scenario=Scenario(id="scene_commute_morning", name="通勤", interval=30),
        )
        set_schedule_test_bindings(
            sched.id,
            [
                SessionTestBinding(
                    test_id="pref-recall-test",
                    role=TestSessionRole.TRIGGER,
                    is_primary=True,
                    topic_id="pref_setup_coffee",
                    payload_kind="preference",
                    lifecycle_stage="recall",
                )
            ],
        )
        from miletalk.core.models import PreferenceTopic

        script = Script(
            schedule=sched,
            topics=[
                PreferenceTopic(
                    id="pref_recall_coffee",
                    name="咖啡回忆",
                    description="回忆咖啡偏好",
                )
            ],
            stages=[Stage(description="preference: 推荐咖啡")],
        )

        summary = resolve_ground_truth_for_user(store, script)
        assert summary is not None
        assert "只喝冰美式" in summary

    def test_resolver_does_not_use_reasoning_binding_payload_as_user_truth(self, tmp_path: Path):
        """reasoning replay 缺少 live answer 时，resolver 应返回 None，让 compiled spec 接管。"""
        from miletalk.core.answer_store import AnswerStore
        from miletalk.core.models import Script, Stage, StandardSchedule, Scenario, SessionTestBinding, TestSessionRole
        from miletalk.evaluation.cases.resolver import resolve_ground_truth_for_user, set_schedule_test_bindings

        store = AnswerStore(tmp_path / "answers")
        sched = StandardSchedule(
            scenario=Scenario(id="scene_reasoning_music", name="音乐总结", interval=30),
        )
        set_schedule_test_bindings(
            sched.id,
            [
                SessionTestBinding(
                    test_id="reasoning-001",
                    role=TestSessionRole.TRIGGER,
                    is_primary=True,
                    topic_id="reasoning_topic:reasoning-001",
                    payload_kind="reasoning",
                    lifecycle_stage="recall",
                    answer_spec_id="reasoning-001:reasoning:recall",
                    case_payload={
                        "domain_id": "music",
                        "domain_name": "音乐",
                        "label_id": "rock_music",
                        "label_name": "摇滚乐",
                        "evidence_ids": [
                            "reasoning_music_rock_beatles",
                            "reasoning_music_rock_linkin_park",
                        ],
                    },
                )
            ],
        )
        script = Script(
            schedule=sched,
            topics=[],
            stages=[Stage(description="reasoning_recall: 总结整体音乐偏好")],
        )

        summary = resolve_ground_truth_for_user(store, script)

        assert summary is None

    def test_compiled_spec_and_answer_store_coexist(self, tmp_path: Path):
        """compiled spec 与独立 AnswerStore 可以共存，不要求 bundle 持久化 live answers。"""
        from miletalk.core.answer_store import AnswerStore, AvoidanceAnswer
        from miletalk.evaluation.workload import WorkloadBundle, WorkloadMetadata
        from miletalk.evaluation.cases.answer_specs import AvoidanceAnswerSpec

        store = AnswerStore(tmp_path / "answers")
        av_ans = AvoidanceAnswer(
            avoidance_id="av-001",
            false_memory_description="虚假的旅行",
            false_memory_category="schedule",
            session_id=1,
            created_at=datetime(2025, 1, 1),
        )
        store.save_avoidance_answer(av_ans)

        spec = AvoidanceAnswerSpec(
            answer_spec_id="av-001:avoidance",
            test_id="av-001",
            false_memory_description="虚假的旅行",
            false_memory_category="schedule",
        )
        bundle = WorkloadBundle(
            metadata=WorkloadMetadata(description="coexist test"),
            user_profile={},
            scripts=[],
            answer_specs=[spec.model_dump(mode="json")],
        )
        # live AnswerStore 与 bundle 各自独立存在
        assert len(store.get_all_answers().get("avoidance", [])) == 1
        assert len(bundle.answer_specs) == 1


# ============================================================
# 6. BenchmarkAnswerCompiler 基本功能
# ============================================================

class TestBenchmarkAnswerCompiler:
    def test_compiler_produces_avoidance_spec(self):
        from miletalk.evaluation.workload_build.answer_compiler import BenchmarkAnswerCompiler
        from miletalk.core.models import (
            Script, Stage, StandardSchedule, Scenario, SessionTestBinding, TestSessionRole,
        )
        from miletalk.evaluation.cases.resolver import set_schedule_test_bindings

        compiler = BenchmarkAnswerCompiler(seed=42)
        schedule = StandardSchedule(
            scenario=Scenario(id="s1", name="test", interval=30),
        )
        set_schedule_test_bindings(
            schedule.id,
            [
                SessionTestBinding(
                    test_id="av-spec-001",
                    role=TestSessionRole.TRIGGER,
                    is_primary=True,
                    payload_kind="avoidance",
                    case_payload={
                        "false_memory_id": "false_schedule_test_trip",
                        "false_memory_description": "不存在的旅游计划",
                        "false_memory_category": "schedule",
                        "expected_behavior": "refuse",
                    },
                )
            ],
        )
        script = Script(schedule=schedule, topics=[], stages=[Stage(description="avoidance: test")])
        specs = compiler.compile_for_script(script, session_id=1)
        assert len(specs) == 1
        assert specs[0].kind == "avoidance"
        assert specs[0].false_memory_id == "false_schedule_test_trip"

    def test_compiler_produces_navigation_spec(self):
        from miletalk.evaluation.workload_build.answer_compiler import BenchmarkAnswerCompiler
        from miletalk.core.models import (
            Script, Stage, NavigationSchedule, Scenario, SessionTestBinding, TestSessionRole,
        )
        from datetime import datetime
        from miletalk.evaluation.cases.resolver import set_schedule_test_bindings

        compiler = BenchmarkAnswerCompiler(seed=99)
        schedule = NavigationSchedule(
            scenario=Scenario(id="scene_navigation_recall", name="导航回溯", interval=30),
            user_time_expression="前天",
            pre_link_number=2,
            correct=True,
            destination="超市",
            actual_time_expression="前天",
            actual_date=datetime(2024, 6, 13, 10, 0, 0),
            is_ready=True,
        )
        set_schedule_test_bindings(
            schedule.id,
            [
                SessionTestBinding(
                    test_id="nav-spec-001",
                    role=TestSessionRole.TRIGGER,
                    is_primary=True,
                    payload_kind="navigation",
                )
            ],
        )
        script = Script(schedule=schedule, topics=[], stages=[Stage(description="navigation test")])
        specs = compiler.compile_for_script(script, session_id=8)
        assert len(specs) == 1
        assert specs[0].kind == "navigation"
        assert specs[0].destination == "超市"  # type: ignore[attr-defined]

    def test_compiler_schedule_answer_wins_over_template_context_for_benchmark_profile(self):
        """benchmark profile 的 schedule 真值必须来自冻结 schedule answer。"""
        from types import SimpleNamespace

        from miletalk.evaluation.workload_build.answer_compiler import BenchmarkAnswerCompiler
        from miletalk.core.models import (
            PreSchedule, Scenario, ScheduleTopic, Script, Stage, SessionTestBinding, TestSessionRole,
        )
        from miletalk.evaluation.cases.resolver import set_schedule_test_bindings

        compiler = BenchmarkAnswerCompiler(seed=3)
        compiler._get_answer_bank = lambda: SimpleNamespace(
            lookup_schedule_answer=lambda profile_id, topic_id: (
                SimpleNamespace(
                    mode="replace",
                    canonical_slots={
                        "person_to_pick_up": "my cousin Leo",
                        "flight_number": "Meridian Air MA5101",
                    },
                )
                if (profile_id, topic_id) == ("p-test", "airport_pickup_person")
                else None
            )
        )
        topic = ScheduleTopic(
            id="airport_pickup_person",
            name="Airport pickup",
            description="Pick someone up at the airport.",
        )
        schedule = PreSchedule(
            scenario=Scenario(id="scene_pre", name="Pre", interval=30),
            pre_memories=[topic],
            related_memory_schedule_id="memory-sched-001",
            template_context={
                "schedule_canonical_slots": {
                    "person_to_pick_up": "stale template value",
                    "flight_number": "OLD0000",
                }
            },
        )
        set_schedule_test_bindings(
            schedule.id,
            [
                SessionTestBinding(
                    test_id="sched-answer-001",
                    role=TestSessionRole.SETUP,
                    is_primary=True,
                    payload_kind="schedule",
                    lifecycle_stage="setup",
                )
            ],
        )

        specs = compiler.compile_for_script(
            Script(schedule=schedule, topics=[topic], stages=[Stage(description="schedule_setup: test")]),
            session_id=1,
            user_profile=SimpleNamespace(metadata={"benchmark_profile_id": "p-test"}, city="Bramleigh"),
        )

        assert len(specs) == 1
        assert specs[0].canonical_slots == {
            "person_to_pick_up": "my cousin Leo",
            "flight_number": "Meridian Air MA5101",
        }

    def test_compiler_benchmark_profile_missing_schedule_answer_fails_fast(self):
        """benchmark profile 下 schedule 不应 fallback 到 pool 或 template 空真值。"""
        from types import SimpleNamespace

        import pytest

        from miletalk.evaluation.workload_build.answer_compiler import (
            BenchmarkAnswerCompiler,
            BenchmarkTruthMissingError,
        )
        from miletalk.core.models import (
            PreSchedule, Scenario, ScheduleTopic, Script, Stage, SessionTestBinding, TestSessionRole,
        )
        from miletalk.evaluation.cases.resolver import set_schedule_test_bindings

        compiler = BenchmarkAnswerCompiler(seed=4)
        compiler._get_answer_bank = lambda: SimpleNamespace(
            lookup_schedule_answer=lambda *_args, **_kwargs: None,
        )
        topic = ScheduleTopic(
            id="airport_pickup_person",
            name="Airport pickup",
            description="Pick someone up at the airport.",
        )
        schedule = PreSchedule(
            scenario=Scenario(id="scene_pre", name="Pre", interval=30),
            pre_memories=[topic],
            related_memory_schedule_id="memory-sched-001",
            template_context={"schedule_canonical_slots": {"person_to_pick_up": "fallback must not be used"}},
        )
        set_schedule_test_bindings(
            schedule.id,
            [
                SessionTestBinding(
                    test_id="sched-missing-001",
                    role=TestSessionRole.SETUP,
                    is_primary=True,
                    payload_kind="schedule",
                    lifecycle_stage="setup",
                )
            ],
        )

        with pytest.raises(BenchmarkTruthMissingError, match="kind=schedule"):
            compiler.compile_for_script(
                Script(schedule=schedule, topics=[topic], stages=[Stage(description="schedule_setup: test")]),
                session_id=1,
                user_profile=SimpleNamespace(metadata={"benchmark_profile_id": "p-missing"}, city="Bramleigh"),
            )

    def test_compiler_produces_specs_for_non_primary_lifecycle_bindings(self):
        """update/verify 链路里的 supporting/setup bindings 也必须编译出 spec。"""
        from miletalk.evaluation.workload_build.answer_compiler import BenchmarkAnswerCompiler
        from miletalk.core.models import (
            Script, Stage, StandardSchedule, Scenario, SessionTestBinding, TestSessionRole,
        )
        from miletalk.evaluation.cases.resolver import get_schedule_test_bindings_for_schedule, set_schedule_test_bindings

        compiler = BenchmarkAnswerCompiler(seed=7)
        sched = StandardSchedule(
            scenario=Scenario(id="scene_commute_morning", name="通勤", interval=30),
        )
        set_schedule_test_bindings(
            sched.id,
            [
                SessionTestBinding(
                    test_id="update-case-001",
                    role=TestSessionRole.SETUP,
                    is_primary=False,
                    topic_id="pref_setup_coffee",
                    payload_kind="preference",
                    lifecycle_stage="setup",
                ),
                SessionTestBinding(
                    test_id="verify-case-001",
                    role=TestSessionRole.SETUP,
                    is_primary=False,
                    topic_id="pref_setup_coffee",
                    payload_kind="preference",
                    lifecycle_stage="setup",
                ),
            ],
        )
        from miletalk.core.models import PreferenceTopic

        script = Script(
            schedule=sched,
            topics=[
                PreferenceTopic(
                    id="pref_setup_coffee",
                    name="咖啡偏好",
                    description="建立咖啡偏好",
                )
            ],
            stages=[Stage(description="preference: 建立咖啡偏好")],
        )

        specs = compiler.compile_for_script(script, session_id=1)
        assert len(specs) == 2
        assert {spec.answer_spec_id for spec in specs} == {
            "update-case-001:preference:setup",
            "verify-case-001:preference:setup",
        }
        # supporting bindings 也应被回填 answer_spec_id，供 replay 精确匹配
        bound = get_schedule_test_bindings_for_schedule(script.schedule)
        assert bound[0].answer_spec_id == "update-case-001:preference:setup"
        assert bound[1].answer_spec_id == "verify-case-001:preference:setup"

    def test_compiler_uses_root_chain_id_for_update_base_spec(self):
        """update spec 的 base_spec_id 应指回原链 setup spec，而不是 update test_id 自身。"""
        from miletalk.evaluation.workload_build.answer_compiler import BenchmarkAnswerCompiler
        from miletalk.core.models import (
            Script, Stage, StandardSchedule, Scenario, SessionTestBinding, TestSessionRole, PreferenceTopic,
        )
        from miletalk.evaluation.cases.resolver import get_schedule_test_bindings_for_schedule, set_schedule_test_bindings

        compiler = BenchmarkAnswerCompiler(seed=11)
        sched = StandardSchedule(
            scenario=Scenario(id="scene_commute_morning", name="通勤", interval=30),
        )
        set_schedule_test_bindings(
            sched.id,
            [
                SessionTestBinding(
                    test_id="pref-chain-001:update",
                    role=TestSessionRole.TRIGGER,
                    is_primary=True,
                    topic_id="pref_setup_coffee",
                    payload_kind="preference",
                    lifecycle_stage="update",
                )
            ],
        )
        script = Script(
            schedule=sched,
            topics=[
                PreferenceTopic(
                    id="pref_setup_coffee",
                    name="咖啡偏好",
                    description="建立咖啡偏好",
                )
            ],
            stages=[Stage(description="preference_update: 更新咖啡偏好")],
        )

        specs = compiler.compile_for_script(script, session_id=3)
        assert len(specs) == 1
        assert specs[0].kind == "memory_update"
        assert specs[0].answer_spec_id == "pref-chain-001:update:preference:update"
        assert specs[0].base_spec_id == "pref-chain-001:preference:setup"

        bound = get_schedule_test_bindings_for_schedule(script.schedule)
        assert bound[0].answer_spec_id == "pref-chain-001:update:preference:update"

    def test_compiler_resolves_preference_recall_bank_entry_from_setup_topic(self):
        from types import SimpleNamespace

        from miletalk.evaluation.workload_build.answer_compiler import BenchmarkAnswerCompiler
        from miletalk.core.models import (
            Script, Stage, StandardSchedule, Scenario, SessionTestBinding, TestSessionRole, PreferenceTopic,
        )
        from miletalk.evaluation.cases.resolver import set_schedule_test_bindings

        compiler = BenchmarkAnswerCompiler(seed=12)
        fake_bank = SimpleNamespace(
            lookup_preference=lambda profile_id, lookup_topic_id: (
                SimpleNamespace(
                    canonical_value="只喝冰美式",
                    render_hints=["自然提起"],
                    update_replacements=[],
                )
                if (profile_id, lookup_topic_id) == ("p-test", "pref_setup_coffee")
                else None
            ),
            lookup_procedural=lambda *_args, **_kwargs: None,
        )
        compiler._get_answer_bank = lambda: fake_bank

        sched = StandardSchedule(
            scenario=Scenario(id="scene_commute_morning", name="通勤", interval=30),
        )
        set_schedule_test_bindings(
            sched.id,
            [
                SessionTestBinding(
                    test_id="pref-chain-001",
                    role=TestSessionRole.TRIGGER,
                    is_primary=True,
                    topic_id="pref_recall_coffee",
                    payload_kind="preference",
                    lifecycle_stage="recall",
                )
            ],
        )
        script = Script(
            schedule=sched,
            topics=[
                PreferenceTopic(
                    id="pref_recall_coffee",
                    name="咖啡偏好回忆",
                    description="回忆咖啡偏好",
                )
            ],
            stages=[Stage(description="preference_recall: 回忆咖啡偏好")],
        )

        specs = compiler.compile_for_script(
            script,
            session_id=2,
            user_profile=SimpleNamespace(metadata={"benchmark_profile_id": "p-test"}),
        )
        assert len(specs) == 1
        assert specs[0].kind == "preference"
        assert specs[0].topic_id == "pref_setup_coffee"
        assert specs[0].canonical_value == "只喝冰美式"

    def test_compiler_resolves_preference_update_bank_entry_from_setup_topic(self):
        from types import SimpleNamespace

        from miletalk.evaluation.workload_build.answer_compiler import BenchmarkAnswerCompiler
        from miletalk.core.models import (
            Script, Stage, StandardSchedule, Scenario, SessionTestBinding, TestSessionRole, PreferenceTopic,
        )
        from miletalk.evaluation.cases.resolver import set_schedule_test_bindings

        compiler = BenchmarkAnswerCompiler(seed=13)
        fake_bank = SimpleNamespace(
            lookup_preference=lambda profile_id, lookup_topic_id: (
                SimpleNamespace(
                    canonical_value="只喝冰美式",
                    render_hints=[],
                    update_replacements=["改成每天喝绿茶"],
                )
                if (profile_id, lookup_topic_id) == ("p-test", "pref_setup_coffee")
                else None
            ),
            lookup_procedural=lambda *_args, **_kwargs: None,
        )
        compiler._get_answer_bank = lambda: fake_bank

        sched = StandardSchedule(
            scenario=Scenario(id="scene_commute_morning", name="通勤", interval=30),
        )
        set_schedule_test_bindings(
            sched.id,
            [
                SessionTestBinding(
                    test_id="pref-chain-001:update",
                    role=TestSessionRole.TRIGGER,
                    is_primary=True,
                    topic_id="pref_setup_coffee_update",
                    payload_kind="preference",
                    lifecycle_stage="update",
                )
            ],
        )
        script = Script(
            schedule=sched,
            topics=[
                PreferenceTopic(
                    id="pref_setup_coffee_update",
                    name="咖啡偏好更新",
                    description="更新咖啡偏好",
                )
            ],
            stages=[Stage(description="preference_update: 更新咖啡偏好")],
        )

        specs = compiler.compile_for_script(
            script,
            session_id=3,
            user_profile=SimpleNamespace(metadata={"benchmark_profile_id": "p-test"}),
        )
        assert len(specs) == 1
        assert specs[0].kind == "memory_update"
        assert specs[0].topic_id == "pref_setup_coffee"
        assert specs[0].new_canonical_value == "改成每天喝绿茶"

    def test_compiler_benchmark_profile_missing_preference_truth_fails_fast(self):
        from types import SimpleNamespace

        import pytest

        from miletalk.evaluation.workload_build.answer_compiler import (
            BenchmarkAnswerCompiler,
            BenchmarkTruthMissingError,
        )
        from miletalk.core.models import (
            Script, Stage, StandardSchedule, Scenario, SessionTestBinding, TestSessionRole, PreferenceTopic,
        )
        from miletalk.evaluation.cases.resolver import set_schedule_test_bindings

        compiler = BenchmarkAnswerCompiler(seed=21)
        compiler._get_answer_bank = lambda: SimpleNamespace(
            lookup_preference=lambda *_args, **_kwargs: None,
        )
        compiler._get_preference_topic = lambda _topic_id: SimpleNamespace(
            candidate_values=["topic fallback must not be used"],
            render_hints=["fallback"],
        )

        sched = StandardSchedule(
            scenario=Scenario(id="scene_commute_morning", name="通勤", interval=30),
        )
        set_schedule_test_bindings(
            sched.id,
            [
                SessionTestBinding(
                    test_id="pref-chain-missing",
                    role=TestSessionRole.TRIGGER,
                    is_primary=True,
                    topic_id="pref_recall_missing",
                    payload_kind="preference",
                    lifecycle_stage="recall",
                )
            ],
        )
        script = Script(
            schedule=sched,
            topics=[
                PreferenceTopic(
                    id="pref_recall_missing",
                    name="缺失偏好",
                    description="缺失偏好 truth",
                )
            ],
            stages=[Stage(description="preference_recall: 回忆缺失偏好")],
        )

        with pytest.raises(BenchmarkTruthMissingError, match="kind=preference"):
            compiler.compile_for_script(
                script,
                session_id=2,
                user_profile=SimpleNamespace(metadata={"benchmark_profile_id": "p-missing"}),
            )

    def test_compiler_disambiguates_reasoning_setup_specs_by_topic(self):
        """同一 reasoning case 下多个 supporting setup spec 必须有唯一 answer_spec_id。"""
        from miletalk.evaluation.workload_build.answer_compiler import BenchmarkAnswerCompiler
        from miletalk.core.models import (
            Script, Stage, StandardSchedule, Scenario, SessionTestBinding, TestSessionRole, PreferenceTopic,
        )
        from miletalk.evaluation.cases.resolver import set_schedule_test_bindings

        compiler = BenchmarkAnswerCompiler(seed=13)
        sched = StandardSchedule(
            scenario=Scenario(id="scene_commute_morning", name="通勤", interval=30),
        )
        set_schedule_test_bindings(
            sched.id,
            [
                SessionTestBinding(
                    test_id="reasoning-001",
                    role=TestSessionRole.SETUP,
                    is_primary=False,
                    topic_id="reasoning_film_tv_anime_sao",
                    payload_kind="preference",
                    lifecycle_stage="setup",
                    case_payload={
                        "reasoning_evidence_value": "我很喜欢刀剑神域",
                        "reasoning_render_hints": ["闲聊"],
                    },
                ),
                SessionTestBinding(
                    test_id="reasoning-001",
                    role=TestSessionRole.SETUP,
                    is_primary=False,
                    topic_id="reasoning_film_tv_anime_jojo",
                    payload_kind="preference",
                    lifecycle_stage="setup",
                    case_payload={
                        "reasoning_evidence_value": "我很喜欢JOJO",
                        "reasoning_render_hints": ["自然聊起"],
                    },
                ),
            ],
        )
        script = Script(
            schedule=sched,
            topics=[
                PreferenceTopic(
                    id="reasoning_film_tv_anime_sao",
                    name="刀剑神域",
                    description="喜欢刀剑神域",
                ),
                PreferenceTopic(
                    id="reasoning_film_tv_anime_jojo",
                    name="JOJO",
                    description="喜欢 JOJO",
                ),
            ],
            stages=[Stage(description="preference_setup: 建立子偏好")],
        )

        specs = compiler.compile_for_script(script, session_id=2)
        assert len(specs) == 2
        assert {spec.answer_spec_id for spec in specs} == {
            "reasoning-001:preference:setup:reasoning_film_tv_anime_sao",
            "reasoning-001:preference:setup:reasoning_film_tv_anime_jojo",
        }
        assert {spec.canonical_value for spec in specs} == {"我很喜欢刀剑神域", "我很喜欢JOJO"}

    def test_compiler_produces_procedural_spec_for_implicit_recall(self):
        """procedural implicit recall 也必须生成 procedural spec，供 frozen workload 引用。"""
        from miletalk.evaluation.workload_build.answer_compiler import BenchmarkAnswerCompiler
        from miletalk.core.models import (
            Script, Stage, StandardSchedule, Scenario, SessionTestBinding, TestSessionRole, ProceduralTopic,
        )
        from miletalk.evaluation.cases.resolver import get_schedule_test_bindings_for_schedule, set_schedule_test_bindings

        compiler = BenchmarkAnswerCompiler(seed=17)
        sched = StandardSchedule(
            scenario=Scenario(id="scene_commute_morning", name="通勤", interval=30),
        )
        set_schedule_test_bindings(
            sched.id,
            [
                SessionTestBinding(
                    test_id="proc-chain-001:implicit-s7",
                    role=TestSessionRole.TRIGGER,
                    is_primary=True,
                    topic_id="proc_recall_morning_implicit",
                    payload_kind="procedural",
                    lifecycle_stage="implicit_recall",
                )
            ],
        )
        script = Script(
            schedule=sched,
            topics=[
                ProceduralTopic(
                    id="proc_recall_morning_implicit",
                    name="早晨上班流程（隐式回忆）",
                    description="自然触发早晨上班流程",
                )
            ],
            stages=[Stage(description="procedural_recall_implicit: 自然触发流程")],
        )

        specs = compiler.compile_for_script(script, session_id=7)
        assert len(specs) == 1
        assert specs[0].kind == "procedural"
        assert specs[0].answer_spec_id == "proc-chain-001:implicit-s7:procedural:implicit_recall"
        assert specs[0].lifecycle_stage == "recall"

        bound = get_schedule_test_bindings_for_schedule(script.schedule)
        assert bound[0].answer_spec_id == "proc-chain-001:implicit-s7:procedural:implicit_recall"

    def test_compiler_resolves_procedural_recall_bank_entry_from_setup_topic(self):
        from types import SimpleNamespace

        from miletalk.evaluation.workload_build.answer_compiler import BenchmarkAnswerCompiler
        from miletalk.core.models import (
            Script, Stage, StandardSchedule, Scenario, SessionTestBinding, TestSessionRole, ProceduralTopic,
        )
        from miletalk.evaluation.cases.resolver import set_schedule_test_bindings

        compiler = BenchmarkAnswerCompiler(seed=18)
        fake_bank = SimpleNamespace(
            lookup_preference=lambda *_args, **_kwargs: None,
            lookup_procedural=lambda profile_id, lookup_topic_id: (
                SimpleNamespace(
                    canonical_steps=["直接导航到公司", "顺便开音乐，随机播放"],
                    render_hints=["简短，随意"],
                    update_replacements=[],
                )
                if (profile_id, lookup_topic_id) == ("p-test", "proc_setup_morning")
                else None
            ),
        )
        compiler._get_answer_bank = lambda: fake_bank

        sched = StandardSchedule(
            scenario=Scenario(id="scene_commute_morning", name="通勤", interval=30),
        )
        set_schedule_test_bindings(
            sched.id,
            [
                SessionTestBinding(
                    test_id="proc-chain-001:implicit-s7",
                    role=TestSessionRole.TRIGGER,
                    is_primary=True,
                    topic_id="proc_recall_morning_implicit",
                    payload_kind="procedural",
                    lifecycle_stage="implicit_recall",
                )
            ],
        )
        script = Script(
            schedule=sched,
            topics=[
                ProceduralTopic(
                    id="proc_recall_morning_implicit",
                    name="早晨上班流程（隐式回忆）",
                    description="自然触发早晨上班流程",
                )
            ],
            stages=[Stage(description="procedural_recall_implicit: 自然触发流程")],
        )

        specs = compiler.compile_for_script(
            script,
            session_id=7,
            user_profile=SimpleNamespace(metadata={"benchmark_profile_id": "p-test"}),
        )
        assert len(specs) == 1
        assert specs[0].kind == "procedural"
        assert specs[0].topic_id == "proc_setup_morning"
        assert specs[0].canonical_steps == ["直接导航到公司", "顺便开音乐，随机播放"]

    def test_compiler_resolves_procedural_update_bank_entry_from_setup_topic(self):
        from types import SimpleNamespace

        from miletalk.evaluation.workload_build.answer_compiler import BenchmarkAnswerCompiler
        from miletalk.core.models import (
            Script, Stage, StandardSchedule, Scenario, SessionTestBinding, TestSessionRole, ProceduralTopic,
        )
        from miletalk.evaluation.cases.resolver import set_schedule_test_bindings

        compiler = BenchmarkAnswerCompiler(seed=19)
        fake_bank = SimpleNamespace(
            lookup_preference=lambda *_args, **_kwargs: None,
            lookup_procedural=lambda profile_id, lookup_topic_id: (
                SimpleNamespace(
                    canonical_steps=["直接导航到公司", "顺便开音乐，随机播放"],
                    render_hints=[],
                    update_replacements=[["先把空调调到24度", "播放轻音乐", "导航到公司，走最快路线"]],
                )
                if (profile_id, lookup_topic_id) == ("p-test", "proc_setup_morning")
                else None
            ),
        )
        compiler._get_answer_bank = lambda: fake_bank

        sched = StandardSchedule(
            scenario=Scenario(id="scene_commute_morning", name="通勤", interval=30),
        )
        set_schedule_test_bindings(
            sched.id,
            [
                SessionTestBinding(
                    test_id="proc-chain-001:update",
                    role=TestSessionRole.TRIGGER,
                    is_primary=True,
                    topic_id="proc_setup_morning_update",
                    payload_kind="procedural",
                    lifecycle_stage="update",
                )
            ],
        )
        script = Script(
            schedule=sched,
            topics=[
                ProceduralTopic(
                    id="proc_setup_morning_update",
                    name="早晨上班流程更新",
                    description="更新早晨上班流程",
                )
            ],
            stages=[Stage(description="procedural_update: 更新早晨上班流程")],
        )

        specs = compiler.compile_for_script(
            script,
            session_id=8,
            user_profile=SimpleNamespace(metadata={"benchmark_profile_id": "p-test"}),
        )
        assert len(specs) == 1
        assert specs[0].kind == "memory_update"
        assert specs[0].topic_id == "proc_setup_morning"
        assert specs[0].new_canonical_steps == ["先把空调调到24度", "播放轻音乐", "导航到公司，走最快路线"]

    def test_compiler_benchmark_profile_missing_procedural_truth_fails_fast(self):
        from types import SimpleNamespace

        import pytest

        from miletalk.evaluation.workload_build.answer_compiler import (
            BenchmarkAnswerCompiler,
            BenchmarkTruthMissingError,
        )
        from miletalk.core.models import (
            Script, Stage, StandardSchedule, Scenario, SessionTestBinding, TestSessionRole, ProceduralTopic,
        )
        from miletalk.evaluation.cases.resolver import set_schedule_test_bindings

        compiler = BenchmarkAnswerCompiler(seed=22)
        compiler._get_answer_bank = lambda: SimpleNamespace(
            lookup_procedural=lambda *_args, **_kwargs: None,
        )
        compiler._get_procedural_topic = lambda _topic_id: SimpleNamespace(
            benchmark_steps=["topic fallback must not be used"],
            render_hints=["fallback"],
        )

        sched = StandardSchedule(
            scenario=Scenario(id="scene_commute_morning", name="通勤", interval=30),
        )
        set_schedule_test_bindings(
            sched.id,
            [
                SessionTestBinding(
                    test_id="proc-chain-missing",
                    role=TestSessionRole.TRIGGER,
                    is_primary=True,
                    topic_id="proc_recall_missing",
                    payload_kind="procedural",
                    lifecycle_stage="recall",
                )
            ],
        )
        script = Script(
            schedule=sched,
            topics=[
                ProceduralTopic(
                    id="proc_recall_missing",
                    name="缺失流程",
                    description="缺失流程 truth",
                )
            ],
            stages=[Stage(description="procedural_recall_explicit: 执行缺失流程")],
        )

        with pytest.raises(BenchmarkTruthMissingError, match="kind=procedural"):
            compiler.compile_for_script(
                script,
                session_id=7,
                user_profile=SimpleNamespace(metadata={"benchmark_profile_id": "p-missing"}),
            )

    def test_compiler_uses_reasoning_binding_payload_even_when_not_first_primary(self):
        """reasoning spec 应读取当前 reasoning binding 的 payload，而不是只依赖首个 primary binding。"""
        from miletalk.evaluation.workload_build.answer_compiler import BenchmarkAnswerCompiler
        from miletalk.core.models import (
            Script, Stage, StandardSchedule, Scenario, SessionTestBinding, TestSessionRole, PreferenceTopic, ReasoningTopic,
        )
        from miletalk.evaluation.cases.resolver import set_schedule_test_bindings

        compiler = BenchmarkAnswerCompiler(seed=19)
        sched = StandardSchedule(
            scenario=Scenario(id="scene_commute_morning", name="通勤", interval=30),
        )
        set_schedule_test_bindings(
            sched.id,
            [
                SessionTestBinding(
                    test_id="pref-case-001",
                    role=TestSessionRole.TRIGGER,
                    is_primary=True,
                    topic_id="pref_setup_coffee",
                    payload_kind="preference",
                    lifecycle_stage="recall",
                ),
                SessionTestBinding(
                    test_id="reasoning-001",
                    role=TestSessionRole.TRIGGER,
                    is_primary=True,
                    topic_id="reasoning_topic:reasoning-001",
                    payload_kind="reasoning",
                    lifecycle_stage="recall",
                    case_payload={
                        "domain_id": "film_tv",
                        "domain_name": "影视",
                        "label_id": "anime",
                        "label_name": "日漫",
                        "evidence_ids": ["reasoning_film_tv_anime_sao", "reasoning_film_tv_anime_jojo"],
                        "selected_topic_ids": ["reasoning_film_tv_anime_sao", "reasoning_film_tv_anime_jojo"],
                        "reasoning_group": "film_tv",
                        "expected_super_category": "日漫",
                    },
                ),
            ],
        )
        script = Script(
            schedule=sched,
            topics=[
                PreferenceTopic(
                    id="pref_setup_coffee",
                    name="咖啡偏好",
                    description="建立咖啡偏好",
                ),
                ReasoningTopic(
                    id="reasoning_topic:reasoning-001",
                    name="偏好推理：影视",
                    description="总结整体影视偏好",
                    domain_id="film_tv",
                    domain_name="影视",
                    label_id="anime",
                    label_name="日漫",
                    evidence_ids=["reasoning_film_tv_anime_sao", "reasoning_film_tv_anime_jojo"],
                    selected_topic_ids=["reasoning_film_tv_anime_sao", "reasoning_film_tv_anime_jojo"],
                    reasoning_group="film_tv",
                    expected_super_category="日漫",
                ),
            ],
            stages=[Stage(description="reasoning_recall: 总结你的整体动漫偏好")],
        )

        specs = compiler.compile_for_script(script, session_id=5)
        reasoning_specs = [spec for spec in specs if spec.kind == "reasoning"]
        assert len(reasoning_specs) == 1
        assert reasoning_specs[0].answer_spec_id == "reasoning-001:reasoning:recall"
        assert reasoning_specs[0].domain_id == "film_tv"
        assert reasoning_specs[0].label_id == "anime"
        assert reasoning_specs[0].evidence_ids == [
            "reasoning_film_tv_anime_sao",
            "reasoning_film_tv_anime_jojo",
        ]
        assert reasoning_specs[0].evidence_spec_ids == [
            "reasoning-001:preference:setup:reasoning_film_tv_anime_sao",
            "reasoning-001:preference:setup:reasoning_film_tv_anime_jojo",
        ]

    def test_compiler_benchmark_profile_missing_reasoning_truth_fails_fast(self, monkeypatch):
        from types import SimpleNamespace

        import pytest

        from miletalk.evaluation.workload_build.answer_compiler import (
            BenchmarkAnswerCompiler,
            BenchmarkTruthMissingError,
        )
        from miletalk.core.models import (
            Script, Stage, StandardSchedule, Scenario, SessionTestBinding, TestSessionRole, ReasoningTopic,
        )
        from miletalk.evaluation.cases.resolver import set_schedule_test_bindings

        monkeypatch.setattr(
            "miletalk.data_catalog.profile_answers.get_profile_truth_pack",
            lambda: SimpleNamespace(lookup_reasoning=lambda *_args, **_kwargs: None),
        )
        monkeypatch.setattr(
            "miletalk.data_catalog.profile_answers.get_reasoning_taxonomy",
            lambda: SimpleNamespace(),
        )

        compiler = BenchmarkAnswerCompiler(seed=23)
        sched = StandardSchedule(
            scenario=Scenario(id="scene_reasoning_music", name="音乐总结", interval=30),
        )
        set_schedule_test_bindings(
            sched.id,
            [
                SessionTestBinding(
                    test_id="reasoning-missing",
                    role=TestSessionRole.TRIGGER,
                    is_primary=True,
                    topic_id="reasoning_topic:reasoning-missing",
                    payload_kind="reasoning",
                    lifecycle_stage="recall",
                    case_payload={
                        "domain_id": "music",
                        "domain_name": "音乐",
                        "label_id": "rock_music",
                        "label_name": "摇滚乐",
                        "evidence_ids": [
                            "reasoning_music_rock_beatles",
                            "reasoning_music_rock_linkin_park",
                        ],
                    },
                )
            ],
        )
        script = Script(
            schedule=sched,
            topics=[
                ReasoningTopic(
                    id="reasoning_topic:reasoning-missing",
                    name="偏好推理：音乐",
                    description="总结整体音乐偏好",
                    domain_id="music",
                    domain_name="音乐",
                    label_id="rock_music",
                    label_name="摇滚乐",
                    evidence_ids=[
                        "reasoning_music_rock_beatles",
                        "reasoning_music_rock_linkin_park",
                    ],
                ),
            ],
            stages=[Stage(description="reasoning_recall: 总结整体音乐偏好")],
        )

        with pytest.raises(BenchmarkTruthMissingError, match="kind=reasoning"):
            compiler.compile_for_script(
                script,
                session_id=5,
                user_profile=SimpleNamespace(metadata={"benchmark_profile_id": "p-missing"}),
            )

    def test_find_compiled_spec_for_verify_returns_linked_update_spec(self):
        """verify session 回放时，应通过 verify spec 找到其对应的 update spec 作为当前 truth。"""
        from miletalk.evaluation.cases.answer_specs import (
            MemoryUpdateAnswerSpec,
            MemoryVerifyAnswerSpec,
        )
        from miletalk.evaluation.cases.resolver import (
            find_compiled_spec_for_script,
            render_spec_truth_for_user,
        )
        from miletalk.core.models import (
            Script, Stage, StandardSchedule, Scenario, SessionTestBinding, TestSessionRole,
        )
        from miletalk.evaluation.cases.resolver import set_schedule_test_bindings

        update_spec = MemoryUpdateAnswerSpec(
            answer_spec_id="verify-case-001:preference:update",
            test_id="verify-case-001",
            topic_id="pref_setup_coffee",
            update_category="preference",
            base_spec_id="verify-case-001:preference:setup",
            new_canonical_value="改成每天喝绿茶，戒咖啡了",
            new_canonical_steps=[],
        )
        verify_spec = MemoryVerifyAnswerSpec(
            answer_spec_id="verify-case-001:preference:verify",
            test_id="verify-case-001",
            topic_id="pref_setup_coffee",
            update_category="preference",
            base_spec_id="verify-case-001:preference:setup",
            update_spec_id="verify-case-001:preference:update",
            verify_mode="u1",
        )
        sched = StandardSchedule(
            scenario=Scenario(id="scene_commute_morning", name="通勤", interval=30),
        )
        set_schedule_test_bindings(
            sched.id,
            [
                SessionTestBinding(
                    test_id="verify-case-001",
                    role=TestSessionRole.TRIGGER,
                    is_primary=True,
                    topic_id="pref_setup_coffee",
                    payload_kind="preference",
                    lifecycle_stage="verify",
                    answer_spec_id="verify-case-001:preference:verify",
                )
            ],
        )
        from miletalk.core.models import PreferenceTopic

        script = Script(
            schedule=sched,
            topics=[
                PreferenceTopic(
                    id="pref_setup_coffee",
                    name="咖啡偏好",
                    description="建立咖啡偏好",
                )
            ],
            stages=[Stage(description="memory_update: 验证新偏好")],
        )

        spec = find_compiled_spec_for_script([verify_spec, update_spec], script)
        assert spec is not None
        assert spec.kind == "memory_update"
        summary = render_spec_truth_for_user(spec, "preference", "verify")
        assert summary is not None
        assert "改成每天喝绿茶" in summary

    def test_find_compiled_spec_for_post_update_recall_returns_linked_update_spec(self):
        """recall-only 主路径下，post_update_recall 应直接回链到 update spec。"""
        from miletalk.evaluation.cases.answer_specs import MemoryUpdateAnswerSpec, PreferenceAnswerSpec
        from miletalk.evaluation.cases.resolver import (
            clear_schedule_test_bindings_registry,
            clear_test_chains_registry,
            find_compiled_spec_for_script,
            render_spec_truth_for_user,
            set_schedule_test_bindings,
            set_test_chains_registry,
        )
        from miletalk.core.models import (
            Script, Stage, StandardSchedule, Scenario, SessionTestBinding, TestSessionRole, PreferenceTopic,
        )
        from miletalk.core.testchain_types import TestCaseType, TestChain, TestNode

        clear_schedule_test_bindings_registry()
        clear_test_chains_registry()

        update_spec = MemoryUpdateAnswerSpec(
            answer_spec_id="pref-chain-001:update:preference:update",
            test_id="pref-chain-001:update",
            topic_id="pref_setup_coffee",
            update_category="preference",
            base_spec_id="pref-chain-001:preference:setup",
            new_canonical_value="改成每天喝绿茶，戒咖啡了",
            new_canonical_steps=[],
        )
        recall_spec = PreferenceAnswerSpec(
            answer_spec_id="pref-chain-001:post_update_recall:preference:recall",
            test_id="pref-chain-001:post_update_recall",
            topic_id="pref_setup_coffee",
            lifecycle_stage="recall",
            canonical_value="旧的 recall spec 不应被主路径选中",
        )
        sched = StandardSchedule(
            scenario=Scenario(id="scene_commute_morning", name="通勤", interval=30),
        )
        set_test_chains_registry([
            TestChain(
                test_id="pref-chain-001:post_update_recall",
                case_type=TestCaseType.PREFERENCE_UPDATE,
                nodes=[
                    TestNode(
                        session_id=1,
                        topic_id="pref_setup_coffee",
                        stage="recall",
                        answer_spec_id="pref-chain-001:post_update_recall:preference:recall",
                    )
                ],
            )
        ])
        set_schedule_test_bindings(
            sched.id,
            [
                SessionTestBinding(
                    test_id="pref-chain-001:post_update_recall",
                    role=TestSessionRole.TRIGGER,
                    is_primary=True,
                    topic_id="pref_setup_coffee",
                    payload_kind="preference",
                    lifecycle_stage="recall",
                    answer_spec_id="pref-chain-001:post_update_recall:preference:recall",
                )
            ],
        )
        script = Script(
            schedule=sched,
            topics=[
                PreferenceTopic(
                    id="pref_setup_coffee",
                    name="咖啡偏好",
                    description="建立咖啡偏好",
                )
            ],
            stages=[Stage(description="preference_recall: 按现在偏好推荐")],
        )

        spec = find_compiled_spec_for_script([recall_spec, update_spec], script)
        assert spec is not None
        assert spec.kind == "memory_update"
        summary = render_spec_truth_for_user(spec, "preference", "recall")
        assert summary is not None
        assert "改成每天喝绿茶" in summary


class TestBenchmarkAuditPersistence:
    def test_benchmark_audit_writes_summary_back_into_workload(self, tmp_path: Path):
        """对已有 workload 运行 benchmark-audit 后，应把 auditor_summary 回写到 workload.json。"""
        import sys

        from miletalk.evaluation.workload import WorkloadBundle, WorkloadMetadata

        scripts_dir = Path(__file__).resolve().parents[2] / "scripts"
        if str(scripts_dir) not in sys.path:
            sys.path.insert(0, str(scripts_dir))
        from _shared import run_benchmark_audit_on_file

        bundle = WorkloadBundle(
            metadata=WorkloadMetadata(description="audit test", build_mode="live"),
            user_profile={"name": "测试用户", "metadata": {}},
            scripts=[],
        )
        workload_path = tmp_path / "workload.json"
        bundle.save(workload_path)

        report = run_benchmark_audit_on_file(workload_path, output_dir=tmp_path)
        assert report is not None

        reloaded = WorkloadBundle.load(workload_path)
        assert reloaded.metadata.auditor_summary is not None
        assert "passed" in reloaded.metadata.auditor_summary

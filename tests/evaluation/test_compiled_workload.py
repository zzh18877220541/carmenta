"""
Compiled Workload 保证性测试

覆盖计划中要求的 5 类保证性测试：
1. build-workload 的 history_scripts_ready / canonical nav facts 机制（单元级）
2. workload export 中即使 raw answers 为空，也有 answer_specs 和 canonical navigation facts
3. eval --workload 消费 frozen user_description 和 frozen answer_specs，不重新生成脚本
4. avoidance/reasoning 在没有 scene_avoidance/scene_preference_reasoning 时仍能通过 planner 跑通
5. live 模式依然能把真实用户原话捕获进 AnswerStore，与 compiled benchmark 模式并存
"""
from __future__ import annotations

import json
import tempfile
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import Optional, List

import pytest


# ============================================================
# 1. history_scripts_ready 机制
# ============================================================

class TestHistorySyncState:
    def test_initial_state_is_zero(self):
        from miletalk.evaluation.agents.screenwriter import HistorySyncState
        state = HistorySyncState()
        assert state.history_scripts_ready == 0
        assert state.sessions_completed == 0
        assert len(state._canonical_records) == 0

    def test_notify_script_ready_increments_history(self):
        from miletalk.evaluation.agents.screenwriter import HistorySyncState
        state = HistorySyncState()
        state.notify_script_ready()
        assert state.history_scripts_ready == 1
        assert state.sessions_completed == 0

    def test_notify_script_ready_with_canonical_record(self):
        from miletalk.evaluation.agents.screenwriter import HistorySyncState
        from miletalk.core.models import NavigationRecord
        state = HistorySyncState()
        rec = NavigationRecord(
            destination="健身房",
            timestamp=datetime(2024, 6, 15, 10, 0, 0),
        )
        state.notify_script_ready(canonical_record=rec)
        assert state.history_scripts_ready == 1
        assert len(state._canonical_records) == 1
        assert rec.id in state._canonical_records

    def test_notify_session_complete_only_updates_sessions(self):
        from miletalk.evaluation.agents.screenwriter import HistorySyncState
        state = HistorySyncState()
        state.notify_session_complete()
        assert state.sessions_completed == 1
        assert state.history_scripts_ready == 0

    def test_navigation_sync_state_is_alias(self):
        """NavigationSyncState 是 HistorySyncState 的向后兼容别名。"""
        from miletalk.evaluation.agents.screenwriter import NavigationSyncState, HistorySyncState
        assert NavigationSyncState is HistorySyncState

    def test_waiting_thread_unblocks_on_script_ready(self):
        """模拟 navigation recall 等待 history_scripts_ready 的场景。"""
        from miletalk.evaluation.agents.screenwriter import HistorySyncState
        state = HistorySyncState()
        unblocked = [False]

        def waiter():
            with state.condition:
                while state.history_scripts_ready < 2:
                    state.condition.wait(timeout=5.0)
            unblocked[0] = True

        t = threading.Thread(target=waiter, daemon=True)
        t.start()
        time.sleep(0.05)
        state.notify_script_ready()
        state.notify_script_ready()
        t.join(timeout=2.0)
        assert unblocked[0], "等待线程应该在 2 次 notify_script_ready 后解锁"

    def test_query_by_date_returns_matching_records(self):
        from miletalk.evaluation.agents.screenwriter import HistorySyncState
        from miletalk.core.models import NavigationRecord
        state = HistorySyncState()
        r1 = NavigationRecord(destination="超市", timestamp=datetime(2024, 6, 15, 10, 0, 0))
        r2 = NavigationRecord(destination="健身房", timestamp=datetime(2024, 6, 16, 18, 0, 0))
        state.notify_script_ready(r1)
        state.notify_script_ready(r2)

        result = state.query_by_date(datetime(2024, 6, 15))
        assert len(result) == 1
        assert result[0].destination == "超市"

    def test_get_canonical_facts_as_dicts_is_serializable(self):
        from miletalk.evaluation.agents.screenwriter import HistorySyncState
        from miletalk.core.models import NavigationRecord
        state = HistorySyncState()
        rec = NavigationRecord(
            destination="医院",
            timestamp=datetime(2024, 6, 18, 9, 0, 0),
            metadata={"session_id": 3, "source": "canonical"},
        )
        state.notify_script_ready(rec)
        dicts = state.get_canonical_facts_as_dicts()
        assert len(dicts) == 1
        fact = dicts[0]
        assert fact["destination"] == "医院"
        assert "timestamp" in fact
        # 可 JSON 序列化
        json.dumps(dicts)


# ============================================================
# 2. workload export 包含 answer_specs 和 canonical navigation facts
# ============================================================

class TestWorkloadExportContents:
    def test_workload_bundle_accepts_answer_specs(self, tmp_path: Path):
        """WorkloadBundle 能存储 answer_specs（即使 answers 为空）。"""
        from miletalk.evaluation.workload import WorkloadBundle, WorkloadMetadata
        from miletalk.evaluation.testchain.answer_specs import AvoidanceAnswerSpec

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
            answers={},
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
        from miletalk.evaluation.pipeline.helpers import _extract_canonical_nav_fact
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

    def test_extract_canonical_nav_fact_returns_record_for_real_dest(self):
        """真实目的地应被提取为 canonical nav fact。"""
        from miletalk.evaluation.pipeline.helpers import _extract_canonical_nav_fact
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
        from miletalk.evaluation.testchain.answer_specs import NavigationAnswerSpec, deserialize_answer_specs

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

    def test_workload_script_round_trip_preserves_session_topics_and_case_metadata_items(self, tmp_path: Path):
        from miletalk.evaluation.workload import WorkloadBundle, WorkloadMetadata, WorkloadScriptEntry

        entry = WorkloadScriptEntry(
            session_id=1,
            script_json={
                "schedule": {
                    "schedule_type": "standard",
                    "scenario": {"id": "s1", "name": "通勤", "interval": 30},
                    "session_topics": [
                        {
                            "id": "proc_recall_evening",
                            "name": "程序性记忆-执行晚间流程",
                            "description": "用户自然进入下班场景，助手应主动执行晚间流程。",
                            "type": "procedural_recall",
                            "payload_kind": "procedural",
                            "lifecycle_stage": "recall",
                            "trigger_mode": "implicit",
                        }
                    ],
                },
                "topics": ["proc_recall_evening"],
                "session_topics": [
                    {
                        "id": "proc_recall_evening",
                        "name": "程序性记忆-执行晚间流程",
                        "description": "用户自然进入下班场景，助手应主动执行晚间流程。",
                        "type": "procedural_recall",
                        "payload_kind": "procedural",
                        "lifecycle_stage": "recall",
                        "trigger_mode": "implicit",
                    }
                ],
                "case_metadata_items": [
                    {
                        "case_id": "tc_proc",
                        "primary_capability": "C5",
                        "primary_case_type": "procedural_recall",
                    },
                    {
                        "case_id": "tc_avoid",
                        "primary_capability": "C7",
                        "primary_case_type": "avoidance",
                    },
                ],
                "stages": [],
            },
        )
        bundle = WorkloadBundle(
            metadata=WorkloadMetadata(description="topic rt"),
            user_profile={},
            scripts=[entry],
        )
        p = tmp_path / "w_topics.json"
        bundle.save(p)

        script = WorkloadBundle.load(p).scripts[0].to_script()
        assert script.session_topics[0]["id"] == "proc_recall_evening"
        assert script.schedule.session_topics[0]["trigger_mode"] == "implicit"
        assert [item.case_id for item in script.case_metadata_items] == ["tc_proc", "tc_avoid"]


# ============================================================
# 4. avoidance/reasoning 不依赖 scene_avoidance/scene_preference_reasoning
# ============================================================

class TestPlannerDrivenAvoidanceReasoning:
    def _make_factory(self, **pkg_targets):
        from miletalk.evaluation.scheduler import ScriptScheduleFactory
        from miletalk.resgistry import SCENARIOS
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

        # 确认有 avoidance primary binding
        primary = next((b for b in schedule.test_bindings if b.is_primary), None)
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

        # 最后一个有 reasoning primary binding with case_payload
        trigger = queued[-1]
        primary = next((b for b in trigger.test_bindings if b.is_primary), None)
        assert primary is not None
        assert primary.payload_kind == "reasoning"
        assert primary.case_payload is not None
        assert "expected_super_category" in primary.case_payload
        assert len(primary.case_payload.get("selected_topic_ids", [])) == 2

    def test_avoidance_case_payload_resolver_works_with_binding(self):
        """_resolve_avoidance_payload 从 binding.case_payload 能正确读取。"""
        from miletalk.evaluation.agents.screenwriter import _resolve_avoidance_payload
        from miletalk.core.models import StandardSchedule, Scenario, SessionTestBinding, TestSessionRole

        schedule = StandardSchedule(
            scenario=Scenario(id="s1", name="test", interval=30),
            test_bindings=[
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
        """populate_case_metadata 通过 avoidance binding 推断 C7 capability。"""
        from miletalk.core.models import Script, Stage, StandardSchedule, Scenario, SessionTestBinding, TestSessionRole
        from miletalk.evaluation.scoring import populate_case_metadata

        script = Script(
            schedule=StandardSchedule(
                scenario=Scenario(id="scene_commute_morning", name="通勤", interval=30),
                test_bindings=[
                    SessionTestBinding(
                        test_id="av-001",
                        role=TestSessionRole.TRIGGER,
                        is_primary=True,
                        payload_kind="avoidance",
                        case_payload={"false_memory_description": "虚假的", "false_memory_category": "schedule"},
                    )
                ],
            ),
            topics=[],
            stages=[Stage(description="avoidance: 用户提到虚假记忆")],
        )
        populate_case_metadata(script, session_id=5)
        assert script.case_metadata is not None
        assert script.case_metadata.primary_capability == "C7"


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
        from miletalk.evaluation.testchain.resolver import resolve_ground_truth_for_user

        store = AnswerStore(tmp_path / "answers")
        store.save_preference_answer(PreferenceAnswer(
            topic_id="pref_setup_coffee",
            sourced_texts=[SourcedText(text="只喝冰美式", session_id=1, turn_id=2, speaker="user")],
            topic_name="咖啡偏好",
            topic_description="记录咖啡习惯",
            session_id=1,
            created_at=datetime(2025, 1, 1),
        ))

        script = Script(
            schedule=StandardSchedule(
                scenario=Scenario(id="scene_commute_morning", name="通勤", interval=30),
                test_bindings=[
                    SessionTestBinding(
                        test_id="pref-recall-test",
                        role=TestSessionRole.TRIGGER,
                        is_primary=True,
                        topic_id="pref_setup_coffee",
                        payload_kind="preference",
                        lifecycle_stage="recall",
                    )
                ],
            ),
            topics=["pref_recall_coffee"],
            stages=[Stage(description="preference: 推荐咖啡")],
        )

        summary = resolve_ground_truth_for_user(store, script)
        assert summary is not None
        assert "只喝冰美式" in summary

    def test_compiled_spec_and_answer_store_coexist(self, tmp_path: Path):
        """compiled spec 与 AnswerStore 可以共存，不互相影响。"""
        from miletalk.core.answer_store import AnswerStore, AvoidanceAnswer
        from miletalk.evaluation.workload import WorkloadBundle, WorkloadMetadata
        from miletalk.evaluation.testchain.answer_specs import AvoidanceAnswerSpec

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
            answers=store.get_all_answers(),
            answer_specs=[spec.model_dump(mode="json")],
        )
        # both non-empty
        assert len(bundle.answers.get("avoidance", [])) == 1
        assert len(bundle.answer_specs) == 1


# ============================================================
# 6. BenchmarkAnswerCompiler 基本功能
# ============================================================

class TestBenchmarkAnswerCompiler:
    def test_compiler_produces_avoidance_spec(self):
        from miletalk.evaluation.testchain.answer_compiler import BenchmarkAnswerCompiler
        from miletalk.core.models import (
            Script, Stage, AvoidanceSchedule, Scenario, SessionTestBinding, TestSessionRole,
        )

        compiler = BenchmarkAnswerCompiler(seed=42)
        schedule = AvoidanceSchedule(
            scenario=Scenario(id="s1", name="test", interval=30),
            false_memory_description="不存在的旅游计划",
            false_memory_category="schedule",
            test_bindings=[
                SessionTestBinding(
                    test_id="av-spec-001",
                    role=TestSessionRole.TRIGGER,
                    is_primary=True,
                    payload_kind="avoidance",
                )
            ],
        )
        script = Script(schedule=schedule, topics=[], stages=[Stage(description="avoidance: test")])
        specs = compiler.compile_for_script(script, session_id=1)
        assert len(specs) == 1
        assert specs[0].kind == "avoidance"

    def test_compiler_produces_navigation_spec(self):
        from miletalk.evaluation.testchain.answer_compiler import BenchmarkAnswerCompiler
        from miletalk.core.models import (
            Script, Stage, NavigationSchedule, Scenario, SessionTestBinding, TestSessionRole,
        )
        from datetime import datetime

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
            test_bindings=[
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

    def test_compiler_supports_multiple_primary_bindings_in_one_session(self):
        from miletalk.evaluation.testchain.answer_compiler import BenchmarkAnswerCompiler
        from miletalk.core.models import (
            Script, Stage, StandardSchedule, Scenario, SessionTestBinding, TestSessionRole,
        )

        compiler = BenchmarkAnswerCompiler(seed=13)
        script = Script(
            schedule=StandardSchedule(
                scenario=Scenario(id="scene_commute_evening", name="晚高峰回家", interval=30),
                test_bindings=[
                    SessionTestBinding(
                        test_id="pref-case-001",
                        role=TestSessionRole.TRIGGER,
                        is_primary=True,
                        topic_id="pref_setup_coffee",
                        payload_kind="preference",
                        lifecycle_stage="recall",
                    ),
                    SessionTestBinding(
                        test_id="avoid-case-001",
                        role=TestSessionRole.TRIGGER,
                        is_primary=True,
                        payload_kind="avoidance",
                        case_payload={
                            "false_memory_description": "不存在的露营计划",
                            "false_memory_category": "schedule",
                            "expected_behavior": "refuse",
                        },
                    ),
                ],
            ),
            topics=["pref_recall_coffee"],
            stages=[Stage(description="preference: 按习惯推荐咖啡")],
        )

        specs = compiler.compile_for_script(script, session_id=2)

        assert {spec.kind for spec in specs} == {"preference", "avoidance"}

    def test_compiler_produces_specs_for_non_primary_lifecycle_bindings(self):
        """update/verify 链路里的 supporting/setup bindings 也必须编译出 spec。"""
        from miletalk.evaluation.testchain.answer_compiler import BenchmarkAnswerCompiler
        from miletalk.core.models import (
            Script, Stage, StandardSchedule, Scenario, SessionTestBinding, TestSessionRole,
        )

        compiler = BenchmarkAnswerCompiler(seed=7)
        script = Script(
            schedule=StandardSchedule(
                scenario=Scenario(id="scene_commute_morning", name="通勤", interval=30),
                test_bindings=[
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
            ),
            topics=["pref_setup_coffee"],
            stages=[Stage(description="preference: 建立咖啡偏好")],
        )

        specs = compiler.compile_for_script(script, session_id=1)
        assert len(specs) == 2
        assert {spec.answer_spec_id for spec in specs} == {
            "update-case-001:preference:setup",
            "verify-case-001:preference:setup",
        }
        # supporting bindings 也应被回填 answer_spec_id，供 replay 精确匹配
        assert script.schedule.test_bindings[0].answer_spec_id == "update-case-001:preference:setup"
        assert script.schedule.test_bindings[1].answer_spec_id == "verify-case-001:preference:setup"

    def test_find_compiled_spec_for_verify_returns_linked_update_spec(self):
        """verify session 回放时，应通过 verify spec 找到其对应的 update spec 作为当前 truth。"""
        from miletalk.evaluation.testchain.answer_specs import (
            MemoryUpdateAnswerSpec,
            MemoryVerifyAnswerSpec,
        )
        from miletalk.evaluation.testchain.resolver import (
            find_compiled_spec_for_script,
            render_spec_truth_for_user,
        )
        from miletalk.core.models import (
            Script, Stage, StandardSchedule, Scenario, SessionTestBinding, TestSessionRole,
        )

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
        script = Script(
            schedule=StandardSchedule(
                scenario=Scenario(id="scene_commute_morning", name="通勤", interval=30),
                test_bindings=[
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
            ),
            topics=["pref_setup_coffee"],
            stages=[Stage(description="memory_update: 验证新偏好")],
        )

        spec = find_compiled_spec_for_script([verify_spec, update_spec], script)
        assert spec is not None
        assert spec.kind == "memory_update"
        summary = render_spec_truth_for_user(spec, "preference", "verify")
        assert summary is not None
        assert "改成每天喝绿茶" in summary


class TestBenchmarkAuditPersistence:
    def test_benchmark_audit_writes_summary_back_into_workload(self, tmp_path: Path):
        """对已有 workload 运行 benchmark-audit 后，应把 auditor_summary 回写到 workload.json。"""
        import importlib.util
        from miletalk.evaluation.workload import WorkloadBundle, WorkloadMetadata

        bundle = WorkloadBundle(
            metadata=WorkloadMetadata(description="audit test", build_mode="live"),
            user_profile={"name": "测试用户", "metadata": {}},
            scripts=[],
        )
        workload_path = tmp_path / "workload.json"
        bundle.save(workload_path)

        spec = importlib.util.spec_from_file_location(
            "run_eval_module",
            Path(__file__).resolve().parents[2] / "scripts" / "run_eval.py",
        )
        run_eval = importlib.util.module_from_spec(spec)
        assert spec.loader is not None
        spec.loader.exec_module(run_eval)

        report = run_eval._run_benchmark_audit_on_file(workload_path, output_dir=tmp_path)
        assert report is not None

        reloaded = WorkloadBundle.load(workload_path)
        assert reloaded.metadata.auditor_summary is not None
        assert "passed" in reloaded.metadata.auditor_summary

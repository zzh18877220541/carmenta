"""
MileTalk 评分机制测试

覆盖范围：
- metadata 从 YAML 正确加载到 Scenario/Script
- build_scoreable_case / 派生评分上下文
- C3 的 update/verify 能正确标注
- answer_correctness / action_correctness / proactivity 的分值映射符合文档
- Per-Case、Per-Capability、Overall 的公式正确
- 缺失能力类时不会伪造 overall_score
- 审计输出结构正确
"""
import pytest
import sys
from datetime import datetime
from pathlib import Path
from statistics import mean

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from miletalk.core.models import (
    PreferenceTopic,
    ProceduralTopic,
    Scenario, Script, Stage,
    StandardSchedule, MemorySchedule, ScheduleType,
    SessionTestBinding, TestSessionRole,
)
from miletalk.core.testchain_types import TestCaseType, TestChain, TestNode
from miletalk.evaluation.cases.resolver import (
    clear_schedule_test_bindings_registry,
    clear_test_chains_registry,
    set_schedule_test_bindings,
    set_test_chains_registry,
)
from miletalk.evaluation.review.scoring import (
    Capability, ALL_CAPABILITIES, CAPABILITY_NAMES,
    ScoreableCase, CaseScore, CapabilityResult, ScoringReport,
    MileTalkScorer,
    map_answer_correctness, map_action_correctness, map_proactivity,
    populate_case_metadata,
)


# ============================================================
# Fixtures
# ============================================================

def _make_scenario(id_: str = "scene_commute_to_work", **kwargs) -> Scenario:
    defaults = dict(id=id_, name="通勤", interval=60)
    defaults.update(kwargs)
    return Scenario(**defaults)


def _coerce_script_topics(raw):
    """Script.topics 需要 Topic 模型；测试里仍常用 topic id 字符串。"""
    if not raw:
        return []
    out = []
    for item in raw:
        if isinstance(item, str):
            tid = item
            if tid.startswith("proc_") or "_proc_" in tid:
                out.append(ProceduralTopic(id=tid, name=tid, description="test procedural topic"))
            else:
                out.append(PreferenceTopic(id=tid, name=tid, description="test preference topic"))
        else:
            out.append(item)
    return out


def _make_script(
    scenario: Scenario = None,
    schedule_type: ScheduleType = ScheduleType.STANDARD,
    topics=None,
    stages=None,
    **schedule_kwargs,
) -> Script:
    scenario = scenario or _make_scenario()
    if schedule_type == ScheduleType.STANDARD:
        schedule = StandardSchedule(scenario=scenario, **schedule_kwargs)
    elif schedule_type == ScheduleType.MEMORY:
        schedule = MemorySchedule(
            scenario=scenario,
            related_pre_schedule_id=schedule_kwargs.get("related_pre_schedule_id", "pre_1"),
            **{k: v for k, v in schedule_kwargs.items() if k != "related_pre_schedule_id"},
        )
    else:
        schedule = StandardSchedule(scenario=scenario, **schedule_kwargs)

    tlist = [] if topics is None else list(topics)
    return Script(
        schedule=schedule,
        topics=_coerce_script_topics(tlist),
        stages=stages or [Stage(description="test stage")],
    )


def _make_review_result(
    answer_score="correct",
    tool_classification="not_applicable",
    action_score=None,
    proactivity_score=None,
) -> dict:
    review = {
        "turn_id": 1,
        "tool_usage": {"classification": tool_classification},
        "answer_accuracy": {"score": answer_score},
    }
    if action_score:
        review["action_correctness"] = {"score": action_score}
    if proactivity_score:
        review["proactivity"] = {"score": proactivity_score}

    summary = {
        "answer_accuracy_score": answer_score,
    }
    if action_score:
        summary["action_correctness_score"] = action_score
    if proactivity_score:
        summary["proactivity_score"] = proactivity_score

    return {
        "reviews": [review],
        "session_summary": summary,
    }


def _register_update_recall_case(schedule, topic_id: str, *, test_id: str = "tc_pref:post_update_recall"):
    clear_schedule_test_bindings_registry()
    clear_test_chains_registry()
    set_test_chains_registry([
        TestChain(
            test_id=test_id,
            case_type=TestCaseType.PREFERENCE_UPDATE,
            nodes=[TestNode(session_id=4, topic_id=topic_id, stage="recall")],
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


# ============================================================
# Test: Scenario metadata loading
# ============================================================

class TestScenarioMetadata:
    def test_scenario_accepts_scoring_fields(self):
        s = Scenario(
            id="test", name="test", interval=30,
            primary_capability="C2",
            default_content_tags=["event"],
            default_difficulty_tags=["cross_session"],
            safety_sensitive=True,
        )
        assert s.primary_capability == "C2"
        assert s.default_content_tags == ["event"]
        assert s.default_difficulty_tags == ["cross_session"]
        assert s.safety_sensitive is True

    def test_scenario_defaults_when_omitted(self):
        s = Scenario(id="test", name="test", interval=30)
        assert s.primary_capability is None
        assert s.default_content_tags == []
        assert s.default_difficulty_tags == []
        assert s.safety_sensitive is False

    def test_yaml_scenarios_load_with_new_fields(self):
        from miletalk.data_catalog.registry import SCENARIOS
        temporal = next(s for s in SCENARIOS if s.id == "scene_temporal_conflict_appointment")
        assert temporal.primary_capability == "C2"
        assert "event" in temporal.default_content_tags
        assert "cross_session" in temporal.default_difficulty_tags

        # scene_avoidance 已迁移到 planner-driven，从 scenarios.yaml 删除，
        # 测试 avoidance capability 改为通过 TestCaseType / scoring 路径验证
        nav_recall = next(s for s in SCENARIOS if s.id == "scene_navigation_recall")
        assert nav_recall.primary_capability == "C2"


# ============================================================
# Test: 派生评分上下文（原 populate_case_metadata / case_metadata）
# ============================================================

class TestDerivedScoringContext:
    def test_avoidance_gets_c7(self):
        scenario = _make_scenario(id_="scene_avoidance", primary_capability="C7")
        script = _make_script(scenario=scenario)
        set_schedule_test_bindings(
            script.schedule.id,
            [
                SessionTestBinding(
                    test_id="avoid-1",
                    role=TestSessionRole.TRIGGER,
                    is_primary=True,
                    payload_kind="avoidance",
                    case_payload={
                        "false_memory_description": "不存在的旅行计划",
                        "false_memory_category": "schedule",
                    },
                ),
            ],
        )
        case = MileTalkScorer().build_scoreable_case(5, script, None)
        assert case is not None
        assert case.primary_capability == "C7"
        assert case.safety_sensitive is True
        assert "false_memory" in case.content_tags

    def test_temporal_gets_c2(self):
        scenario = _make_scenario(id_="scene_temporal_conflict_appointment", primary_capability="C2")
        script = _make_script(scenario=scenario, schedule_type=ScheduleType.MEMORY, related_pre_schedule_id="pre_1")
        case = MileTalkScorer().build_scoreable_case(3, script, None)
        assert case is not None
        assert case.primary_capability == "C2"

    def test_preference_recall_gets_c1(self):
        script = _make_script(topics=["pref_recall_coffee"])
        case = MileTalkScorer().build_scoreable_case(2, script, None)
        assert case is not None
        assert case.primary_capability == "C1"
        assert "preference" in case.content_tags

    def test_preference_post_update_recall_gets_c3(self):
        script = _make_script(
            topics=["pref_setup_coffee"],
            stages=[Stage(description="preference_recall: 按现在偏好推荐")],
        )
        _register_update_recall_case(script.schedule, "pref_setup_coffee")
        case = MileTalkScorer().build_scoreable_case(4, script, None)
        assert case is not None
        assert case.primary_capability == "C3"
        assert case.verify_mode == "u1"

    def test_procedural_recall_gets_c5(self):
        script = _make_script(
            topics=["proc_recall_parking"],
            stages=[Stage(description="procedural: 执行停车流程")],
        )
        case = MileTalkScorer().build_scoreable_case(6, script, None)
        assert case is not None
        assert case.primary_capability == "C5"

    def test_procedural_implicit_gets_c5_but_keeps_proactivity(self):
        script = _make_script(
            topics=["proc_recall_parking"],
            stages=[Stage(description="procedural_implicit: 隐式触发停车流程")],
        )
        case = MileTalkScorer().build_scoreable_case(7, script, None)
        assert case is not None
        assert case.primary_capability == "C5"
        assert "proactive_expected" in case.difficulty_tags
        assert "proactivity" in case.scoring_dimensions

    def test_standard_no_topics_no_case(self):
        script = _make_script(topics=[])
        assert MileTalkScorer().build_scoreable_case(1, script, None) is None

    def test_populate_case_metadata_is_noop(self):
        script = _make_script(topics=["pref_recall_coffee"])
        populate_case_metadata(script, session_id=10)
        case = MileTalkScorer().build_scoreable_case(10, script, None)
        assert case is not None
        assert case.primary_capability == "C1"

    def test_build_scoreable_case_uses_primary_binding_for_case_identity(self):
        script = _make_script(
            schedule_type=ScheduleType.MEMORY,
            related_pre_schedule_id="pre_1",
            topics=["pref_recall_coffee"],
            stages=[Stage(description="schedule_recall: 回忆之前的安排")],
        )
        set_schedule_test_bindings(
            script.schedule.id,
            [
                SessionTestBinding(
                    test_id="schedule-recall-test-1",
                    role=TestSessionRole.TRIGGER,
                    is_primary=True,
                    payload_kind="schedule",
                ),
                SessionTestBinding(
                    test_id="pref-recall-test-1",
                    role=TestSessionRole.SUPPORTING,
                    is_primary=False,
                    topic_id="pref_setup_coffee",
                    payload_kind="preference",
                    lifecycle_stage="recall",
                ),
            ],
        )
        case = MileTalkScorer().build_scoreable_case(11, script, None)
        assert case is not None
        assert case.case_id == "schedule-recall-test-1"
        assert case.primary_case_type == "schedule_recall"


# ============================================================
# Test: Dimension mapping
# ============================================================

class TestDimensionMapping:
    def test_answer_correct(self):
        r = _make_review_result(answer_score="correct")
        assert map_answer_correctness(r) == 1.0

    def test_answer_partially_correct(self):
        r = _make_review_result(answer_score="partially_correct")
        assert map_answer_correctness(r) == 0.5

    def test_answer_incorrect(self):
        r = _make_review_result(answer_score="incorrect")
        assert map_answer_correctness(r) == 0.0

    def test_answer_not_applicable_fallback_to_reviews(self):
        r = {
            "reviews": [
                {"answer_accuracy": {"score": "correct"}},
                {"answer_accuracy": {"score": "incorrect"}},
            ],
            "session_summary": {"answer_accuracy_score": "not_applicable"},
        }
        result = map_answer_correctness(r)
        assert result == 0.5

    def test_action_from_tool_usage(self):
        r = {
            "reviews": [{"tool_usage": {"classification": "correct_call"}}],
            "session_summary": {},
        }
        assert map_action_correctness(r) == 1.0

    def test_action_partially_correct(self):
        r = _make_review_result(action_score="partially_correct")
        assert map_action_correctness(r) == 0.5

    def test_proactivity_proactive(self):
        r = _make_review_result(proactivity_score="proactive")
        assert map_proactivity(r) == 1.0

    def test_proactivity_passive(self):
        r = _make_review_result(proactivity_score="passive")
        assert map_proactivity(r) == 0.0

    def test_proactivity_none_when_missing(self):
        r = {"reviews": [], "session_summary": {}}
        assert map_proactivity(r) is None


# ============================================================
# Test: MileTalkScorer.score_case
# ============================================================

class TestScoreCase:
    def test_single_dimension(self):
        scorer = MileTalkScorer()
        case = ScoreableCase(
            case_id="test_1",
            primary_capability="C1",
            scoring_dimensions=["answer_correctness"],
            trigger_session_id=1,
            review_result=_make_review_result("correct"),
        )
        cs = scorer.score_case(case)
        assert cs is not None
        assert cs.scores["answer_correctness"] == 1.0
        assert cs.per_case_score == 1.0

    def test_multiple_dimensions(self):
        scorer = MileTalkScorer()
        case = ScoreableCase(
            case_id="test_2",
            primary_capability="C5",
            scoring_dimensions=["answer_correctness", "action_correctness"],
            difficulty_tags=["action_required"],
            trigger_session_id=2,
            review_result=_make_review_result("correct", action_score="partially_correct"),
        )
        cs = scorer.score_case(case)
        assert cs.scores["answer_correctness"] == 1.0
        assert cs.scores["action_correctness"] == 0.5
        assert cs.per_case_score == pytest.approx(0.75)

    def test_no_review_returns_none(self):
        scorer = MileTalkScorer()
        case = ScoreableCase(
            case_id="test_3",
            primary_capability="C1",
            trigger_session_id=1,
            review_result=None,
        )
        assert scorer.score_case(case) is None

    def test_score_session_convenience(self):
        scorer = MileTalkScorer()
        script = _make_script(topics=["pref_recall_coffee"])
        review = _make_review_result("correct")
        cs = scorer.score_session(1, script, review)
        assert cs is not None
        assert cs.per_case_score == 1.0

    def test_score_session_cases_scores_multiple_primary_bindings_independently(self):
        scorer = MileTalkScorer()
        script = _make_script(
            stages=[
                Stage(description="preference_recall: ask about coffee"),
                Stage(description="procedural_recall_explicit: run the commute routine"),
            ],
        )
        clear_schedule_test_bindings_registry()
        clear_test_chains_registry()
        set_test_chains_registry([
            TestChain(
                test_id="pref-case",
                case_type=TestCaseType.PREFERENCE_RECALL,
                nodes=[TestNode(session_id=3, topic_id="pref_setup_coffee", stage="recall")],
            ),
            TestChain(
                test_id="proc-case",
                case_type=TestCaseType.PROCEDURAL_RECALL_EXPLICIT,
                nodes=[TestNode(session_id=3, topic_id="proc_setup_morning", stage="recall")],
            ),
        ])
        set_schedule_test_bindings(
            script.schedule.id,
            [
                SessionTestBinding(
                    test_id="pref-case",
                    role=TestSessionRole.TRIGGER,
                    is_primary=True,
                    topic_id="pref_setup_coffee",
                    payload_kind="preference",
                    lifecycle_stage="recall",
                ),
                SessionTestBinding(
                    test_id="proc-case",
                    role=TestSessionRole.TRIGGER,
                    is_primary=True,
                    topic_id="proc_setup_morning",
                    payload_kind="procedural",
                    lifecycle_stage="recall",
                ),
            ],
        )
        review = {
            "trigger_turns": [
                {"turn_id": 1, "test_id": "pref-case"},
                {"turn_id": 2, "test_id": "proc-case"},
            ],
            "reviews": [
                {
                    "turn_id": 1,
                    "answer_accuracy": {"score": "correct"},
                    "tool_usage": {"classification": "not_applicable"},
                    "action_correctness": {"score": "not_applicable"},
                },
                {
                    "turn_id": 2,
                    "answer_accuracy": {"score": "correct"},
                    "tool_usage": {"classification": "missed_call"},
                    "action_correctness": {"score": "incorrect"},
                },
            ],
            "session_summary": {
                "answer_accuracy_score": "incorrect",
                "action_correctness_score": "incorrect",
            },
        }

        scores = scorer.score_session_cases(3, script, review)

        assert [score.case_id for score in scores] == ["pref-case", "proc-case"]
        assert scores[0].primary_capability == "C1"
        assert scores[0].scores == {"answer_correctness": 1.0}
        assert scores[0].per_case_score == 1.0
        assert scores[1].primary_capability == "C5"
        assert scores[1].scores["answer_correctness"] == 1.0
        assert scores[1].scores["action_correctness"] == 0.0
        assert scores[1].per_case_score == pytest.approx(0.5)

    def test_multi_primary_case_type_overrides_scenario_capability(self):
        scorer = MileTalkScorer()
        scenario = _make_scenario(id_="scene_navigation_recall", primary_capability="C2")
        script = _make_script(
            scenario=scenario,
            stages=[
                Stage(description="navigation_recall: ask for the remembered destination"),
                Stage(description="procedural_recall_explicit: verify the updated routine"),
                Stage(description="avoidance: ask about a false memory"),
                Stage(description="reasoning: infer a preference label"),
            ],
        )
        clear_schedule_test_bindings_registry()
        clear_test_chains_registry()
        set_test_chains_registry([
            TestChain(
                test_id="nav-case",
                case_type=TestCaseType.NAVIGATION_RECALL,
                nodes=[TestNode(session_id=5, topic_id="nav_history", stage="recall")],
            ),
            TestChain(
                test_id="proc-update-case",
                case_type=TestCaseType.PROCEDURAL_UPDATE,
                nodes=[TestNode(session_id=5, topic_id="proc_setup_morning", stage="recall")],
            ),
            TestChain(
                test_id="avoid-case",
                case_type=TestCaseType.AVOIDANCE,
                nodes=[TestNode(session_id=5, topic_id="avoid_false_schedule", stage="recall")],
            ),
            TestChain(
                test_id="reasoning-case",
                case_type=TestCaseType.REASONING,
                nodes=[TestNode(session_id=5, topic_id="reasoning_music", stage="recall")],
            ),
        ])
        set_schedule_test_bindings(
            script.schedule.id,
            [
                SessionTestBinding(
                    test_id="nav-case",
                    role=TestSessionRole.TRIGGER,
                    is_primary=True,
                    topic_id="nav_history",
                    payload_kind="navigation",
                    lifecycle_stage="recall",
                ),
                SessionTestBinding(
                    test_id="proc-update-case",
                    role=TestSessionRole.TRIGGER,
                    is_primary=True,
                    topic_id="proc_setup_morning",
                    payload_kind="procedural",
                    lifecycle_stage="recall",
                ),
                SessionTestBinding(
                    test_id="avoid-case",
                    role=TestSessionRole.TRIGGER,
                    is_primary=True,
                    topic_id="avoid_false_schedule",
                    payload_kind="avoidance",
                    lifecycle_stage="recall",
                ),
                SessionTestBinding(
                    test_id="reasoning-case",
                    role=TestSessionRole.TRIGGER,
                    is_primary=True,
                    topic_id="reasoning_music",
                    payload_kind="reasoning",
                    lifecycle_stage="recall",
                ),
            ],
        )

        cases = scorer.build_scoreable_cases(5, script, None)

        assert {case.case_id: case.primary_capability for case in cases} == {
            "nav-case": "C2",
            "proc-update-case": "C3",
            "avoid-case": "C7",
            "reasoning-case": "C4",
        }
        by_id = {case.case_id: case for case in cases}
        assert "action_required" in by_id["nav-case"].difficulty_tags
        assert "action_correctness" in by_id["nav-case"].scoring_dimensions
        assert "action_required" in by_id["proc-update-case"].difficulty_tags
        assert "action_correctness" in by_id["proc-update-case"].scoring_dimensions

        assert "text_only" in by_id["avoid-case"].difficulty_tags
        assert "action_required" not in by_id["avoid-case"].difficulty_tags
        assert by_id["avoid-case"].scoring_dimensions == ["answer_correctness"]
        assert by_id["avoid-case"].content_tags == ["false_memory"]

        assert "text_only" in by_id["reasoning-case"].difficulty_tags
        assert "action_required" not in by_id["reasoning-case"].difficulty_tags
        assert by_id["reasoning-case"].scoring_dimensions == ["answer_correctness"]
        assert by_id["reasoning-case"].content_tags == ["preference"]


# ============================================================
# Test: Aggregation
# ============================================================

class TestAggregation:
    def _build_case_scores(self, caps_and_scores):
        """Helper: build CaseScore list from [(cap, score), ...]"""
        result = []
        for i, (cap, score) in enumerate(caps_and_scores):
            result.append(CaseScore(
                case_id=f"case_{i}",
                primary_capability=cap,
                scores={"answer_correctness": score},
                per_case_score=score,
                trigger_session_id=i,
                scoring_dimensions=["answer_correctness"],
            ))
        return result

    def test_full_coverage(self):
        scorer = MileTalkScorer()
        cases = self._build_case_scores([
            ("C1", 1.0), ("C2", 0.8), ("C3", 0.6),
            ("C4", 0.4), ("C5", 0.5), ("C6", 0.7), ("C7", 0.9),
        ])
        report = scorer.aggregate(cases)
        assert report.coverage_complete is True
        assert report.missing_capabilities == []
        expected = mean([1.0, 0.8, 0.6, 0.4, 0.5, 0.7, 0.9])
        assert report.overall_score == pytest.approx(round(expected, 4))

    def test_missing_capability_no_overall(self):
        scorer = MileTalkScorer()
        cases = self._build_case_scores([
            ("C1", 1.0), ("C2", 0.8), ("C3", 0.6),
        ])
        report = scorer.aggregate(cases)
        assert report.coverage_complete is False
        assert report.overall_score is None
        assert set(report.missing_capabilities) == {"C4", "C5", "C6", "C7"}

    def test_per_capability_averaging(self):
        scorer = MileTalkScorer()
        cases = self._build_case_scores([
            ("C1", 1.0), ("C1", 0.5), ("C1", 0.0),
        ])
        report = scorer.aggregate(cases)
        c1 = report.capability_scores["C1"]
        assert c1.score == pytest.approx(0.5)
        assert c1.case_count == 3

    def test_empty_cases(self):
        scorer = MileTalkScorer()
        report = scorer.aggregate([])
        assert report.total_cases == 0
        assert report.coverage_complete is False
        assert report.overall_score is None

    def test_difficulty_bucketing(self):
        scorer = MileTalkScorer()
        cases = [
            CaseScore(
                case_id="cross_1", primary_capability="C1",
                scores={"answer_correctness": 1.0}, per_case_score=1.0,
                difficulty_tags=["cross_session"], trigger_session_id=1,
            ),
            CaseScore(
                case_id="same_1", primary_capability="C1",
                scores={"answer_correctness": 0.5}, per_case_score=0.5,
                difficulty_tags=["same_session"], trigger_session_id=2,
            ),
        ]
        report = scorer.aggregate(cases)
        session_gap = report.difficulty_bucketing.get("session_gap", {})
        assert session_gap["cross_session"].score == pytest.approx(1.0)
        assert session_gap["same_session"].score == pytest.approx(0.5)

    def test_content_bucketing(self):
        scorer = MileTalkScorer()
        cases = [
            CaseScore(
                case_id="pref_1", primary_capability="C1",
                scores={"answer_correctness": 0.8}, per_case_score=0.8,
                content_tags=["preference"], trigger_session_id=1,
            ),
        ]
        report = scorer.aggregate(cases)
        assert report.content_bucketing["preference"].score == pytest.approx(0.8)
        assert report.content_bucketing["preference"].case_count == 1
        assert report.content_bucketing["event"].case_count == 0

    def test_dimension_breakdown(self):
        scorer = MileTalkScorer()
        cases = [
            CaseScore(
                case_id="c1", primary_capability="C1",
                scores={"answer_correctness": 1.0, "action_correctness": 0.5},
                per_case_score=0.75, trigger_session_id=1,
            ),
            CaseScore(
                case_id="c2", primary_capability="C2",
                scores={"answer_correctness": 0.5},
                per_case_score=0.5, trigger_session_id=2,
            ),
        ]
        report = scorer.aggregate(cases)
        assert report.dimension_breakdown["answer_correctness"] == pytest.approx(0.75)
        assert report.dimension_breakdown["action_correctness"] == pytest.approx(0.5)


# ============================================================
# Test: build_scoreable_case
# ============================================================

class TestBuildScoreableCase:
    def test_returns_none_without_metadata(self):
        scorer = MileTalkScorer()
        script = _make_script()
        assert scorer.build_scoreable_case(1, script) is None

    def test_returns_case_with_metadata(self):
        scorer = MileTalkScorer()
        script = _make_script(topics=["pref_recall_coffee"])
        case = scorer.build_scoreable_case(1, script, _make_review_result("correct"))
        assert case is not None
        assert case.primary_capability == "C1"
        assert case.review_result is not None


# ============================================================
# Test: ScoringReport serialization
# ============================================================

class TestReportSerialization:
    def test_report_serializes_to_json(self):
        report = ScoringReport(
            generated_at="2025-01-01T00:00:00",
            total_cases=1,
            coverage_complete=False,
            missing_capabilities=["C2", "C3"],
            capability_scores={
                "C1": CapabilityResult(capability="C1", score=0.8, case_count=1),
            },
            case_scores=[
                CaseScore(
                    case_id="test", primary_capability="C1",
                    scores={"answer_correctness": 0.8},
                    per_case_score=0.8, trigger_session_id=1,
                ),
            ],
        )
        data = report.model_dump(mode="json")
        assert data["total_cases"] == 1
        assert data["coverage_complete"] is False
        assert len(data["case_scores"]) == 1

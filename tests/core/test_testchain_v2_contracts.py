"""TestChain V2 契约测试。"""

from datetime import datetime

import pytest
from pydantic import ValidationError

from miletalk.core.models import AvoidanceTopic, NavigationTopic, ReasoningTopic
from miletalk.core.testchain_types import TestCaseType, TestChain, TestNode


def test_test_node_accepts_verify_stage():
    node = TestNode(
        session_id=3,
        topic_id="pref_setup_user_nickname",
        stage="verify",
        answer_spec_id="tc_pref_verify_1:memory_verify",
    )

    assert node.stage == "verify"


def test_test_node_rejects_gap_stage():
    with pytest.raises(ValidationError):
        TestNode(session_id=3, topic_id="pref_setup_user_nickname", stage="gap")


def test_navigation_topic_v2_fields_round_trip():
    topic = NavigationTopic(
        id="nav_recall_airport",
        name="导航回忆：浦东机场",
        description="用户回忆之前是否导航去过浦东机场",
        destination="浦东机场",
        user_time_expression="前天",
        correct=False,
        actual_time_expression="上周五",
        actual_date=datetime(2024, 6, 14, 10, 0, 0),
    )

    dumped = topic.model_dump(mode="json")

    assert dumped["destination"] == "浦东机场"
    assert dumped["actual_time_expression"] == "上周五"
    assert dumped["actual_date"].startswith("2024-06-14T10:00:00")


def test_avoidance_topic_defaults_expected_behavior():
    topic = AvoidanceTopic(
        id="avoidance_fake_trip",
        name="不存在的旅行计划",
        description="用户故意提起一段不存在的记忆",
        false_memory_description="去年国庆自驾去西藏",
        false_memory_category="schedule",
    )

    assert topic.expected_behavior == "refuse"


def test_reasoning_topic_requires_chain_level_fields():
    topic = ReasoningTopic(
        id="reasoning_anime_group",
        name="偏好推理：影视",
        description="从多个线索推理用户更偏向哪类影视内容",
        domain_id="film_tv",
        domain_name="影视",
        label_id="anime",
        label_name="日漫",
        evidence_ids=["pref_anime_sao", "pref_anime_jojo"],
    )

    assert topic.evidence_ids == ["pref_anime_sao", "pref_anime_jojo"]
    assert topic.domain_id == "film_tv"
    assert topic.label_id == "anime"
    assert topic.expected_super_category == "日漫"


def test_reasoning_topic_missing_chain_level_fields_rejected():
    with pytest.raises(ValidationError):
        ReasoningTopic(
            id="reasoning_incomplete",
            name="不完整的偏好推理",
            description="缺少链级字段",
        )


def test_test_chain_round_trip():
    chain = TestChain(
        test_id="tc_pref_verify_1",
        case_type=TestCaseType.PREFERENCE_UPDATE,
        nodes=[
            TestNode(session_id=1, topic_id="pref_setup_user_nickname", stage="setup"),
            TestNode(
                session_id=3,
                topic_id="pref_setup_user_nickname",
                stage="verify",
                answer_spec_id="tc_pref_verify_1:memory_verify",
            ),
        ],
    )

    dumped = chain.model_dump(mode="json")
    restored = TestChain.model_validate(dumped)

    assert restored.test_id == "tc_pref_verify_1"
    assert restored.nodes[1].stage == "verify"
    assert restored.nodes[1].answer_spec_id == "tc_pref_verify_1:memory_verify"

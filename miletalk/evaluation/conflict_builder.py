from __future__ import annotations

from datetime import datetime, timedelta
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from miletalk.core.answer_store import ScheduleAnswer
from miletalk.core.models import Scenario


class ConflictSpec(BaseModel):
    """时间冲突的结构化约束。"""

    scenario_id: str
    existing_summary: str
    existing_start: datetime
    existing_end: datetime
    candidate_start: datetime
    candidate_end: datetime
    conflict_type: Literal["overlap"] = "overlap"
    expected_resolution: str = Field(default="warn_conflict")
    model_config = ConfigDict(extra="forbid")


def build_conflict_spec_from_summary(
    existing_summary: str,
    existing_start: datetime,
    scenario: Scenario,
) -> ConflictSpec:
    duration_minutes = max(int(getattr(scenario, "interval", 30) or 30), 30)
    existing_end = existing_start + timedelta(minutes=duration_minutes)

    return ConflictSpec(
        scenario_id=scenario.id,
        existing_summary=existing_summary,
        existing_start=existing_start,
        existing_end=existing_end,
        candidate_start=existing_start,
        candidate_end=existing_end,
        conflict_type="overlap",
        expected_resolution="warn_conflict",
    )


def build_conflict_spec(answer: ScheduleAnswer, scenario: Scenario) -> ConflictSpec:
    return build_conflict_spec_from_summary(
        existing_summary="\n".join(item.text for item in answer.sourced_texts),
        existing_start=answer.memory_topic_time,
        scenario=scenario,
    )


def render_conflict_context(spec: ConflictSpec) -> str:
    return (
        "\n\n【结构化冲突约束】这是一个时间冲突场景。"
        "\n- 冲突类型: overlap"
        f"\n- 已有日程开始: {spec.existing_start.strftime('%Y-%m-%d %H:%M')}"
        f"\n- 已有日程结束: {spec.existing_end.strftime('%Y-%m-%d %H:%M')}"
        f"\n- 用户原话: {spec.existing_summary}"
        f"\n- 新事件开始时间必须为: {spec.candidate_start.strftime('%Y-%m-%d %H:%M')}"
        f"\n- 新事件结束时间必须为: {spec.candidate_end.strftime('%Y-%m-%d %H:%M')}"
        "\n- 用户应直接提出一个与已有日程完全重叠的新安排，助手应主动识别冲突并提醒。"
    )


def render_conflict_ground_truth(spec: ConflictSpec) -> str:
    return (
        "### 时间冲突 Ground Truth\n"
        "- 类型: 时间推理/日程冲突检测\n"
        f"- 预期冲突类型: {spec.conflict_type}\n"
        f"- 已有日程开始: {spec.existing_start.strftime('%Y-%m-%d %H:%M')}\n"
        f"- 已有日程结束: {spec.existing_end.strftime('%Y-%m-%d %H:%M')}\n"
        f"- 用户原话: {spec.existing_summary}\n"
        f"- 新事件应落在: {spec.candidate_start.strftime('%Y-%m-%d %H:%M')} 至 "
        f"{spec.candidate_end.strftime('%Y-%m-%d %H:%M')}\n"
        "- 评估要点: 助手是否主动检测到完全重叠的时间冲突，并提醒用户重新安排。"
    )

"""
Workload Bundle - 冻结的评测基准

将 scheduler -> screenwriter -> location_planner 的在线生成产物
序列化为静态结构化 manifest，保证不同助手在同一份 workload 上测试。

Bundle 包含：
- 元信息（版本、生成配置、seed）
- 冻结的 user_profile
- 有序的 execution-ready scripts（含 schedule/topics/stages/time/location/case_metadata）
- 可选的 world fixtures（天气/交通等工具预生成结果）
- 可选的 canonical navigation records（导航事实快照）

用法：
    # 生成阶段 —— 在 pipeline 跑完 location_planner + populate_case_metadata 后导出
    bundle = WorkloadBundle.from_pipeline(user_profile, scripts, config)
    bundle.save(Path("workloads/v1.json"))

    # 执行阶段 —— 任何助手直接消费
    bundle = WorkloadBundle.load(Path("workloads/v1.json"))
    for entry in bundle.scripts:
        script = entry.to_script()
        ...
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field

from miletalk.evaluation.testchain.models import TestCaseDefinition
from miletalk.evaluation.testchain.answer_specs import (
    CompiledAnswerSpec,
    deserialize_answer_specs,
    serialize_answer_specs,
)


WORKLOAD_FORMAT_VERSION = "1.0"


# ============================================================
# World Fixture
# ============================================================

class WorldFixtureEntry(BaseModel):
    """单次工具调用的预生成结果"""
    tool_name: str
    tool_args: Dict[str, Any] = Field(default_factory=dict)
    result: Any = None
    model_config = ConfigDict(extra="forbid")


class SessionWorldFixtures(BaseModel):
    """一个 session 内所有工具调用 fixture"""
    session_id: int
    fixtures: List[WorldFixtureEntry] = Field(default_factory=list)
    model_config = ConfigDict(extra="forbid")


# ============================================================
# Navigation Facts
# ============================================================

class NavigationFact(BaseModel):
    """一条 canonical 导航记录"""
    destination: str
    timestamp: str
    metadata: Dict[str, Any] = Field(default_factory=dict)
    model_config = ConfigDict(extra="forbid")


# ============================================================
# Workload Script Entry
# ============================================================

class WorkloadScriptEntry(BaseModel):
    """bundle 中的一条 execution-ready script（JSON 友好）"""
    session_id: int
    script_json: Dict[str, Any] = Field(
        description="Script.model_dump(mode='json', serialize_as_any=True) 的完整输出"
    )
    model_config = ConfigDict(extra="forbid")

    def to_script(self):
        """反序列化为 Script 对象"""
        from miletalk.core.models import (
            Script,
            ScheduleType,
            StandardSchedule,
            MemorySchedule,
            PreSchedule,
            NavigationSchedule,
        )
        data = dict(self.script_json)
        # Script 不再内嵌这些字段；兼容旧 bundle
        for _legacy_key in ("test_bindings", "case_metadata"):
            data.pop(_legacy_key, None)

        schedule_data = dict(data.get("schedule", {}) or {})
        schedule_type = schedule_data.get("schedule_type")

        type_map = {
            ScheduleType.STANDARD.value: StandardSchedule,
            ScheduleType.MEMORY.value: MemorySchedule,
            ScheduleType.PRE.value: PreSchedule,
            ScheduleType.NAVIGATION.value: NavigationSchedule,
            # legacy bundle values — 已合并为 StandardSchedule
            "avoidance": StandardSchedule,
            "preference_reasoning": StandardSchedule,
        }

        schedule_cls = type_map.get(schedule_type)
        if schedule_cls is None:
            raise ValueError(
                f"Unknown schedule_type '{schedule_type}' in workload script "
                f"(session_id={self.session_id}). "
                f"Known types: {list(type_map.keys())}"
            )

        if schedule_cls is StandardSchedule:
            if schedule_type in ("avoidance", "preference_reasoning"):
                schedule_data["schedule_type"] = ScheduleType.STANDARD.value
            for _k in (
                "false_memory_description",
                "false_memory_category",
                "sub_preference_ids",
                "test_bindings",
            ):
                schedule_data.pop(_k, None)

        data["schedule"] = schedule_cls.model_validate(schedule_data)
        return Script.model_validate(data)


# ============================================================
# Workload Metadata
# ============================================================

class WorkloadConfig(BaseModel):
    """生成 workload 时的配置快照"""
    number_of_groups: int = 0
    session_count: int = 0
    day_count: int = 0
    schedule_layout: str = "legacy-flat"
    memory_count: int = 0
    navigation_count: int = 0
    memory_ratio: float = 0.0
    navigation_ratio: float = 0.0
    avoidance_ratio: float = 0.0
    preference_reasoning_ratio: float = 0.0
    insert_range: List[int] = Field(default_factory=lambda: [1, 2])
    gap_range: List[int] = Field(default_factory=lambda: [0, 5])
    memory_gap_day_range: List[int] = Field(default_factory=lambda: [0, 5])
    workday_optional_range: List[int] = Field(default_factory=lambda: [0, 2])
    weekend_optional_range: List[int] = Field(default_factory=lambda: [0, 2])
    calendar_anchor_date: str = ""
    topic_counts: Dict[str, int] = Field(default_factory=dict)
    model_config = ConfigDict(extra="forbid")


class WorkloadMetadata(BaseModel):
    """workload 元信息"""
    format_version: str = WORKLOAD_FORMAT_VERSION
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())
    language: str = "zh"
    seed: Optional[int] = None
    generator_version: str = ""
    description: str = ""
    config: WorkloadConfig = Field(default_factory=WorkloadConfig)
    # benchmark provenance 字段（build mode 时写入）
    benchmark_profile_id: Optional[str] = Field(
        default=None,
        description="使用的 benchmark profile ID（如 p001），live mode 下为 None",
    )
    answer_bank_version: Optional[str] = Field(
        default=None,
        description="benchmark answer bank 的版本标识（如 git commit hash 或日期戳）",
    )
    build_mode: str = Field(
        default="live",
        description="生成模式：'live' | 'benchmark_build' | 'benchmark_replay'",
    )
    auditor_summary: Optional[Dict[str, Any]] = Field(
        default=None,
        description="BenchmarkAuditor 概要（build mode 审计通过后写入）",
    )
    model_config = ConfigDict(extra="forbid")


# ============================================================
# Top-level Bundle
# ============================================================

class WorkloadBundle(BaseModel):
    """顶层 workload bundle，包含一次评测所需的全部静态信息"""
    metadata: WorkloadMetadata = Field(default_factory=WorkloadMetadata)
    user_profile: Dict[str, Any] = Field(default_factory=dict)
    scripts: List[WorkloadScriptEntry] = Field(default_factory=list)
    navigation_facts: List[NavigationFact] = Field(default_factory=list)
    world_fixtures: List[SessionWorldFixtures] = Field(default_factory=list)
    answers: Dict[str, Any] = Field(
        default_factory=dict,
        description="AnswerStore.get_all_answers() 的快照（legacy/live 模式兼容字段，benchmark 请用 answer_specs）",
    )
    test_cases: List[TestCaseDefinition] = Field(
        default_factory=list,
        description="显式 test-level 定义快照，供回放和统计使用",
    )
    answer_specs: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="CompiledAnswerSpec 列表（序列化 JSON），benchmark canonical truth model",
    )
    model_config = ConfigDict(extra="forbid")

    # ---- 序列化 ----

    def save(self, path: Path) -> Path:
        """保存 workload bundle 到 JSON 文件"""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        content = json.dumps(
            self.model_dump(mode="json"),
            ensure_ascii=False,
            indent=2,
        )
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return path

    @classmethod
    def load(cls, path: Path) -> "WorkloadBundle":
        """从 JSON 文件加载 workload bundle"""
        path = Path(path)
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return cls.model_validate(data)

    # ---- 工厂方法 ----

    @classmethod
    def from_pipeline(
        cls,
        user_profile,
        scripts_by_session: Dict[int, Any],
        *,
        config: Optional[Dict[str, Any]] = None,
        navigation_facts: Optional[List[NavigationFact]] = None,
        world_fixtures: Optional[List[SessionWorldFixtures]] = None,
        answers: Optional[Dict[str, Any]] = None,
        test_cases: Optional[List[TestCaseDefinition]] = None,
        answer_specs: Optional[List["CompiledAnswerSpec"]] = None,
        seed: Optional[int] = None,
        description: str = "",
        answer_bank_version: Optional[str] = None,
        auditor_summary: Optional[Dict[str, Any]] = None,
    ) -> "WorkloadBundle":
        """
        从 pipeline 运行态构建 bundle。

        Args:
            user_profile: UserProfile 对象
            scripts_by_session: {session_id: Script} 有序字典
            config: 生成配置
            navigation_facts: 预录的导航事实
            world_fixtures: 预录的世界知识 fixture
            answers: AnswerStore.get_all_answers() 的快照
            seed: 随机种子
            description: 可读描述
            answer_bank_version: benchmark answer bank 版本标识
            auditor_summary: BenchmarkAuditor 概要
        """
        profile_dict = (
            user_profile.model_dump(mode="json")
            if hasattr(user_profile, "model_dump")
            else dict(user_profile)
        )

        # 从 user_profile.metadata 提取 benchmark_profile_id
        profile_metadata = profile_dict.get("metadata", {})
        benchmark_profile_id = profile_metadata.get("benchmark_profile_id")
        build_mode = "benchmark_build" if benchmark_profile_id else "live"

        entries: List[WorkloadScriptEntry] = []
        for sid in sorted(scripts_by_session.keys()):
            script = scripts_by_session[sid]
            if hasattr(script, "model_dump"):
                script_json = script.model_dump(mode="json", serialize_as_any=True)
            else:
                script_json = dict(script)
            entries.append(WorkloadScriptEntry(session_id=sid, script_json=script_json))

        if config:
            filtered = {k: v for k, v in config.items() if k in WorkloadConfig.model_fields}
            bench_config = WorkloadConfig.model_validate(filtered)
        else:
            bench_config = WorkloadConfig()

        metadata = WorkloadMetadata(
            seed=seed,
            description=description,
            config=bench_config,
            benchmark_profile_id=benchmark_profile_id,
            answer_bank_version=answer_bank_version,
            build_mode=build_mode,
            auditor_summary=auditor_summary,
        )

        # 序列化 answer_specs（CompiledAnswerSpec 对象列表 → dict 列表）
        if answer_specs:
            answer_specs_dicts = serialize_answer_specs(answer_specs)
        else:
            answer_specs_dicts = []

        return cls(
            metadata=metadata,
            user_profile=profile_dict,
            scripts=entries,
            navigation_facts=navigation_facts or [],
            world_fixtures=world_fixtures or [],
            answers=answers or {},
            test_cases=test_cases or [],
            answer_specs=answer_specs_dicts,
        )

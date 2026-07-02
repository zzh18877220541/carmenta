"""
编译期规格 — YAML 蓝图中的非域字段，由 BenchmarkAnswerCompiler 消费。

这些字段不属于 Topic 域模型，而是 benchmark 编译器用来随机选取具体值的候选池。
"""
from __future__ import annotations

from typing import Any, Dict, List, Union

from pydantic import BaseModel, Field


class TopicCompilationSpec(BaseModel):
    """编译期规格——YAML 蓝图中的非域字段，由 BenchmarkAnswerCompiler 消费。"""
    topic_id: str
    candidate_values: List[str] = Field(default_factory=list)
    update_replacements: Union[List[str], List[List[str]]] = Field(default_factory=list)
    render_hints: List[str] = Field(default_factory=list)
    benchmark_steps: List[str] = Field(default_factory=list)
    step_parameters: Dict[str, Any] = Field(default_factory=dict)


class TopicChainBlueprint(BaseModel):
    """YAML 蓝图中提取的链关系——只存链结构，不复制域字段。

    Allocator 需要 is_updatable、update_mode、linked_scenario_ids 时
    直接从 Topic 对象读取，不在 Blueprint 中复制，避免双真相源。
    """
    topic_id: str
    recall_topic_ids: List[str] = Field(default_factory=list)
    # recall_id -> user_line（由 YAML 中 linked_recall_topic 子项的 user_line 提取），
    # 供 allocator 构造 recall topic 时回填，渲染自然口语台词。
    recall_user_lines: Dict[str, str] = Field(default_factory=dict)

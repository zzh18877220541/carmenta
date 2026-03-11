# miletalk/evaluation/__init__.py
"""
评估框架层 - 数据编排和质量评估

这一层是固定不变的，负责：
1. 数据编排：脚本生成、用户模拟、阶段控制
2. 质量评估：答案检查、记忆调用审核

主要组件：
- EvaluationPipeline: 评估流水线
- generate_pipeline: 向后兼容的入口函数
- scheduler: 脚本调度器

评估相关 Agents（在 evaluation.agents 子模块中）：
- screenwriter: 生成对话脚本
- time_scheduler: 时间调度
- director: 阶段控制
- user: 用户模拟
- profile_generator: 用户画像生成
- scenario_validator: 场景验证
- answer_checker: 答案检查
- reviewer: 质量审核
"""

__all__ = [
    "EvaluationPipeline",
    "generate_pipeline",
    "script_schedule_factory",
    "ScriptScheduleFactory",
    "BenchmarkBundle",
]


def __getattr__(name: str):
    if name in {"EvaluationPipeline", "generate_pipeline"}:
        from miletalk.evaluation.pipeline import EvaluationPipeline, generate_pipeline

        exports = {
            "EvaluationPipeline": EvaluationPipeline,
            "generate_pipeline": generate_pipeline,
        }
        return exports[name]

    if name in {"script_schedule_factory", "ScriptScheduleFactory"}:
        from miletalk.evaluation.scheduler import script_schedule_factory, ScriptScheduleFactory

        exports = {
            "script_schedule_factory": script_schedule_factory,
            "ScriptScheduleFactory": ScriptScheduleFactory,
        }
        return exports[name]

    if name == "BenchmarkBundle":
        from miletalk.evaluation.benchmark import BenchmarkBundle
        return BenchmarkBundle

    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

# miletalk/evaluation/__init__.py
"""
评估框架层 - workload 构建、runtime 回放和质量评估

这一层是固定不变的，负责：
1. 数据编排：脚本生成、用户模拟、阶段控制
2. 质量评估：答案检查、记忆调用审核

主要组件：
- EvaluationPipeline: 评估流水线
- generate_pipeline: 向后兼容的入口函数
- scheduler: 脚本调度器

主要目录：
- workload_build: frozen workload 构建
- runtime: frozen workload runtime/replay
- cases: 可评分 case 拓扑、answer spec 和 payload 解析
- agents: user/director 等运行期 simulator
- review: reviewer + scoring
"""

__all__ = [
    "EvaluationPipeline",
    "generate_pipeline",
    "script_schedule_factory",
    "ScriptScheduleFactory",
    "WorkloadBundle",
]


def __getattr__(name: str):
    if name in {"EvaluationPipeline", "generate_pipeline"}:
        from miletalk.evaluation.runtime import EvaluationPipeline, generate_pipeline

        exports = {
            "EvaluationPipeline": EvaluationPipeline,
            "generate_pipeline": generate_pipeline,
        }
        return exports[name]

    if name in {"script_schedule_factory", "ScriptScheduleFactory"}:
        from miletalk.evaluation.workload_build.scheduler import script_schedule_factory, ScriptScheduleFactory

        exports = {
            "script_schedule_factory": script_schedule_factory,
            "ScriptScheduleFactory": ScriptScheduleFactory,
        }
        return exports[name]

    if name == "WorkloadBundle":
        from miletalk.evaluation.workload import WorkloadBundle
        return WorkloadBundle

    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

"""
benchmark 模块 - benchmark build/replay 专用数据层

提供：
- ProfileRegistry：冻结 profile 加载
- BenchmarkAnswerBank：topic_id + profile_id -> canonical answer 查找
- BenchmarkAuditor：一致性校验 + coverage 统计
"""
from miletalk.evaluation.benchmark.profiles import ProfileRegistry, get_benchmark_profile
from miletalk.evaluation.benchmark.answer_bank import BenchmarkAnswerBank, get_answer_bank
from miletalk.evaluation.benchmark.auditor import BenchmarkAuditor

__all__ = [
    "ProfileRegistry",
    "get_benchmark_profile",
    "BenchmarkAnswerBank",
    "get_answer_bank",
    "BenchmarkAuditor",
]

"""
流水线配置

三阶段 workload 构建支持两种 profile：
- test: 功能测试，小规模快速验证
- production: 正式测试，完整规模

切换方式：修改下方 WORKLOAD_PROFILE 的值。
"""
from .paths import OUTPUT_DIR


# ============================================================
# 当前 Profile（修改这里切换）
# ============================================================

WORKLOAD_PROFILE = "production"  # "test" | "production"


# ============================================================
# Profile 定义（三阶段 workload 构建专用）
# ============================================================

WORKLOAD_PROFILES = {
    "test": {
        # Stage 1: 调度
        "MEMORY_COUNT": 2,
        "NAVIGATION_COUNT": 2,
        "GAP_RANGE": (0, 5),
        # Stage 2: 测试分配
        "PREFERENCE_COUNT": 5,
        "PROCEDURAL_COUNT": 3,
        "AVOIDANCE_COUNT": 1,
        "SECOND_ROUND_PREFERENCE": 1,
        "SECOND_ROUND_PROCEDURAL": 0,
    },
    "production": {
        # Stage 1: 调度
        "MEMORY_COUNT": 20,
        "NAVIGATION_COUNT": 20,
        "GAP_RANGE": (0, 50),
        # Stage 2: 测试分配（-1 = 全选）
        "PREFERENCE_COUNT": -1,
        "PROCEDURAL_COUNT": -1,
        "AVOIDANCE_COUNT": 10,
        "SECOND_ROUND_PREFERENCE": 10,
        "SECOND_ROUND_PROCEDURAL": 5,
    },
}


# ============================================================
# 加载 Profile
# ============================================================

_profile = WORKLOAD_PROFILES.get(WORKLOAD_PROFILE)
if _profile is None:
    raise ValueError(
        f"未知的 WORKLOAD_PROFILE: '{WORKLOAD_PROFILE}'，"
        f"可选值: {list(WORKLOAD_PROFILES.keys())}"
    )


# ============================================================
# 三阶段 workload 构建配置（从 Profile 加载）
# ============================================================

MEMORY_COUNT = _profile["MEMORY_COUNT"]
NAVIGATION_COUNT = _profile["NAVIGATION_COUNT"]
GAP_RANGE = _profile["GAP_RANGE"]

PREFERENCE_COUNT = _profile["PREFERENCE_COUNT"]
PROCEDURAL_COUNT = _profile["PROCEDURAL_COUNT"]
AVOIDANCE_COUNT = _profile["AVOIDANCE_COUNT"]
SECOND_ROUND_PREFERENCE = _profile["SECOND_ROUND_PREFERENCE"]
SECOND_ROUND_PROCEDURAL = _profile["SECOND_ROUND_PROCEDURAL"]


# ============================================================
# Live-eval 配置（不受 Profile 影响，保持向后兼容）
# ============================================================

NUMBER_OF_GROUPS = 100
MEMORY_RATIO = 0.4
NAVIGATION_RATIO = 0.1
AVOIDANCE_RATIO = 0.1
PREFERENCE_REASONING_RATIO = 0.1
INSERT_RANGE = (1, 2)
ENABLE_GUARANTEE = True
GUARANTEE_CONFIG = {
    "memory": {"min_count": 5, "deadline_ratio": 0.5},
    "avoidance": {"min_count": 1, "deadline_ratio": 0.7},
    "preference_reasoning": {"min_count": 1, "deadline_ratio": 0.7},
    "navigation": {"min_count": 1, "deadline_ratio": 0.8},
}
PACKAGE_TARGETS = {
    "preference_recall": 1,
    "procedural_recall": 1,
    "preference_update": 1,
    "procedural_update": 1,
}
ENABLE_CHECKPOINT = True
CHECKPOINT_INTERVAL = 1


# ============================================================
# 与 Profile 无关的固定配置
# ============================================================

# 调度器参数
MAX_SCENARIO_VALIDATION_RETRIES = 10    # 场景验证最大重试次数
NAVIGATION_WAIT_TIMEOUT = 30.0          # 导航脚本阻塞等待超时（秒）
NAVIGATION_LINK_RANGE = (1, 7)          # 导航回忆时间范围（天）
REASONING_SUB_PREF_RANGE = (2, 4)       # 偏好推理子偏好数量范围
SCRIPT_PRODUCER_MAX_LOOKAHEAD = 1       # Producer 最多领先多少个未完成 script

# 会话质量检测
REPETITION_THRESHOLD = 0.85   # 重复检测相似度阈值
CONSECUTIVE_REPETITIONS = 2   # 连续重复次数阈值
MIN_TURNS_FOR_CHECK = 4       # 开始检测所需的最小轮次数

# 记忆与导航
CLEAR_MEMORY_ON_EXIT = True
ENABLE_NAVIGATION_RECORDING = True
CLEAR_NAVIGATION_ON_EXIT = True
ENABLE_ANSWER_STORE = True

# Checkpoint（路径不受 profile 影响）
CHECKPOINT_PATH = None  # 断点恢复路径，如 "/path/to/checkpoint.json"

# 审核与输出
REVIEW_REASONING_MAX_LENGTH = 1000
ENABLE_CONSOLE = True
OUTPUT_BASE_DIR = OUTPUT_DIR

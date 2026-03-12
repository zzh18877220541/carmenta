"""
流水线配置

支持两种 workload profile：
- smoke: 冒烟测试，最小规模快速验证流水线是否跑通
- production: 正式测试，完整规模覆盖所有记忆类型

切换方式：修改下方 WORKLOAD_PROFILE 的值。
"""
from .paths import OUTPUT_DIR


# ============================================================
# 当前 Profile（修改这里切换）
# ============================================================

WORKLOAD_PROFILE = "production"  # "smoke" | "production"


# ============================================================
# Profile 定义
# ============================================================

WORKLOAD_PROFILES = {
    # ── 功能测试：小规模但覆盖所有记忆类型 + 保底 ──
    "test": {
        "NUMBER_OF_GROUPS": 15,
        "MEMORY_RATIO": 0.3,
        "NAVIGATION_RATIO": 0.1,
        "AVOIDANCE_RATIO": 0.1,
        "PREFERENCE_REASONING_RATIO": 0.1,
        "INSERT_RANGE": (1, 1),
        "ENABLE_GUARANTEE": True,
        "GUARANTEE_CONFIG": {
            "memory": {"min_count": 2, "deadline_ratio": 0.4},
            "avoidance": {"min_count": 1, "deadline_ratio": 0.6},
            "preference_reasoning": {"min_count": 1, "deadline_ratio": 0.7},
            "navigation": {"min_count": 1, "deadline_ratio": 0.9},
        },
        "ENABLE_CHECKPOINT": False,
        "CHECKPOINT_INTERVAL": 999,
        "PACKAGE_TARGETS": {
            "preference_recall": 1,
            "procedural_recall": 0,
            "preference_update": 0,
            "procedural_update": 0,
        },
    },

    # ── 冒烟测试：快速验证流水线能否跑通 ──
    "smoke": {
        "NUMBER_OF_GROUPS": 5,
        "MEMORY_RATIO": 0.5,
        "NAVIGATION_RATIO": 0.0,        # 关闭导航（减少等待）
        "AVOIDANCE_RATIO": 0.0,          # 关闭回避
        "PREFERENCE_REASONING_RATIO": 0.0,  # 关闭推理
        "INSERT_RANGE": (0, 0),
        "ENABLE_GUARANTEE": False,       # 不需要保底
        "GUARANTEE_CONFIG": {},
        "ENABLE_CHECKPOINT": False,      # 冒烟不需要断点
        "CHECKPOINT_INTERVAL": 999,
        "PACKAGE_TARGETS": {
            "preference_recall": 0,
            "procedural_recall": 1,
            "preference_update": 0,
            "procedural_update": 0,
        },
    },

    # ── 正式测试：完整覆盖所有记忆类型 ──
    "production": {
        "NUMBER_OF_GROUPS": 100,
        "MEMORY_RATIO": 0.4,
        "NAVIGATION_RATIO": 0.1,
        "AVOIDANCE_RATIO": 0.1,
        "PREFERENCE_REASONING_RATIO": 0.1,
        "INSERT_RANGE": (1, 2),
        "ENABLE_GUARANTEE": True,
        "GUARANTEE_CONFIG": {
            "memory": {"min_count": 5, "deadline_ratio": 0.5},
            "avoidance": {"min_count": 1, "deadline_ratio": 0.7},
            "preference_reasoning": {"min_count": 1, "deadline_ratio": 0.7},
            "navigation": {"min_count": 1, "deadline_ratio": 0.8},
        },
        "ENABLE_CHECKPOINT": True,
        "CHECKPOINT_INTERVAL": 1,
        "PACKAGE_TARGETS": {
            "preference_recall": 1,
            "procedural_recall": 1,
            "preference_update": 1,
            "procedural_update": 1,
        },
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
# 从 Profile 加载的配置（可被覆盖）
# ============================================================

NUMBER_OF_GROUPS = _profile["NUMBER_OF_GROUPS"]
MEMORY_RATIO = _profile["MEMORY_RATIO"]
NAVIGATION_RATIO = _profile["NAVIGATION_RATIO"]
AVOIDANCE_RATIO = _profile["AVOIDANCE_RATIO"]
PREFERENCE_REASONING_RATIO = _profile["PREFERENCE_REASONING_RATIO"]
INSERT_RANGE = _profile["INSERT_RANGE"]
ENABLE_GUARANTEE = _profile["ENABLE_GUARANTEE"]
GUARANTEE_CONFIG = _profile["GUARANTEE_CONFIG"]
ENABLE_CHECKPOINT = _profile["ENABLE_CHECKPOINT"]
CHECKPOINT_INTERVAL = _profile["CHECKPOINT_INTERVAL"]
PACKAGE_TARGETS = _profile["PACKAGE_TARGETS"]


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

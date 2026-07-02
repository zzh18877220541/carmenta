"""
流水线配置

三阶段 workload 构建支持四种 profile：
- smoke: 冒烟测试，最小规模快速验证流程是否跑通
- short-test: 5 session 短测，尽量在极小 workload 中塞入核心记忆类型
- test: 功能测试，约 30 session 覆盖主要记忆类型
- production: 正式评测，完整规模

切换方式：修改下方 WORKLOAD_PROFILE 的值，或 CLI --profile 运行时覆盖。
"""
from .paths import OUTPUT_DIR


# ============================================================
# 当前 Profile（修改这里切换）
# ============================================================

WORKLOAD_PROFILE = "production"  # "smoke" | "short-test" | "test" | "production"


# ============================================================
# Profile 定义（三阶段 workload 构建专用）
# ============================================================

WORKLOAD_PROFILES = {
    "smoke": {
        # 快速反馈路径：保留 preference/procedural/reasoning 主链路，
        # 但刻意压缩天数和可选 slot，不追求 coverage-complete。
        "DAY_COUNT": 3,
        "SCHEDULE_LAYOUT": "weekday-template",
        # Stage 1: 调度
        "MEMORY_COUNT": 0,
        "NAVIGATION_COUNT": 0,
        "MEMORY_GAP_DAY_RANGE": (0, 0),
        "WORKDAY_OPTIONAL_RANGE": (0, 0),
        "WEEKEND_OPTIONAL_RANGE": (0, 0),
        "CALENDAR_ANCHOR_DATE": "2024-06-17",
        # Stage 2: 测试分配
        "PREFERENCE_COUNT": 1,
        "PROCEDURAL_COUNT": 1,
        "AVOIDANCE_COUNT": 0,
        "SECOND_ROUND_PREFERENCE": 0,
        "SECOND_ROUND_PROCEDURAL": 0,
    },
    "short-test": {
        # 5-session 短测路径：使用 legacy-flat 精确控制 session 数，
        # 并开启 compact packing，在有限会话里尽量覆盖核心记忆类型。
        "DAY_COUNT": 5,
        "SCHEDULE_LAYOUT": "legacy-flat",
        # Stage 1: 调度
        "MEMORY_COUNT": 1,
        "NAVIGATION_COUNT": 1,
        "MEMORY_GAP_DAY_RANGE": (1, 1),
        "WORKDAY_OPTIONAL_RANGE": (0, 0),
        "WEEKEND_OPTIONAL_RANGE": (0, 0),
        "CALENDAR_ANCHOR_DATE": "2024-06-17",
        # Stage 2: 测试分配
        "PREFERENCE_COUNT": 1,
        "PROCEDURAL_COUNT": 1,
        "AVOIDANCE_COUNT": 1,
        "SECOND_ROUND_PREFERENCE": 0,
        "SECOND_ROUND_PROCEDURAL": 0,
        "COMPACT_CASE_PACKING": True,
    },
    "test": {
        "DAY_COUNT": 10,
        "SCHEDULE_LAYOUT": "weekday-template",
        # Stage 1: 调度
        "MEMORY_COUNT": 2,
        "NAVIGATION_COUNT": 2,
        "MEMORY_GAP_DAY_RANGE": (0, 5),
        "WORKDAY_OPTIONAL_RANGE": (0, 2),
        "WEEKEND_OPTIONAL_RANGE": (0, 2),
        "CALENDAR_ANCHOR_DATE": "2024-06-17",
        # Stage 2: 测试分配
        "PREFERENCE_COUNT": -1,
        "PROCEDURAL_COUNT": -1,
        "AVOIDANCE_COUNT": 3,
        "SECOND_ROUND_PREFERENCE": 3,
        "SECOND_ROUND_PROCEDURAL": 1,
    },
    "production": {
        "DAY_COUNT": 60,
        "SCHEDULE_LAYOUT": "weekday-template",
        # Stage 1: 调度
        "MEMORY_COUNT": 20,
        "NAVIGATION_COUNT": 20,
        "MEMORY_GAP_DAY_RANGE": (0, 50),
        "WORKDAY_OPTIONAL_RANGE": (0, 2),
        "WEEKEND_OPTIONAL_RANGE": (0, 2),
        "CALENDAR_ANCHOR_DATE": "2024-06-17",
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

DAY_COUNT = _profile["DAY_COUNT"]
SESSION_COUNT = DAY_COUNT  # benchmark-build 向后兼容字段；实际 session 数由模板展开后决定
SCHEDULE_LAYOUT = _profile["SCHEDULE_LAYOUT"]
MEMORY_COUNT = _profile["MEMORY_COUNT"]
NAVIGATION_COUNT = _profile["NAVIGATION_COUNT"]
MEMORY_GAP_DAY_RANGE = _profile["MEMORY_GAP_DAY_RANGE"]
GAP_RANGE = MEMORY_GAP_DAY_RANGE  # 向后兼容 legacy flat builder
WORKDAY_OPTIONAL_RANGE = _profile["WORKDAY_OPTIONAL_RANGE"]
WEEKEND_OPTIONAL_RANGE = _profile["WEEKEND_OPTIONAL_RANGE"]
CALENDAR_ANCHOR_DATE = _profile["CALENDAR_ANCHOR_DATE"]

PREFERENCE_COUNT = _profile["PREFERENCE_COUNT"]
PROCEDURAL_COUNT = _profile["PROCEDURAL_COUNT"]
AVOIDANCE_COUNT = _profile["AVOIDANCE_COUNT"]
SECOND_ROUND_PREFERENCE = _profile["SECOND_ROUND_PREFERENCE"]
SECOND_ROUND_PROCEDURAL = _profile["SECOND_ROUND_PROCEDURAL"]
COMPACT_CASE_PACKING = bool(_profile.get("COMPACT_CASE_PACKING", False))


# ============================================================
# eval 运行时配置
# ============================================================

NUMBER_OF_GROUPS = 100                  # 限制执行的 session 数，0 = 全部


# ============================================================
# 与 Profile 无关的固定配置
# ============================================================

# 调度器参数
MAX_SCENARIO_VALIDATION_RETRIES = 10    # 场景验证最大重试次数
NAVIGATION_LINK_RANGE = (1, 7)          # 导航回忆时间范围（天）
REASONING_SUB_PREF_RANGE = (2, 4)       # 偏好推理子偏好数量范围

# 会话质量检测
REPETITION_THRESHOLD = 0.85   # 重复检测相似度阈值
CONSECUTIVE_REPETITIONS = 2   # 连续重复次数阈值
MIN_TURNS_FOR_CHECK = 4       # 开始检测所需的最小轮次数

# 记忆与导航
CLEAR_MEMORY_ON_EXIT = True
ENABLE_NAVIGATION_RECORDING = True
CLEAR_NAVIGATION_ON_EXIT = True
ENABLE_ANSWER_STORE = True

# 审核与输出
REVIEW_REASONING_MAX_LENGTH = 1000
ENABLE_CONSOLE = True
OUTPUT_BASE_DIR = OUTPUT_DIR

#!/usr/bin/env python3
"""
对话生成流水线入口

直接在此文件中配置参数，然后运行：
    python scripts/run_pipeline.py

输出目录结构：
    output/yyyy-mm-dd-hh-mm-ss/
    ├── conversation.json     # 对话数据
    ├── user_profile.json     # 用户档案
    ├── script.log            # 脚本日志
    ├── pipeline.log          # 流水线日志
    └── agents/               # Agent 提示词（待实现）
"""
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from miletalk.workflows.pipeline import generate_pipeline, PipelineResult
from miletalk.presentation.output_manager import OutputManager
from miletalk.utils.profiler import is_profiling_enabled, get_profiler
from miletalk.config import set_verbose_scheduler


# =================================================
# = 配置区（在此修改参数）
# =================================================

# 对话组数量
# - 一个"组"可以是：单个标准脚本 或 一个记忆脚本组（pre + inserts + memory）
NUMBER_OF_CONVERSATION_GROUPS = 20

# 调度器配置
MEMORY_RATIO = 0.3       # 使用记忆脚本的概率（0.0-1.0），设为 0 则只生成标准脚本
NAVIGATION_RATIO = 1.0   # 使用导航回忆脚本的概率（0.0-1.0），仅在 7 个会话后可用
INSERT_RANGE = (0, 0)  # 记忆组中插入的标准脚本数量范围 (min, max)
# 注意：standard_ratio = 1.0 - MEMORY_RATIO - NAVIGATION_RATIO = 0.3

# 记忆管理配置
MEMORY_FILE = str(PROJECT_ROOT / "data" / "memories.json")
CLEAR_MEMORY_ON_EXIT = True

# 导航记录配置
NAVIGATION_FILE = str(PROJECT_ROOT / "data" / "navigation.json")
ENABLE_NAVIGATION_RECORDING = True  # 是否记录导航行为
CLEAR_NAVIGATION_ON_EXIT = True     # 结束时是否清空导航记录

# 话题选择数量配置
TOPIC_COUNTS = {
    "general_count": 1,      # 通用话题数量
    "tool_count": 1,         # 工具话题数量
    "preference_count": 1,   # 偏好话题数量
}

# Checkpoint 配置（断点恢复）
ENABLE_CHECKPOINT = True         # 是否启用 checkpoint
CHECKPOINT_INTERVAL = 1          # 自动保存间隔（每 N 个会话）
# CHECKPOINT_PATH = None           # 恢复用的 checkpoint 路径，设为 None 则从头开始
# 示例：从 checkpoint 恢复
CHECKPOINT_PATH = None #str(PROJECT_ROOT / "output" / "2026-01-04-15-44-32" / "checkpoint.json")

# 审核配置
REVIEW_REASONING_MAX_LENGTH = 1000  # 审核推理文字显示的最大长度

# 输出配置
ENABLE_CONSOLE = True
VERBOSE_SCHEDULER = False  # 是否输出调度器详细信息（编剧、话题选择、时间调度）
OUTPUT_BASE_DIR = PROJECT_ROOT / "output"  # 输出基础目录，实际输出会在时间戳子目录中


# =================================================
# = 主函数
# =================================================
def main():
    # 设置调度器详细输出开关
    set_verbose_scheduler(VERBOSE_SCHEDULER)
    
    # 创建输出管理器（自动生成时间戳目录）
    output_manager = OutputManager(base_dir=OUTPUT_BASE_DIR)
    
    # 启用性能监控（如果设置了 MILETALK_PROFILING=1）
    if is_profiling_enabled():
        get_profiler().enable(output_manager.output_dir)
    
    print(f"\n🚀 启动对话生成流水线")
    print(f"   对话组数量: {NUMBER_OF_CONVERSATION_GROUPS}")
    print(f"   输出目录: {output_manager.output_dir}")
    if is_profiling_enabled():
        print(f"   📊 性能监控: 已启用")
    if ENABLE_CHECKPOINT:
        print(f"   💾 Checkpoint: 已启用 (每 {CHECKPOINT_INTERVAL} 个会话)")
        if CHECKPOINT_PATH:
            print(f"   📂 恢复路径: {CHECKPOINT_PATH}")
    print()
    
    # 会话完成回调
    def on_session_complete(session, session_id):
        pass  # 由 pipeline 内部处理日志
    
    # 运行流水线
    conversation, user_profile = generate_pipeline(
        number_of_groups=NUMBER_OF_CONVERSATION_GROUPS,
        output_manager=output_manager,  # 使用统一输出管理器
        enable_console=ENABLE_CONSOLE,
        memory_file_path=MEMORY_FILE,
        clear_memory_on_exit=CLEAR_MEMORY_ON_EXIT,
        on_session_complete=on_session_complete,
        memory_ratio=MEMORY_RATIO,
        navigation_ratio=NAVIGATION_RATIO,
        insert_range=INSERT_RANGE,
        navigation_file_path=NAVIGATION_FILE,
        enable_navigation_recording=ENABLE_NAVIGATION_RECORDING,
        clear_navigation_on_exit=CLEAR_NAVIGATION_ON_EXIT,
        topic_counts=TOPIC_COUNTS,
        # Checkpoint 配置
        checkpoint_path=CHECKPOINT_PATH,
        checkpoint_interval=CHECKPOINT_INTERVAL,
        enable_checkpoint=ENABLE_CHECKPOINT,
        # 审核配置
        review_reasoning_max_length=REVIEW_REASONING_MAX_LENGTH,
    )
    
    # 生成性能报告（如果启用）
    if is_profiling_enabled():
        get_profiler().print_report()
    
    # 输出最终摘要
    print(f"\n✨ 完成！生成了 {len(conversation.sessions)} 个会话")
    print(f"\n📁 输出文件:")
    print(f"   {output_manager.conversation_file}")
    print(f"   {output_manager.user_profile_file}")
    print(f"   {output_manager.script_log_file}")
    print(f"\n📂 输出目录: {output_manager.output_dir}")


if __name__ == "__main__":
    main()




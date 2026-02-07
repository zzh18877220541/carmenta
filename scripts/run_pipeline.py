#!/usr/bin/env python3
"""
对话生成流水线入口

配置文件: miletalk/config.py
运行: python scripts/run_pipeline.py

支持三种助手类型：
- carmenta: 自研白盒助手（默认）
- evermemos: EverMemOS 专用记忆系统
- supermate: 通用记忆系统
"""
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import miletalk.config as cfg
from miletalk.evaluation import generate_pipeline
from miletalk.assistants import AssistantType
from miletalk.presentation.output_manager import OutputManager
from miletalk.utils.profiler import is_profiling_enabled, get_profiler
from miletalk.utils.token_tracker import is_token_tracking_enabled, get_token_tracker


def main():
    # 设置调度器详细输出开关
    cfg.set_verbose_scheduler(cfg._verbose_scheduler)
    
    # 创建输出管理器
    output_manager = OutputManager(base_dir=cfg.OUTPUT_BASE_DIR)
    
    # 启用性能监控（如果设置了 MILETALK_PROFILING=1）
    if is_profiling_enabled():
        get_profiler().enable(output_manager.output_dir)
    
    # 启用 Token 追踪（如果设置了 MILETALK_TOKEN_TRACKING=1）
    if is_token_tracking_enabled():
        get_token_tracker().enable(output_manager.output_dir)
    
    # 获取助手类型和配置
    assistant_type = AssistantType(cfg.ASSISTANT_TYPE)
    assistant_config = cfg.get_assistant_config()
    
    # 打印启动信息
    print(f"\n🚀 启动对话生成流水线")
    print(f"   对话组数量: {cfg.NUMBER_OF_GROUPS}")
    print(f"   助手类型: {assistant_type.value}")
    print(f"   输出目录: {output_manager.output_dir}")
    if is_profiling_enabled():
        print(f"   📊 性能监控: 已启用")
    if is_token_tracking_enabled():
        print(f"   💰 Token追踪: 已启用")
    if cfg.ENABLE_CHECKPOINT:
        print(f"   💾 Checkpoint: 已启用 (每 {cfg.CHECKPOINT_INTERVAL} 个会话)")
        if cfg.CHECKPOINT_PATH:
            print(f"   📂 恢复路径: {cfg.CHECKPOINT_PATH}")
    if cfg.ENABLE_ANSWER_STORE:
        print(f"   📝 答案预存: 已启用")
    print()
    
    # 运行流水线
    conversation, user_profile = generate_pipeline(
        number_of_groups=cfg.NUMBER_OF_GROUPS,
        output_manager=output_manager,
        enable_console=cfg.ENABLE_CONSOLE,
        # 记忆配置
        memory_file_path=cfg.MEMORY_FILE,
        clear_memory_on_exit=cfg.CLEAR_MEMORY_ON_EXIT,
        # 调度器配置
        memory_ratio=cfg.MEMORY_RATIO,
        navigation_ratio=cfg.NAVIGATION_RATIO,
        insert_range=cfg.INSERT_RANGE,
        # 导航配置
        navigation_file_path=cfg.NAVIGATION_FILE,
        enable_navigation_recording=cfg.ENABLE_NAVIGATION_RECORDING,
        clear_navigation_on_exit=cfg.CLEAR_NAVIGATION_ON_EXIT,
        # 话题配置
        topic_counts=cfg.TOPIC_COUNTS,
        # Checkpoint 配置
        checkpoint_path=cfg.CHECKPOINT_PATH,
        checkpoint_interval=cfg.CHECKPOINT_INTERVAL,
        enable_checkpoint=cfg.ENABLE_CHECKPOINT,
        # 审核配置
        review_reasoning_max_length=cfg.REVIEW_REASONING_MAX_LENGTH,
        # 助手配置（新增）
        assistant_type=assistant_type,
        assistant_config=assistant_config,
    )
    
    # 生成性能报告（如果启用）
    if is_profiling_enabled():
        get_profiler().print_report()
    
    # 生成 Token 使用报告（如果启用）
    if is_token_tracking_enabled():
        get_token_tracker().print_report()
    
    # 输出最终摘要
    print(f"\n✨ 完成！生成了 {len(conversation.sessions)} 个会话")
    print(f"\n📁 输出文件:")
    print(f"   {output_manager.conversation_file}")
    print(f"   {output_manager.user_profile_file}")
    print(f"   {output_manager.script_log_file}")
    print(f"\n📂 输出目录: {output_manager.output_dir}")


if __name__ == "__main__":
    main()

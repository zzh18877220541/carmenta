#!/usr/bin/env python3
"""
对话生成流水线入口

运行:
  python scripts/run_pipeline.py                          # 使用 config 默认助手
  python scripts/run_pipeline.py --assistant-type mem0    # 指定助手类型
  python scripts/run_pipeline.py --assistant-type letta   # 指定助手类型

并行运行（三个终端各跑一种，运行时数据自动隔离）:
  python scripts/run_pipeline.py --assistant-type carmenta
  python scripts/run_pipeline.py --assistant-type mem0
  python scripts/run_pipeline.py --assistant-type letta

Bad Case 重放：
  python scripts/run_pipeline.py --checkpoint output/xxx/checkpoint.json --rewind 5 3
"""
import argparse
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import miletalk.config as cfg
from miletalk.evaluation import generate_pipeline
from miletalk.assistants import AssistantType
from miletalk.assistants.registry import get_registered_assistant_types
from miletalk.presentation.output_manager import OutputManager
from miletalk.utils.profiler import is_profiling_enabled, get_profiler
from miletalk.utils.token_tracker import is_token_tracking_enabled, get_token_tracker


def parse_args():
    valid_types = get_registered_assistant_types(cli_only=True)
    parser = argparse.ArgumentParser(description="MileTalk 对话生成流水线")
    parser.add_argument(
        "--assistant-type", type=str, default=None, choices=valid_types,
        help=f"助手类型 ({', '.join(valid_types)})。未指定时使用 config 默认值。"
             f"指定后自动隔离运行时数据目录，支持多实例并行。",
    )
    parser.add_argument(
        "--checkpoint", type=str, default=None,
        help="从 checkpoint 恢复（覆盖 cfg.CHECKPOINT_PATH）",
    )
    parser.add_argument(
        "--rewind", type=int, nargs=2, metavar=("SESSION", "TURN"),
        help="回溯到指定 session/turn（需配合 --checkpoint 使用）",
    )
    parser.add_argument(
        "--benchmark", type=str, default=None,
        help="使用预生成的 benchmark bundle（JSON 路径）。"
             "提供时跳过 scheduler/screenwriter，直接消费冻结脚本。",
    )
    return parser.parse_args()


def _setup_isolated_runtime(assistant_type_str: str):
    """
    为指定助手类型创建隔离的运行时目录，
    修改 cfg 中的 MEMORY_FILE / NAVIGATION_FILE / ANSWER_STORE_DIR，
    使多个 pipeline 实例可以并行运行而不冲突。
    """
    isolated_dir = cfg.RUNTIME_DIR / assistant_type_str
    isolated_dir.mkdir(parents=True, exist_ok=True)

    cfg.MEMORY_FILE = str(isolated_dir / "memories.json")
    cfg.NAVIGATION_FILE = str(isolated_dir / "navigation.json")
    cfg.ANSWER_STORE_DIR = str(isolated_dir / "answers")

    import miletalk.configs.paths as paths_mod
    paths_mod.MEMORY_FILE = cfg.MEMORY_FILE
    paths_mod.NAVIGATION_FILE = cfg.NAVIGATION_FILE
    paths_mod.ANSWER_STORE_DIR = cfg.ANSWER_STORE_DIR

    return isolated_dir


def main():
    args = parse_args()

    # ===== 助手类型：CLI > 环境变量 > config 默认值 =====
    assistant_type_str = args.assistant_type or cfg.ASSISTANT_TYPE
    assistant_type = AssistantType(assistant_type_str)
    assistant_config = cfg.get_assistant_config(assistant_type_str)

    # 如果通过 CLI 显式指定了助手类型，隔离运行时目录
    if args.assistant_type:
        isolated_dir = _setup_isolated_runtime(assistant_type_str)
    else:
        isolated_dir = None

    # CLI 参数覆盖配置
    checkpoint_path = args.checkpoint or cfg.CHECKPOINT_PATH
    rewind_target = tuple(args.rewind) if args.rewind else None

    if rewind_target and not checkpoint_path:
        print("❌ --rewind 需要配合 --checkpoint 使用")
        sys.exit(1)

    cfg.set_verbose_scheduler(False)

    output_manager = OutputManager(base_dir=cfg.OUTPUT_BASE_DIR)

    if is_profiling_enabled():
        get_profiler().enable(output_manager.output_dir)
    if is_token_tracking_enabled():
        get_token_tracker().enable(output_manager.output_dir)

    # 打印启动信息
    print(f"\n🚀 启动对话生成流水线")
    print(f"   对话组数量: {cfg.NUMBER_OF_GROUPS}")
    print(f"   助手类型: {assistant_type.value}")
    if isolated_dir:
        print(f"   🔒 隔离运行时: {isolated_dir}")
    print(f"   输出目录: {output_manager.output_dir}")
    if is_profiling_enabled():
        print(f"   📊 性能监控: 已启用")
    if is_token_tracking_enabled():
        print(f"   💰 Token追踪: 已启用")
    if cfg.ENABLE_CHECKPOINT:
        print(f"   💾 Checkpoint: 已启用 (每 {cfg.CHECKPOINT_INTERVAL} 个会话)")
        if checkpoint_path:
            print(f"   📂 恢复路径: {checkpoint_path}")
    if rewind_target:
        print(f"   ⏪ 回溯目标: Session {rewind_target[0]}, Turn {rewind_target[1]}")
    if cfg.ENABLE_ANSWER_STORE:
        print(f"   📝 答案预存: 已启用")
    if args.benchmark:
        print(f"   📦 Benchmark: {args.benchmark}")
    print()

    conversation, user_profile = generate_pipeline(
        number_of_groups=cfg.NUMBER_OF_GROUPS,
        output_manager=output_manager,
        enable_console=cfg.ENABLE_CONSOLE,
        memory_file_path=cfg.MEMORY_FILE,
        clear_memory_on_exit=cfg.CLEAR_MEMORY_ON_EXIT,
        memory_ratio=cfg.MEMORY_RATIO,
        navigation_ratio=cfg.NAVIGATION_RATIO,
        insert_range=cfg.INSERT_RANGE,
        navigation_file_path=cfg.NAVIGATION_FILE,
        enable_navigation_recording=cfg.ENABLE_NAVIGATION_RECORDING,
        clear_navigation_on_exit=cfg.CLEAR_NAVIGATION_ON_EXIT,
        topic_counts=cfg.TOPIC_COUNTS,
        checkpoint_path=checkpoint_path,
        checkpoint_interval=cfg.CHECKPOINT_INTERVAL,
        enable_checkpoint=cfg.ENABLE_CHECKPOINT,
        review_reasoning_max_length=cfg.REVIEW_REASONING_MAX_LENGTH,
        assistant_type=assistant_type,
        assistant_config=assistant_config,
        rewind_target=rewind_target,
        benchmark_path=args.benchmark,
    )

    if is_profiling_enabled():
        get_profiler().print_report()
    if is_token_tracking_enabled():
        get_token_tracker().print_report()

    print(f"\n✨ 完成！生成了 {len(conversation.sessions)} 个会话")
    print(f"\n📁 输出文件:")
    print(f"   {output_manager.conversation_file}")
    print(f"   {output_manager.user_profile_file}")
    print(f"   {output_manager.script_log_file}")
    print(f"\n📂 输出目录: {output_manager.output_dir}")


if __name__ == "__main__":
    main()

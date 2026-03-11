#!/usr/bin/env python3
"""
MileTalk 评测统一入口

子命令：
  build-workload      只生成冻结 workload（不跑助手）
  inspect-workload    审阅 workload（CLI 摘要 + HTML 报告）
  eval                基于现成 workload 跑某个助手
  live-eval           在线生成 workload 并直接执行
  resume              从 checkpoint 继续当前 run
  replay              从 checkpoint 回退到指定 session/turn 并重跑
  batch-eval          同一 workload 跑多个助手
  compare             比较多个 run 结果

用法：
  python scripts/run_eval.py build-workload --profile production
  python scripts/run_eval.py inspect-workload output/workloads/<id>/workload.json -o
  python scripts/run_eval.py eval --workload output/workloads/<id>/workload.json --assistant-type mem0
  python scripts/run_eval.py live-eval --assistant-type carmenta
  python scripts/run_eval.py resume --checkpoint output/runs/<id>/checkpoint.json
  python scripts/run_eval.py replay --checkpoint output/runs/<id>/checkpoint.json --session 5 --turn 3
  python scripts/run_eval.py batch-eval --workload output/workloads/<id>/workload.json --assistants carmenta,mem0,letta
  python scripts/run_eval.py compare output/runs/run_a output/runs/run_b
"""
import argparse
import json
import sys
import webbrowser
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


# ============================================================
# Shared helpers
# ============================================================

def _setup_isolated_runtime(assistant_type_str: str):
    import miletalk.config as cfg
    import miletalk.configs.paths as paths_mod
    isolated_dir = cfg.RUNTIME_DIR / assistant_type_str
    isolated_dir.mkdir(parents=True, exist_ok=True)
    cfg.MEMORY_FILE = str(isolated_dir / "memories.json")
    cfg.NAVIGATION_FILE = str(isolated_dir / "navigation.json")
    cfg.ANSWER_STORE_DIR = str(isolated_dir / "answers")
    paths_mod.MEMORY_FILE = cfg.MEMORY_FILE
    paths_mod.NAVIGATION_FILE = cfg.NAVIGATION_FILE
    paths_mod.ANSWER_STORE_DIR = cfg.ANSWER_STORE_DIR
    return isolated_dir


def _resolve_assistant(args):
    import miletalk.config as cfg
    from miletalk.assistants import AssistantType
    assistant_type_str = getattr(args, "assistant_type", None) or cfg.ASSISTANT_TYPE
    assistant_type = AssistantType(assistant_type_str)
    assistant_config = cfg.get_assistant_config(assistant_type_str)
    if getattr(args, "assistant_type", None):
        isolated_dir = _setup_isolated_runtime(assistant_type_str)
    else:
        isolated_dir = None
    return assistant_type, assistant_config, isolated_dir


def _init_profiling(output_dir: Path):
    from miletalk.utils.profiler import is_profiling_enabled, get_profiler
    from miletalk.utils.token_tracker import is_token_tracking_enabled, get_token_tracker
    if is_profiling_enabled():
        get_profiler().enable(output_dir)
    if is_token_tracking_enabled():
        get_token_tracker().enable(output_dir)


def _print_profiling():
    from miletalk.utils.profiler import is_profiling_enabled, get_profiler
    from miletalk.utils.token_tracker import is_token_tracking_enabled, get_token_tracker
    if is_profiling_enabled():
        get_profiler().print_report()
    if is_token_tracking_enabled():
        get_token_tracker().print_report()


def _run_pipeline(*, assistant_type, assistant_config, output_manager,
                  workload_path=None, checkpoint_path=None, rewind_target=None):
    """Core pipeline execution shared by eval / live-eval / resume / replay."""
    import miletalk.config as cfg
    from miletalk.evaluation import generate_pipeline

    cfg.set_verbose_scheduler(False)
    _init_profiling(output_manager.output_dir)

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
        workload_path=workload_path,
    )

    _print_profiling()

    print(f"\n完成！生成了 {len(conversation.sessions)} 个会话")
    print(f"输出目录: {output_manager.output_dir}")
    return conversation, user_profile


# ============================================================
# Subcommand: build-workload
# ============================================================

def cmd_build_workload(args):
    """只生成冻结 workload，不跑助手。"""
    import miletalk.config as cfg
    from miletalk.presentation.output_manager import OutputManager
    from miletalk.evaluation import generate_pipeline
    from miletalk.assistants import AssistantType

    if args.profile:
        _apply_profile(args.profile)

    cfg.set_verbose_scheduler(False)
    output_manager = OutputManager(base_dir=cfg.OUTPUT_BASE_DIR, mode="workload")
    _init_profiling(output_manager.output_dir)

    assistant_type_str = cfg.ASSISTANT_TYPE
    assistant_type = AssistantType(assistant_type_str)
    assistant_config = cfg.get_assistant_config(assistant_type_str)

    print(f"\n[build-workload] 生成冻结 workload")
    print(f"   profile: {getattr(cfg, 'WORKLOAD_PROFILE', 'default')}")
    print(f"   会话数: {cfg.NUMBER_OF_GROUPS}")
    print(f"   输出目录: {output_manager.output_dir}")
    print()

    generate_pipeline(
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
        checkpoint_path=None,
        checkpoint_interval=999,
        enable_checkpoint=False,
        review_reasoning_max_length=cfg.REVIEW_REASONING_MAX_LENGTH,
        assistant_type=assistant_type,
        assistant_config=assistant_config,
    )

    _print_profiling()
    workload_file = output_manager.output_dir / "workload.json"
    if workload_file.exists():
        print(f"\n[build-workload] workload 已生成: {workload_file}")
    else:
        print(f"\n[build-workload] 完成，输出目录: {output_manager.output_dir}")


# ============================================================
# Subcommand: inspect-workload
# ============================================================

def cmd_inspect_workload(args):
    """审阅 workload（CLI 摘要 + HTML 报告）"""
    target = _resolve_workload_path(args.path)
    if target is None:
        print("错误: 未找到 workload.json")
        sys.exit(1)

    data = json.loads(target.read_text(encoding="utf-8"))

    from miletalk.presentation.workload_report import save_workload_html, cli_summary
    cli_summary(data, str(target))

    if not args.cli_only:
        html_path = target.with_name("workload.html")
        save_workload_html(data, html_path, source_path=str(target))
        print(f"  HTML 报告: {html_path}")
        if args.open:
            webbrowser.open(f"file://{html_path.resolve()}")


# ============================================================
# Subcommand: eval
# ============================================================

def cmd_eval(args):
    """基于现成 workload 跑某个 assistant。"""
    import miletalk.config as cfg
    from miletalk.presentation.output_manager import OutputManager

    workload_path = _resolve_workload_path(args.workload)
    if workload_path is None:
        print("错误: 未找到 workload.json")
        sys.exit(1)

    assistant_type, assistant_config, isolated_dir = _resolve_assistant(args)
    output_manager = OutputManager(base_dir=cfg.OUTPUT_BASE_DIR, mode="run")

    print(f"\n[eval] 基于 workload 评测")
    print(f"   workload: {workload_path}")
    print(f"   assistant: {assistant_type.value}")
    if isolated_dir:
        print(f"   隔离运行时: {isolated_dir}")
    print(f"   输出目录: {output_manager.output_dir}")
    print()

    _run_pipeline(
        assistant_type=assistant_type,
        assistant_config=assistant_config,
        output_manager=output_manager,
        workload_path=str(workload_path),
    )


# ============================================================
# Subcommand: live-eval
# ============================================================

def cmd_live_eval(args):
    """在线生成 workload 并直接执行。"""
    import miletalk.config as cfg
    from miletalk.presentation.output_manager import OutputManager

    if args.profile:
        _apply_profile(args.profile)

    assistant_type, assistant_config, isolated_dir = _resolve_assistant(args)
    output_manager = OutputManager(base_dir=cfg.OUTPUT_BASE_DIR, mode="run")

    print(f"\n[live-eval] 在线生成 + 评测")
    print(f"   profile: {getattr(cfg, 'WORKLOAD_PROFILE', 'default')}")
    print(f"   assistant: {assistant_type.value}")
    if isolated_dir:
        print(f"   隔离运行时: {isolated_dir}")
    print(f"   输出目录: {output_manager.output_dir}")
    print()

    _run_pipeline(
        assistant_type=assistant_type,
        assistant_config=assistant_config,
        output_manager=output_manager,
    )


# ============================================================
# Subcommand: resume
# ============================================================

def cmd_resume(args):
    """从 checkpoint 继续当前 run。"""
    import miletalk.config as cfg
    from miletalk.presentation.output_manager import OutputManager

    checkpoint_path = args.checkpoint
    if not Path(checkpoint_path).exists():
        print(f"错误: checkpoint 文件不存在: {checkpoint_path}")
        sys.exit(1)

    assistant_type, assistant_config, isolated_dir = _resolve_assistant(args)
    output_manager = OutputManager(base_dir=cfg.OUTPUT_BASE_DIR, mode="run")

    print(f"\n[resume] 从 checkpoint 继续")
    print(f"   checkpoint: {checkpoint_path}")
    print(f"   assistant: {assistant_type.value}")
    print(f"   输出目录: {output_manager.output_dir}")
    print()

    _run_pipeline(
        assistant_type=assistant_type,
        assistant_config=assistant_config,
        output_manager=output_manager,
        checkpoint_path=checkpoint_path,
    )


# ============================================================
# Subcommand: replay
# ============================================================

def cmd_replay(args):
    """从 checkpoint 回退到指定 session/turn 并重跑 bad case。"""
    import miletalk.config as cfg
    from miletalk.presentation.output_manager import OutputManager

    checkpoint_path = args.checkpoint
    if not Path(checkpoint_path).exists():
        print(f"错误: checkpoint 文件不存在: {checkpoint_path}")
        sys.exit(1)

    rewind_target = (args.session, args.turn)
    assistant_type, assistant_config, isolated_dir = _resolve_assistant(args)
    output_manager = OutputManager(base_dir=cfg.OUTPUT_BASE_DIR, mode="run")

    print(f"\n[replay] Bad case 回放")
    print(f"   checkpoint: {checkpoint_path}")
    print(f"   目标: Session {args.session}, Turn {args.turn}")
    print(f"   assistant: {assistant_type.value}")
    print(f"   输出目录: {output_manager.output_dir}")
    print()

    _run_pipeline(
        assistant_type=assistant_type,
        assistant_config=assistant_config,
        output_manager=output_manager,
        checkpoint_path=checkpoint_path,
        rewind_target=rewind_target,
    )


# ============================================================
# Subcommand: batch-eval
# ============================================================

def cmd_batch_eval(args):
    """同一 workload 跑多个助手。"""
    import miletalk.config as cfg
    from miletalk.presentation.output_manager import OutputManager

    workload_path = _resolve_workload_path(args.workload)
    if workload_path is None:
        print("错误: 未找到 workload.json")
        sys.exit(1)

    assistant_names = [a.strip() for a in args.assistants.split(",") if a.strip()]
    if not assistant_names:
        print("错误: --assistants 不能为空")
        sys.exit(1)

    from miletalk.assistants import AssistantType

    print(f"\n[batch-eval] 批量评测")
    print(f"   workload: {workload_path}")
    print(f"   assistants: {', '.join(assistant_names)}")
    print()

    for i, name in enumerate(assistant_names, 1):
        print(f"\n{'='*50}")
        print(f"  [{i}/{len(assistant_names)}] {name}")
        print(f"{'='*50}")
        try:
            assistant_type = AssistantType(name)
            assistant_config = cfg.get_assistant_config(name)
            isolated_dir = _setup_isolated_runtime(name)
            output_manager = OutputManager(base_dir=cfg.OUTPUT_BASE_DIR, mode="run")
            _run_pipeline(
                assistant_type=assistant_type,
                assistant_config=assistant_config,
                output_manager=output_manager,
                workload_path=str(workload_path),
            )
        except Exception as e:
            print(f"  [{name}] 失败: {e}")
            import traceback
            traceback.print_exc()

    print(f"\n[batch-eval] 全部完成")


# ============================================================
# Subcommand: compare
# ============================================================

def cmd_compare(args):
    """比较多个 run 的评测结果。"""
    run_dirs = [Path(p) for p in args.runs]
    results = []

    for d in run_dirs:
        reviews_file = d / "reviews.json" if d.is_dir() else d
        if not reviews_file.exists():
            print(f"  跳过 {d}: 未找到 reviews.json")
            continue

        data = json.loads(reviews_file.read_text(encoding="utf-8"))
        stats = data.get("overall_statistics", {})
        tool_stats = stats.get("tool_statistics", {})
        memory_stats = stats.get("memory_success_rates", {})
        scoring = d / "scoring_report.json" if d.is_dir() else None

        run_name = d.name if d.is_dir() else d.parent.name
        entry = {
            "run": run_name,
            "sessions": stats.get("total_sessions_reviewed", 0),
            "tool_accuracy": tool_stats.get("accuracy_rate", "N/A"),
        }
        for mem_type in ["schedule_recall", "preference_recall", "procedural_recall", "avoidance", "reasoning"]:
            ms = memory_stats.get(mem_type, {})
            entry[mem_type] = ms.get("rate", "N/A")

        if scoring and scoring.exists():
            sr = json.loads(scoring.read_text(encoding="utf-8"))
            entry["overall_score"] = sr.get("overall_score", "N/A")

        results.append(entry)

    if not results:
        print("未找到可比较的 run")
        sys.exit(1)

    print(f"\n{'='*80}")
    print(f"  COMPARISON ({len(results)} runs)")
    print(f"{'='*80}")

    header = f"{'Run':<25s} {'Sessions':>8s} {'Tool%':>7s} {'Schedule':>9s} {'Pref':>7s} {'Proc':>7s} {'Avoid':>7s} {'Reason':>7s}"
    print(header)
    print("-" * len(header))
    for r in results:
        print(
            f"{r['run']:<25s} {r['sessions']:>8} {r['tool_accuracy']:>7s} "
            f"{r.get('schedule_recall', 'N/A'):>9s} {r.get('preference_recall', 'N/A'):>7s} "
            f"{r.get('procedural_recall', 'N/A'):>7s} {r.get('avoidance', 'N/A'):>7s} "
            f"{r.get('reasoning', 'N/A'):>7s}"
        )
    print()


# ============================================================
# Helpers
# ============================================================

def _resolve_workload_path(path_str):
    """Resolve a workload.json path from a file, directory, or auto-discover latest."""
    if path_str is None:
        import miletalk.config as cfg
        output_base = Path(cfg.OUTPUT_BASE_DIR)
        candidates = sorted(
            list(output_base.glob("workloads/*/workload.json")) + list(output_base.glob("*/workload.json")),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )
        return candidates[0] if candidates else None

    p = Path(path_str)
    if not p.is_absolute():
        p = PROJECT_ROOT / p
    if p.is_file():
        return p
    if p.is_dir():
        wf = p / "workload.json"
        return wf if wf.exists() else None
    return None


def _apply_profile(profile_name: str):
    """Override the workload profile at runtime."""
    import miletalk.config as cfg

    profiles = getattr(cfg, "WORKLOAD_PROFILES", None)
    if profiles is None:
        from miletalk.configs.pipeline import WORKLOAD_PROFILES
        profiles = WORKLOAD_PROFILES

    if profile_name not in profiles:
        print(f"错误: 未知 profile '{profile_name}'，可选: {list(profiles.keys())}")
        sys.exit(1)

    p = profiles[profile_name]
    if hasattr(cfg, "WORKLOAD_PROFILE"):
        cfg.WORKLOAD_PROFILE = profile_name
    for key, value in p.items():
        setattr(cfg, key, value)


# ============================================================
# Main parser
# ============================================================

def main():
    from miletalk.assistants.registry import get_registered_assistant_types
    valid_types = get_registered_assistant_types(cli_only=True)

    parser = argparse.ArgumentParser(
        prog="run_eval",
        description="MileTalk 评测统一入口",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # ---- build-workload ----
    p_build = subparsers.add_parser("build-workload", help="只生成冻结 workload")
    p_build.add_argument("--profile", type=str, default=None, help="workload profile (smoke/test/production)")

    # ---- inspect-workload ----
    p_inspect = subparsers.add_parser("inspect-workload", help="审阅 workload (CLI 摘要 + HTML)")
    p_inspect.add_argument("path", nargs="?", default=None, help="workload.json 路径或所在目录")
    p_inspect.add_argument("-o", "--open", action="store_true", help="生成 HTML 后在浏览器打开")
    p_inspect.add_argument("--cli-only", action="store_true", help="仅 CLI 摘要")

    # ---- eval ----
    p_eval = subparsers.add_parser("eval", help="基于 workload 跑某个助手")
    p_eval.add_argument("--workload", type=str, required=True, help="workload.json 路径")
    p_eval.add_argument("--assistant-type", type=str, default=None, choices=valid_types, help="助手类型")

    # ---- live-eval ----
    p_live = subparsers.add_parser("live-eval", help="在线生成 workload 并直接执行")
    p_live.add_argument("--assistant-type", type=str, default=None, choices=valid_types, help="助手类型")
    p_live.add_argument("--profile", type=str, default=None, help="workload profile (smoke/test/production)")

    # ---- resume ----
    p_resume = subparsers.add_parser("resume", help="从 checkpoint 继续当前 run")
    p_resume.add_argument("--checkpoint", type=str, required=True, help="checkpoint.json 路径")
    p_resume.add_argument("--assistant-type", type=str, default=None, choices=valid_types, help="助手类型")

    # ---- replay ----
    p_replay = subparsers.add_parser("replay", help="Bad case 回放：回退到指定 session/turn")
    p_replay.add_argument("--checkpoint", type=str, required=True, help="checkpoint.json 路径")
    p_replay.add_argument("--session", type=int, required=True, help="目标 session ID")
    p_replay.add_argument("--turn", type=int, required=True, help="目标 turn ID")
    p_replay.add_argument("--assistant-type", type=str, default=None, choices=valid_types, help="助手类型")

    # ---- batch-eval ----
    p_batch = subparsers.add_parser("batch-eval", help="同一 workload 跑多个助手")
    p_batch.add_argument("--workload", type=str, required=True, help="workload.json 路径")
    p_batch.add_argument("--assistants", type=str, required=True, help="逗号分隔的助手类型列表")

    # ---- compare ----
    p_compare = subparsers.add_parser("compare", help="比较多个 run 结果")
    p_compare.add_argument("runs", nargs="+", help="run 目录列表")

    args = parser.parse_args()

    dispatch = {
        "build-workload": cmd_build_workload,
        "inspect-workload": cmd_inspect_workload,
        "eval": cmd_eval,
        "live-eval": cmd_live_eval,
        "resume": cmd_resume,
        "replay": cmd_replay,
        "batch-eval": cmd_batch_eval,
        "compare": cmd_compare,
    }

    handler = dispatch.get(args.command)
    if handler:
        handler(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()

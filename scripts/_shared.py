import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from rich.panel import Panel

from miletalk.presentation._console import console


def setup_isolated_runtime(assistant_type_str: str):
    import miletalk.configs as cfg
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


def resolve_assistant(args):
    import miletalk.configs as cfg
    from miletalk.assistants import AssistantType
    assistant_type_str = getattr(args, "assistant_type", None) or cfg.ASSISTANT_TYPE
    assistant_type = AssistantType(assistant_type_str)
    assistant_config = cfg.get_assistant_config(assistant_type_str)
    if getattr(args, "assistant_type", None):
        isolated_dir = setup_isolated_runtime(assistant_type_str)
    else:
        isolated_dir = None
    return assistant_type, assistant_config, isolated_dir


def init_profiling(output_dir: Path):
    from miletalk.utils.profiler import is_profiling_enabled, get_profiler
    from miletalk.utils.token_tracker import is_token_tracking_enabled, get_token_tracker
    if is_profiling_enabled():
        get_profiler().enable(output_dir)
    if is_token_tracking_enabled():
        get_token_tracker().enable(output_dir)


def print_profiling():
    from miletalk.utils.profiler import is_profiling_enabled, get_profiler
    from miletalk.utils.token_tracker import is_token_tracking_enabled, get_token_tracker
    if is_profiling_enabled():
        get_profiler().print_report()
    if is_token_tracking_enabled():
        get_token_tracker().print_report()


def get_answer_bank_version():
    try:
        from miletalk.data_catalog.answer_bank import get_answer_bank_version
        return get_answer_bank_version()
    except Exception:
        return None


def save_run_manifest(
    output_manager,
    *,
    run_mode: str,
    assistant_type: str,
    workload_path: str | None = None,
    config_snapshot: dict | None = None,
    benchmark_profile_id: str | None = None,
    answer_bank_version: str | None = None,
) -> None:
    try:
        output_manager.save_run_manifest(
            run_mode=run_mode,
            assistant_type=assistant_type,
            workload_path=workload_path,
            config_snapshot=config_snapshot,
            benchmark_profile_id=benchmark_profile_id,
            answer_bank_version=answer_bank_version,
        )
    except Exception as exc:
        print(f"[run_manifest] 写入失败（忽略）: {exc}")


def run_pipeline(*, assistant_type, assistant_config, output_manager,
                  workload_path=None, benchmark_profile_id=None,
                  run_mode=None, answer_bank_version=None,
                  number_of_groups=None, session_ids=None):
    import miletalk.configs as cfg
    from miletalk.evaluation import generate_pipeline

    cfg.set_verbose_scheduler(False)
    init_profiling(output_manager.output_dir)

    if run_mode:
        save_run_manifest(
            output_manager,
            run_mode=run_mode,
            assistant_type=assistant_type.value,
            workload_path=str(workload_path) if workload_path else None,
            benchmark_profile_id=benchmark_profile_id,
            answer_bank_version=answer_bank_version,
        )

    conversation, user_profile = generate_pipeline(
        workload_path=workload_path,
        number_of_groups=cfg.NUMBER_OF_GROUPS if number_of_groups is None else number_of_groups,
        session_ids=session_ids,
        output_manager=output_manager,
        enable_console=cfg.ENABLE_CONSOLE,
        memory_file_path=cfg.MEMORY_FILE,
        clear_memory_on_exit=cfg.CLEAR_MEMORY_ON_EXIT,
        navigation_file_path=cfg.NAVIGATION_FILE,
        enable_navigation_recording=cfg.ENABLE_NAVIGATION_RECORDING,
        clear_navigation_on_exit=cfg.CLEAR_NAVIGATION_ON_EXIT,
        review_reasoning_max_length=cfg.REVIEW_REASONING_MAX_LENGTH,
        assistant_type=assistant_type,
        assistant_config=assistant_config,
        benchmark_profile_id=benchmark_profile_id,
    )

    print_profiling()
    print(f"\n完成！生成了 {len(conversation.sessions)} 个会话")
    print(f"输出目录: {output_manager.output_dir}")
    return conversation, user_profile


def parse_session_ids(value: str) -> list[int]:
    try:
        session_ids = [int(part.strip()) for part in value.split(",") if part.strip()]
    except ValueError as exc:
        raise argparse.ArgumentTypeError("session IDs must be comma-separated integers") from exc
    if not session_ids:
        raise argparse.ArgumentTypeError("provide at least one session ID")
    if any(session_id <= 0 for session_id in session_ids):
        raise argparse.ArgumentTypeError("session IDs must be positive integers")
    return session_ids


def build_workload_eval_parser(
    *,
    prog: str = "eval-workload",
    description: str = "基于现成 workload 跑某个助手",
    epilog: str | None = None,
    assistant_help: str = "助手类型",
) -> argparse.ArgumentParser:
    from miletalk.assistants.registry import get_registered_assistant_types

    valid_types = get_registered_assistant_types(cli_only=True)
    parser = argparse.ArgumentParser(
        prog=prog,
        description=description,
        epilog=epilog
        or (
            "示例:\n"
            "  python scripts/eval_workload.py --workload output/workloads/<id>/workload.json --assistant-type carmenta\n"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--workload", type=str, required=True, help="workload.json 路径")
    parser.add_argument("--assistant-type", type=str, default=None, choices=valid_types, help=assistant_help)
    parser.add_argument(
        "--max-sessions",
        type=int,
        default=None,
        help="最多执行前 N 个 session；默认使用配置 NUMBER_OF_GROUPS，0 表示完整 workload",
    )
    parser.add_argument(
        "--session-ids",
        type=parse_session_ids,
        default=None,
        help="只执行指定 session ID，逗号分隔；调试用，不会自动回放前置 session",
    )
    return parser


def load_workload_metadata(workload_path: Path) -> dict:
    data = json.loads(Path(workload_path).read_text(encoding="utf-8"))
    metadata = data.get("metadata") or {}
    return metadata if isinstance(metadata, dict) else {}


def run_workload_eval(
    args: argparse.Namespace,
    *,
    run_mode: str = "eval",
    panel_title: str = "[bold]eval[/]",
    panel_subtitle: str = "基于 workload 评测",
    border_style: str = "green",
    include_benchmark_manifest: bool = False,
    show_benchmark_profile: bool = False,
    show_isolated_runtime: bool = True,
) -> None:
    import miletalk.configs as cfg
    from miletalk.presentation.output_manager import OutputManager

    workload_path = resolve_workload_path(args.workload)
    if workload_path is None:
        print("错误: 未找到 workload.json")
        sys.exit(1)

    assistant_type, assistant_config, isolated_dir = resolve_assistant(args)
    if getattr(args, "max_sessions", None) is not None and getattr(args, "session_ids", None):
        print("错误: --max-sessions 与 --session-ids 不能同时使用")
        sys.exit(2)
    output_manager = OutputManager(base_dir=cfg.OUTPUT_BASE_DIR, mode="run")
    metadata = load_workload_metadata(workload_path) if include_benchmark_manifest else {}
    benchmark_profile_id = metadata.get("benchmark_profile_id")
    answer_bank_version = metadata.get("answer_bank_version")

    body = f"workload: {workload_path}\nassistant: {assistant_type.value}"
    if show_benchmark_profile:
        body = (
            f"workload: {workload_path}\n"
            f"benchmark profile: {benchmark_profile_id or 'N/A'}\n"
            f"assistant: {assistant_type.value}"
        )
    if isolated_dir and show_isolated_runtime:
        body += f"\n隔离运行时: {isolated_dir}"
    body += f"\n输出: {output_manager.output_dir}"
    console.print(Panel(body, title=panel_title, subtitle=panel_subtitle, border_style=border_style))

    run_pipeline(
        assistant_type=assistant_type,
        assistant_config=assistant_config,
        output_manager=output_manager,
        workload_path=str(workload_path),
        run_mode=run_mode,
        benchmark_profile_id=benchmark_profile_id if include_benchmark_manifest else None,
        answer_bank_version=answer_bank_version if include_benchmark_manifest else None,
        number_of_groups=getattr(args, "max_sessions", None),
        session_ids=getattr(args, "session_ids", None),
    )


def build_workload_three_stage(
    output_manager,
    benchmark_profile_id=None,
    callback_factory=None,
    schedule_layout=None,
):
    import miletalk.configs as cfg
    from miletalk.presentation.output_manager import PromptLoggingCallbackFactory

    user_profile = load_user_profile(benchmark_profile_id)
    init_profiling(output_manager.output_dir)
    if callback_factory is None and output_manager and PromptLoggingCallbackFactory is not None:
        callback_factory = PromptLoggingCallbackFactory(output_manager)

    from miletalk.evaluation.workload_build.builder import build_workload

    bundle = build_workload(
        user_profile=user_profile,
        output_manager=output_manager,
        day_count=cfg.DAY_COUNT,
        memory_count=cfg.MEMORY_COUNT,
        navigation_count=cfg.NAVIGATION_COUNT,
        gap_range=cfg.GAP_RANGE,
        schedule_layout=schedule_layout or cfg.SCHEDULE_LAYOUT,
        memory_gap_day_range=cfg.MEMORY_GAP_DAY_RANGE,
        workday_optional_range=cfg.WORKDAY_OPTIONAL_RANGE,
        weekend_optional_range=cfg.WEEKEND_OPTIONAL_RANGE,
        calendar_anchor_date=cfg.CALENDAR_ANCHOR_DATE,
        preference_count=cfg.PREFERENCE_COUNT,
        procedural_count=cfg.PROCEDURAL_COUNT,
        avoidance_count=cfg.AVOIDANCE_COUNT,
        second_round_preference=cfg.SECOND_ROUND_PREFERENCE,
        second_round_procedural=cfg.SECOND_ROUND_PROCEDURAL,
        compact_case_packing=getattr(cfg, "COMPACT_CASE_PACKING", False),
        benchmark_profile_id=benchmark_profile_id,
        callback_factory=callback_factory,
        topic_counts=cfg.TOPIC_COUNTS,
        enable_console=cfg.ENABLE_CONSOLE,
    )
    print_profiling()
    return bundle


def load_user_profile(benchmark_profile_id=None):
    if benchmark_profile_id:
        from miletalk.data_catalog.profiles import get_benchmark_profile
        from miletalk.core.models import UserProfile
        bp = get_benchmark_profile(benchmark_profile_id)
        if bp is None:
            print(f"错误: 找不到 benchmark profile '{benchmark_profile_id}'")
            sys.exit(1)
        profile_dict = bp.to_user_profile_dict(inject_profile_id=True)
        return UserProfile.model_validate(profile_dict)
    from miletalk.evaluation.workload_build.profile_generator import profile_generator
    return profile_generator.generate_profile()


def resolve_workload_path(path_str):
    if path_str is None:
        import miletalk.configs as cfg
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


def apply_profile(profile_name: str):
    import miletalk.configs as cfg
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
    if "DAY_COUNT" in p:
        setattr(cfg, "SESSION_COUNT", p["DAY_COUNT"])
    if "MEMORY_GAP_DAY_RANGE" in p:
        setattr(cfg, "GAP_RANGE", p["MEMORY_GAP_DAY_RANGE"])


def next_benchmark_profile_index(output_path: Path) -> int:
    if not output_path.exists():
        return 1
    try:
        import yaml as _yaml
        raw = _yaml.safe_load(output_path.read_text(encoding="utf-8")) or []
    except Exception:
        return 1
    if not isinstance(raw, list):
        return 1
    max_index = 0
    for entry in raw:
        if not isinstance(entry, dict):
            continue
        profile_id = str(entry.get("id") or "")
        if profile_id.startswith("p") and profile_id[1:].isdigit():
            max_index = max(max_index, int(profile_id[1:]))
    return max_index + 1


def run_benchmark_audit_on_file(workload_path, output_dir=None):
    from miletalk.evaluation.workload import WorkloadBundle
    from miletalk.data_catalog.auditor import BenchmarkAuditor

    workload_path = Path(workload_path)
    bundle = WorkloadBundle.load(workload_path)
    auditor = BenchmarkAuditor()
    report = auditor.audit(bundle)

    output_dir = Path(output_dir) if output_dir else Path(workload_path).parent
    auditor.audit_and_save(bundle, output_dir)

    bundle.metadata.auditor_summary = {
        "profile_id": report.profile_id,
        "passed": report.passed,
        "validation_error_count": len(report.validation_errors),
        "coverage": report.coverage.model_dump(mode="json"),
    }
    bundle.save(workload_path)

    print(f"\n[BenchmarkAuditor] profile={report.profile_id}")
    print(f"  passed: {'✅' if report.passed else '❌'}")
    if report.validation_errors:
        print(f"  validation errors ({len(report.validation_errors)}):")
        for e in report.validation_errors:
            print(f"    [{e.rule}] {e.message}")
    cov = report.coverage
    print(f"  total specs: {cov.total_cases}")
    print(f"  capability: {cov.capability_counts}")
    print(f"  lifecycle: {cov.lifecycle_counts}")
    if cov.target_gaps:
        print(f"  coverage gaps: {cov.target_gaps}")
    print(f"  report saved to: {output_dir / 'auditor_report.json'}")
    return report

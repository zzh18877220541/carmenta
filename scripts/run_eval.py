#!/usr/bin/env python3
"""
MileTalk 评测统一入口

子命令：
  build-workload              只生成冻结 workload（出题，自动输出 CLI 摘要 + HTML 报告）
  eval                        基于现成 workload 跑某个助手
  live-eval                   在线生成 workload 并直接执行
  resume                      从 checkpoint 继续当前 run
  replay                      从 checkpoint 回退到指定 session/turn 并重跑
  batch-eval                  同一 workload 跑多个助手
  compare                     比较多个 run 结果

  benchmark-generate-profiles 调用 LLM 批量生成冻结 benchmark profiles（第一步）
  benchmark-build             指定固定 profile 构建可复现 benchmark workload
  benchmark-replay            基于冻结 workload 回放，不依赖 answer bank
  benchmark-audit             对已有 workload.json 运行 BenchmarkAuditor

Benchmark 典型工作流：
  # 第一步：生成并冻结 10 个高质量 profile
  python scripts/run_eval.py benchmark-generate-profiles --count 10

  # 第二步：指定 profile 构建 workload（每个 profile 一个 bundle）
  python scripts/run_eval.py benchmark-build --benchmark-profile p001 --profile smoke --audit

  # 第三步：用不同助手回放
  python scripts/run_eval.py benchmark-replay --workload output/workloads/<id>/workload.json --assistant-type mem0

  # 独立审计
  python scripts/run_eval.py benchmark-audit --workload output/workloads/<id>/workload.json

用法：
  python scripts/run_eval.py build-workload --profile production [-o]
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


def _get_answer_bank_version():
    try:
        from miletalk.evaluation.benchmark.answer_bank import get_answer_bank_version
        return get_answer_bank_version()
    except Exception:
        return None


def _save_run_manifest(
    output_manager,
    *,
    run_mode: str,
    assistant_type: str,
    workload_path: str | None = None,
    checkpoint_parent: str | None = None,
    config_snapshot: dict | None = None,
    benchmark_profile_id: str | None = None,
    answer_bank_version: str | None = None,
) -> None:
    try:
        output_manager.save_run_manifest(
            run_mode=run_mode,
            assistant_type=assistant_type,
            workload_path=workload_path,
            checkpoint_parent=checkpoint_parent,
            config_snapshot=config_snapshot,
            benchmark_profile_id=benchmark_profile_id,
            answer_bank_version=answer_bank_version,
        )
    except Exception as exc:
        print(f"[run_manifest] 写入失败（忽略）: {exc}")


def _run_pipeline(*, assistant_type, assistant_config, output_manager,
                  workload_path=None, checkpoint_path=None, rewind_target=None,
                  workload_only=False, benchmark_profile_id=None,
                  run_mode=None, answer_bank_version=None):
    """Core pipeline execution shared by eval / live-eval / resume / replay / build-workload."""
    import miletalk.config as cfg
    from miletalk.evaluation import generate_pipeline

    cfg.set_verbose_scheduler(False)
    _init_profiling(output_manager.output_dir)

    if run_mode:
        _save_run_manifest(
            output_manager,
            run_mode=run_mode,
            assistant_type=assistant_type.value,
            workload_path=str(workload_path) if workload_path else None,
            checkpoint_parent=str(checkpoint_path) if checkpoint_path else None,
            benchmark_profile_id=benchmark_profile_id,
            answer_bank_version=answer_bank_version,
        )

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
        workload_only=workload_only,
        benchmark_profile_id=benchmark_profile_id,
    )

    _print_profiling()

    if workload_only:
        print(f"\n完成！输出目录: {output_manager.output_dir}")
    else:
        print(f"\n完成！生成了 {len(conversation.sessions)} 个会话")
        print(f"输出目录: {output_manager.output_dir}")
    return conversation, user_profile


# ============================================================
# Subcommand: build-workload
# ============================================================

def _build_workload_three_stage(
    output_manager,
    benchmark_profile_id=None,
    callback_factory=None,
    schedule_layout=None,
):
    """Shared three-stage workload builder for build-workload and benchmark-build."""
    import miletalk.config as cfg

    user_profile = _load_user_profile(benchmark_profile_id)

    _init_profiling(output_manager.output_dir)

    from miletalk.evaluation.workload_builder import build_workload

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
        benchmark_profile_id=benchmark_profile_id,
        callback_factory=callback_factory,
        topic_counts=cfg.TOPIC_COUNTS,
        enable_console=cfg.ENABLE_CONSOLE,
    )

    _print_profiling()
    return bundle


def _load_user_profile(benchmark_profile_id=None):
    """Load or generate user profile."""
    if benchmark_profile_id:
        from miletalk.evaluation.benchmark.profiles import get_benchmark_profile
        from miletalk.core.models import UserProfile
        bp = get_benchmark_profile(benchmark_profile_id)
        if bp is None:
            print(f"错误: 找不到 benchmark profile '{benchmark_profile_id}'")
            sys.exit(1)
        profile_dict = bp.to_user_profile_dict(inject_profile_id=True)
        return UserProfile.model_validate(profile_dict)
    from miletalk.evaluation.agents import profile_generator
    return profile_generator.generate_profile()


def cmd_build_workload(args):
    """只生成冻结 workload，不跑助手（三阶段流水线）。"""
    import miletalk.config as cfg
    from miletalk.presentation.output_manager import OutputManager

    if args.profile:
        _apply_profile(args.profile)

    benchmark_profile_id = getattr(args, "benchmark_profile", None)
    output_manager = OutputManager(base_dir=cfg.OUTPUT_BASE_DIR, mode="workload")

    print(f"\n[build-workload] 三阶段冻结 workload 生成")
    print(f"   profile: {getattr(cfg, 'WORKLOAD_PROFILE', 'default')}")
    if benchmark_profile_id:
        print(f"   benchmark profile: {benchmark_profile_id}")
    print(f"   天数: {cfg.DAY_COUNT}")
    print(f"   输出目录: {output_manager.output_dir}")
    print()

    _build_workload_three_stage(
        output_manager=output_manager,
        benchmark_profile_id=benchmark_profile_id,
        schedule_layout="legacy-flat",
    )

    workload_file = output_manager.output_dir / "workload.json"
    if workload_file.exists():
        data = json.loads(workload_file.read_text(encoding="utf-8"))

        from miletalk.presentation.workload_report import save_workload_html, cli_summary
        cli_summary(data, str(workload_file))

        html_path = workload_file.with_name("workload.html")
        save_workload_html(data, html_path, source_path=str(workload_file))
        print(f"  HTML 报告: {html_path}")

        if getattr(args, "open", False):
            webbrowser.open(f"file://{html_path.resolve()}")
    else:
        print(f"\n[build-workload] 未生成 workload.json，输出目录: {output_manager.output_dir}")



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
        run_mode="eval",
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
        run_mode="live-eval",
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
        run_mode="resume",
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
        run_mode="replay",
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
# Benchmark subcommands
# ============================================================

def _next_benchmark_profile_index(output_path: Path) -> int:
    """从现有 profiles.yaml 中读取下一个可用的递增 profile 序号。"""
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


def cmd_benchmark_generate_profiles(args):
    """[Benchmark] 调用 LLM profile 生成器，批量生成冻结 benchmark profiles 并写入 YAML。"""
    import miletalk.config as cfg
    from pathlib import Path as _Path

    count: int = args.count
    output_path = _Path(args.output) if args.output else (
        _Path(__file__).resolve().parent.parent / "data" / "benchmark" / "profiles.yaml"
    )

    print(f"\n[benchmark-generate-profiles] 生成 {count} 个高质量 benchmark profiles")
    print(f"   输出文件: {output_path}")
    print()

    # 按需导入（避免模块顶层循环 import）
    from miletalk.evaluation.agents.profile_generator import profile_generator
    from miletalk.evaluation.benchmark.profiles import infer_tags_from_profile

    import yaml as _yaml

    start_index = _next_benchmark_profile_index(output_path) if args.append else 1

    # 多样性网格：预计算 count 个格位，每格指定硬约束，保证跨 batch 分布均匀。
    _GENDERS = ["男", "女"]
    _CITIES = ["北京", "上海", "广州", "深圳", "成都", "武汉", "西安", "南京", "杭州", "重庆"]
    _FAMILY = ["单身，无孩子", "已婚，无孩子", "已婚，有孩子（学龄前）", "已婚，有孩子（小学生）"]
    _CAR_TYPES = [
        "燃油车（如奔驰E级、宝马5系、大众帕萨特、本田雅阁等）",
        "燃油车（如丰田凯美瑞、马自达CX-5、别克君越等）",
        "纯电动车（如特斯拉Model 3/Y、比亚迪海豹/EV、小鹏P7、零跑C11等，注意不要选蔚来）",
        "增程/插混车（如理想L7/L8/L9、问界M5/M7、深蓝S7等）",
    ]
    _AGES = [
        "25-30岁",
        "30-35岁",
        "35-42岁",
        "42-52岁",
    ]
    diversity_grid = [
        {
            "gender": _GENDERS[i % len(_GENDERS)],
            "city": _CITIES[i % len(_CITIES)],
            "family": _FAMILY[i % len(_FAMILY)],
            "car_type": _CAR_TYPES[i % len(_CAR_TYPES)],
            "age_range": _AGES[i % len(_AGES)],
        }
        for i in range(count)
    ]

    results = []
    used_names: list[str] = []
    for i in range(1, count + 1):
        profile_id = f"p{start_index + i - 1:03d}"
        slot = diversity_grid[i - 1]
        used_names_note = (
            f"本批次已用姓名（禁止重复）：{', '.join(used_names)}。\n" if used_names else ""
        )
        diversity_hint = (
            f"请严格按照以下约束生成这个用户（这是第 {i}/{count} 个 benchmark profile，"
            f"请确保与其他 profile 有明显区分）：\n"
            f"- 性别：{slot['gender']}\n"
            f"- 所在城市：{slot['city']}\n"
            f"- 家庭状态：{slot['family']}\n"
            f"- 车型类别：{slot['car_type']}\n"
            f"- 年龄段：{slot['age_range']}\n"
            f"{used_names_note}"
            f"姓名必须是该性别常见的中国姓名，且必须与上述已用姓名完全不同。"
            f"严格遵守上述约束，仍然只输出 JSON。"
        )
        print(f"  [{i}/{count}] 正在生成 {profile_id} "
              f"({slot['gender']} / {slot['city']} / {slot['family'][:4]} / {slot['car_type'][:6]})...",
              flush=True)
        try:
            user_profile = profile_generator.generate_profile(diversity_hint=diversity_hint)
            profile_dict = user_profile.model_dump(mode="json")
            tags = infer_tags_from_profile(profile_dict)
            entry = {
                "id": profile_id,
                "user_profile": profile_dict,
                "tags": tags,
                "notes": f"auto-generated profile #{i}",
            }
            results.append(entry)
            used_names.append(user_profile.name)
            print(
                f"       ✓ {user_profile.name} / {user_profile.city} / "
                f"car={user_profile.car_model} / tags={tags}"
            )
        except Exception as e:
            print(f"       ✗ {profile_id} 生成失败: {e}")

    if not results:
        print("\n[benchmark-generate-profiles] 所有 profile 生成失败，未写入文件。")
        return

    output_path.parent.mkdir(parents=True, exist_ok=True)

    # 写入 YAML，保留文件头注释
    header = (
        "# benchmark/profiles.yaml\n"
        "# 此文件由 benchmark-generate-profiles 命令自动生成，请勿手动编辑。\n"
        "# 生成命令：\n"
        "#   python scripts/run_eval.py benchmark-generate-profiles "
        f"--count {count} --output {output_path}\n"
        "#\n"
        "# tag 规范（由生成器从 user_profile 字段自动推断）：\n"
        "#   employed        - 有正式工作\n"
        "#   not_employed    - 无正式工作（全职父母/自由职业等）\n"
        "#   parent          - 有未成年孩子\n"
        "#   no_parent       - 无孩子\n"
        "#   electric        - 纯电动车\n"
        "#   fuel            - 燃油车\n"
        "#   phev            - 增程/混动车\n"
        "#   has_hometown    - 有老家城市\n"
        "\n"
    )

    yaml_body = _yaml.dump(
        results,
        allow_unicode=True,
        default_flow_style=False,
        sort_keys=False,
        width=120,
    )

    if args.append and output_path.exists():
        existing_content = output_path.read_text(encoding="utf-8")
        output_path.write_text(
            existing_content.rstrip() + ("\n\n" if existing_content.strip() else "") + yaml_body,
            encoding="utf-8",
        )
        print(f"\n[benchmark-generate-profiles] 追加 {len(results)} 条 profile → {output_path}")
    else:
        output_path.write_text(header + yaml_body, encoding="utf-8")
        print(f"\n[benchmark-generate-profiles] 写入 {len(results)} 条 profile → {output_path}")

    print("\n下一步：检查生成的 profiles，然后运行:")
    print(f"  python scripts/run_eval.py benchmark-build --benchmark-profile p001 --profile smoke")


def cmd_benchmark_build(args):
    """[Benchmark] 指定固定 profile 构建可复现 workload（三阶段流水线），可选自动审计。"""
    import miletalk.config as cfg
    from miletalk.presentation.output_manager import OutputManager

    if args.profile:
        _apply_profile(args.profile)

    benchmark_profile_id = args.benchmark_profile
    output_manager = OutputManager(base_dir=cfg.OUTPUT_BASE_DIR, mode="workload")

    print(f"\n[benchmark-build] 构建可复现 benchmark workload")
    print(f"   benchmark profile: {benchmark_profile_id}")
    print(f"   scale profile: {getattr(cfg, 'WORKLOAD_PROFILE', 'default')}")
    print(f"   天数: {cfg.DAY_COUNT}")
    print(f"   schedule layout: {args.schedule_layout}")
    print(f"   输出目录: {output_manager.output_dir}")
    print()

    _build_workload_three_stage(
        output_manager=output_manager,
        benchmark_profile_id=benchmark_profile_id,
        schedule_layout=args.schedule_layout,
    )

    workload_file = output_manager.output_dir / "workload.json"
    if not workload_file.exists():
        print(f"\n[benchmark-build] 未生成 workload.json，输出目录: {output_manager.output_dir}")
        return

    data = json.loads(workload_file.read_text(encoding="utf-8"))

    from miletalk.presentation.workload_report import save_workload_html, cli_summary
    cli_summary(data, str(workload_file))

    html_path = workload_file.with_name("workload.html")
    save_workload_html(data, html_path, source_path=str(workload_file))
    print(f"  HTML 报告: {html_path}")

    if getattr(args, "audit", False):
        print("\n[benchmark-build] 运行 BenchmarkAuditor...")
        report = _run_benchmark_audit_on_file(workload_file, output_dir=output_manager.output_dir)
        if not report.passed:
            print("\n[benchmark-build] 审计未通过，workload 不应作为成功 benchmark 产物使用。")
            sys.exit(2)

    if getattr(args, "open", False):
        webbrowser.open(f"file://{html_path.resolve()}")


def cmd_benchmark_replay(args):
    """[Benchmark] 基于冻结 workload 回放，不依赖 answer bank。"""
    import miletalk.config as cfg
    from miletalk.presentation.output_manager import OutputManager

    workload_path = _resolve_workload_path(args.workload)
    if workload_path is None:
        print("错误: 未找到 workload.json")
        sys.exit(1)

    assistant_type, assistant_config, isolated_dir = _resolve_assistant(args)
    output_manager = OutputManager(base_dir=cfg.OUTPUT_BASE_DIR, mode="run")

    # 读取 benchmark_profile_id 供显示
    data = json.loads(Path(workload_path).read_text(encoding="utf-8"))
    bp_id = data.get("metadata", {}).get("benchmark_profile_id", "N/A")

    print(f"\n[benchmark-replay] 回放 benchmark workload")
    print(f"   workload: {workload_path}")
    print(f"   benchmark profile: {bp_id}")
    print(f"   assistant: {assistant_type.value}")
    print(f"   输出目录: {output_manager.output_dir}")
    print()

    _run_pipeline(
        assistant_type=assistant_type,
        assistant_config=assistant_config,
        output_manager=output_manager,
        workload_path=str(workload_path),
        run_mode="benchmark-replay",
        benchmark_profile_id=bp_id if bp_id != "N/A" else None,
        answer_bank_version=data.get("metadata", {}).get("answer_bank_version"),
    )


def cmd_benchmark_audit(args):
    """[Benchmark] 对已有 workload.json 运行 BenchmarkAuditor。"""
    workload_path = _resolve_workload_path(args.workload)
    if workload_path is None:
        print("错误: 未找到 workload.json")
        sys.exit(1)

    output_dir = Path(args.output) if args.output else workload_path.parent
    report = _run_benchmark_audit_on_file(workload_path, output_dir=output_dir)
    if not report.passed:
        sys.exit(2)


def _run_benchmark_audit_on_file(workload_path, output_dir=None):
    """内部工具：对 workload.json 运行审计并打印/保存 report。"""
    from miletalk.evaluation.workload import WorkloadBundle
    from miletalk.evaluation.benchmark.auditor import BenchmarkAuditor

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
    p_build.add_argument("--benchmark-profile", type=str, default=None, metavar="PROFILE_ID",
                         help="使用固定 benchmark profile（如 p001），指定后跳过 LLM 生成 profile")
    p_build.add_argument("-o", "--open", action="store_true", help="生成后在浏览器打开 HTML 报告")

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

    # ---- benchmark generate-profiles ----
    p_bm_gen = subparsers.add_parser(
        "benchmark-generate-profiles",
        help="[Benchmark] 调用 LLM 批量生成冻结 benchmark profiles，写入 data/benchmark/profiles.yaml",
    )
    p_bm_gen.add_argument("--count", type=int, default=10, metavar="N",
                          help="生成 profile 数量（默认 10）")
    p_bm_gen.add_argument("--output", type=str, default=None,
                          help="输出文件路径（默认 data/benchmark/profiles.yaml）")
    p_bm_gen.add_argument("--append", action="store_true",
                          help="追加到现有文件（自动续编 ID），否则覆盖")

    # ---- benchmark build ----
    p_bm_build = subparsers.add_parser(
        "benchmark-build",
        help="[Benchmark] 指定固定 profile 构建可复现 workload",
    )
    p_bm_build.add_argument("--benchmark-profile", type=str, required=True, metavar="PROFILE_ID",
                            help="固定 benchmark profile ID（如 p001）")
    p_bm_build.add_argument("--profile", type=str, default=None,
                            help="workload scale profile (smoke/test/production)")
    p_bm_build.add_argument(
        "--schedule-layout",
        type=str,
        default="weekday-template",
        choices=["weekday-template", "legacy-flat"],
        help="benchmark-build 的调度布局（默认 weekday-template）",
    )
    p_bm_build.add_argument("--audit", action="store_true", help="构建完成后自动运行 BenchmarkAuditor")
    p_bm_build.add_argument("-o", "--open", action="store_true", help="生成后在浏览器打开 HTML 报告")

    # ---- benchmark replay ----
    p_bm_replay = subparsers.add_parser(
        "benchmark-replay",
        help="[Benchmark] 基于冻结 workload 回放，不依赖 answer bank",
    )
    p_bm_replay.add_argument("--workload", type=str, required=True, help="workload.json 路径")
    p_bm_replay.add_argument("--assistant-type", type=str, default=None, choices=valid_types)

    # ---- benchmark audit ----
    p_bm_audit = subparsers.add_parser(
        "benchmark-audit",
        help="[Benchmark] 对已有 workload.json 运行 BenchmarkAuditor",
    )
    p_bm_audit.add_argument("--workload", type=str, required=True, help="workload.json 路径")
    p_bm_audit.add_argument("-o", "--output", type=str, default=None,
                            help="auditor report 输出目录（默认与 workload 同目录）")

    args = parser.parse_args()

    dispatch = {
        "build-workload": cmd_build_workload,
        "eval": cmd_eval,
        "live-eval": cmd_live_eval,
        "resume": cmd_resume,
        "replay": cmd_replay,
        "batch-eval": cmd_batch_eval,
        "compare": cmd_compare,
        "benchmark-generate-profiles": cmd_benchmark_generate_profiles,
        "benchmark-build": cmd_benchmark_build,
        "benchmark-replay": cmd_benchmark_replay,
        "benchmark-audit": cmd_benchmark_audit,
    }

    handler = dispatch.get(args.command)
    if handler:
        handler(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()

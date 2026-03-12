import json
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING, Iterable, List

if TYPE_CHECKING:
    from miletalk.core.models import Script

RESET = "\033[0m"
COLORS = {
    "accent": "\033[95m",
    "title": "\033[94m",
    "info": "\033[96m",
    "success": "\033[92m",
    "detail": "\033[90m",
}

LOG_DIR = Path(__file__).resolve().parents[2] / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)
LOG_FILE = LOG_DIR / "test_script.log"


def colorize(text: str, color: str = "") -> str:
    code = COLORS.get(color, "")
    return f"{code}{text}{RESET if code else ''}"


def log_print(message: str, color: str = "") -> None:
    lines = message.splitlines() or [""]
    colored_lines = [colorize(line, color) for line in lines]

    for line in colored_lines:
        print(line)

    with LOG_FILE.open("a", encoding="utf-8") as fp:
        for raw_line in lines:
            fp.write(f"{raw_line}\n")


def banner(title: str) -> None:
    line = "=" * (len(title) + 12)
    log_print(line, "accent")
    log_print(f"   {title}   ", "title")
    log_print(line, "accent")


def format_time(timestamp) -> str:
    if not timestamp:
        return "未设置"
    return timestamp.strftime("%Y-%m-%d %H:%M:%S")


def preview_topics(topics: List[str]) -> str:
    if not topics:
        return "无"
    preview = ", ".join(topics[:5])
    if len(topics) > 5:
        preview += ", ..."
    return preview


def describe_scripts(scripts: Iterable["Script"]) -> None:
    scripts = list(scripts)
    total = len(scripts)

    if not scripts:
        log_print("未在队列中找到脚本。", "detail")
        return

    for idx, script in enumerate(scripts, start=1):
        schedule = script.schedule
        schedule_type = getattr(schedule, "schedule_type", "unknown")
        scenario = getattr(schedule, "scenario", None)
        scenario_name = getattr(scenario, "name", "未知场景")
        schedule_label = (
            schedule_type.value if hasattr(schedule_type, "value") else str(schedule_type)
        )

        header = f"[{idx}/{total}] {scenario_name} · {schedule_label}"
        log_print(header, "info")
        log_print(
            f"  时间段: {format_time(schedule.start_time)} -> {format_time(schedule.end_time)}",
            "detail",
        )
        if hasattr(schedule, "insert_number") and schedule.insert_number is not None:
            log_print(f"  插入记忆脚本数: {schedule.insert_number}", "detail")
        if hasattr(schedule, "memory_topic_time") and schedule.memory_topic_time is not None:
            log_print(f"  记忆话题时间: {format_time(schedule.memory_topic_time)}", "detail")
        log_print(f"  话题预览: {preview_topics(script.topics)}", "detail")
        log_print("")

    log_print(f"共生成 {total} 条脚本，全部写入本地文件。", "success")

def main() -> None:
    from miletalk.core.models import Script
    from miletalk.evaluation.agents.director import director
    from miletalk.evaluation.pipeline import generate_pipeline

    base_dir = Path(__file__).resolve().parents[0]
    sample_count = 10

    banner("Script Generation Runner")
    log_print(f"准备生成 {sample_count} 条脚本...", "info")

    conversation, _ = generate_pipeline(
        number_of_groups=sample_count,
        enable_console=False,
    )

    scripts: List[Script] = [session.script for session in conversation.sessions if session.script]
    output_dir = base_dir / "output_script"
    output_dir.mkdir(exist_ok=True)
    run_timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    run_dir = output_dir / run_timestamp
    run_dir.mkdir(parents=True, exist_ok=True)
    log_print(f"脚本输出目录: {run_dir}", "info")

    for idx, script in enumerate(scripts):
        script_file = run_dir / f"script_{idx+1}.json"
        with script_file.open("w", encoding="utf-8") as f:
            json.dump(script.model_dump(mode="json"), f, ensure_ascii=False, indent=2)
        log_print(f"写入文件: {script_file.name}", "success")

    log_print("")
    describe_scripts(scripts)


if __name__ == "__main__":
    main()

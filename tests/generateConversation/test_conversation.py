import json
from datetime import datetime
from pathlib import Path
from typing import Iterable, List

from miletalk.agents.screenwriter import screenwriter
from miletalk.core.models import Script, Conversation, Session
from miletalk.workflows.pipeline import generate_scripts, generate_conversation
from miletalk.resgistry import TOOLS_CUR

RESET = "\033[0m"
COLORS = {
    "accent": "\033[95m",
    "title": "\033[94m",
    "info": "\033[96m",
    "success": "\033[92m",
    "detail": "\033[90m",
    "warning": "\033[93m",
    "error": "\033[91m",
}

LOG_DIR = Path(__file__).resolve().parents[2] / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)
LOG_FILE = LOG_DIR / "test_conversation.log"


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


def describe_scripts(scripts: Iterable[Script]) -> None:
    scripts = list(scripts)
    total = len(scripts)

    if not scripts:
        log_print("未在队列中找到脚本。", "detail")
        return

    log_print(f"\n共生成 {total} 条脚本:", "info")
    for idx, script in enumerate(scripts, start=1):
        schedule = script.schedule
        schedule_type = getattr(schedule, "schedule_type", "unknown")
        scenario = getattr(schedule, "scenario", None)
        scenario_name = getattr(scenario, "name", "未知场景")
        schedule_label = (
            schedule_type.value if hasattr(schedule_type, "value") else str(schedule_type)
        )

        header = f"[{idx}/{total}] {scenario_name} · {schedule_label}"
        log_print(header, "success")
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


def describe_conversation(conversation: Conversation) -> None:
    """描述对话内容"""
    log_print(f"\n对话 ID: {conversation.id}", "info")
    log_print(f"会话数量: {len(conversation.sessions)}", "info")
    
    for session in conversation.sessions:
        log_print(f"\n  会话 #{session.id}", "title")
        log_print(f"    开始时间: {format_time(session.started_at)}", "detail")
        log_print(f"    轮次数量: {len(session.turns)}", "detail")
        
        for turn in session.turns:
            speaker_color = "info" if turn.speaker == "user" else "success"
            speaker_label = "用户" if turn.speaker == "user" else "助手"
            log_print(f"      [{speaker_label}] Turn {turn.id}:", speaker_color)
            
            if turn.text:
                # 限制输出长度
                text_preview = turn.text[:100] + "..." if len(turn.text) > 100 else turn.text
                log_print(f"        {text_preview}", "detail")
            
            flags = []
            if turn.query:
                flags.append("查询")
            if turn.answer:
                flags.append("回答")
            if turn.end:
                flags.append("结束")
            if turn.error:
                flags.append("错误")
            if turn.tool_call:
                flags.append(f"工具调用:{turn.tool_call.name}")
            
            if flags:
                log_print(f"        标记: {', '.join(flags)}", "warning")


def save_conversation_to_json(conversation: Conversation, output_dir: Path) -> Path:
    """将对话保存为JSON文件"""
    output_dir.mkdir(parents=True, exist_ok=True)
    run_timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    conversation_file = output_dir / f"conversation_{run_timestamp}.json"
    
    # 使用 model_dump 将 Pydantic 模型转换为字典
    conversation_dict = conversation.model_dump(mode="json")
    
    with conversation_file.open("w", encoding="utf-8") as f:
        json.dump(conversation_dict, f, ensure_ascii=False, indent=2)
    
    return conversation_file


# =================================================
# = 主测试流程
# =================================================

BASE_DIR = Path(__file__).resolve().parents[0]
OUTPUT_DIR = BASE_DIR / "output_conversation"
MEMORY_FILE = Path(__file__).resolve().parents[2] / "data" / "test_memories.json"

# 配置参数
SCRIPT_COUNT = 1  # 生成脚本数量

banner("对话生成测试")

# =================================================
# = 步骤 1: 生成脚本
# =================================================
log_print(f"\n[步骤 1/3] 准备生成 {SCRIPT_COUNT} 条脚本...", "info")
try:
    generate_scripts(SCRIPT_COUNT)
    log_print("✓ 脚本生成完成", "success")
except Exception as e:
    log_print(f"✗ 脚本生成失败: {e}", "error")
    raise

# 获取生成的脚本
scripts = list(screenwriter.script_queue.queue)
describe_scripts(scripts)

# =================================================
# = 步骤 2: 生成对话
# =================================================
log_print(f"\n[步骤 2/3] 开始生成对话...", "info")
log_print(f"使用 {len(scripts)} 个脚本", "detail")
log_print(f"可用工具数量: {len(TOOLS_CUR)}", "detail")

try:
    # 生成对话，启用记忆管理
    # clear_memory_on_exit=True（默认）: 对话结束或 Ctrl+C 中断时自动清空记忆
    # clear_memory_on_exit=False: 保留记忆不清空
    conversation = generate_conversation(
        scripts, 
        TOOLS_CUR,
        memory_file_path=str(MEMORY_FILE),  # 启用记忆管理
        clear_memory_on_exit=True  # 结束时自动清空记忆
    )
    log_print("✓ 对话生成完成", "success")
except Exception as e:
    log_print(f"✗ 对话生成失败: {e}", "error")
    raise

# 描述生成的对话
describe_conversation(conversation)

# =================================================
# = 步骤 3: 保存到文件
# =================================================
log_print(f"\n[步骤 3/3] 保存对话到文件...", "info")
try:
    conversation_file = save_conversation_to_json(conversation, OUTPUT_DIR)
    log_print(f"✓ 对话已保存到: {conversation_file}", "success")
    log_print(f"  文件大小: {conversation_file.stat().st_size / 1024:.2f} KB", "detail")
except Exception as e:
    log_print(f"✗ 保存失败: {e}", "error")
    raise

# =================================================
# = 完成
# =================================================
log_print("")
banner("测试完成")
log_print(f"脚本数量: {len(scripts)}", "info")
log_print(f"会话数量: {len(conversation.sessions)}", "info")
log_print(f"总轮次数: {sum(len(s.turns) for s in conversation.sessions)}", "info")
log_print(f"输出文件: {conversation_file}", "success")
log_print(f"记忆文件: {MEMORY_FILE}", "info")
log_print(f"日志文件: {LOG_FILE}", "detail")
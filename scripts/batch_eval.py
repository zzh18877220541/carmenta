#!/usr/bin/env python3
"""同一 workload 跑多个助手。"""
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import argparse

from rich.panel import Panel
import _shared as s
from _shared import console


def main():
    import miletalk.configs as cfg
    from miletalk.presentation.output_manager import OutputManager
    from miletalk.assistants import AssistantType

    parser = argparse.ArgumentParser(
        prog="batch-eval",
        description="同一 workload 跑多个助手",
        epilog=(
            "示例:\n"
            "  python scripts/batch_eval.py --workload output/workloads/<id>/workload.json --assistants carmenta,mem0,letta\n"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--workload", type=str, required=True, help="workload.json 路径")
    parser.add_argument("--assistants", type=str, required=True, help="逗号分隔的助手类型列表")
    args = parser.parse_args()

    workload_path = s.resolve_workload_path(args.workload)
    if workload_path is None:
        print("错误: 未找到 workload.json")
        sys.exit(1)

    assistant_names = [a.strip() for a in args.assistants.split(",") if a.strip()]
    if not assistant_names:
        print("错误: --assistants 不能为空")
        sys.exit(1)

    console.print(Panel(
        f"workload: {workload_path}\nassistants: {', '.join(assistant_names)}",
        title="[bold]batch-eval[/]", subtitle="批量评测", border_style="green",
    ))

    for i, name in enumerate(assistant_names, 1):
        print(f"\n{'='*50}")
        print(f"  [{i}/{len(assistant_names)}] {name}")
        print(f"{'='*50}")
        try:
            assistant_type = AssistantType(name)
            assistant_config = cfg.get_assistant_config(name)
            isolated_dir = s.setup_isolated_runtime(name)
            output_manager = OutputManager(base_dir=cfg.OUTPUT_BASE_DIR, mode="run")
            s.run_pipeline(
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


if __name__ == "__main__":
    main()

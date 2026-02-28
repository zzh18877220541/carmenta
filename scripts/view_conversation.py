#!/usr/bin/env python3
"""
对话 HTML 报告生成工具

将 conversation.json 转换为人类友好的 HTML 页面。

用法：
    # 指定 conversation.json 路径
    python scripts/view_conversation.py output/2026-02-06-17-30-41/conversation.json

    # 指定输出目录（自动寻找其中的 conversation.json）
    python scripts/view_conversation.py output/2026-02-06-17-30-41

    # 不带参数：转换 output/ 下最新的 conversation.json
    python scripts/view_conversation.py

    # 转换所有已有的 output 目录
    python scripts/view_conversation.py --all

    # 生成后自动在浏览器中打开
    python scripts/view_conversation.py -o
"""

import argparse
import json
import sys
import webbrowser
from pathlib import Path

# 确保项目根目录在 sys.path 中
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

from miletalk.presentation.html_report import save_html_report


def find_latest_conversation(output_base: Path) -> Path | None:
    """在 output 目录中寻找最新的 conversation.json"""
    if not output_base.exists():
        return None

    # 按修改时间排序，最新的在前
    candidates = sorted(
        output_base.glob("*/conversation.json"),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    return candidates[0] if candidates else None


def find_all_conversations(output_base: Path) -> list[Path]:
    """寻找所有 conversation.json"""
    if not output_base.exists():
        return []
    return sorted(output_base.glob("*/conversation.json"))


def convert_one(json_path: Path, open_browser: bool = False) -> Path | None:
    """转换单个 conversation.json"""
    if not json_path.exists():
        print(f"  错误: 文件不存在 {json_path}")
        return None

    try:
        data = json.loads(json_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        print(f"  错误: JSON 解析失败 {json_path}: {e}")
        return None

    # 尝试加载同目录的 reviews.json
    reviews_data = None
    reviews_path = json_path.parent / "reviews.json"
    if reviews_path.exists():
        try:
            reviews_data = json.loads(reviews_path.read_text(encoding="utf-8"))
            print(f"  ✓ 加载评审数据: {reviews_path.name}")
        except json.JSONDecodeError:
            pass

    html_path = json_path.with_suffix(".html")
    save_html_report(data, html_path, reviews_data=reviews_data)
    print(f"  ✓ {html_path}")

    if open_browser:
        webbrowser.open(f"file://{html_path.resolve()}")

    return html_path


def main():
    parser = argparse.ArgumentParser(
        description="将 conversation.json 转换为 HTML 报告",
    )
    parser.add_argument(
        "path",
        nargs="?",
        default=None,
        help="conversation.json 路径或其所在目录。不指定则使用最新的输出目录",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="转换 output/ 下所有 conversation.json",
    )
    parser.add_argument(
        "-o", "--open",
        action="store_true",
        help="生成后在浏览器中打开",
    )
    parser.add_argument(
        "--output-dir",
        default="output",
        help="输出基础目录（默认: output）",
    )

    args = parser.parse_args()
    output_base = project_root / args.output_dir

    if args.all:
        # 转换所有
        conversations = find_all_conversations(output_base)
        if not conversations:
            print("未找到任何 conversation.json")
            sys.exit(1)

        print(f"找到 {len(conversations)} 个对话文件，开始转换...")
        success = 0
        for conv_path in conversations:
            result = convert_one(conv_path, open_browser=False)
            if result:
                success += 1

        print(f"\n完成！成功转换 {success}/{len(conversations)} 个文件")
        return

    # 确定目标文件
    target = None
    if args.path:
        p = Path(args.path)
        if not p.is_absolute():
            p = project_root / p
        if p.is_file():
            target = p
        elif p.is_dir():
            target = p / "conversation.json"
        else:
            print(f"错误: 路径不存在 {args.path}")
            sys.exit(1)
    else:
        target = find_latest_conversation(output_base)
        if target is None:
            print(f"错误: 在 {output_base} 下未找到 conversation.json")
            sys.exit(1)
        print(f"使用最新的输出: {target.parent.name}/")

    result = convert_one(target, open_browser=args.open)
    if result is None:
        sys.exit(1)


if __name__ == "__main__":
    main()

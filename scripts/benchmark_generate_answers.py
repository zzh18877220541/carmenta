#!/usr/bin/env python3
"""调用 LLM 批量生成 benchmark 记忆答案，写入 profile_truth_pack.yaml + schedule_answer_overrides.yaml。"""
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import argparse
import json
import yaml
from dotenv import load_dotenv

load_dotenv()

from rich.panel import Panel
from _shared import console


def _load_profiles(path: Path) -> list:
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f) or []


def _get_car_type(tags: list) -> str | None:
    for t in ("electric", "fuel", "phev"):
        if t in tags:
            return t
    return None


def _get_car_brand(car_model: str | None) -> str | None:
    if not car_model:
        return None
    brands = ["Veltrix", "Strandive", "Aurorra", "Quintor", "Vorenza", "Halcyne", "Driveln", "Junipeer"]
    for b in brands:
        if car_model.startswith(b):
            return b
    return None


def _extract_avoid_pref(truth_pack_data: dict) -> list:
    """从已有 truth pack 中提取所有 canonical_value 作为 avoid list。"""
    values = []
    for pid, entry in truth_pack_data.items():
        if not isinstance(entry, dict):
            continue
        for tid, ans in (entry.get("preferences") or {}).items():
            if isinstance(ans, dict):
                cv = ans.get("canonical_value")
                if cv:
                    values.append(cv)
    return values


def _extract_avoid_proc(truth_pack_data: dict) -> list:
    values = []
    for pid, entry in truth_pack_data.items():
        if not isinstance(entry, dict):
            continue
        for tid, ans in (entry.get("procedurals") or {}).items():
            if isinstance(ans, dict):
                for s in ans.get("canonical_steps") or []:
                    values.append(s)
    return values


def _extract_avoid_reasoning(truth_pack_data: dict) -> list:
    combos = []
    for pid, entry in truth_pack_data.items():
        if not isinstance(entry, dict):
            continue
        reasoning = entry.get("reasoning") or {}
        combo = {}
        for did, ans in reasoning.items():
            if isinstance(ans, dict) and ans.get("label_id"):
                combo[did] = ans["label_id"]
        if combo:
            combos.append(combo)
    return combos


def _extract_avoid_sched(overrides_data: dict) -> list:
    values = []
    for tid, by_profile in overrides_data.items():
        if not isinstance(by_profile, dict):
            continue
        for pid, entry in by_profile.items():
            if isinstance(entry, dict):
                slots = entry.get("canonical_slots") or {}
                for v in slots.values():
                    if isinstance(v, str) and v:
                        values.append(v)
    return values


def cmd_generate_answers(args):
    profiles_path = Path(args.profiles) if args.profiles else (
        PROJECT_ROOT / "data" / "benchmark" / "profiles.yaml"
    )
    truth_pack_path = Path(args.truth_pack) if args.truth_pack else (
        PROJECT_ROOT / "data" / "benchmark" / "profile_truth_pack.yaml"
    )
    sched_path = Path(args.schedule) if args.schedule else (
        PROJECT_ROOT / "data" / "benchmark" / "schedule_answer_overrides.yaml"
    )

    profiles = _load_profiles(profiles_path)
    if not profiles:
        print(f"[benchmark-generate-answers] 未找到 profiles: {profiles_path}")
        return

    target_ids = None
    if args.profiles_ids:
        target_ids = set(args.profiles_ids.split(","))

    console.print(Panel(
        f"Profiles: {profiles_path}\n"
        f"Truth pack: {truth_pack_path}\n"
        f"Schedule: {sched_path}\n"
        f"Target IDs: {target_ids or 'all'}",
        title="[bold]benchmark-generate-answers[/]",
        subtitle="批量生成记忆答案",
        border_style="magenta",
    ))

    from miletalk.evaluation.workload_build.answer_generator import answer_generator

    # 加载已有数据（用于 avoid list）
    existing_truth: dict = {}
    if truth_pack_path.exists() and not args.overwrite:
        with truth_pack_path.open(encoding="utf-8") as f:
            existing_truth = yaml.safe_load(f) or {}

    existing_sched: dict = {}
    if sched_path.exists() and not args.overwrite:
        with sched_path.open(encoding="utf-8") as f:
            existing_sched = yaml.safe_load(f) or {}

    truth_pack_data = dict(existing_truth)
    sched_data = dict(existing_sched)

    for bp in profiles:
        pid = bp["id"]
        if target_ids and pid not in target_ids:
            continue

        up = bp["user_profile"]
        tags = bp.get("tags", [])
        car_type = _get_car_type(tags)
        car_brand = _get_car_brand(up.get("car_model"))
        is_parent = "parent" in tags

        print(f"\n[{pid}] {up['name']} / {up.get('gender','')} / age={up.get('age','')} / car={up.get('car_model','')} / tags={tags}")
        print(f"  car_type={car_type}, car_brand={car_brand}, is_parent={is_parent}")

        avoid_pref = _extract_avoid_pref(truth_pack_data)
        avoid_proc = _extract_avoid_proc(truth_pack_data)
        avoid_reasoning = _extract_avoid_reasoning(truth_pack_data)
        avoid_sched = _extract_avoid_sched(sched_data)

        try:
            all_answers = answer_generator.generate_all_answers(
                profile=up,
                car_type=car_type,
                is_parent=is_parent,
                car_brand=car_brand,
                avoid_pref=avoid_pref,
                avoid_proc=avoid_proc,
                avoid_reasoning=avoid_reasoning,
                avoid_sched=avoid_sched,
            )

            truth_pack_data[pid] = {
                "preferences": all_answers["preferences"],
                "procedurals": all_answers["procedurals"],
                "reasoning": all_answers["reasoning"],
            }

            for topic_id, entry in all_answers["schedule_overrides"].items():
                sched_data.setdefault(topic_id, {})[pid] = entry

            n_pref = len(all_answers["preferences"])
            n_proc = len(all_answers["procedurals"])
            n_reason = len(all_answers["reasoning"])
            n_sched = len(all_answers["schedule_overrides"])
            print(f"  ✓ pref={n_pref}, proc={n_proc}, reasoning={n_reason}, schedule={n_sched}")

        except Exception as e:
            print(f"  ✗ 生成失败: {e}")
            import traceback
            traceback.print_exc()

    # 写入 truth pack
    header = (
        "# benchmark/profile_truth_pack.yaml\n"
        "# 由 benchmark-generate-answers 命令自动生成。\n"
        "# 结构：profile_id → {preferences, procedurals, reasoning}\n\n"
    )
    truth_body = yaml.dump(truth_pack_data, allow_unicode=True, default_flow_style=False, sort_keys=True, width=120)
    truth_pack_path.parent.mkdir(parents=True, exist_ok=True)
    truth_pack_path.write_text(header + truth_body, encoding="utf-8")
    print(f"\n[truth_pack] 写入 {len(truth_pack_data)} profiles → {truth_pack_path}")

    # 写入 schedule overrides
    sched_header = (
        "# benchmark/schedule_answer_overrides.yaml\n"
        "# 由 benchmark-generate-answers 命令自动生成。\n\n"
    )
    sched_body = yaml.dump(sched_data, allow_unicode=True, default_flow_style=False, sort_keys=True, width=120)
    sched_path.parent.mkdir(parents=True, exist_ok=True)
    sched_path.write_text(sched_header + sched_body, encoding="utf-8")
    print(f"[schedule]   写入 {len(sched_data)} topics → {sched_path}")


def main():
    parser = argparse.ArgumentParser(
        prog="benchmark-generate-answers",
        description="[Benchmark] 调用 LLM 批量生成记忆答案",
    )
    parser.add_argument("--profiles", type=str, default=None,
                        help="profiles.yaml 路径（默认 data/benchmark/profiles.yaml）")
    parser.add_argument("--truth-pack", type=str, default=None,
                        help="profile_truth_pack.yaml 输出路径")
    parser.add_argument("--schedule", type=str, default=None,
                        help="schedule_answer_overrides.yaml 输出路径")
    parser.add_argument("--profiles-ids", type=str, default=None,
                        help="逗号分隔的 profile ID，如 p001,p002（默认全部）")
    parser.add_argument("--overwrite", action="store_true",
                        help="覆盖已有数据（不加载 avoid list）")
    args = parser.parse_args()
    cmd_generate_answers(args)


if __name__ == "__main__":
    main()

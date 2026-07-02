#!/usr/bin/env python3
"""调用 LLM 批量生成冻结 benchmark profiles，写入 data/benchmark/profiles.yaml。"""
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import argparse

from rich.panel import Panel
from _shared import console, next_benchmark_profile_index


def cmd_benchmark_generate_profiles(args):
    count: int = args.count
    output_path = Path(args.output) if args.output else (
        PROJECT_ROOT / "data" / "benchmark" / "profiles.yaml"
    )

    use_persona_hub: bool = args.persona_hub

    console.print(Panel(
        f"数量: {count}\n输出: {output_path}\nPersonaHub seed: {use_persona_hub}",
        title="[bold]benchmark-generate-profiles[/]", subtitle="批量生成冻结 benchmark profiles", border_style="magenta",
    ))

    from miletalk.evaluation.workload_build.profile_generator import profile_generator
    from miletalk.data_catalog.profiles import infer_tags_from_profile

    import yaml as _yaml

    persona_seeds: list[str] = []
    if use_persona_hub:
        from miletalk.core.persona_hub_provider import get_persona_hub_provider
        ph_provider = get_persona_hub_provider()
        persona_seeds = ph_provider.sample_batch(count)
        print(f"  PersonaHub: 已采样 {len(persona_seeds)} 条 persona seed")

    start_index = next_benchmark_profile_index(output_path) if args.append else 1

    _GENDERS = ["male", "female"]
    from miletalk.data_catalog.world.schema import SUPPORTED_SLUGS as _SUPPORTED_SLUGS
    _CITIES = _SUPPORTED_SLUGS
    _FAMILY = [
        "Single, no children",
        "Married, no children",
        "Married, has a preschool-age child",
        "Married, has a primary-school-age child",
    ]
    _CAR_TYPES = [
        "a fuel (gasoline) car, brand must be Vorenza or Halcyne (e.g. 'Vorenza V60', 'Halcyne H5')",
        "a fuel (gasoline) car, brand must be Vorenza or Halcyne (e.g. 'Halcyne H7', 'Vorenza V40')",
        "a battery electric car, brand must be Veltrix, Aurorra or Driveln (e.g. 'Veltrix E5', 'Aurorra Crest', 'Driveln D3')",
        "a plug-in hybrid (PHEV) car, brand must be Quintor, Strandive or Junipeer (e.g. 'Quintor Q7 PHEV', 'Strandive S6 PHEV', 'Junipeer J9 PHEV')",
    ]
    _AGES = [
        "25-30 years old",
        "30-35 years old",
        "35-42 years old",
        "42-52 years old",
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
            f"Names already used in this batch (must NOT repeat): {', '.join(used_names)}.\n" if used_names else ""
        )
        diversity_hint = (
            f"Generate this user strictly under the following constraints "
            f"(this is benchmark profile {i}/{count}; make it clearly distinct from the others):\n"
            f"- gender: {slot['gender']}\n"
            f"- current city (use this exact slug for `city` and embed it in `home_address`): {slot['city']}\n"
            f"- family status: {slot['family']}\n"
            f"- car: {slot['car_type']}\n"
            f"- age range: {slot['age_range']}\n"
            f"{used_names_note}"
            f"The name must be a fictional English name matching the gender, and must differ from all names listed above. "
            f"Obey every constraint above and still output ONLY JSON."
        )
        print(f"  [{i}/{count}] 正在生成 {profile_id} "
              f"({slot['gender']} / {slot['city']} / {slot['family'][:4]} / {slot['car_type'][:6]})...",
              flush=True)
        try:
            persona_seed = persona_seeds[i - 1] if persona_seeds else None
            user_profile = profile_generator.generate_profile(
                diversity_hint=diversity_hint,
                persona_seed=persona_seed,
            )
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
            print(f"       ✓ {user_profile.name} / {user_profile.city} / "
                  f"car={user_profile.car_model} / tags={tags}")
        except Exception as e:
            print(f"       ✗ {profile_id} 生成失败: {e}")

    if not results:
        print("\n[benchmark-generate-profiles] 所有 profile 生成失败，未写入文件。")
        return

    output_path.parent.mkdir(parents=True, exist_ok=True)

    header = (
        "# benchmark/profiles.yaml\n"
        "# 此文件由 benchmark-generate-profiles 命令自动生成，请勿手动编辑。\n"
        "# 生成命令：\n"
        "#   python scripts/benchmark_generate_profiles.py "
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
    print(f"  python scripts/benchmark_build.py --benchmark-profile p001 --profile smoke")


def main():
    parser = argparse.ArgumentParser(
        prog="benchmark-generate-profiles",
        description="[Benchmark] 调用 LLM 批量生成冻结 benchmark profiles，写入 data/benchmark/profiles.yaml",
    )
    parser.add_argument("--count", type=int, default=10, metavar="N",
                        help="生成 profile 数量（默认 10）")
    parser.add_argument("--output", type=str, default=None,
                        help="输出文件路径（默认 data/benchmark/profiles.yaml）")
    parser.add_argument("--append", action="store_true",
                        help="追加到现有文件（自动续编 ID），否则覆盖")
    parser.add_argument("--persona-hub", action="store_true",
                        help="从 PersonaHub 数据集采样 persona 文本作为生成 seed（需安装 datasets 库）")
    args = parser.parse_args()
    cmd_benchmark_generate_profiles(args)


if __name__ == "__main__":
    main()

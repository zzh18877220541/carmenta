#!/usr/bin/env python3
"""生成离线世界沙盒数据（合成路网 + POI + anchor manifest），写入 data/world/<city>/。"""
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import argparse
from rich.panel import Panel

from _shared import console


def main():
    parser = argparse.ArgumentParser(
        prog="world-build",
        description="[World] 生成离线世界沙盒数据（合成路网 + POI），写入 data/world/<city>/",
        epilog=(
            "示例:\n"
            "  python scripts/world_build.py --city bramleigh --seed 42 --sample\n"
            "  python scripts/world_build.py --city all --seed 42 --force\n"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--city", type=str, required=True,
                        help="城市 slug 或英文名（如 bramleigh；all = 全部注册城市）")
    parser.add_argument("--seed", type=int, default=42, help="world seed（默认 42）")
    parser.add_argument("--semantic-seed", type=int, default=None, help="semantic seed（默认 seed+1）")
    parser.add_argument("--scale", type=float, default=1.0, help="POI 数量缩放（默认 1.0）")
    parser.add_argument("--force", action="store_true", help="覆盖已存在的世界数据")
    parser.add_argument("--sample", action="store_true", help="打印道路/POI/anchor 样本")
    args = parser.parse_args()

    from miletalk.data_catalog.world import CITY_REGISTRY, generate_world, resolve_city
    from miletalk.data_catalog.world.generator import world_dir_for

    HOMETOWN_SCALE = 0.4

    if args.city.strip().lower() == "all":
        cities = list(CITY_REGISTRY.values())
    else:
        cities = [resolve_city(args.city)]

    for info in cities:
        world_dir = world_dir_for(info.slug)
        if world_dir.exists() and any(world_dir.iterdir()) and not args.force:
            print(f"错误: {world_dir} 已存在，使用 --force 覆盖")
            sys.exit(1)

    console.print(Panel(
        f"cities: {', '.join(i.name for i in cities)}\n"
        f"world_seed: {args.seed}  semantic_seed: {args.semantic_seed or args.seed + 1}\n"
        f"scale: main={args.scale} / hometown={args.scale * HOMETOWN_SCALE:.2f}",
        title="[bold]world-build[/]", subtitle="离线世界沙盒生成", border_style="blue",
    ))

    last_world = None
    for info in cities:
        scale = args.scale * (HOMETOWN_SCALE if info.tier == "hometown" else 1.0)
        world = generate_world(
            info.slug,
            world_seed=args.seed,
            semantic_seed=args.semantic_seed,
            scale=scale,
        )
        world_dir = world_dir_for(info.slug)
        world.save(world_dir)
        last_world = world
        meta = world.meta
        print(f"[world-build] {info.name}({info.tier}): "
              f"{meta.counts['nodes']}节点/{meta.counts['edges']}边/"
              f"{meta.counts['pois']}POI/{meta.counts['anchors']}anchor "
              f"hash={meta.content_hash[:12]} → {world_dir}")

    if args.sample and last_world is not None:
        world = last_world
        rng_pois = world.pois[:: max(1, len(world.pois) // 30)][:30]
        road_names = sorted({e.name for e in world.edges})[:10]
        print(f"\n  道路样本（{world.meta.city_name}）:")
        for name in road_names:
            print(f"    {name}")
        print(f"\n  POI 样本（{world.meta.city_name}）:")
        for poi in rng_pois:
            print(f"    [{poi.type_name}] {poi.name} —— {poi.address}")
        print("\n  可混淆 anchor 样本:")
        for anchor in world.anchors[:6]:
            print(f"    [{anchor.kind}] {' / '.join(anchor.names)}")


if __name__ == "__main__":
    main()

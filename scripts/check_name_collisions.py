"""虚构地名 vs 真实地名词典（GeoNames / USGS GNIS）碰撞校验。

核心逻辑在 miletalk.data_catalog.world.name_validator；本脚本只负责 CLI 参数解析与输出。

数据集（不入库，下载后通过 CLI 参数指定路径）：
  - GeoNames 全球地名：https://download.geonames.org/export/dump/allCountries.zip
  - USGS GNIS 美国国内地名：
    https://prd-tnm.s3.amazonaws.com/StagedProducts/GeographicNames/DomesticNames/DomesticNames_National_Text.zip

用法：
  uv run python scripts/check_name_collisions.py \\
      --geonames /path/to/allCountries.txt \\
      --gnis /path/to/DomesticNames_National.txt \\
      --output output/name_collision_report.json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from miletalk.configs import DATA_DIR
from miletalk.data_catalog.world.name_validator import (
    BLOCKING_LEVELS,
    build_collision_report,
    collect_world_names,
    scan_gazetteers,
)

WORLD_DIR = DATA_DIR / "world"
LEXICON_PATH = WORLD_DIR / "lexicons" / "en_lexicon.yaml"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--geonames", type=Path, help="GeoNames allCountries.txt 路径")
    parser.add_argument("--gnis", type=Path, help="GNIS DomesticNames_National.txt 路径")
    parser.add_argument(
        "--output",
        type=Path,
        default=DATA_DIR.parent / "output" / "name_collision_report.json",
    )
    parser.add_argument("--max-hits-per-name", type=int, default=20)
    args = parser.parse_args()
    if not args.geonames and not args.gnis:
        parser.error("至少提供 --geonames 或 --gnis 之一")

    names = collect_world_names(WORLD_DIR, LEXICON_PATH)
    print(
        f"待校验名称: {sum(len(v) for v in names.values())} "
        f"({', '.join(f'{k}={len(v)}' for k, v in sorted(names.items()))})"
    )

    print(f"扫描数据源: geonames={'yes' if args.geonames else 'no'}"
          f", gnis={'yes' if args.gnis else 'no'}")
    all_hits = scan_gazetteers(
        names,
        geonames_path=args.geonames,
        gnis_path=args.gnis,
        max_hits_per_name=args.max_hits_per_name,
    )

    report = build_collision_report(names, all_hits, args.max_hits_per_name)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, ensure_ascii=False))
    print(f"\n报告已写入: {args.output}")

    blocking_names = sorted(report["blocking"])
    info_names = sorted(report["informational"])

    print(f"\n== Blocking 碰撞（{len(blocking_names)} 个名称）==")
    for name in blocking_names:
        entry = report["blocking"][name]
        sources = {h["source"] for h in entry["hits"]}
        print(
            f"  {name}  [levels: {', '.join(entry['levels'])}] "
            f"hits={entry['hit_count']} sources={', '.join(sorted(sources))}"
        )
    print(f"\n== Informational 碰撞（{len(info_names)} 个，常用意象词，仅统计）==")
    print("  " + ", ".join(info_names) if info_names else "  (none)")

    if blocking_names:
        print(f"\nFAIL: {len(blocking_names)} 个 blocking 名称与真实地名词典精确重名")
        return 1
    print("\nPASS: zero-overlap 在 blocking 层级成立")
    return 0


if __name__ == "__main__":
    sys.exit(main())

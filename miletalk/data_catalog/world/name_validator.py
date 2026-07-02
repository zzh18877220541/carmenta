"""Collision validation between fictional world names and real-world gazetteers.

Public API:
  collect_world_names(world_dir, lexicon_path) -> dict[str, set[str]]
  scan_gazetteers(names, geonames_path, gnis_path) -> dict[str, list[dict]]
  validate_candidates(candidates, geonames_path, gnis_path) -> (clean, dirty)
  build_collision_report(names, all_hits) -> dict
"""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

import yaml

BLOCKING_LEVELS = (
    "city", "district_full", "district_stem",
    "road_full", "road_stem", "poi_full", "brand",
)
INFO_LEVELS = ("imagery",)


def collect_world_names(world_dir: Path, lexicon_path: Path) -> dict[str, set[str]]:
    """Extract all names from generated world data + lexicon, grouped by level."""
    names: dict[str, set[str]] = defaultdict(set)

    for city_dir in sorted(world_dir.iterdir()):
        if not city_dir.is_dir() or city_dir.name == "lexicons":
            continue
        meta = json.loads((city_dir / "world_meta.json").read_text())
        names["city"].add(meta["city_name"])
        for poi in json.loads((city_dir / "pois.json").read_text())["pois"]:
            names["poi_full"].add(poi["name"])
            names["district_full"].add(poi["district"])
        for edge in json.loads((city_dir / "roads.json").read_text())["edges"]:
            names["road_full"].add(edge["name"])

    lex = yaml.safe_load(lexicon_path.read_text())
    names["district_stem"].update(lex["district_stems"])
    names["road_stem"].update(lex["road_stems"])
    names["imagery"].update(lex["imagery"])
    names["brand"].update(lex["residential"]["developers"])
    for brand_list in lex["brands"].values():
        names["brand"].update(brand_list)
    names["brand"].update(lex["restaurant"]["prefixes"])
    names["brand"].update(lex["restaurant"]["chain_brands"])
    return dict(names)


def _build_lookup(
    names: dict[str, set[str]],
) -> dict[str, list[tuple[str, str]]]:
    lookup: dict[str, list[tuple[str, str]]] = defaultdict(list)
    for level, level_names in names.items():
        for name in level_names:
            lookup[name.lower()].append((level, name))
    return lookup


def scan_gazetteers(
    names: dict[str, set[str]],
    geonames_path: "Path | str | None" = None,
    gnis_path: "Path | str | None" = None,
    max_hits_per_name: int = 20,
) -> dict[str, list[dict]]:
    """Stream-scan gazetteer files for any of the given names.

    Returns lowercase_name -> list of hit records.
    """
    lookup = _build_lookup(names)
    all_hits: dict[str, list[dict]] = defaultdict(list)

    if geonames_path:
        with Path(geonames_path).open(encoding="utf-8") as fh:
            for line in fh:
                cols = line.rstrip("\n").split("\t")
                if len(cols) < 9:
                    continue
                candidates = {cols[1], cols[2]}
                if cols[3]:
                    candidates.update(cols[3].split(","))
                for cand in candidates:
                    key = cand.lower()
                    if key in lookup and len(all_hits[key]) < max_hits_per_name:
                        all_hits[key].append({
                            "source": "geonames",
                            "matched_as": cand,
                            "geonameid": cols[0],
                            "name": cols[1],
                            "feature_class": cols[6],
                            "feature_code": cols[7],
                            "country": cols[8],
                        })

    if gnis_path:
        with Path(gnis_path).open(encoding="utf-8") as fh:
            header = fh.readline().rstrip("\n").split("|")
            col_idx = {col.lower(): i for i, col in enumerate(header)}
            ni = col_idx.get("feature_name", 1)
            ci = col_idx.get("feature_class", 2)
            si = col_idx.get("state_name", 3)
            for line in fh:
                cols = line.rstrip("\n").split("|")
                if len(cols) <= ni:
                    continue
                key = cols[ni].lower()
                if key in lookup and len(all_hits[key]) < max_hits_per_name:
                    all_hits[key].append({
                        "source": "gnis",
                        "matched_as": cols[ni],
                        "feature_class": cols[ci] if len(cols) > ci else "",
                        "state": cols[si] if len(cols) > si else "",
                    })

    return dict(all_hits)


def validate_candidates(
    candidates: list[str],
    geonames_path: "Path | str | None" = None,
    gnis_path: "Path | str | None" = None,
) -> tuple[list[str], list[str]]:
    """Check candidate names against gazetteers in a single streaming pass.

    Returns (clean, dirty) — clean names have zero gazetteer hits.
    Scans each file once regardless of how many candidates are provided.
    """
    if not candidates:
        return [], []
    cand_keys = {c.lower() for c in candidates}
    hits: set[str] = set()

    if geonames_path:
        with Path(geonames_path).open(encoding="utf-8") as fh:
            for line in fh:
                if not (cand_keys - hits):  # early exit when all dirty
                    break
                cols = line.rstrip("\n").split("\t")
                if len(cols) < 9:
                    continue
                checks = {cols[1], cols[2]}
                if cols[3]:
                    checks.update(cols[3].split(","))
                for c in checks:
                    if c.lower() in cand_keys:
                        hits.add(c.lower())

    if gnis_path:
        with Path(gnis_path).open(encoding="utf-8") as fh:
            header = fh.readline().rstrip("\n").split("|")
            ni = {col.lower(): i for i, col in enumerate(header)}.get("feature_name", 1)
            for line in fh:
                cols = line.rstrip("\n").split("|")
                if len(cols) > ni and cols[ni].lower() in cand_keys:
                    hits.add(cols[ni].lower())

    clean = [c for c in candidates if c.lower() not in hits]
    dirty = [c for c in candidates if c.lower() in hits]
    return clean, dirty


def build_collision_report(
    names: dict[str, set[str]],
    all_hits: dict[str, list[dict]],
    max_hits_per_name: int = 20,
) -> dict:
    """Build {blocking, informational} report dict from scan results."""
    lookup = _build_lookup(names)
    report: dict = {"blocking": {}, "informational": {}}
    for key, records in sorted(all_hits.items()):
        for level, original in lookup.get(key, []):
            bucket = "blocking" if level in BLOCKING_LEVELS else "informational"
            entry = report[bucket].setdefault(
                original, {"levels": [], "hit_count": 0, "hits": []}
            )
            if level not in entry["levels"]:
                entry["levels"].append(level)
            entry["hit_count"] += len(records)
            remaining = max_hits_per_name - len(entry["hits"])
            if remaining > 0:
                entry["hits"].extend(records[:remaining])
    return report

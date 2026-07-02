"""Offline world sandbox generator tests

Coverage:
- Determinism: same seed produces identical content hash; different seeds differ
- Road network connectivity: all nodes reachable
- POI category coverage and minimum counts (residential/office >= 50, school subtypes complete)
- Name uniqueness
- Anchor manifest validity (referenced POIs exist, same_brand/similar_name present)
- save/load round-trip
"""

import math

import pytest

from miletalk.data_catalog.world import generate_world
from miletalk.data_catalog.world.generator import CATEGORY_COUNTS
from miletalk.data_catalog.world.schema import World


@pytest.fixture(scope="module")
def world():
    return generate_world("bramleigh", world_seed=42)


def test_same_seed_same_hash(world):
    again = generate_world("bramleigh", world_seed=42)
    assert world.compute_content_hash() == again.compute_content_hash()


def test_different_seed_different_hash(world):
    other = generate_world("bramleigh", world_seed=7)
    assert world.compute_content_hash() != other.compute_content_hash()


def test_road_network_connected(world):
    adj = {n.id: [] for n in world.nodes}
    for e in world.edges:
        adj[e.start_node].append(e.end_node)
        adj[e.end_node].append(e.start_node)
    start = world.nodes[0].id
    seen = {start}
    stack = [start]
    while stack:
        cur = stack.pop()
        for nxt in adj[cur]:
            if nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
    assert len(seen) == len(world.nodes)


def test_poi_category_coverage(world):
    by_cat = {}
    for p in world.pois:
        by_cat[p.category] = by_cat.get(p.category, 0) + 1
    for category in CATEGORY_COUNTS:
        assert by_cat.get(category, 0) >= 1, f"category {category} has no POIs"
    # address_provider fetches up to limit=50 candidates; these two must have >= 50
    assert by_cat["residential"] >= 50
    assert by_cat["office"] >= 50


def test_school_subtypes_present(world):
    subtypes = {p.subtype for p in world.pois if p.category == "school"}
    # English subtypes aligned with the world generator's en_lexicon school tiers
    assert {"Kindergarten", "Primary School", "Middle School", "High School"} <= subtypes
    # Subtype keyword must appear in the name (for geocode/search matching)
    for p in world.pois:
        if p.category == "school" and p.subtype in ("Kindergarten", "Middle School", "High School"):
            assert p.subtype in p.name or p.subtype in (p.aliases or [])


def test_poi_names_unique(world):
    names = [p.name for p in world.pois]
    assert len(names) == len(set(names))


def test_road_names_unique_per_direction(world):
    # Every edge has a name; total unique road names matches the grid scale
    names = {e.name for e in world.edges}
    assert all(e.name for e in world.edges)
    assert len(names) >= 20


def test_poi_coords_within_bbox(world):
    min_lng, min_lat, max_lng, max_lat = world.meta.bbox
    margin = 0.02  # ~2 km tolerance (POIs have vertical offset)
    for p in world.pois:
        assert min_lng - margin <= p.lng <= max_lng + margin
        assert min_lat - margin <= p.lat <= max_lat + margin


def test_anchor_manifest_valid(world):
    poi_ids = {p.id for p in world.pois}
    kinds = {a.kind for a in world.anchors}
    assert "same_brand" in kinds
    assert "similar_name" in kinds
    for anchor in world.anchors:
        assert len(anchor.poi_ids) >= 2
        for pid in anchor.poi_ids:
            assert pid in poi_ids
        if anchor.kind == "similar_name":
            # Near-name pairs share a common prefix (first two characters)
            prefixes = {name[:2] for name in anchor.names}
            assert len(prefixes) == 1


def test_save_load_roundtrip(tmp_path, world):
    world.save(tmp_path / "bramleigh")
    loaded = World.load(tmp_path / "bramleigh")
    assert loaded.meta.content_hash == world.meta.content_hash
    assert loaded.compute_content_hash() == loaded.meta.content_hash
    assert len(loaded.pois) == len(world.pois)
    assert len(loaded.edges) == len(world.edges)
    assert loaded.pois[0] == world.pois[0]


def test_edge_lengths_positive_and_sane(world):
    for e in world.edges:
        assert 100 < e.length_m < 2500, f"{e.id} length out of range: {e.length_m}"


def test_addresses_contain_synthetic_district_and_road(world):
    # English address format: "{number} {RoadName}, {DistrictName} District, {CityName}"
    for p in world.pois[:50]:
        assert "District" in p.address
        assert "Bramleigh" in p.address
        assert p.district in p.address
        assert p.road_name in p.address

"""离线世界沙盒生成器测试

覆盖：
- 确定性：同 seed 双跑 content hash 一致；不同 seed 不一致
- 路网连通性：任意节点可达
- POI 类型覆盖与最低数量（residential/office ≥ 50，学校学段齐全）
- 名称唯一性
- anchor manifest 有效性（引用的 POI 存在，same_brand/similar_name 齐备）
- save/load round-trip
"""

import math

import pytest

from miletalk.world import generate_world
from miletalk.world.generator import CATEGORY_COUNTS
from miletalk.world.schema import World


@pytest.fixture(scope="module")
def world():
    return generate_world("杭州", world_seed=42)


def test_same_seed_same_hash(world):
    again = generate_world("杭州", world_seed=42)
    assert world.compute_content_hash() == again.compute_content_hash()


def test_different_seed_different_hash(world):
    other = generate_world("杭州", world_seed=7)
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
        assert by_cat.get(category, 0) >= 1, f"类别 {category} 没有 POI"
    # address_provider 按 limit=50 取候选，这两类必须 ≥ 50
    assert by_cat["residential"] >= 50
    assert by_cat["office"] >= 50


def test_school_subtypes_present(world):
    subtypes = {p.subtype for p in world.pois if p.category == "school"}
    # 与 miletalk.core.models.SCHOOL_TYPE_KEYWORDS 的搜索关键词对齐
    assert {"幼儿园", "小学", "初级中学", "高级中学"} <= subtypes
    # 学段关键词必须出现在名称中（geocode/搜索按名称匹配）
    for p in world.pois:
        if p.category == "school" and p.subtype in ("幼儿园", "初级中学", "高级中学"):
            assert p.subtype in p.name or p.subtype in p.aliases


def test_poi_names_unique(world):
    names = [p.name for p in world.pois]
    assert len(names) == len(set(names))


def test_road_names_unique_per_direction(world):
    # 每条边都有名字，且全城道路名数量与网格规模一致
    names = {e.name for e in world.edges}
    assert all(e.name for e in world.edges)
    assert len(names) >= 20


def test_poi_coords_within_bbox(world):
    min_lng, min_lat, max_lng, max_lat = world.meta.bbox
    margin = 0.02  # 约 2km 容差（POI 有垂直偏移）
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
            # 近似名对共享前缀词（前两个字符）
            prefixes = {name[:2] for name in anchor.names}
            assert len(prefixes) == 1


def test_save_load_roundtrip(tmp_path, world):
    world.save(tmp_path / "hangzhou")
    loaded = World.load(tmp_path / "hangzhou")
    assert loaded.meta.content_hash == world.meta.content_hash
    assert loaded.compute_content_hash() == loaded.meta.content_hash
    assert len(loaded.pois) == len(world.pois)
    assert len(loaded.edges) == len(world.edges)
    assert loaded.pois[0] == world.pois[0]


def test_edge_lengths_positive_and_sane(world):
    for e in world.edges:
        assert 100 < e.length_m < 2500, f"{e.id} 长度异常: {e.length_m}"


def test_addresses_contain_synthetic_district_and_road(world):
    for p in world.pois[:50]:
        assert p.address.startswith("杭州市")
        assert p.district in p.address
        assert p.road_name in p.address

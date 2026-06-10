"""离线沙盒地图客户端测试

依赖 data/world/hangzhou/（已随仓库冻结）。覆盖：
- 四类查询语义（关键字/分类/周边/geocode）
- 路由：polyline ≥3 点、任意中途坐标起点、距离/时长合理、via_roads 非空
- 与导航位置仿真的兼容（build_stage_locations_from_route 消费 polyline）
- 确定性：同一查询双跑结果一致
- 工厂：默认 sandbox 后端 + is_map_available
"""

import pytest

from miletalk.core.map_provider import get_map_provider, is_map_available, get_provider_name
from miletalk.core.navigation_state import build_stage_locations_from_route
from miletalk.core.sandbox_map import SandboxMapClient
from miletalk.world.schema import World
from miletalk.world.generator import world_dir_for


@pytest.fixture(scope="module")
def client() -> SandboxMapClient:
    return SandboxMapClient()


@pytest.fixture(scope="module")
def hz_world() -> World:
    return World.load(world_dir_for("杭州"))


# ------------------------------------------------------------
# 工厂
# ------------------------------------------------------------

def test_factory_defaults_to_sandbox(monkeypatch):
    monkeypatch.delenv("MILETALK_MAP_PROVIDER", raising=False)
    assert get_provider_name() == "sandbox"
    provider = get_map_provider()
    assert isinstance(provider, SandboxMapClient)
    assert is_map_available() is True   # hangzhou 世界已冻结在仓库中


# ------------------------------------------------------------
# 关键字搜索 / geocode
# ------------------------------------------------------------

def test_search_poi_exact_name(client, hz_world):
    target = hz_world.pois[10]
    results = client.search_poi(keywords=target.name, city="杭州", offset=5)
    assert results
    assert results[0].name == target.name
    assert results[0].location == (target.lng, target.lat)
    assert results[0].city == "杭州"


def test_search_poi_category_alias(client):
    # 用户口语「健身房」应命中 type_name=「健身中心」的 POI
    results = client.search_poi(keywords="健身房", city="杭州", offset=10)
    assert results
    assert all(r.typecode == "gym" for r in results[:3])


def test_search_poi_no_city_searches_all_worlds(client):
    results = client.search_poi(keywords="加油站", offset=5)
    assert results
    assert all(r.typecode == "gas_station" for r in results[:3])


def test_search_poi_empty_keywords_no_types_returns_empty(client):
    assert client.search_poi(keywords="", city="杭州") == []


def test_geocode_full_address(client, hz_world):
    target = hz_world.pois[3]
    coords = client.geocode(target.address, city="杭州")
    assert coords == (target.lng, target.lat)


def test_geocode_unknown_returns_none(client):
    assert client.geocode("不存在的虚空地点XYZW", city="杭州") is None


# ------------------------------------------------------------
# 分类搜索
# ------------------------------------------------------------

def test_search_poi_by_type_residential_limit_50(client):
    pois = client.search_poi_by_type("杭州", "residential", limit=50)
    assert len(pois) == 25 or len(pois) == 50  # page_size 上限 25（与高德 v5 对齐）
    assert all(p.type_name == "住宅小区" for p in pois)


def test_search_poi_by_type_school_keyword(client):
    # profile_generator 按学段关键词搜索（如「初级中学」）
    pois = client.search_poi(keywords="初级中学", city="杭州", offset=10)
    assert pois
    assert all("中学" in p.name for p in pois[:5])


def test_search_poi_by_amap_typecode(client):
    # navigation_runtime 传高德编码 010700（4S 店）
    pois = client.search_poi(types="010700", city="杭州", offset=10)
    assert pois
    assert all(p.typecode == "car_dealer" for p in pois)


# ------------------------------------------------------------
# 周边搜索
# ------------------------------------------------------------

def test_search_poi_around_distance_sorted(client, hz_world):
    center_poi = hz_world.pois[0]
    location = f"{center_poi.lng},{center_poi.lat}"
    results = client.search_poi_around(location=location, radius=3000, page_size=10)
    assert results
    distances = [r.distance for r in results]
    assert distances == sorted(distances)
    assert all(d <= 3000 for d in distances)


def test_search_poi_around_with_keyword(client, hz_world):
    center_poi = hz_world.pois[0]
    location = f"{center_poi.lng},{center_poi.lat}"
    results = client.search_poi_around(
        location=location, radius=20000, keywords="充电站", page_size=10)
    assert results
    assert all(r.typecode == "charging_station" for r in results)


# ------------------------------------------------------------
# 路由
# ------------------------------------------------------------

def test_plan_driving_route_basic(client, hz_world):
    a, b = hz_world.pois[0], hz_world.pois[200]
    route = client.plan_driving_route(
        origin=f"{a.lng},{a.lat}",
        destination=f"{b.lng},{b.lat}",
    )
    assert route is not None
    assert len(route.polyline) >= 3
    assert route.distance_meters > 0
    assert route.duration_seconds > 0
    assert route.via_roads
    # 直线距离 ≤ 路网距离 ≤ 直线距离 × 3（合成网格的合理绕行上界）
    idx = client._get_index("杭州")[0]
    straight = idx.dist_m((a.lng, a.lat), (b.lng, b.lat))
    assert straight <= route.distance_meters <= max(straight * 3, straight + 500)


def test_plan_driving_route_from_mid_route_coordinate(client, hz_world):
    """起点可为路线中任意坐标（位置仿真推进后再次导航的场景）"""
    a, b, c = hz_world.pois[5], hz_world.pois[300], hz_world.pois[400]
    first = client.plan_driving_route(f"{a.lng},{a.lat}", f"{b.lng},{b.lat}")
    assert first and len(first.polyline) >= 5
    mid = first.polyline[len(first.polyline) // 2]   # 途中任意点
    second = client.plan_driving_route(f"{mid[0]},{mid[1]}", f"{c.lng},{c.lat}")
    assert second is not None
    assert second.distance_meters > 0


def test_plan_driving_route_with_waypoints(client, hz_world):
    a, w, b = hz_world.pois[0], hz_world.pois[100], hz_world.pois[200]
    direct = client.plan_driving_route(f"{a.lng},{a.lat}", f"{b.lng},{b.lat}")
    via = client.plan_driving_route(
        f"{a.lng},{a.lat}", f"{b.lng},{b.lat}",
        waypoints=[f"{w.lng},{w.lat}"],
    )
    assert via is not None
    assert via.distance_meters >= direct.distance_meters * 0.9  # 途经点不应让路线变短太多


def test_route_polyline_feeds_stage_locations(client, hz_world):
    """polyline 必须能被位置仿真消费（与 navigation_runtime 同路径）"""
    a, b = hz_world.pois[0], hz_world.pois[200]
    route = client.plan_driving_route(f"{a.lng},{a.lat}", f"{b.lng},{b.lat}")
    route.destination_name = b.name
    route.destination_address = b.address
    locations = build_stage_locations_from_route(
        origin_location=(a.lng, a.lat),
        origin_name=a.name,
        origin_type="home",
        route=route,
        stage_count=5,
    )
    assert len(locations) == 5
    assert locations[0].type == "home"
    assert locations[-1].type == "destination"
    assert locations[-1].name == b.name
    assert all(loc.coordinates for loc in locations)


def test_plan_driving_route_cross_city(client):
    """跨城路由（回老家场景）：本地段 + 合成高速 + 本地段"""
    hz = client.search_poi_by_type("杭州", "residential", limit=1)[0]
    nj = client.search_poi_by_type("南京", "residential", limit=1)[0]
    route = client.plan_driving_route(
        f"{hz.location[0]},{hz.location[1]}",
        f"{nj.location[0]},{nj.location[1]}",
    )
    assert route is not None
    # 杭州—南京直线约 240km，路网距离应在合理区间
    assert 200_000 < route.distance_meters < 450_000
    assert 2 * 3600 < route.duration_seconds < 6 * 3600
    assert "杭州南京高速" in route.via_roads
    assert len(route.polyline) > 20


def test_route_invalid_coords_returns_none(client):
    assert client.plan_driving_route("not-a-coord", "120.1,30.2") is None


# ------------------------------------------------------------
# 确定性
# ------------------------------------------------------------

def test_queries_deterministic(client, hz_world):
    a, b = hz_world.pois[0], hz_world.pois[200]
    r1 = client.search_poi(keywords="咖啡", city="杭州", offset=10)
    r2 = client.search_poi(keywords="咖啡", city="杭州", offset=10)
    assert [p.poi_id for p in r1] == [p.poi_id for p in r2]

    route1 = client.plan_driving_route(f"{a.lng},{a.lat}", f"{b.lng},{b.lat}")
    route2 = client.plan_driving_route(f"{a.lng},{a.lat}", f"{b.lng},{b.lat}")
    assert route1.polyline == route2.polyline
    assert route1.duration_seconds == route2.duration_seconds

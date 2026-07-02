"""Offline sandbox map client tests

Depends on data/world/bramleigh/ (frozen in repo). Covers:
- Four query types (keyword / category / nearby / geocode)
- Routing: polyline >= 3 points, arbitrary mid-route origin, sane distance/duration, non-empty via_roads
- Compatibility with navigation position simulation (build_stage_locations_from_route consumes polyline)
- Determinism: same query run twice produces identical results
- Factory: default sandbox backend + is_map_available
"""

import pytest

from miletalk.environment.map.provider import get_map_provider, is_map_available
from miletalk.environment.state.navigation_state import build_stage_locations_from_route
from miletalk.environment.map.sandbox_client import SandboxMapClient
from miletalk.data_catalog.world.schema import World
from miletalk.data_catalog.world.generator import world_dir_for


@pytest.fixture(scope="module")
def client() -> SandboxMapClient:
    return SandboxMapClient()


@pytest.fixture(scope="module")
def hz_world() -> World:
    return World.load(world_dir_for("bramleigh"))


# ------------------------------------------------------------
# Factory
# ------------------------------------------------------------

def test_factory_returns_sandbox_client():
    """Since Phase 6 only the sandbox backend is kept; factory always returns SandboxMapClient"""
    provider = get_map_provider()
    assert isinstance(provider, SandboxMapClient)
    assert is_map_available() is True   # bramleigh world is frozen in repo


# ------------------------------------------------------------
# Keyword search / geocode
# ------------------------------------------------------------

def test_search_poi_exact_name(client, hz_world):
    target = hz_world.pois[10]
    results = client.search_poi(keywords=target.name, city="bramleigh", offset=5)
    assert results
    assert results[0].name == target.name
    assert results[0].location == (target.lng, target.lat)
    assert results[0].city == "Bramleigh"


def test_search_poi_category_alias(client):
    # "gym" should match POIs with category gym / type_name "Fitness Center"
    results = client.search_poi(keywords="gym", city="bramleigh", offset=10)
    assert results
    assert all(r.typecode == "gym" for r in results[:3])


def test_search_poi_no_city_searches_all_worlds(client):
    results = client.search_poi(keywords="gas station", offset=5)
    assert results
    assert all(r.typecode == "gas_station" for r in results[:3])


def test_search_poi_empty_keywords_no_types_returns_empty(client):
    assert client.search_poi(keywords="", city="bramleigh") == []


def test_geocode_full_address(client, hz_world):
    target = hz_world.pois[3]
    coords = client.geocode(target.address, city="bramleigh")
    assert coords == (target.lng, target.lat)


def test_geocode_unknown_returns_none(client):
    assert client.geocode("Nonexistent Place XYZW", city="bramleigh") is None


# ------------------------------------------------------------
# Category search
# ------------------------------------------------------------

def test_search_poi_by_type_residential_limit_50(client):
    pois = client.search_poi_by_type("bramleigh", "residential", limit=50)
    assert len(pois) == 25 or len(pois) == 50  # page_size cap 25 (aligned with amap v5)
    assert all(p.type_name == "Residential Complex" for p in pois)


def test_search_poi_by_type_school_keyword(client):
    # profile_generator searches by school level keyword (e.g. "Middle School")
    pois = client.search_poi(keywords="Middle School", city="bramleigh", offset=10)
    assert pois
    assert all("Middle School" in p.name for p in pois[:5])


def test_search_poi_by_amap_typecode(client):
    # navigation_runtime passes amap typecode 010700 (car dealer)
    pois = client.search_poi(types="010700", city="bramleigh", offset=10)
    assert pois
    assert all(p.typecode == "car_dealer" for p in pois)


# ------------------------------------------------------------
# Nearby search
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
        location=location, radius=20000, keywords="charging", page_size=10)
    assert results
    assert all(r.typecode == "charging_station" for r in results)


# ------------------------------------------------------------
# Routing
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
    # straight-line distance <= road distance <= straight * 3 (reasonable detour upper bound)
    idx = client._get_index("bramleigh")[0]
    straight = idx.dist_m((a.lng, a.lat), (b.lng, b.lat))
    assert straight <= route.distance_meters <= max(straight * 3, straight + 500)


def test_plan_driving_route_from_mid_route_coordinate(client, hz_world):
    """Origin can be any coordinate along a route (re-navigation after position simulation advances)"""
    a, b, c = hz_world.pois[5], hz_world.pois[300], hz_world.pois[400]
    first = client.plan_driving_route(f"{a.lng},{a.lat}", f"{b.lng},{b.lat}")
    assert first and len(first.polyline) >= 5
    mid = first.polyline[len(first.polyline) // 2]   # any mid-route point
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
    assert via.distance_meters >= direct.distance_meters * 0.9  # waypoint should not shorten route much


def test_route_polyline_feeds_stage_locations(client, hz_world):
    """polyline must be consumable by position simulation (same path as navigation_runtime)"""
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


def test_route_location_fallbacks_keep_coordinates():
    """即使 route polyline 没有足够采样点，中间 stage 也不能得到空坐标。"""
    class _SparseRoute:
        polyline = []
        destination_location = "120.1,30.1"
        destination_name = "Destination"
        destination_address = "1 Destination Road"

        def sample_waypoints(self, count):
            return []

    locations = build_stage_locations_from_route(
        origin_location=(120.0, 30.0),
        origin_name="Origin",
        origin_type="home",
        route=_SparseRoute(),
        stage_count=4,
        origin_address="1 Origin Road",
    )

    assert len(locations) == 4
    assert all(location.coordinates for location in locations)
    assert locations[0].address == "1 Origin Road"


def test_plan_driving_route_cross_city(client):
    """Cross-city routing (hometown trip): local segment + synthetic highway + local segment"""
    src = client.search_poi_by_type("bramleigh", "residential", limit=1)[0]
    dst = client.search_poi_by_type("thornwick", "residential", limit=1)[0]
    route = client.plan_driving_route(
        f"{src.location[0]},{src.location[1]}",
        f"{dst.location[0]},{dst.location[1]}",
    )
    assert route is not None
    # Bramleigh-Thornwick straight line ~240km, road distance in a reasonable range
    assert 200_000 < route.distance_meters < 500_000
    assert 2 * 3600 < route.duration_seconds < 8 * 3600
    assert "Bramleigh-Thornwick Highway" in route.via_roads
    assert len(route.polyline) > 20


def test_route_invalid_coords_returns_none(client):
    assert client.plan_driving_route("not-a-coord", "120.1,30.2") is None


# ------------------------------------------------------------
# Determinism
# ------------------------------------------------------------

def test_queries_deterministic(client, hz_world):
    a, b = hz_world.pois[0], hz_world.pois[200]
    r1 = client.search_poi(keywords="coffee", city="bramleigh", offset=10)
    r2 = client.search_poi(keywords="coffee", city="bramleigh", offset=10)
    assert [p.poi_id for p in r1] == [p.poi_id for p in r2]

    route1 = client.plan_driving_route(f"{a.lng},{a.lat}", f"{b.lng},{b.lat}")
    route2 = client.plan_driving_route(f"{a.lng},{a.lat}", f"{b.lng},{b.lat}")
    assert route1.polyline == route2.polyline
    assert route1.duration_seconds == route2.duration_seconds

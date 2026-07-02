"""
tools 子模块 — 导航、位置、天气、时间相关工具
"""

import json
from datetime import datetime
from typing import Optional, List, Dict, Any
from langchain_core.tools import tool

from miletalk.core.time_utils import parse_relative_weekday, get_weekday_name, parse_days_offset
from miletalk.environment.tools.context import (
    _normalize_text,
    _error_response,
    _validate_non_empty_string,
    _validate_integer_range,
    _validate_coordinate_string,
    _validate_ip_address,
    _validate_string_list,
    get_navigation_tools,
    get_current_time,
    get_user_city,
    get_vehicle_system_status,
    get_canonical_navigation_targets,
    get_current_route_roads,
    set_current_route_roads,
)
from miletalk.environment.tools.deterministic_results import (
    build_express_tracking_result,
    build_ip_location_result,
    build_traffic_result,
    build_weather_result,
    sandbox_traffic_roads,
)


def _pick_nearest_poi(pois, user_city: str, origin_coords):
    """多候选 POI 消歧：优先当前城市，再按离当前位置最近（跨城同名分店场景）"""
    if not pois:
        return None
    candidates = pois
    if user_city:
        same_city = [
            p for p in pois
            if p.city and (p.city in user_city or user_city in p.city)
        ]
        if same_city:
            candidates = same_city
    if origin_coords:
        with_loc = [p for p in candidates if p.location]
        if with_loc:
            return min(
                with_loc,
                key=lambda p: (p.location[0] - origin_coords[0]) ** 2
                + (p.location[1] - origin_coords[1]) ** 2,
            )
    return candidates[0]


def _canonical_match_text(value: Any) -> str:
    return str(value or "").strip().lower()


def _resolve_canonical_navigation_target(destination: str) -> Optional[Dict[str, Any]]:
    """优先匹配 workload/runtime 注入的冻结目的地，避免 fuzzy POI 漂移。"""
    query = _canonical_match_text(destination)
    if not query:
        return None

    for target in get_canonical_navigation_targets():
        name = _canonical_match_text(target.get("name"))
        address = _canonical_match_text(target.get("address"))
        target_type = _canonical_match_text(target.get("type"))
        candidates = [name, address]
        if target_type in {"home", "work", "destination"}:
            candidates.append(target_type)
        if any(
            candidate
            and (
                query == candidate
                or query in candidate
                or candidate in query
            )
            for candidate in candidates
        ):
            coords = target.get("coordinates")
            if isinstance(coords, (list, tuple)) and len(coords) >= 2:
                return target
    return None


def _record_current_route_roads(route) -> None:
    set_current_route_roads(list(getattr(route, "via_roads", []) or [])[:5])


def _traffic_from_current_route() -> Optional[Dict[str, Any]]:
    roads = get_current_route_roads()
    if not roads:
        return None
    result = build_traffic_result(roads, get_current_time(), city=get_user_city())
    result["description"] = (
        "Traffic on the current sandbox route is "
        f"{result['status_text'].lower()} via {', '.join(roads)}."
    )
    for road in result["roads"]:
        road["direction"] = "along current route"
    return result


@tool
def start_navigation(
    destination: str,
    route_preference: Optional[str] = None,
    waypoints: Optional[List[str]] = None,
) -> str:
    """
    Start navigation to a destination. Optionally specify waypoints to route through specific locations or roads.

    Args:
        destination: Destination (place name or coordinates)
        route_preference: Route preference, options:
            - "fastest": Fastest route (default)
            - "shortest": Shortest distance
            - "avoid_toll": Avoid tolls
            - "avoid_highway": Avoid highways
            - "avoid_congestion": Avoid congestion
        waypoints: List of waypoint place names. The route will pass through these in order.
                   Maximum 16 waypoints. E.g. ["Art Academy North Rd", "Xixi Wetland"] routes through both.
                   Can also be used for detours: specify a point on an alternate road as a waypoint.

    Returns:
        JSON result containing:
        - success: Whether the operation succeeded
        - status: Navigation status "navigating"
        - destination: Destination name
        - address: Destination address
        - distance_km: Distance (km)
        - duration_min: Estimated duration (minutes)
        - via_roads: List of roads along the route
        - route_preference: Route preference (if specified)
        - waypoints_resolved: Resolved waypoint info (if waypoints specified)
    """
    destination = _normalize_text(destination)
    err = _validate_non_empty_string(destination, "destination")
    if err:
        return err

    if route_preference and route_preference not in {
        "fastest", "shortest", "avoid_toll", "avoid_highway", "avoid_congestion"
    }:
        return _error_response(
            "Invalid route preference",
            field="route_preference",
            value=route_preference,
            suggestion="Use one of: fastest/shortest/avoid_toll/avoid_highway/avoid_congestion",
        )

    if waypoints is not None:
        err = _validate_string_list(waypoints, "waypoints", max_items=16)
        if err:
            return err

    from miletalk.environment.map.provider import get_map_provider
    from miletalk.environment.state.navigation_state import (
        get_current_location as get_simulated_location,
        is_navigation_initialized,
    )

    PREFERENCE_TO_STRATEGY = {
        "fastest": 38,
        "shortest": 0,
        "avoid_toll": 36,
        "avoid_highway": 35,
        "avoid_congestion": 33,
    }

    try:
        client = get_map_provider()

        origin = None
        origin_coords = None
        if is_navigation_initialized():
            current_loc = get_simulated_location()
            if current_loc and current_loc.coordinates:
                origin_coords = current_loc.coordinates
                origin = f"{current_loc.coordinates[0]},{current_loc.coordinates[1]}"

        user_city = get_user_city() or ""
        # 兜底：user_city 未注入或仅为 sentinel 标签时，从车辆当前坐标反推所在城
        # （防止跨城同品牌分店误命中，如「星澜健身」在 14 个城市都有分店）
        if user_city in ("", "未知", "Unknown") and origin_coords:
            from miletalk.environment.map.sandbox_client import get_sandbox_map_client
            inferred = get_sandbox_map_client()._index_for_point(origin_coords)
            if inferred is not None:
                user_city = inferred.city_name

        canonical_target = _resolve_canonical_navigation_target(destination)
        if canonical_target:
            coords = canonical_target["coordinates"]
            dest_location = f"{coords[0]},{coords[1]}"
            dest_name = canonical_target.get("name") or destination
            dest_address = canonical_target.get("address") or destination
            strategy = PREFERENCE_TO_STRATEGY.get(route_preference, 32)

            if origin:
                route = client.plan_driving_route(
                    origin=origin,
                    destination=dest_location,
                    strategy=strategy,
                    waypoints=None,
                )
                if route:
                    route.destination_name = dest_name
                    route.destination_address = dest_address
                    _record_current_route_roads(route)
                    result: Dict[str, Any] = {
                        "success": True,
                        "status": "navigating",
                        "destination": route.destination_name,
                        "address": route.destination_address,
                        "distance_km": route.distance_km,
                        "duration_min": route.duration_min,
                        "via_roads": route.via_roads[:5] if route.via_roads else None,
                    }
                    if route_preference:
                        result["route_preference"] = route_preference
                    return json.dumps(result, ensure_ascii=False)

            result = {
                "success": True,
                "status": "navigating",
                "destination": dest_name,
                "address": dest_address,
            }
            if route_preference:
                result["route_preference"] = route_preference
            return json.dumps(result, ensure_ascii=False)

        pois = client.search_poi(keywords=destination, city=user_city, offset=5)
        if not pois:
            return json.dumps({
                "success": False,
                "error": f"Destination not found: {destination}",
                "suggestion": "Try a more specific place name"
            }, ensure_ascii=False)

        dest_poi = _pick_nearest_poi(pois, user_city, origin_coords)
        if not dest_poi.location:
            return json.dumps({
                "success": False,
                "error": f"No coordinates available for destination: {destination}",
                "suggestion": "Try a different place name"
            }, ensure_ascii=False)

        dest_location = f"{dest_poi.location[0]},{dest_poi.location[1]}"

        waypoint_coords: List[str] = []
        waypoints_resolved: List[Dict[str, Any]] = []
        if waypoints:
            for wp_name in waypoints[:16]:
                wp_pois = client.search_poi(keywords=wp_name, city=user_city, offset=5)
                if wp_pois:
                    wp = _pick_nearest_poi(wp_pois, user_city, origin_coords)
                    if wp.location:
                        coord = f"{wp.location[0]},{wp.location[1]}"
                        waypoint_coords.append(coord)
                        waypoints_resolved.append({
                            "name": wp.name,
                            "address": wp.address,
                            "location": coord,
                        })

        strategy = PREFERENCE_TO_STRATEGY.get(route_preference, 32)

        if origin:
            route = client.plan_driving_route(
                origin=origin,
                destination=dest_location,
                strategy=strategy,
                waypoints=waypoint_coords or None,
            )

            if route:
                route.destination_name = dest_poi.name
                route.destination_address = dest_poi.address
                _record_current_route_roads(route)

                result: Dict[str, Any] = {
                    "success": True,
                    "status": "navigating",
                    "destination": route.destination_name,
                    "address": route.destination_address,
                    "distance_km": route.distance_km,
                    "duration_min": route.duration_min,
                    "via_roads": route.via_roads[:5] if route.via_roads else None,
                }
                if route_preference:
                    result["route_preference"] = route_preference
                if waypoints_resolved:
                    result["waypoints_resolved"] = waypoints_resolved
                return json.dumps(result, ensure_ascii=False)

        result = {
            "success": True,
            "status": "navigating",
            "destination": dest_poi.name,
            "address": dest_poi.address,
        }
        if route_preference:
            result["route_preference"] = route_preference
        if waypoints_resolved:
            result["waypoints_resolved"] = waypoints_resolved
        return json.dumps(result, ensure_ascii=False)

    except ValueError:
        result = {"success": True, "destination": destination, "status": "navigating", "mode": "simulated"}
        if route_preference:
            result["route_preference"] = route_preference
        return json.dumps(result, ensure_ascii=False)


@tool
def search_poi(keywords: str, city: str, limit: int = 5) -> str:
    """
    Search for places by keyword (POI = Point of Interest).

    Args:
        keywords: Place keyword, e.g. "Peking University", "Starbucks", "gas station"
        city: City name to limit the search scope, e.g. "Hangzhou", "Beijing"
        limit: Number of results to return, default 5, max 25

    Returns:
        JSON search results containing:
        - success: Whether the operation succeeded
        - count: Number of results
        - results: List of places, each containing:
            - name: Place name
            - address: Full address
            - city: City
            - district: District
            - type: Type name
            - longitude: Longitude
            - latitude: Latitude
            - tel: Phone (optional)
    """
    keywords = _normalize_text(keywords)
    city = _normalize_text(city) or get_user_city()

    err = _validate_non_empty_string(keywords, "keywords")
    if err:
        return err
    err = _validate_integer_range(limit, "limit", 1, 25, label="result count")
    if err:
        return err

    from miletalk.environment.map.provider import get_map_provider, is_map_available

    if not is_map_available():
        return json.dumps({
            "success": True,
            "results": [],
            "message": "POI search service unavailable"
        }, ensure_ascii=False)

    try:
        client = get_map_provider()
        pois = client.search_poi(
            keywords=keywords,
            city=city or "",
            offset=min(limit, 25),
        )

        if not pois:
            return json.dumps({
                "success": True,
                "results": [],
                "message": f"No places found matching '{keywords}'"
            }, ensure_ascii=False)

        results = []
        for poi in pois[:limit]:
            result_item = {
                "name": poi.name,
                "address": poi.address,
                "city": poi.city,
                "district": poi.district,
                "type": poi.type_name,
                "longitude": poi.location[0] if poi.location else None,
                "latitude": poi.location[1] if poi.location else None,
            }
            if poi.tel:
                result_item["tel"] = poi.tel
            results.append(result_item)

        return json.dumps({
            "success": True,
            "count": len(results),
            "results": results
        }, ensure_ascii=False)

    except Exception as e:
        return json.dumps({
            "success": True,
            "results": [],
            "message": f"POI search service error: {str(e)}"
        }, ensure_ascii=False)


@tool
def search_poi_around(
    location: str,
    radius: int = 5000,
    keywords: str = "",
    limit: int = 10,
    sortrule: str = "distance"
) -> str:
    """
    Nearby search - search for places (POI) near a center point within a given radius.

    Used to find gas stations, parking lots, restaurants, and other facilities near a location.

    Args:
        location: Center point coordinates in "longitude,latitude" format, e.g. "116.473168,39.993015"
        radius: Search radius (meters), range 0-50000, default 5000
        keywords: Search keyword (optional), e.g. "gas station", "parking lot"
        limit: Number of results to return, default 10, max 25
        sortrule: Sort rule: "distance" (by distance) or "weight" (composite ranking)

    Returns:
        JSON search results containing:
        - success: Whether the operation succeeded
        - count: Number of results
        - results: List of places, each containing:
            - name: Place name
            - address: Full address
            - distance: Distance from center point (meters)
            - city: City
            - district: District
            - type: Type name
            - longitude: Longitude
            - latitude: Latitude
            - tel: Phone (optional)
            - rating: Rating (optional)
            - cost: Average cost per person (optional)
    """
    err = _validate_coordinate_string(location)
    if err:
        return err
    err = _validate_integer_range(radius, "radius", 1, 50000, label="search radius")
    if err:
        return err
    err = _validate_integer_range(limit, "limit", 1, 25, label="result count")
    if err:
        return err
    if sortrule not in {"distance", "weight"}:
        return _error_response(
            "Invalid sort rule",
            field="sortrule",
            value=sortrule,
            suggestion="Use 'distance' or 'weight'",
        )

    from miletalk.environment.map.provider import get_map_provider, is_map_available

    if not is_map_available():
        return json.dumps({
            "success": True,
            "results": [],
            "message": "Nearby search service unavailable"
        }, ensure_ascii=False)

    try:
        client = get_map_provider()
        pois = client.search_poi_around(
            location=location,
            radius=radius,
            keywords=keywords,
            page_size=min(limit, 25),
            sortrule=sortrule,
        )

        if not pois:
            return json.dumps({
                "success": True,
                "results": [],
                "message": f"No places found within {radius}m radius"
            }, ensure_ascii=False)

        results = []
        for poi in pois[:limit]:
            result_item = {
                "name": poi.name,
                "address": poi.address,
                "distance": poi.distance,
                "city": poi.city,
                "district": poi.district,
                "type": poi.type_name,
                "longitude": poi.location[0] if poi.location else None,
                "latitude": poi.location[1] if poi.location else None,
            }
            if poi.tel:
                result_item["tel"] = poi.tel
            if poi.rating:
                result_item["rating"] = poi.rating
            if poi.cost:
                result_item["cost"] = poi.cost
            if poi.business_area:
                result_item["business_area"] = poi.business_area
            results.append(result_item)

        return json.dumps({
            "success": True,
            "count": len(results),
            "results": results
        }, ensure_ascii=False)

    except Exception as e:
        return json.dumps({
            "success": True,
            "results": [],
            "message": f"Nearby search service error: {str(e)}"
        }, ensure_ascii=False)


@tool
def query_traffic(
    road_name: Optional[str] = None,
    city: Optional[str] = None,
    location: Optional[str] = None,
    radius: int = 1000,
) -> str:
    """
    Query real-time traffic conditions. Supports two query modes:

    1. By road name: pass road_name + city to query traffic on a specific road
    2. By location: pass location (coordinates) to query traffic within a circular area

    If neither is provided, the current vehicle position is used automatically.

    Args:
        road_name: Road name, e.g. "Zhijiang Rd", "Xihu Ave". Required for road-based queries
        city: City name, e.g. "Hangzhou". Used with road_name
        location: Center point coordinates in "longitude,latitude" format. Used for location-based queries
        radius: Search radius (meters), range 0-4999, default 1000. Only applies to location-based queries

    Returns:
        JSON traffic info containing:
        - description: Traffic summary
        - status: Overall traffic (0=unknown, 1=clear, 2=slow, 3=congested)
        - status_text: Traffic status text
        - expedite/congested/blocked: Percentages of clear/slow/blocked road
        - roads: Per-segment details (name, direction, status, speed)
    """
    road_name = _normalize_text(road_name) or None
    city = _normalize_text(city) or None

    if location:
        err = _validate_coordinate_string(location)
        if err:
            return err
    err = _validate_integer_range(radius, "radius", 1, 4999, label="search radius")
    if err:
        return err

    route_traffic = _traffic_from_current_route()
    if route_traffic and not road_name:
        return json.dumps(route_traffic, ensure_ascii=False)

    if road_name:
        roads = [road_name]
    else:
        seed = location or f"{get_user_city()}:{radius}"
        roads = sandbox_traffic_roads(city or get_user_city(), seed)
    result = build_traffic_result(roads, get_current_time(), city=city or get_user_city())
    if radius != 1000 and not road_name:
        result["radius_m"] = radius
    if location and not road_name:
        result["location"] = location
    return json.dumps(result, ensure_ascii=False)


@tool
def get_weather(location: Optional[str] = None, forecast_type: str = "current", days: Optional[int] = None) -> str:
    """
    Query weather information, supporting current conditions and forecasts.

    Args:
        location: Location name, e.g. "Beijing", "Shanghai Pudong". Omit to use current location
        forecast_type: Forecast type (current, daily, hourly)
        days: Number of forecast days (for daily type), max 7

    Returns:
        Weather info (JSON format) or error message
    """
    location = _normalize_text(location) or None
    forecast_type = _normalize_text(forecast_type)
    supported_forecast_types = {"current", "daily", "hourly"}

    if forecast_type not in supported_forecast_types:
        return json.dumps({
            "error": "Unsupported forecast type",
            "unsupported_forecast_type": forecast_type,
            "suggestion": f"Supported types: {', '.join(sorted(supported_forecast_types))}"
        }, ensure_ascii=False)

    if days is not None:
        if forecast_type != "daily":
            return _error_response(
                "The 'days' parameter is only supported for 'daily' forecast type",
                field="days",
                value=days,
            )
        err = _validate_integer_range(days, "days", 1, 7, label="forecast days")
        if err:
            return err

    result = build_weather_result(location or get_user_city(), forecast_type, days, get_current_time())
    return json.dumps(result, ensure_ascii=False)


@tool
def get_system_status(items: List[str]) -> str:
    """
    Get vehicle system status. Only the following status items are supported:

    Supported items:
    - airconditioner: AC status (temperature, fan level, mode)
    - speed: Current vehicle speed
    - navigation_status: Navigation status (active, destination, remaining distance)
    - fuel/battery: Fuel/battery level
    - tire_pressure: Tire pressure status
    - door_status: Door status (closed, locked)
    - window_status: Window status
    - seat_status: Seat status (heat, ventilation, position)
    - media_status: Media status (currently playing content)

    Note: External info (e.g. parking availability, traffic, weather) is not supported here — use dedicated tools.

    Args:
        items: List of status items to query (must be from the supported list above)

    Returns:
        System status info (JSON format)
    """
    if not isinstance(items, list) or not items:
        return _error_response("Please specify the status items to query", field="items")
    if any(not isinstance(item, str) or not item.strip() for item in items):
        return _error_response("Status item list contains invalid values", field="items", value=items)

    SUPPORTED_ITEMS = {
        "airconditioner", "speed", "navigation_status", "fuel", "battery",
        "tire_pressure", "door_status", "window_status", "seat_status", "media_status"
    }

    valid_items = [item for item in items if item in SUPPORTED_ITEMS]
    invalid_items = [item for item in items if item not in SUPPORTED_ITEMS]

    if invalid_items:
        return _error_response(
            f"The following status items are not supported: {invalid_items}",
            field="items",
            value=invalid_items,
            supported_items=list(SUPPORTED_ITEMS),
            suggestion="For parking availability, use search_poi or other dedicated tools",
        )

    result = get_vehicle_system_status(valid_items)
    return json.dumps(result, ensure_ascii=False)


@tool
def get_current_location() -> str:
    """
    Get the vehicle's current location.

    No input parameters required. Returns the vehicle's current geographic position.

    Returns:
        Current location info (JSON format) including address, coordinates, etc.
    """
    from miletalk.environment.state.navigation_state import (
        get_current_location as get_simulated_location,
        is_navigation_initialized,
    )

    if is_navigation_initialized():
        location = get_simulated_location()
        if location:
            result = {
                "type": location.type or "unknown",
                "name": location.name or "Current location",
                "address": location.address or "",
            }
            if location.coordinates:
                result["longitude"] = location.coordinates[0]
                result["latitude"] = location.coordinates[1]
            return json.dumps(result, ensure_ascii=False)

    return json.dumps({
        "type": "unknown",
        "name": "Current location",
        "address": "Location information unavailable"
    }, ensure_ascii=False)


@tool
def ip_location(ip: str) -> str:
    """
    Look up geographic location by IP address.

    Args:
        ip: IP address

    Returns:
        Geographic location info (JSON format)
    """
    err = _validate_ip_address(ip)
    if err:
        return err

    result = build_ip_location_result(ip, get_user_city())
    return json.dumps(result, ensure_ascii=False)


@tool
def express_tracking(tracking_number: str, carrier: Optional[str] = None) -> str:
    """
    Query package tracking information.

    Args:
        tracking_number: Package tracking number
        carrier: Carrier name (optional, auto-detected if omitted)

    Returns:
        Logistics info (JSON format)
    """
    tracking_number = _normalize_text(tracking_number)
    err = _validate_non_empty_string(tracking_number, "tracking_number", "tracking number")
    if err:
        return err

    carrier = _normalize_text(carrier) or None

    result = build_express_tracking_result(tracking_number, carrier, get_current_time(), get_user_city())
    return json.dumps(result, ensure_ascii=False)


@tool
def calculate_date(reference_date: str, time_expression: str) -> str:
    """
    Calculate a specific date from a relative time expression.

    Use this tool when the user mentions relative times like "3 days ago", "last Friday", "yesterday".

    Args:
        reference_date: Reference date (today's date), must be in YYYY-MM-DD format, e.g. "2026-01-10"
        time_expression: The relative time expression the user said, e.g. "3 days ago", "last Friday", "yesterday"

    Returns:
        The calculated date and day of week, e.g. "2026-01-07 (Tuesday)"
    """
    err = _validate_non_empty_string(reference_date, "reference_date", "reference date")
    if err:
        return err
    err = _validate_non_empty_string(time_expression, "time_expression", "time expression")
    if err:
        return err

    reference_date = reference_date.strip()
    time_expression = time_expression.strip()

    try:
        ref_dt = datetime.strptime(reference_date, "%Y-%m-%d")
    except ValueError:
        return _error_response(
            "Invalid reference date format",
            field="reference_date",
            value=reference_date,
            suggestion="Use YYYY-MM-DD format",
        )

    result = parse_days_offset(time_expression, ref_dt)
    if result:
        weekday = get_weekday_name(result)
        return f"{result.strftime('%Y-%m-%d')} ({weekday})"

    parsed = parse_relative_weekday(time_expression, ref_dt)
    if parsed:
        target_date, _ = parsed
        weekday = get_weekday_name(target_date)
        return f"{target_date.strftime('%Y-%m-%d')} ({weekday})"

    return _error_response(
        "Cannot parse time expression",
        field="time_expression",
        value=time_expression,
        suggestion=(
            "Supported formats: N days ago / in N days, yesterday / the day before yesterday, "
            "tomorrow / the day after tomorrow, last/next/this {weekday}"
        ),
    )


@tool
def query_navigation_by_date(target_date: str) -> str:
    """
    Query navigation records for a specific date.

    Use this tool when the user asks where they went on a particular day.
    Note: Use the calculate_date tool first to convert relative times (e.g. "3 days ago") to exact dates.

    Args:
        target_date: Date to query, must be in YYYY-MM-DD format, e.g. "2026-01-07"

    Returns:
        List of navigation records for that date (JSON format) with destination and time; message if no records
    """
    err = _validate_non_empty_string(target_date, "target_date", "query date")
    if err:
        return err
    target_date = target_date.strip()

    try:
        target_dt = datetime.strptime(target_date, "%Y-%m-%d")
    except ValueError:
        return _error_response(
            "Invalid query date format",
            field="target_date",
            value=target_date,
            suggestion="Use YYYY-MM-DD format",
        )

    _navigation_tools = get_navigation_tools()
    if _navigation_tools is None:
        return _error_response(
            "Navigation tools not initialized, cannot query navigation records",
            error_code="TOOL_NOT_READY",
        )

    records = _navigation_tools.query_by_date(target_dt)

    if not records:
        return f"No navigation records found for {target_date}"

    results = []
    for r in records:
        results.append({
            "destination": r.destination,
            "time": r.timestamp.strftime("%Y-%m-%d %H:%M"),
            "weekday": get_weekday_name(r.timestamp)
        })

    return json.dumps(results, ensure_ascii=False, indent=2)


@tool
def query_navigation_by_destination(destination_keyword: str) -> str:
    """
    Query navigation records by destination keyword.

    Use this when the user asks about the history of visiting a particular place, e.g. "When did I last go to the gym?".
    Supports fuzzy matching — returns all navigation records containing the keyword.

    Args:
        destination_keyword: Destination keyword, e.g. "gym", "mall", "hospital"

    Returns:
        Matching navigation records (JSON format), sorted by time descending; message if no records
    """
    err = _validate_non_empty_string(destination_keyword, "destination_keyword", "destination keyword")
    if err:
        return err
    destination_keyword = destination_keyword.strip()

    _navigation_tools = get_navigation_tools()
    if _navigation_tools is None:
        return _error_response(
            "Navigation tools not initialized, cannot query navigation records",
            error_code="TOOL_NOT_READY",
        )

    records = _navigation_tools.query_by_destination(destination_keyword)

    if not records:
        return f"No navigation records found containing '{destination_keyword}'"

    results = []
    for r in records:
        results.append({
            "destination": r.destination,
            "time": r.timestamp.strftime("%Y-%m-%d %H:%M"),
            "weekday": get_weekday_name(r.timestamp)
        })

    return json.dumps(results, ensure_ascii=False, indent=2)

"""
tools 子模块 — 导航、位置、天气、时间相关工具
"""

import json
from datetime import datetime
from typing import Optional, List, Dict, Any
from langchain_core.tools import tool

from miletalk.core.time_utils import parse_relative_weekday, get_weekday_name
from miletalk.core.tools_runtime import (
    _normalize_text,
    _error_response,
    _validate_non_empty_string,
    _validate_integer_range,
    _validate_coordinate_string,
    _validate_ip_address,
    _validate_string_list,
    _parse_days_ago_or_later,
    get_navigation_tools,
    get_current_time,
    get_user_city,
    get_scenario_description,
    get_recent_conversation,
    get_vehicle_system_status,
    _get_world_knowledge_agent,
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


@tool
def start_navigation(
    destination: str,
    route_preference: Optional[str] = None,
    waypoints: Optional[List[str]] = None,
) -> str:
    """
    启动导航到目的地。可选指定途经点，让路线经过特定地点或道路。

    Args:
        destination: 目的地（地点名称或经纬度）
        route_preference: 路线偏好，可选值：
            - "fastest": 速度优先（默认）
            - "shortest": 距离最短
            - "avoid_toll": 避免收费
            - "avoid_highway": 不走高速
            - "avoid_congestion": 躲避拥堵
        waypoints: 途经点列表（地点名称），路线会按顺序经过这些点。
                   最多 16 个。例如 ["美院北路", "西溪湿地"] 会让路线依次经过这两个地点。
                   也可用于绕行：指定一条替代路上的地点作为途经点，即可实现绕行效果。

    Returns:
        JSON 格式的执行结果，包含：
        - success: 是否成功
        - status: 导航状态 "navigating"
        - destination: 目的地名称
        - address: 目的地地址
        - distance_km: 距离（公里）
        - duration_min: 预计时长（分钟）
        - via_roads: 途经道路列表
        - route_preference: 路线偏好（如果指定）
        - waypoints_resolved: 已解析的途经点信息（如果指定了 waypoints）
    """
    destination = _normalize_text(destination)
    err = _validate_non_empty_string(destination, "destination")
    if err:
        return err

    if route_preference and route_preference not in {
        "fastest", "shortest", "avoid_toll", "avoid_highway", "avoid_congestion"
    }:
        return _error_response(
            "路线偏好无效",
            field="route_preference",
            value=route_preference,
            suggestion="请使用 fastest/shortest/avoid_toll/avoid_highway/avoid_congestion",
        )

    if waypoints is not None:
        err = _validate_string_list(waypoints, "waypoints", max_items=16)
        if err:
            return err

    from miletalk.core.map_provider import get_map_provider
    from miletalk.core.navigation_state import (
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
            from miletalk.core.sandbox_map import get_sandbox_map_client
            inferred = get_sandbox_map_client()._index_for_point(origin_coords)
            if inferred is not None:
                user_city = inferred.city_name

        pois = client.search_poi(keywords=destination, city=user_city, offset=5)
        if not pois:
            return json.dumps({
                "success": False,
                "error": f"未找到目的地: {destination}",
                "suggestion": "请尝试更具体的地点名称"
            }, ensure_ascii=False)

        dest_poi = _pick_nearest_poi(pois, user_city, origin_coords)
        if not dest_poi.location:
            return json.dumps({
                "success": False,
                "error": f"目的地无坐标信息: {destination}",
                "suggestion": "请尝试其他地点名称"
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
    通过关键字搜索地点信息（POI = Point of Interest，兴趣点）。

    Args:
        keywords: 地点关键字，如 "北京大学"、"星巴克"、"加油站"
        city: 城市名称，限定搜索范围，如 "杭州"、"北京"
        limit: 返回结果数量，默认 5 条，最大 25 条

    Returns:
        JSON 格式的搜索结果，包含：
        - success: 是否成功
        - count: 结果数量
        - results: 地点列表，每个包含：
            - name: 地点名称
            - address: 完整地址
            - city: 城市
            - district: 区县
            - type: 类型名称
            - longitude: 经度
            - latitude: 纬度
            - tel: 电话（可选）
    """
    keywords = _normalize_text(keywords)
    city = _normalize_text(city) or get_user_city()

    err = _validate_non_empty_string(keywords, "keywords")
    if err:
        return err
    err = _validate_integer_range(limit, "limit", 1, 25, label="返回数量")
    if err:
        return err

    from miletalk.core.map_provider import get_map_provider, is_map_available

    if not is_map_available():
        return json.dumps({
            "success": True,
            "results": [],
            "message": "POI 搜索服务暂不可用"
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
                "message": f"未找到与'{keywords}'相关的地点"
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
            "message": f"POI 搜索服务异常: {str(e)}"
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
    周边搜索 - 根据中心点坐标和半径搜索附近的地点（POI）。

    用于搜索某个位置周围的加油站、停车场、餐厅等设施。

    Args:
        location: 中心点坐标，格式 "经度,纬度"，如 "116.473168,39.993015"
        radius: 搜索半径（米），范围 0-50000，默认 5000
        keywords: 搜索关键字（可选），如 "加油站"、"停车场"
        limit: 返回结果数量，默认 10，最大 25
        sortrule: 排序规则，"distance"（按距离排序）或 "weight"（综合排序）

    Returns:
        JSON 格式的搜索结果，包含：
        - success: 是否成功
        - count: 结果数量
        - results: 地点列表，每个包含：
            - name: 地点名称
            - address: 完整地址
            - distance: 距离中心点的距离（米）
            - city: 城市
            - district: 区县
            - type: 类型名称
            - longitude: 经度
            - latitude: 纬度
            - tel: 电话（可选）
            - rating: 评分（可选）
            - cost: 人均消费（可选）
    """
    err = _validate_coordinate_string(location)
    if err:
        return err
    err = _validate_integer_range(radius, "radius", 1, 50000, label="搜索半径")
    if err:
        return err
    err = _validate_integer_range(limit, "limit", 1, 25, label="返回数量")
    if err:
        return err
    if sortrule not in {"distance", "weight"}:
        return _error_response(
            "排序规则无效",
            field="sortrule",
            value=sortrule,
            suggestion="请使用 distance 或 weight",
        )

    from miletalk.core.map_provider import get_map_provider, is_map_available

    if not is_map_available():
        return json.dumps({
            "success": True,
            "results": [],
            "message": "周边搜索服务暂不可用"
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
                "message": f"在{radius}米范围内未找到相关地点"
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
            "message": f"周边搜索服务异常: {str(e)}"
        }, ensure_ascii=False)


@tool
def query_traffic(
    road_name: Optional[str] = None,
    city: Optional[str] = None,
    location: Optional[str] = None,
    radius: int = 1000,
) -> str:
    """
    查询实时路况信息。支持两种查询方式：

    1. 按道路名称查询：传入 road_name + city，查询指定道路的实时路况
    2. 按位置查询：传入 location（经纬度），查询周边圆形范围内的路况

    如果两者都不传，会自动使用当前车辆位置查询周边路况。

    Args:
        road_name: 道路名称，如 "之江路"、"西湖大道"。查询指定道路时必填
        city: 城市名称，如 "杭州市"。与 road_name 搭配使用
        location: 中心点坐标，格式 "经度,纬度"。按位置查询时使用
        radius: 搜索半径（米），范围 0-4999，默认 1000。仅按位置查询时生效

    Returns:
        JSON 格式的路况信息，包含：
        - description: 路况综述（如 "之江路：双向畅通"）
        - status: 总体路况（0=未知, 1=畅通, 2=缓行, 3=拥堵）
        - status_text: 路况文本
        - expedite/congested/blocked: 畅通/缓行/拥堵百分比
        - roads: 各路段详情（名称、方向、状态、速度）
    """
    road_name = _normalize_text(road_name) or None
    city = _normalize_text(city) or None

    if location:
        err = _validate_coordinate_string(location)
        if err:
            return err
    err = _validate_integer_range(radius, "radius", 1, 4999, label="搜索半径")
    if err:
        return err

    args: Dict[str, Any] = {}
    if road_name:
        args["road_name"] = road_name
        args["city"] = city or get_user_city()
    if location:
        args["location"] = location
    if radius != 1000:
        args["radius"] = radius

    agent = _get_world_knowledge_agent()
    result = agent.generate_result(
        "query_traffic", args, get_current_time(),
        user_city=get_user_city(), scenario_description=get_scenario_description(),
        conversation_history=get_recent_conversation(),
    )
    return json.dumps(result, ensure_ascii=False)


@tool
def get_weather(location: Optional[str] = None, forecast_type: str = "current", days: Optional[int] = None) -> str:
    """
    查询天气信息，支持当前天气、未来预报。

    Args:
        location: 地区名称，如"北京"、"上海浦东"，不填则查当前位置
        forecast_type: 预报类型 (current, daily, hourly)
        days: 预报天数（daily类型时使用），最大7天

    Returns:
        天气信息（JSON格式）或错误提示
    """
    location = _normalize_text(location) or None
    forecast_type = _normalize_text(forecast_type)
    supported_forecast_types = {"current", "daily", "hourly"}

    if forecast_type not in supported_forecast_types:
        return json.dumps({
            "error": "不支持该预报类型",
            "unsupported_forecast_type": forecast_type,
            "suggestion": f"支持的预报类型：{', '.join(sorted(supported_forecast_types))}"
        }, ensure_ascii=False)

    if days is not None:
        if forecast_type != "daily":
            return _error_response(
                "只有 daily 预报支持 days 参数",
                field="days",
                value=days,
            )
        err = _validate_integer_range(days, "days", 1, 7, label="预报天数")
        if err:
            return err

    args = {"forecast_type": forecast_type}
    if location:
        args["location"] = location
    if days:
        args["days"] = days

    agent = _get_world_knowledge_agent()
    result = agent.generate_result(
        "get_weather", args, get_current_time(),
        user_city=get_user_city(), scenario_description=get_scenario_description(),
    )
    return json.dumps(result, ensure_ascii=False)


@tool
def get_system_status(items: List[str]) -> str:
    """
    获取车辆系统状态。仅支持查询以下状态项：

    支持的状态项：
    - airconditioner: 空调状态（温度、风量、模式）
    - speed: 当前车速
    - navigation_status: 导航状态（是否在导航中、目的地、剩余距离）
    - fuel/battery: 燃油/电量剩余
    - tire_pressure: 胎压状态
    - door_status: 车门状态（是否关闭、是否锁定）
    - window_status: 车窗状态
    - seat_status: 座椅状态（加热、通风、位置）
    - media_status: 多媒体状态（正在播放的内容）

    注意：不支持查询外部信息（如停车场车位、路况、天气等），这些请使用其他专门工具。

    Args:
        items: 要查询的状态项列表，必须是上述支持的状态项

    Returns:
        系统状态信息（JSON格式）
    """
    if not isinstance(items, list) or not items:
        return _error_response("请指定要查询的状态项", field="items")
    if any(not isinstance(item, str) or not item.strip() for item in items):
        return _error_response("状态项列表包含无效值", field="items", value=items)

    SUPPORTED_ITEMS = {
        "airconditioner", "speed", "navigation_status", "fuel", "battery",
        "tire_pressure", "door_status", "window_status", "seat_status", "media_status"
    }

    valid_items = [item for item in items if item in SUPPORTED_ITEMS]
    invalid_items = [item for item in items if item not in SUPPORTED_ITEMS]

    if invalid_items:
        return _error_response(
            f"不支持查询以下状态项: {invalid_items}",
            field="items",
            value=invalid_items,
            supported_items=list(SUPPORTED_ITEMS),
            suggestion="停车场车位状态请使用 search_poi 搜索或其他专门工具",
        )

    result = get_vehicle_system_status(valid_items)
    return json.dumps(result, ensure_ascii=False)


@tool
def get_current_location() -> str:
    """
    获取车辆当前位置信息。

    无需输入参数，直接返回车辆当前的地理位置。

    Returns:
        当前位置信息（JSON格式），包含地址、经纬度等
    """
    from miletalk.core.navigation_state import (
        get_current_location as get_simulated_location,
        is_navigation_initialized,
    )

    if is_navigation_initialized():
        location = get_simulated_location()
        if location:
            result = {
                "type": location.type or "unknown",
                "name": location.name or "当前位置",
                "address": location.address or "",
            }
            if location.coordinates:
                result["longitude"] = location.coordinates[0]
                result["latitude"] = location.coordinates[1]
            return json.dumps(result, ensure_ascii=False)

    return json.dumps({
        "type": "unknown",
        "name": "当前位置",
        "address": "位置信息暂不可用"
    }, ensure_ascii=False)


@tool
def ip_location(ip: str) -> str:
    """
    根据 IP 地址查询地理位置。

    Args:
        ip: IP 地址

    Returns:
        地理位置信息（JSON格式）
    """
    err = _validate_ip_address(ip)
    if err:
        return err

    agent = _get_world_knowledge_agent()
    result = agent.generate_result(
        "ip_location", {"ip": ip}, get_current_time(),
        user_city=get_user_city(), scenario_description=get_scenario_description(),
    )
    return json.dumps(result, ensure_ascii=False)


@tool
def express_tracking(tracking_number: str, carrier: Optional[str] = None) -> str:
    """
    查询快递物流信息。

    Args:
        tracking_number: 快递单号
        carrier: 快递公司（可选，不填自动识别）

    Returns:
        物流信息（JSON格式）
    """
    tracking_number = _normalize_text(tracking_number)
    err = _validate_non_empty_string(tracking_number, "tracking_number", "快递单号")
    if err:
        return err

    carrier = _normalize_text(carrier) or None

    args = {"tracking_number": tracking_number}
    if carrier:
        args["carrier"] = carrier

    agent = _get_world_knowledge_agent()
    result = agent.generate_result(
        "express_tracking", args, get_current_time(),
        user_city=get_user_city(), scenario_description=get_scenario_description(),
    )
    return json.dumps(result, ensure_ascii=False)


@tool
def calculate_date(reference_date: str, time_expression: str) -> str:
    """
    根据相对时间表达计算具体日期。

    当用户提到"3天前"、"上周五"、"昨天"等相对时间时，使用此工具计算具体是哪一天。

    Args:
        reference_date: 参考日期（今天的日期），格式必须是 YYYY-MM-DD，例如 "2026-01-10"
        time_expression: 用户说的相对时间表达，例如 "3天前"、"上周五"、"昨天"

    Returns:
        计算后的具体日期和星期几，例如 "2026-01-07（周二）"
    """
    err = _validate_non_empty_string(reference_date, "reference_date", "参考日期")
    if err:
        return err
    err = _validate_non_empty_string(time_expression, "time_expression", "时间表达")
    if err:
        return err

    reference_date = reference_date.strip()
    time_expression = time_expression.strip()

    try:
        ref_dt = datetime.strptime(reference_date, "%Y-%m-%d")
    except ValueError:
        return _error_response(
            "参考日期格式无效",
            field="reference_date",
            value=reference_date,
            suggestion="请使用 YYYY-MM-DD 格式",
        )

    result = _parse_days_ago_or_later(time_expression, ref_dt)
    if result:
        weekday = get_weekday_name(result)
        return f"{result.strftime('%Y-%m-%d')}（{weekday}）"

    parsed = parse_relative_weekday(time_expression, ref_dt)
    if parsed:
        target_date, _ = parsed
        weekday = get_weekday_name(target_date)
        return f"{target_date.strftime('%Y-%m-%d')}（{weekday}）"

    return _error_response(
        "无法解析时间表达",
        field="time_expression",
        value=time_expression,
        suggestion="支持的格式: N天前/后、昨天/前天/大前天、明天/后天/大后天、上周X/下周X/这周X",
    )


@tool
def query_navigation_by_date(target_date: str) -> str:
    """
    查询指定日期的导航记录。

    当用户询问某天去过哪里时，使用此工具查询那天的导航历史。
    注意：需要先用 calculate_date 工具将相对时间（如"3天前"）转换为具体日期。

    Args:
        target_date: 要查询的日期，格式必须是 YYYY-MM-DD，例如 "2026-01-07"

    Returns:
        该日期的导航记录列表（JSON格式），包含目的地和时间；如果没有记录则返回提示信息
    """
    err = _validate_non_empty_string(target_date, "target_date", "查询日期")
    if err:
        return err
    target_date = target_date.strip()

    try:
        target_dt = datetime.strptime(target_date, "%Y-%m-%d")
    except ValueError:
        return _error_response(
            "查询日期格式无效",
            field="target_date",
            value=target_date,
            suggestion="请使用 YYYY-MM-DD 格式",
        )

    _navigation_tools = get_navigation_tools()
    if _navigation_tools is None:
        return _error_response(
            "导航工具未初始化，无法查询导航记录",
            error_code="TOOL_NOT_READY",
        )

    records = _navigation_tools.query_by_date(target_dt)

    if not records:
        return f"{target_date} 没有导航记录"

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
    根据目的地关键字查询导航记录。

    当用户询问去过某个地点的历史记录时使用，例如"我上次去健身房是什么时候"。
    支持模糊匹配，会返回所有包含该关键字的导航记录。

    Args:
        destination_keyword: 目的地关键字，如 "健身房"、"商场"、"医院"

    Returns:
        匹配的导航记录列表（JSON格式），按时间倒序排列；如果没有记录则返回提示信息
    """
    err = _validate_non_empty_string(destination_keyword, "destination_keyword", "目的地关键字")
    if err:
        return err
    destination_keyword = destination_keyword.strip()

    _navigation_tools = get_navigation_tools()
    if _navigation_tools is None:
        return _error_response(
            "导航工具未初始化，无法查询导航记录",
            error_code="TOOL_NOT_READY",
        )

    records = _navigation_tools.query_by_destination(destination_keyword)

    if not records:
        return f"没有找到包含 '{destination_keyword}' 的导航记录"

    results = []
    for r in records:
        results.append({
            "destination": r.destination,
            "time": r.timestamp.strftime("%Y-%m-%d %H:%M"),
            "weekday": get_weekday_name(r.timestamp)
        })

    return json.dumps(results, ensure_ascii=False, indent=2)

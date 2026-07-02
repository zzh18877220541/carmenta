"""导航位置状态管理 - 模拟车辆沿路线移动的模块级状态

纯内存状态，无任何网络 / 地图后端依赖：
- session 开始时 reset + 设置起点
- 首次导航后填充全部途径点（与 script.stages 一一对应）
- Director 推进阶段时 advance_stage() 移动当前位置
"""

from __future__ import annotations

import logging
from typing import Any, List, Optional, Tuple, TYPE_CHECKING

if TYPE_CHECKING:
    from miletalk.environment.map.types import RouteResult

logger = logging.getLogger(__name__)

# 模块级状态变量
_current_stage_index: int = 0
_stage_locations: List[Any] = []  # List[Location]
_navigation_initialized: bool = False  # 是否已设置起点（set_stage_locations 被调用过）
_waypoints_filled: bool = False         # 途径点是否已填充（首次导航后填充）


def set_stage_locations(locations: List[Any]) -> None:
    """
    设置各阶段的位置信息

    两种调用场景：
    1. Session 开始时：只设置起点（1 个元素），_waypoints_filled = False
    2. 首次导航后：填充全部途径点（N 个元素），_waypoints_filled = True
    3. workload replay 已冻结完整路线：启动时直接传入全部阶段位置

    Args:
        locations: Location 对象列表，与 script.stages 一一对应
    """
    global _stage_locations, _current_stage_index, _navigation_initialized, _waypoints_filled

    # 传入多个阶段位置时，说明路线已经由导航或冻结 workload 填充完成。
    if len(locations) > 1:
        _waypoints_filled = True

    _stage_locations = locations
    # 途径点填充时不重置 index（保持当前阶段）
    if not _navigation_initialized:
        _current_stage_index = 0
    _navigation_initialized = True
    logger.debug(f"设置 {len(locations)} 个阶段位置 (waypoints_filled={_waypoints_filled})")


def get_stage_locations() -> List[Any]:
    """获取所有阶段的位置信息"""
    return _stage_locations


def get_current_stage_index() -> int:
    """获取当前阶段索引（从 0 开始）"""
    return _current_stage_index


def set_current_stage_index(index: int) -> None:
    """设置当前阶段索引"""
    global _current_stage_index
    _current_stage_index = max(0, min(index, len(_stage_locations) - 1) if _stage_locations else 0)


def advance_stage() -> None:
    """
    推进到下一个阶段

    当 Director 判断阶段变化时调用此函数。
    如果途径点尚未填充，不推进位置（保持在起点）。
    """
    global _current_stage_index
    if not _waypoints_filled:
        # 途径点未填充，保持在起点不动
        logger.debug(f"途径点未填充，位置保持在起点 (stage_index={_current_stage_index})")
        return
    if _stage_locations and _current_stage_index < len(_stage_locations) - 1:
        _current_stage_index += 1
        logger.debug(f"位置推进到阶段 {_current_stage_index}")


def get_current_location() -> Optional[Any]:
    """
    获取当前位置

    逻辑：
    - 如果途径点未填充，始终返回起点（index 0）
    - 如果途径点已填充，返回当前 stage 对应的位置
    - 索引越界时返回最后一个有效位置（不返回 None）

    Returns:
        当前阶段的 Location 对象，如果完全未初始化则返回 None
    """
    if not _stage_locations:
        return None

    if not _waypoints_filled:
        # 途径点未填充，始终返回起点
        return _stage_locations[0]

    if 0 <= _current_stage_index < len(_stage_locations):
        return _stage_locations[_current_stage_index]

    # 索引越界：返回最后一个有效位置
    return _stage_locations[-1]


def is_navigation_initialized() -> bool:
    """检查导航是否已初始化（起点已设置）"""
    return _navigation_initialized


def are_waypoints_filled() -> bool:
    """检查途径点是否已填充（首次导航已完成）"""
    return _waypoints_filled


def reset_navigation_state() -> None:
    """重置导航状态（新的 session 开始时调用）"""
    global _current_stage_index, _stage_locations, _navigation_initialized, _waypoints_filled
    _current_stage_index = 0
    _stage_locations = []
    _navigation_initialized = False
    _waypoints_filled = False
    logger.debug("导航状态已重置")


def build_stage_locations_from_route(
    origin_location: Tuple[float, float],
    origin_name: str,
    origin_type: str,
    route: "RouteResult",
    stage_count: int,
    origin_address: Optional[str] = None,
) -> List:
    """
    从路线信息构建各阶段的位置

    根据起点、终点和路线 polyline，为每个 stage 生成对应的位置信息。

    Args:
        origin_location: 起点坐标 (lng, lat)
        origin_name: 起点名称（如 "家"、"公司"）
        origin_type: 起点类型（"home" | "work" | "random"）
        route: 路径规划结果（包含 polyline）
        stage_count: 总阶段数

    Returns:
        Location 对象列表，长度等于 stage_count
    """
    from miletalk.core.models import Location

    locations = []

    # 第一个 stage：起点
    locations.append(Location(
        type=origin_type,
        name=origin_name,
        address=origin_address,
        coordinates=origin_location,
    ))

    if stage_count <= 1:
        return locations

    # 中间 stages：途径点（从 polyline 采样）
    waypoint_count = stage_count - 2  # 排除起点和终点
    if waypoint_count > 0 and route.polyline:
        waypoints = route.sample_waypoints(waypoint_count)
        for i, coords in enumerate(waypoints):
            locations.append(Location(
                type="waypoint",
                name=f"Waypoint {i + 1}",
                coordinates=coords,
            ))

    dest_coords = None
    if route.destination_location:
        try:
            lng, lat = route.destination_location.split(",")
            dest_coords = (float(lng), float(lat))
        except (ValueError, AttributeError):
            pass

    # 补齐中间位置（如果 polyline 采样不足）
    fallback_coords = dest_coords or origin_location
    while len(locations) < stage_count - 1:
        locations.append(Location(
            type="waypoint",
            name="En route",
            coordinates=fallback_coords,
        ))

    # 最后一个 stage：终点
    locations.append(Location(
        type="destination",
        name=route.destination_name or "目的地",
        address=route.destination_address,
        coordinates=dest_coords,
    ))

    return locations

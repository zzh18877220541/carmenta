"""
Assistant 工具集 - 所有真实可执行的工具

工具分类：
1. vehicle_control - 车辆控制类（成功校验后写入 VehicleState）
2. environment_query - 沙盒环境查询类（规则化返回值）
3. time_navigation - 时间导航类（使用现有实现）
4. communication - 通讯与社交类（电话、消息）

此文件为聚合入口，实际实现分布在子模块中：
- tools_runtime: 全局状态、校验辅助、通讯录管理
- tools_vehicle: 车辆控制工具
- tools_navigation: 导航/位置/天气/时间工具
- tools_communication: 通讯与社交工具
"""

from typing import List

# --- 全局状态 & 辅助（供 runtime / assistant 等外部模块直接导入） ---
from miletalk.environment.tools.context import (  # noqa: F401
    set_navigation_tools,
    get_navigation_tools,
    set_current_time,
    get_current_time,
    set_world_context,
    set_canonical_navigation_targets,
    set_current_route_roads,
    set_recent_conversation,
    get_vehicle_system_status,
    reset_vehicle_state,
    reset_contacts,
)

# --- 车辆控制工具 ---
from miletalk.environment.tools.vehicle import (  # noqa: F401
    DOMAIN_ACTION_MAP,
    car_control,
    control_seat,
    music_play,
    control_media,
)

# --- 导航 / 位置 / 天气 / 时间工具 ---
from miletalk.environment.tools.navigation import (  # noqa: F401
    start_navigation,
    search_poi,
    search_poi_around,
    query_traffic,
    get_weather,
    get_system_status,
    get_current_location,
    ip_location,
    express_tracking,
    calculate_date,
    query_navigation_by_date,
    query_navigation_by_destination,
)

# --- 通讯与社交工具 ---
from miletalk.environment.tools.communication import (  # noqa: F401
    add_contact,
    make_phone_call,
    send_message,
    read_latest_message,
    order_takeout,
)


# ============================================================
# 工具集合（保持原始顺序）
# ============================================================

ALL_TOOLS = [
    # 车辆控制类
    car_control,
    control_seat,
    music_play,
    control_media,
    start_navigation,
    # 沙盒环境查询类
    search_poi,
    search_poi_around,
    query_traffic,
    get_weather,
    get_system_status,
    get_current_location,
    express_tracking,
    ip_location,
    # 时间导航类
    calculate_date,
    query_navigation_by_date,
    query_navigation_by_destination,
    # 通讯与社交类
    add_contact,
    make_phone_call,
    send_message,
    order_takeout,
    read_latest_message,
]

TOOL_MAP = {tool.name: tool for tool in ALL_TOOLS}


def get_all_tools() -> List:
    """获取所有可用工具"""
    return ALL_TOOLS


def get_tool_by_name(name: str):
    """根据名称获取工具"""
    return TOOL_MAP.get(name)

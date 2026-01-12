"""
Assistant 工具集 - 所有真实可执行的工具

工具分类：
1. vehicle_control - 车辆控制类（直接返回成功）
2. world_knowledge - 世界知识类（由 WorldKnowledgeAgent 生成返回值）
3. time_navigation - 时间导航类（使用现有实现）
"""

import re
import json
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from langchain_core.tools import tool

from miletalk.core.navigationtools import NavigationTools
from miletalk.core.time_utils import (
    parse_relative_weekday, 
    get_weekday_name
)


# ============================================================
# 全局状态管理
# ============================================================

# NavigationTools 实例引用（由 pipeline 注入）
_navigation_tools: Optional[NavigationTools] = None

# 当前时间引用（由 pipeline 注入）
_current_time: Optional[datetime] = None

# WorldKnowledgeAgent 实例（延迟初始化）
_world_knowledge_agent = None


def set_navigation_tools(nav_tools: NavigationTools) -> None:
    """注入 NavigationTools 实例"""
    global _navigation_tools
    _navigation_tools = nav_tools


def get_navigation_tools() -> Optional[NavigationTools]:
    """获取当前的 NavigationTools 实例"""
    return _navigation_tools


def set_current_time(current_time: datetime) -> None:
    """设置当前时间（用于时间计算和世界知识生成）"""
    global _current_time
    _current_time = current_time


def get_current_time() -> datetime:
    """获取当前时间"""
    return _current_time or datetime.now()


def _get_world_knowledge_agent():
    """延迟获取 WorldKnowledgeAgent 实例"""
    global _world_knowledge_agent
    if _world_knowledge_agent is None:
        from miletalk.agents.world_knowledge import get_world_knowledge_agent
        _world_knowledge_agent = get_world_knowledge_agent()
    return _world_knowledge_agent


# ============================================================
# 辅助函数
# ============================================================

def _parse_days_ago_or_later(text: str, reference_date: datetime) -> Optional[datetime]:
    """解析 "N天前" 或 "N天后" 格式的相对时间"""
    pattern_ago = r"(\d+)\s*天前"
    pattern_later = r"(\d+)\s*天后"
    
    match_ago = re.search(pattern_ago, text)
    if match_ago:
        days = int(match_ago.group(1))
        return reference_date - timedelta(days=days)
    
    match_later = re.search(pattern_later, text)
    if match_later:
        days = int(match_later.group(1))
        return reference_date + timedelta(days=days)
    
    return None


# ============================================================
# 1. 车辆控制类工具（直接返回成功）
# ============================================================

@tool
def car_control(domain: str, action: str, param: Optional[Dict] = None, zone: Optional[str] = None) -> str:
    """
    通用车辆控制工具，统一控制空调、车窗、天窗、车锁、儿童锁、车灯等。
    
    Args:
        domain: 车控部位，如 left_front_window, airconditioner, headlights 等
        action: 执行动作，如 open, close, turn_on, turn_off, set_temp 等
        param: 可选参数，如 {"temperature": 23}, {"percentage": 50} 等
        zone: 空调分区（仅空调使用），如 driver, all 等
    
    Returns:
        执行结果
    """
    result = {"success": True, "domain": domain, "action": action}
    if param:
        result["param"] = param
    if zone:
        result["zone"] = zone
    return json.dumps(result, ensure_ascii=False)


@tool
def control_seat(position: str, function: str, action: str, level: Optional[int] = None) -> str:
    """
    控制座椅功能，包括加热、通风、按摩。
    
    Args:
        position: 座椅位置，如 driver, passenger_front 等
        function: 功能类型，如 heat, ventilation, massage
        action: 动作，on 或 off
        level: 等级 (1-3)
    
    Returns:
        执行结果
    """
    result = {"success": True, "position": position, "function": function, "action": action}
    if level:
        result["level"] = level
    return json.dumps(result, ensure_ascii=False)


@tool
def music_play(singer: Optional[str] = None, song: Optional[List[str]] = None, playlist: Optional[str] = None) -> str:
    """
    播放音乐。可以指定歌手、歌曲或歌单。
    
    Args:
        singer: 歌手名称
        song: 歌曲列表
        playlist: 歌单名称
    
    Returns:
        执行结果
    """
    result = {"success": True, "action": "play"}
    if singer:
        result["singer"] = singer
    if song:
        result["song"] = song
    if playlist:
        result["playlist"] = playlist
    return json.dumps(result, ensure_ascii=False)


@tool
def control_media(action: str, volume: Optional[int] = None, source: Optional[str] = None) -> str:
    """
    控制多媒体系统，包括播放控制、音量调节、音源切换。
    
    Args:
        action: 操作类型，如 play, pause, volume_set 等
        volume: 音量值 (0-100)，action 为 volume_set 时使用
        source: 音源，如 bluetooth, usb, radio, online
    
    Returns:
        执行结果
    """
    result = {"success": True, "action": action}
    if volume is not None:
        result["volume"] = volume
    if source:
        result["source"] = source
    return json.dumps(result, ensure_ascii=False)


@tool
def start_navigation(destination: str, route_preference: Optional[str] = None) -> str:
    """
    启动导航到目的地。
    
    Args:
        destination: 目的地（地点名称或经纬度）
        route_preference: 路线偏好，如 fastest, shortest, avoid_highway, avoid_toll
    
    Returns:
        执行结果
    """
    result = {"success": True, "destination": destination, "status": "navigating"}
    if route_preference:
        result["route_preference"] = route_preference
    return json.dumps(result, ensure_ascii=False)


# ============================================================
# 2. 世界知识类工具（由 WorldKnowledgeAgent 生成返回值）
# ============================================================

@tool
def search_poi(keywords: str) -> str:
    """
    通过关键字搜索地点信息，获取地址和经纬度。
    
    Args:
        keywords: 地点关键字，如"北京大学"、"最近的加油站"
    
    Returns:
        地点信息（JSON格式），包含名称、地址、经纬度
    """
    agent = _get_world_knowledge_agent()
    result = agent.generate_result("search_poi", {"keywords": keywords}, get_current_time())
    return json.dumps(result, ensure_ascii=False)


@tool
def get_weather(location: Optional[str] = None, forecast_type: str = "current", days: Optional[int] = None) -> str:
    """
    查询天气信息，支持当前天气、未来预报。
    
    Args:
        location: 地区名称，如"北京"、"上海浦东"，不填则查当前位置
        forecast_type: 预报类型，current/daily/hourly
        days: 预报天数（daily类型时使用），最大7天
    
    Returns:
        天气信息（JSON格式）
    """
    args = {"forecast_type": forecast_type}
    if location:
        args["location"] = location
    if days:
        args["days"] = days
    
    agent = _get_world_knowledge_agent()
    result = agent.generate_result("get_weather", args, get_current_time())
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
    # 支持的状态项白名单
    SUPPORTED_ITEMS = {
        "airconditioner", "speed", "navigation_status", "fuel", "battery",
        "tire_pressure", "door_status", "window_status", "seat_status", "media_status"
    }
    
    # 过滤不支持的状态项
    valid_items = [item for item in items if item in SUPPORTED_ITEMS]
    invalid_items = [item for item in items if item not in SUPPORTED_ITEMS]
    
    if invalid_items:
        return json.dumps({
            "error": f"不支持查询以下状态项: {invalid_items}",
            "supported_items": list(SUPPORTED_ITEMS),
            "hint": "停车场车位状态请使用 search_poi 搜索或其他专门工具"
        }, ensure_ascii=False)
    
    if not valid_items:
        return json.dumps({"error": "请指定要查询的状态项"}, ensure_ascii=False)
    
    agent = _get_world_knowledge_agent()
    result = agent.generate_result("get_system_status", {"items": valid_items}, get_current_time())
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
    args = {"tracking_number": tracking_number}
    if carrier:
        args["carrier"] = carrier
    
    agent = _get_world_knowledge_agent()
    result = agent.generate_result("express_tracking", args, get_current_time())
    return json.dumps(result, ensure_ascii=False)


@tool
def get_current_location() -> str:
    """
    获取车辆当前位置信息。
    
    无需输入参数，直接返回车辆当前的地理位置。
    
    Returns:
        当前位置信息（JSON格式），包含地址、经纬度等
    """
    agent = _get_world_knowledge_agent()
    result = agent.generate_result("get_current_location", {}, get_current_time())
    return json.dumps(result, ensure_ascii=False)


@tool
def ip_location(ip: str) -> str:
    """
    根据 IP 地址查询地理位置。
    
    Args:
        ip: IP 地址
    
    Returns:
        地理位置信息（JSON格式）
    """
    agent = _get_world_knowledge_agent()
    result = agent.generate_result("ip_location", {"ip": ip}, get_current_time())
    return json.dumps(result, ensure_ascii=False)


# ============================================================
# 3. 时间导航类工具
# ============================================================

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
    try:
        ref_dt = datetime.strptime(reference_date, "%Y-%m-%d")
    except ValueError:
        return f"错误: 无效的参考日期格式 '{reference_date}'，请使用 YYYY-MM-DD 格式"
    
    # 1. 尝试解析 "N天前/后" 格式
    result = _parse_days_ago_or_later(time_expression, ref_dt)
    if result:
        weekday = get_weekday_name(result)
        return f"{result.strftime('%Y-%m-%d')}（{weekday}）"
    
    # 2. 尝试使用 time_utils 中的解析器（支持昨天、上周五等）
    parsed = parse_relative_weekday(time_expression, ref_dt)
    if parsed:
        target_date, _ = parsed
        weekday = get_weekday_name(target_date)
        return f"{target_date.strftime('%Y-%m-%d')}（{weekday}）"
    
    return f"无法解析时间表达: '{time_expression}'。支持的格式: N天前/后、昨天/前天/大前天、明天/后天/大后天、上周X/下周X/这周X"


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
    if _navigation_tools is None:
        return "错误: 导航工具未初始化，无法查询导航记录"
    
    try:
        target_dt = datetime.strptime(target_date, "%Y-%m-%d")
    except ValueError:
        return f"错误: 无效的日期格式 '{target_date}'，请使用 YYYY-MM-DD 格式"
    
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
    if _navigation_tools is None:
        return "错误: 导航工具未初始化，无法查询导航记录"
    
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


# ============================================================
# 工具集合
# ============================================================

# 所有可用工具
ALL_TOOLS = [
    # 车辆控制类
    car_control,
    control_seat,
    music_play,
    control_media,
    start_navigation,
    # 世界知识类
    search_poi,
    get_weather,
    get_system_status,
    get_current_location,
    express_tracking,
    ip_location,
    # 时间导航类
    calculate_date,
    query_navigation_by_date,
    query_navigation_by_destination,
]

# 工具名称到工具的映射
TOOL_MAP = {tool.name: tool for tool in ALL_TOOLS}


def get_all_tools() -> List:
    """获取所有可用工具"""
    return ALL_TOOLS


def get_tool_by_name(name: str):
    """根据名称获取工具"""
    return TOOL_MAP.get(name)

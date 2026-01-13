"""
Assistant 工具集 - 所有真实可执行的工具

工具分类：
1. vehicle_control - 车辆控制类（直接返回成功）
2. world_knowledge - 世界知识类（由 WorldKnowledgeAgent 生成返回值）
3. time_navigation - 时间导航类（使用现有实现）
4. communication - 通讯与社交类（电话、消息、拍照）
"""

import re
import json
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any, Literal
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


# 通讯录数据（延迟加载）
_contacts_data: Optional[Dict] = None
_contacts_file_path: Optional[Path] = None

def _get_contacts_file() -> Path:
    """获取通讯录文件路径"""
    global _contacts_file_path
    if _contacts_file_path is None:
        _contacts_file_path = Path(__file__).parent.parent.parent / "data" / "contacts.json"
    return _contacts_file_path

def _load_contacts() -> List[Dict]:
    """加载通讯录数据"""
    global _contacts_data
    if _contacts_data is None:
        contacts_file = _get_contacts_file()
        if contacts_file.exists():
            with open(contacts_file, 'r', encoding='utf-8') as f:
                _contacts_data = json.load(f)
        else:
            _contacts_data = {"contacts": []}
    return _contacts_data.get("contacts", [])

def _save_contacts() -> None:
    """保存通讯录数据到文件"""
    global _contacts_data
    if _contacts_data is not None:
        contacts_file = _get_contacts_file()
        with open(contacts_file, 'w', encoding='utf-8') as f:
            json.dump(_contacts_data, f, ensure_ascii=False, indent=2)

def _add_contact(
    name: str, 
    phone: Optional[str] = None, 
    wechat: Optional[str] = None,
    relationship: Optional[str] = None
) -> Dict:
    """添加联系人到通讯录"""
    global _contacts_data
    _load_contacts()  # 确保已加载
    
    import uuid
    new_contact = {
        "id": f"c{uuid.uuid4().hex[:8]}",
        "name": name,
    }
    if phone:
        new_contact["phone"] = phone
    if wechat:
        new_contact["wechat"] = wechat
    if relationship:
        new_contact["relationship"] = relationship
    
    _contacts_data["contacts"].append(new_contact)
    _save_contacts()
    return new_contact


def _find_contacts_by_name(name: str) -> List[Dict]:
    """根据名称查找联系人（支持模糊匹配）"""
    contacts = _load_contacts()
    matches = []
    name_lower = name.lower()
    for contact in contacts:
        # 精确匹配名称
        if contact["name"] == name:
            matches.append(contact)
        # 拼音匹配
        elif contact.get("pinyin", "").lower() == name_lower:
            matches.append(contact)
        # 关系匹配（如"老婆"、"爸爸"）
        elif contact.get("relationship", "") == name_lower:
            matches.append(contact)
    return matches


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
    通用车辆控制工具，控制车辆各种设备和功能。
    
    支持的 domain（车控部位）：
    - 车窗: left_front_window, right_front_window, left_rear_window, right_rear_window
    - 天窗: sunroof
    - 车门/锁: door_lock, child_lock
    - 车灯: headlights, fog_lights, interior_lights, hazard_lights
    - 空调: airconditioner
    - 后视镜: left_mirror, right_mirror
    - 雨刷: wipers
    - 安全辅助: radar_warning, lane_assist, auto_hold, parking_sensor
    - 驾驶模式: drive_mode (param: {"mode": "eco|sport|comfort|snow"})
    
    支持的 action（动作）：
    - 开关类: turn_on, turn_off, open, close, lock, unlock
    - 调节类: set_temp, set_level, adjust
    
    Args:
        domain: 车控部位（见上方列表）
        action: 执行动作（见上方列表）
        param: 可选参数，如 {"temperature": 23}, {"level": 3} 等
        zone: 空调分区（仅空调使用），如 driver, passenger, rear, all
    
    Returns:
        执行结果或错误提示
    """
    # 支持的 domain 白名单
    supported_domains = {
        # 车窗
        "left_front_window", "right_front_window", "left_rear_window", "right_rear_window",
        # 天窗
        "sunroof",
        # 车门/锁
        "door_lock", "child_lock",
        # 车灯
        "headlights", "fog_lights", "interior_lights", "hazard_lights",
        # 空调
        "airconditioner",
        # 后视镜
        "left_mirror", "right_mirror",
        # 雨刷
        "wipers",
        # 安全辅助
        "radar_warning", "lane_assist", "auto_hold", "parking_sensor",
        # 驾驶模式
        "drive_mode",
    }
    
    # 支持的 action 白名单
    supported_actions = {
        # 开关类
        "turn_on", "turn_off", "open", "close", "lock", "unlock",
        # 调节类
        "set_temp", "set_level", "adjust",
    }
    
    # 验证 domain
    if domain not in supported_domains:
        return json.dumps({
            "error": "不支持控制该设备",
            "unsupported_domain": domain,
            "suggestion": f"目前只支持控制：{', '.join(sorted(supported_domains))}"
        }, ensure_ascii=False)
    
    # 验证 action
    if action not in supported_actions:
        return json.dumps({
            "error": "不支持该操作",
            "unsupported_action": action,
            "suggestion": f"目前只支持的操作：{', '.join(sorted(supported_actions))}"
        }, ensure_ascii=False)
    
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
        position: 座椅位置 (driver, passenger_front, left_rear, right_rear)
        function: 功能类型 (heat, ventilation, massage)
        action: 动作 (on, off)
        level: 等级 (1-3)
    
    Returns:
        执行结果或错误提示
    """
    supported_positions = {"driver", "passenger_front", "left_rear", "right_rear"}
    supported_functions = {"heat", "ventilation", "massage"}
    supported_actions = {"on", "off"}
    
    if position not in supported_positions:
        return json.dumps({
            "error": "不支持该座椅位置",
            "unsupported_position": position,
            "suggestion": f"支持的座椅位置：{', '.join(sorted(supported_positions))}"
        }, ensure_ascii=False)
    
    if function not in supported_functions:
        return json.dumps({
            "error": "不支持该座椅功能",
            "unsupported_function": function,
            "suggestion": f"支持的功能：{', '.join(sorted(supported_functions))}"
        }, ensure_ascii=False)
    
    if action not in supported_actions:
        return json.dumps({
            "error": "不支持该操作",
            "unsupported_action": action,
            "suggestion": f"支持的操作：{', '.join(sorted(supported_actions))}"
        }, ensure_ascii=False)
    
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
        action: 操作类型 (play, pause, stop, next, previous, volume_set, volume_up, volume_down, mute, unmute, switch_source)
        volume: 音量值 (0-100)，action 为 volume_set 时使用
        source: 音源 (bluetooth, usb, radio, online)，action 为 switch_source 时使用
    
    Returns:
        执行结果或错误提示
    """
    supported_actions = {
        "play", "pause", "stop", "next", "previous",
        "volume_set", "volume_up", "volume_down", "mute", "unmute",
        "switch_source"
    }
    supported_sources = {"bluetooth", "usb", "radio", "online"}
    
    if action not in supported_actions:
        return json.dumps({
            "error": "不支持该媒体操作",
            "unsupported_action": action,
            "suggestion": f"支持的操作：{', '.join(sorted(supported_actions))}"
        }, ensure_ascii=False)
    
    if source and source not in supported_sources:
        return json.dumps({
            "error": "不支持该音源",
            "unsupported_source": source,
            "suggestion": f"支持的音源：{', '.join(sorted(supported_sources))}"
        }, ensure_ascii=False)
    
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
        forecast_type: 预报类型 (current, daily, hourly)
        days: 预报天数（daily类型时使用），最大7天
    
    Returns:
        天气信息（JSON格式）或错误提示
    """
    supported_forecast_types = {"current", "daily", "hourly"}
    
    if forecast_type not in supported_forecast_types:
        return json.dumps({
            "error": "不支持该预报类型",
            "unsupported_forecast_type": forecast_type,
            "suggestion": f"支持的预报类型：{', '.join(sorted(supported_forecast_types))}"
        }, ensure_ascii=False)
    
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
# 4. 通讯与社交类工具
# ============================================================

@tool
def add_contact(
    name: str, 
    phone: Optional[str] = None, 
    wechat: Optional[str] = None,
    relationship: Optional[str] = None
) -> str:
    """
    添加联系人到通讯录。
    
    当用户提供了新联系人信息时，使用此工具保存到通讯录。
    至少需要提供电话号码或微信号之一。
    
    Args:
        name: 联系人姓名，如"张伟"、"老婆"
        phone: 电话号码（用于打电话和发短信）
        wechat: 微信号（用于发微信，如果不填则用电话号码作为微信号）
        relationship: 关系描述（可选），如"同事"、"朋友"
    
    Returns:
        添加结果
    """
    if not phone and not wechat:
        return json.dumps({
            "success": False,
            "message": "请至少提供电话号码或微信号"
        }, ensure_ascii=False)
    
    # 检查是否已存在相同名称和号码的联系人
    existing = _find_contacts_by_name(name)
    for c in existing:
        if phone and c.get("phone") == phone:
            return json.dumps({
                "success": False,
                "message": f'通讯录中已存在"{name}"（电话：{phone}）'
            }, ensure_ascii=False)
        if wechat and c.get("wechat") == wechat:
            return json.dumps({
                "success": False,
                "message": f'通讯录中已存在"{name}"（微信：{wechat}）'
            }, ensure_ascii=False)
    
    # 添加新联系人
    new_contact = _add_contact(name, phone, wechat, relationship)
    
    # 构建提示信息
    info_parts = []
    if phone:
        info_parts.append(f"电话：{phone}")
    if wechat:
        info_parts.append(f"微信：{wechat}")
    info_str = "，".join(info_parts)
    
    return json.dumps({
        "success": True,
        "message": f'已将"{name}"添加到通讯录（{info_str}）',
        "contact": new_contact
    }, ensure_ascii=False)


@tool
def make_phone_call(
    contact_name: str, 
    phone_number: Optional[str] = None,
    contact_id: Optional[str] = None,
    save_to_contacts: bool = True
) -> str:
    """
    拨打电话。
    
    驾驶时的安全通话功能。
    - 如果通讯录中有该联系人，直接拨打
    - 如果有重名，需要用户确认
    - 如果通讯录中没有，需要用户提供电话号码
    
    Args:
        contact_name: 联系人姓名，如"老婆"、"张伟"、"爸爸"
        phone_number: 电话号码（当通讯录中没有该联系人时，由用户提供）
        contact_id: 联系人ID（当有重名时，用户确认后传入此参数）
        save_to_contacts: 是否将新号码保存到通讯录，默认 True
    
    Returns:
        拨打结果或需要用户提供信息的提示
    """
    # 如果提供了电话号码，直接拨打
    if phone_number:
        # 可选：保存到通讯录（电话号码同时作为微信号）
        if save_to_contacts:
            existing = _find_contacts_by_name(contact_name)
            if not any(c.get("phone") == phone_number for c in existing):
                _add_contact(contact_name, phone=phone_number, wechat=phone_number)
        
        return json.dumps({
            "success": True,
            "action": "calling",
            "contact": {
                "name": contact_name,
                "phone": phone_number,
            },
            "message": f"正在拨打 {contact_name}（{phone_number}）..."
        }, ensure_ascii=False)
    
    # 如果提供了 contact_id，直接拨打
    if contact_id:
        contacts = _load_contacts()
        contact = next((c for c in contacts if c["id"] == contact_id), None)
        if contact:
            return json.dumps({
                "success": True,
                "action": "calling",
                "contact": {
                    "name": contact["name"],
                    "phone": contact["phone"],
                    "relationship": contact.get("relationship", ""),
                },
                "message": f"正在拨打 {contact['name']} 的电话..."
            }, ensure_ascii=False)
        else:
            return json.dumps({"error": f"未找到ID为 {contact_id} 的联系人"}, ensure_ascii=False)
    
    # 查找联系人
    matches = _find_contacts_by_name(contact_name)
    
    if not matches:
        # 通讯录中没有，需要用户提供号码
        return json.dumps({
            "needs_phone_number": True,
            "contact_name": contact_name,
            "message": f'通讯录中没有"{contact_name}"的号码',
            "hint": "请询问用户电话号码，获取后再次调用时传入 phone_number 参数"
        }, ensure_ascii=False)
    
    if len(matches) == 1:
        # 只有一个匹配，直接拨打
        contact = matches[0]
        return json.dumps({
            "success": True,
            "action": "calling",
            "contact": {
                "name": contact["name"],
                "phone": contact["phone"],
                "relationship": contact.get("relationship", ""),
            },
            "message": f'正在拨打 {contact["name"]} 的电话...'
        }, ensure_ascii=False)
    
    # 有多个重名联系人，需要用户确认
    options = []
    for c in matches:
        option = {
            "id": c["id"],
            "name": c["name"],
            "phone": c["phone"][-4:],  # 只显示后4位
            "relationship": c.get("relationship", ""),
        }
        if c.get("note"):
            option["note"] = c["note"]
        options.append(option)
    
    return json.dumps({
        "needs_confirmation": True,
        "message": f'找到 {len(matches)} 个"{contact_name}"，请确认要拨打哪一个：',
        "options": options,
        "hint": "请告诉用户有多个重名联系人，让用户选择后再次调用时传入 contact_id"
    }, ensure_ascii=False)


@tool
def send_message(
    contact_name: str, 
    content: str, 
    app: Literal["wechat", "sms"] = "wechat",
    confirmed: bool = False,
    contact_id: Optional[str] = None,
    phone_number: Optional[str] = None
) -> str:
    """
    发送消息给联系人。
    
    驾驶时的安全消息发送功能。发送前需要向用户复述确认消息内容。
    - 如果通讯录中没有该联系人，需要用户提供电话号码
    - 发送前需要复述确认
    
    Args:
        contact_name: 联系人姓名
        content: 消息内容
        app: 发送渠道，"wechat"（微信）或"sms"（短信）
        confirmed: 是否已经过用户确认（首次调用为 False，复述后用户确认再调用时为 True）
        contact_id: 联系人ID（当有重名时使用）
        phone_number: 电话号码（当通讯录中没有该联系人时使用）
    
    Returns:
        发送结果或需要确认的提示
    """
    app_name = "微信" if app == "wechat" else "短信"
    
    # 如果提供了电话号码，使用该号码
    if phone_number:
        if not confirmed:
            return json.dumps({
                "needs_confirmation": True,
                "confirmation_type": "content_confirmation",
                "message": f'您要通过{app_name}发送给 {contact_name}（{phone_number}）："{content}"，确认发送吗？',
                "pending": {
                    "contact_name": contact_name,
                    "phone_number": phone_number,
                    "content": content,
                    "app": app
                },
                "hint": "请向用户复述消息内容，用户确认后再次调用并设置 confirmed=True"
            }, ensure_ascii=False)
        
        # 已确认，发送并保存联系人（电话号码同时作为微信号）
        existing = _find_contacts_by_name(contact_name)
        if not any(c.get("phone") == phone_number for c in existing):
            # 保存时电话号码同时作为微信号（手机号通常绑定微信）
            _add_contact(contact_name, phone=phone_number, wechat=phone_number)
        
        return json.dumps({
            "success": True,
            "action": "message_sent",
            "details": {
                "contact": contact_name,
                "phone": phone_number,
                "app": app_name,
                "content": content,
            },
            "message": f"已通过{app_name}发送给 {contact_name}"
        }, ensure_ascii=False)
    
    # 查找联系人
    if contact_id:
        contacts = _load_contacts()
        matches = [c for c in contacts if c["id"] == contact_id]
    else:
        matches = _find_contacts_by_name(contact_name)
    
    if not matches:
        # 通讯录中没有，需要用户提供号码
        return json.dumps({
            "needs_phone_number": True,
            "contact_name": contact_name,
            "content": content,
            "app": app,
            "message": f'通讯录中没有"{contact_name}"的号码',
            "hint": "请询问用户电话号码，获取后再次调用时传入 phone_number 参数"
        }, ensure_ascii=False)
    
    # 处理重名
    if len(matches) > 1 and not contact_id:
        options = []
        for c in matches:
            option = {
                "id": c["id"],
                "name": c["name"],
                "relationship": c.get("relationship", ""),
            }
            if c.get("note"):
                option["note"] = c["note"]
            options.append(option)
        
        return json.dumps({
            "needs_confirmation": True,
            "confirmation_type": "contact_selection",
            "message": f'找到 {len(matches)} 个"{contact_name}"，请确认要发给哪一个：',
            "options": options
        }, ensure_ascii=False)
    
    contact = matches[0]
    app_name = "微信" if app == "wechat" else "短信"
    
    # 首次调用，需要复述确认
    if not confirmed:
        return json.dumps({
            "needs_confirmation": True,
            "confirmation_type": "content_confirmation",
            "message": f'您要通过{app_name}发送给 {contact["name"]}："{content}"，确认发送吗？',
            "pending": {
                "contact_name": contact["name"],
                "contact_id": contact["id"],
                "content": content,
                "app": app
            },
            "hint": "请向用户复述消息内容，用户确认后再次调用并设置 confirmed=True"
        }, ensure_ascii=False)
    
    # 已确认，发送消息
    return json.dumps({
        "success": True,
        "action": "message_sent",
        "details": {
            "contact": contact["name"],
            "app": app_name,
            "content": content,
        },
        "message": f"已通过{app_name}发送给 {contact['name']}"
    }, ensure_ascii=False)


@tool
def read_latest_message() -> str:
    """
    播报未读消息。
    
    驾驶时安全地获取最新未读消息，直接播报给用户。
    无需参数，自动读取所有未读消息。
    
    Returns:
        未读消息内容，包含发送人、时间和内容
    """
    # 由 WorldKnowledgeAgent 生成模拟的未读消息
    agent = _get_world_knowledge_agent()
    result = agent.generate_result("read_latest_message", {}, get_current_time())
    return json.dumps(result, ensure_ascii=False)


@tool
def take_picture(purpose: str = "general") -> str:
    """
    使用车载摄像头拍照。
    
    用于识别周围环境，如停车位、地锁、路标等。
    
    Args:
        purpose: 拍照目的，描述要识别什么，如"识别前方地锁"、"查看停车位"、"识别路标"
    
    Returns:
        拍照结果和识别内容
    """
    # 由 WorldKnowledgeAgent 生成模拟的识别结果
    agent = _get_world_knowledge_agent()
    result = agent.generate_result("take_picture", {"purpose": purpose}, get_current_time())
    return json.dumps(result, ensure_ascii=False)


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
    # 通讯与社交类
    add_contact,
    make_phone_call,
    send_message,
    read_latest_message,
    take_picture,
]

# 工具名称到工具的映射
TOOL_MAP = {tool.name: tool for tool in ALL_TOOLS}


def get_all_tools() -> List:
    """获取所有可用工具"""
    return ALL_TOOLS


def get_tool_by_name(name: str):
    """根据名称获取工具"""
    return TOOL_MAP.get(name)

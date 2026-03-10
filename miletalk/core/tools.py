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
import ipaddress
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

# 场景上下文（由 pipeline 注入，供 WorldKnowledgeAgent 使用）
_user_city: str = "未知"
_scenario_description: str = ""

# 最近对话历史（由 assistant 注入，供需要对话上下文的工具使用）
_recent_conversation: str = ""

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


def set_world_context(user_city: str = "未知", scenario_description: str = "") -> None:
    """设置场景上下文（由 pipeline 在每个 session 开始时注入）"""
    global _user_city, _scenario_description
    _user_city = user_city or "未知"
    _scenario_description = scenario_description or ""


def set_recent_conversation(turns_or_text) -> None:
    """
    设置最近对话历史（取最近 2 轮，供路况等工具提供对话上下文）。
    
    接受 List[Turn] 或已格式化的 str。
    """
    global _recent_conversation
    if isinstance(turns_or_text, str):
        _recent_conversation = turns_or_text
        return
    if not turns_or_text:
        _recent_conversation = ""
        return
    recent = turns_or_text[-4:]
    lines = []
    for t in recent:
        speaker = "用户" if getattr(t, "speaker", "") == "user" else "助手"
        text = getattr(t, "text", "") or ""
        if text:
            lines.append(f"{speaker}: {text}")
    _recent_conversation = "\n".join(lines)


def _get_world_knowledge_agent():
    """延迟获取 WorldKnowledgeAgent 实例"""
    global _world_knowledge_agent
    if _world_knowledge_agent is None:
        from miletalk.evaluation.agents.world_knowledge import get_world_knowledge_agent
        _world_knowledge_agent = get_world_knowledge_agent()
    return _world_knowledge_agent


# 通讯录数据（延迟加载）
_contacts_data: Optional[Dict] = None
_contacts_file_path: Optional[Path] = None

def _get_contacts_file() -> Path:
    """获取通讯录文件路径"""
    global _contacts_file_path
    if _contacts_file_path is None:
        _contacts_file_path = Path(__file__).parent.parent.parent / "data" / "runtime" / "contacts.json"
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


def reset_contacts() -> None:
    """
    重置通讯录状态
    
    在新的 session 开始时调用，清空内存中的通讯录数据和文件。
    """
    global _contacts_data
    _contacts_data = None
    contacts_file = _get_contacts_file()
    if contacts_file.exists():
        contacts_file.unlink()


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


def _error_response(
    error: str,
    *,
    field: Optional[str] = None,
    value: Any = None,
    error_code: str = "INVALID_ARGUMENT",
    suggestion: Optional[str] = None,
    **extra: Any,
) -> str:
    """统一的参数校验错误返回"""
    payload: Dict[str, Any] = {
        "success": False,
        "error": error,
        "error_code": error_code,
    }
    if field is not None:
        payload["field"] = field
    if value is not None:
        payload["value"] = value
    if suggestion:
        payload["suggestion"] = suggestion
    payload.update(extra)
    return json.dumps(payload, ensure_ascii=False)


def _normalize_text(value: Optional[str]) -> str:
    return value.strip() if isinstance(value, str) else ""


def _validate_non_empty_string(value: Any, field: str, label: Optional[str] = None) -> Optional[str]:
    if not isinstance(value, str) or not value.strip():
        return _error_response(f"{label or field} 不能为空", field=field)
    return None


def _validate_integer_range(
    value: Any,
    field: str,
    min_value: int,
    max_value: int,
    *,
    label: Optional[str] = None,
) -> Optional[str]:
    if isinstance(value, bool) or not isinstance(value, int):
        return _error_response(
            f"{label or field} 必须是整数",
            field=field,
            value=value,
        )
    if value < min_value or value > max_value:
        return _error_response(
            f"{label or field} 超出允许范围",
            field=field,
            value=value,
            suggestion=f"请使用 {min_value}-{max_value} 之间的整数",
        )
    return None


def _validate_coordinate_string(location: Any, field: str = "location") -> Optional[str]:
    if not isinstance(location, str) or not location.strip():
        return _error_response("坐标不能为空", field=field)

    parts = location.split(",")
    if len(parts) != 2:
        return _error_response(
            "坐标格式无效",
            field=field,
            value=location,
            suggestion='请使用 "经度,纬度" 格式',
        )

    try:
        lng = float(parts[0].strip())
        lat = float(parts[1].strip())
    except ValueError:
        return _error_response(
            "坐标格式无效",
            field=field,
            value=location,
            suggestion='请使用 "经度,纬度" 格式',
        )

    if not (-180 <= lng <= 180 and -90 <= lat <= 90):
        return _error_response(
            "坐标超出有效范围",
            field=field,
            value=location,
        )
    return None


def _validate_phone_number(phone: Any, field: str = "phone") -> Optional[str]:
    if not isinstance(phone, str) or not re.fullmatch(r"1\d{10}", phone.strip()):
        return _error_response(
            "手机号格式无效",
            field=field,
            value=phone,
            suggestion="请使用 11 位中国大陆手机号",
        )
    return None


def _validate_wechat_id(wechat: Any, field: str = "wechat") -> Optional[str]:
    if not isinstance(wechat, str) or not wechat.strip():
        return _error_response("微信号不能为空", field=field)

    text = wechat.strip()
    if re.fullmatch(r"1\d{10}", text):
        return None
    if re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{5,31}", text):
        return None
    return _error_response(
        "微信号格式无效",
        field=field,
        value=wechat,
        suggestion="请使用合法微信号，或绑定手机号作为微信号",
    )


def _validate_ip_address(ip: Any, field: str = "ip") -> Optional[str]:
    if not isinstance(ip, str) or not ip.strip():
        return _error_response("IP 地址不能为空", field=field)
    try:
        ipaddress.ip_address(ip.strip())
    except ValueError:
        return _error_response(
            "IP 地址格式无效",
            field=field,
            value=ip,
        )
    return None


def _validate_string_list(
    values: Any,
    field: str,
    *,
    allow_empty: bool = False,
    max_items: Optional[int] = None,
) -> Optional[str]:
    if not isinstance(values, list):
        return _error_response(f"{field} 必须是字符串列表", field=field, value=values)
    if not allow_empty and not values:
        return _error_response(f"{field} 不能为空", field=field)
    if max_items is not None and len(values) > max_items:
        return _error_response(
            f"{field} 数量超出限制",
            field=field,
            value=len(values),
            suggestion=f"最多允许 {max_items} 项",
        )
    for item in values:
        if not isinstance(item, str) or not item.strip():
            return _error_response(
                f"{field} 中包含无效项",
                field=field,
                value=values,
            )
    return None


# ============================================================
# 1. 车辆控制类工具（直接返回成功）
# ============================================================

DOMAIN_ACTION_MAP: Dict[str, set] = {
    # 车窗: 开/关/开度调节
    "left_front_window":  {"open", "close", "set_level"},
    "right_front_window": {"open", "close", "set_level"},
    "left_rear_window":   {"open", "close", "set_level"},
    "right_rear_window":  {"open", "close", "set_level"},
    # 天窗: 开/关/开度调节
    "sunroof": {"open", "close", "set_level"},
    # 车门锁 & 儿童锁: 上锁/解锁
    "door_lock":  {"lock", "unlock"},
    "child_lock": {"lock", "unlock"},
    # 后备箱: 开/关
    "tailgate": {"open", "close"},
    "trunk": {"open", "close"},
    # 车灯: 开/关；大灯和氛围灯可调亮度
    "headlights":      {"turn_on", "turn_off", "set_level"},
    "fog_lights":      {"turn_on", "turn_off"},
    "interior_lights": {"turn_on", "turn_off", "set_level"},
    "hazard_lights":   {"turn_on", "turn_off"},
    # 空调: 开/关/温度/风量
    "airconditioner": {"turn_on", "turn_off", "set_temp", "set_level"},
    # 后视镜: 展开/折叠/角度调节
    "left_mirror":  {"open", "close", "adjust"},
    "right_mirror": {"open", "close", "adjust"},
    # 雨刷: 开/关/速度调节
    "wipers": {"turn_on", "turn_off", "set_level"},
    # 安全辅助: 开/关
    "radar_warning": {"turn_on", "turn_off"},
    "lane_assist":   {"turn_on", "turn_off"},
    "auto_hold":     {"turn_on", "turn_off"},
    "parking_sensor": {"turn_on", "turn_off"},
    # 驾驶模式: 切换
    "drive_mode": {"adjust"},
}


@tool
def car_control(domain: str, action: str, param: Optional[Dict] = None, zone: Optional[str] = None) -> str:
    """
    通用车辆控制工具，控制车辆各种设备和功能。

    每个 domain 只能搭配特定的 action 使用，对应关系如下：

    - 车窗 (left_front_window, right_front_window, left_rear_window, right_rear_window):
      open | close | set_level (param: {"level": 1-100} 开度百分比)
    - 天窗 (sunroof):
      open | close | set_level (param: {"level": 1-100} 开度百分比)
    - 车门锁 (door_lock):
      lock | unlock
    - 儿童锁 (child_lock):
      lock | unlock
    - 大灯 (headlights) / 氛围灯 (interior_lights):
      turn_on | turn_off | set_level (param: {"level": 1-5} 亮度)
    - 雾灯 (fog_lights) / 双闪 (hazard_lights):
      turn_on | turn_off
    - 空调 (airconditioner):
      turn_on | turn_off | set_temp (param: {"temperature": 16-32}) | set_level (param: {"level": 1-7} 风量)
      zone 参数仅空调可用: driver | passenger | rear | all
    - 后视镜 (left_mirror, right_mirror):
      open (展开) | close (折叠) | adjust (param: {"direction": "up|down|left|right"})
    - 雨刷 (wipers):
      turn_on | turn_off | set_level (param: {"level": 1-3} 速度)
    - 安全辅助 (radar_warning, lane_assist, auto_hold, parking_sensor):
      turn_on | turn_off
    - 驾驶模式 (drive_mode):
      adjust (param: {"mode": "eco|sport|comfort|snow"})

    Args:
        domain: 车控部位（必须是上方列出的值之一）
        action: 执行动作（必须是该 domain 对应的合法 action）
        param: 可选参数，取决于具体 domain+action 组合（见上方说明）
        zone: 空调分区（仅 domain=airconditioner 时有效）

    Returns:
        执行结果或错误提示
    """
    domain = _normalize_text(domain)
    action = _normalize_text(action)
    zone = _normalize_text(zone) or None

    err = _validate_non_empty_string(domain, "domain")
    if err:
        return err
    err = _validate_non_empty_string(action, "action")
    if err:
        return err

    if domain not in DOMAIN_ACTION_MAP:
        return json.dumps({
            "error": "不支持控制该设备",
            "unsupported_domain": domain,
            "supported_domains": sorted(DOMAIN_ACTION_MAP.keys()),
        }, ensure_ascii=False)

    valid_actions = DOMAIN_ACTION_MAP[domain]
    if action not in valid_actions:
        return json.dumps({
            "error": f"设备 '{domain}' 不支持操作 '{action}'",
            "domain": domain,
            "invalid_action": action,
            "valid_actions_for_this_domain": sorted(valid_actions),
        }, ensure_ascii=False)

    if action == "set_temp":
        if not isinstance(param, dict):
            return _error_response("设置温度时必须提供 param", field="param")
        err = _validate_integer_range(
            param.get("temperature"),
            "param.temperature",
            16,
            32,
            label="温度",
        )
        if err:
            return err

    if action == "set_level":
        if not isinstance(param, dict):
            return _error_response("设置档位时必须提供 param", field="param")
        level = param.get("level")
        if domain in {"left_front_window", "right_front_window", "left_rear_window", "right_rear_window", "sunroof"}:
            err = _validate_integer_range(level, "param.level", 1, 100, label="开度")
        elif domain in {"headlights", "interior_lights"}:
            err = _validate_integer_range(level, "param.level", 1, 5, label="亮度等级")
        elif domain == "wipers":
            err = _validate_integer_range(level, "param.level", 1, 3, label="雨刷档位")
        elif domain == "airconditioner":
            err = _validate_integer_range(level, "param.level", 1, 7, label="风量档位")
        else:
            err = None
        if err:
            return err

    if action == "adjust" and domain in {"left_mirror", "right_mirror"}:
        if not isinstance(param, dict):
            return _error_response("调整后视镜时必须提供 param", field="param")
        direction = _normalize_text(param.get("direction"))
        if direction not in {"up", "down", "left", "right"}:
            return _error_response(
                "后视镜调节方向无效",
                field="param.direction",
                value=param.get("direction"),
                suggestion="请使用 up/down/left/right",
            )

    if action == "adjust" and domain == "drive_mode":
        if not isinstance(param, dict):
            return _error_response("切换驾驶模式时必须提供 param", field="param")
        mode = _normalize_text(param.get("mode"))
        if mode not in {"eco", "sport", "comfort", "snow"}:
            return _error_response(
                "驾驶模式无效",
                field="param.mode",
                value=param.get("mode"),
                suggestion="请使用 eco/sport/comfort/snow",
            )

    if zone and domain != "airconditioner":
        return json.dumps({
            "error": "zone 参数仅在 domain='airconditioner' 时可用",
            "domain": domain,
            "invalid_param": "zone",
        }, ensure_ascii=False)
    if zone and zone not in {"driver", "passenger", "rear", "all"}:
        return _error_response(
            "空调分区无效",
            field="zone",
            value=zone,
            suggestion="请使用 driver/passenger/rear/all",
        )

    result = {"success": True, "domain": domain, "action": action}
    if param:
        result["param"] = param
    if zone:
        result["zone"] = zone
    return json.dumps(result, ensure_ascii=False)


@tool
def control_seat(
    position: str,
    function: str,
    action: str,
    level: Optional[int] = None,
    preset: Optional[str] = None,
) -> str:
    """
    控制座椅功能，包括加热、通风、按摩和姿态预设。
    
    Args:
        position: 座椅位置 (driver, passenger_front, left_rear, right_rear)
        function: 功能类型 (heat, ventilation, massage, position)
        action: 动作
            - heat / ventilation / massage: on, off
            - position: set_preset
        level: 等级 (1-3)
        preset: 姿态预设（仅 function=position 时可用），支持 upright / relax / flat
    
    Returns:
        执行结果或错误提示
    """
    position = _normalize_text(position)
    function = _normalize_text(function)
    action = _normalize_text(action)
    preset = _normalize_text(preset) or None

    supported_positions = {"driver", "passenger_front", "left_rear", "right_rear"}
    supported_functions = {"heat", "ventilation", "massage", "position"}
    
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
    
    if function == "position":
        if action != "set_preset":
            return _error_response(
                "座椅姿态仅支持 set_preset 操作",
                field="action",
                value=action,
                suggestion="请使用 set_preset",
            )
        if level is not None:
            return _error_response(
                "姿态预设不支持 level 参数",
                field="level",
                value=level,
            )
        if preset not in {"upright", "relax", "flat"}:
            return _error_response(
                "座椅姿态预设无效",
                field="preset",
                value=preset,
                suggestion="请使用 upright/relax/flat",
            )
        result = {
            "success": True,
            "position": position,
            "function": function,
            "action": action,
            "preset": preset,
        }
        return json.dumps(result, ensure_ascii=False)

    supported_actions = {"on", "off"}
    if action not in supported_actions:
        return json.dumps({
            "error": "不支持该操作",
            "unsupported_action": action,
            "suggestion": f"支持的操作：{', '.join(sorted(supported_actions))}"
        }, ensure_ascii=False)

    if level is not None:
        err = _validate_integer_range(level, "level", 1, 3, label="座椅档位")
        if err:
            return err
    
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
    singer = _normalize_text(singer) or None
    playlist = _normalize_text(playlist) or None

    if song is not None:
        err = _validate_string_list(song, "song")
        if err:
            return err

    if not singer and not song and not playlist:
        return _error_response(
            "播放音乐时至少需要提供歌手、歌曲或歌单之一",
            field="singer|song|playlist",
        )

    result = {"success": True, "action": "play"}
    if singer:
        result["singer"] = singer
    if song:
        result["song"] = song
    if playlist:
        result["playlist"] = playlist
    return json.dumps(result, ensure_ascii=False)


@tool
def control_media(
    action: str,
    volume: Optional[int] = None,
    source: Optional[str] = None,
    content: Optional[str] = None,
) -> str:
    """
    控制多媒体系统，包括播放控制、音量调节、音源切换，以及蓝牙和播客相关操作。
    
    Args:
        action: 操作类型
            - 基础媒体：play, pause, stop, next, previous
            - 音量控制：volume_set, volume_up, volume_down, mute, unmute
            - 音源切换：switch_source
            - 蓝牙控制：bluetooth_on, bluetooth_off
        volume: 音量值 (0-100)，action 为 volume_set 时使用
        source: 音源 (bluetooth, usb, radio, online, podcast)，action 为 switch_source 或播客播放时使用
        content: 媒体内容名称。当前主要用于 `source=podcast` 时指定播客名称
    
    Returns:
        执行结果或错误提示
    """
    action = _normalize_text(action)
    source = _normalize_text(source) or None
    content = _normalize_text(content) or None

    supported_actions = {
        "play", "pause", "stop", "next", "previous",
        "volume_set", "volume_up", "volume_down", "mute", "unmute",
        "switch_source", "bluetooth_on", "bluetooth_off"
    }
    supported_sources = {"bluetooth", "usb", "radio", "online", "podcast"}
    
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

    if action == "volume_set":
        if volume is None:
            return _error_response("设置音量时必须提供 volume", field="volume")
        err = _validate_integer_range(volume, "volume", 0, 100, label="音量")
        if err:
            return err

    if action in {"volume_up", "volume_down"} and volume is not None:
        err = _validate_integer_range(volume, "volume", 1, 100, label="音量变化值")
        if err:
            return err

    if action == "switch_source" and not source:
        return _error_response("切换音源时必须提供 source", field="source")

    if source == "podcast" and action == "play" and not content:
        return _error_response(
            "播放播客时必须提供 content",
            field="content",
            suggestion="请提供播客名称或节目标题",
        )
    
    result = {"success": True, "action": action}
    if volume is not None:
        result["volume"] = volume
    if source:
        result["source"] = source
    if content:
        result["content"] = content
    return json.dumps(result, ensure_ascii=False)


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

    from miletalk.core.amap_client import (
        get_amap_client,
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
        client = get_amap_client()
        
        # 获取当前位置作为起点
        origin = None
        if is_navigation_initialized():
            current_loc = get_simulated_location()
            if current_loc and current_loc.coordinates:
                origin = f"{current_loc.coordinates[0]},{current_loc.coordinates[1]}"
        
        # 1. 搜索目的地获取经纬度
        pois = client.search_poi(keywords=destination, offset=1)
        if not pois:
            return json.dumps({
                "success": False,
                "error": f"未找到目的地: {destination}",
                "suggestion": "请尝试更具体的地点名称"
            }, ensure_ascii=False)
        
        dest_poi = pois[0]
        if not dest_poi.location:
            return json.dumps({
                "success": False,
                "error": f"目的地无坐标信息: {destination}",
                "suggestion": "请尝试其他地点名称"
            }, ensure_ascii=False)
        
        dest_location = f"{dest_poi.location[0]},{dest_poi.location[1]}"
        
        # 2. 解析途经点名称为坐标
        waypoint_coords: List[str] = []
        waypoints_resolved: List[Dict[str, Any]] = []
        if waypoints:
            for wp_name in waypoints[:16]:
                wp_pois = client.search_poi(keywords=wp_name, offset=1)
                if wp_pois and wp_pois[0].location:
                    wp = wp_pois[0]
                    coord = f"{wp.location[0]},{wp.location[1]}"
                    waypoint_coords.append(coord)
                    waypoints_resolved.append({
                        "name": wp.name,
                        "address": wp.address,
                        "location": coord,
                    })
        
        # 3. 确定路线策略
        strategy = PREFERENCE_TO_STRATEGY.get(route_preference, 32)
        
        # 4. 规划路线（需要起点）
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
        
        # 无起点或路线规划失败：返回目的地信息（无路线详情）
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


# ============================================================
# 2. 世界知识类工具
# ============================================================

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
    city = _normalize_text(city) or _user_city

    err = _validate_non_empty_string(keywords, "keywords")
    if err:
        return err
    err = _validate_integer_range(limit, "limit", 1, 25, label="返回数量")
    if err:
        return err

    from miletalk.core.amap_client import get_amap_client, is_amap_available
    
    # 如果没有 API Key，返回空结果
    if not is_amap_available():
        return json.dumps({
            "success": True,
            "results": [],
            "message": "POI 搜索服务暂不可用"
        }, ensure_ascii=False)
    
    try:
        client = get_amap_client()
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
        # API 调用失败，返回空结果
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

    from miletalk.core.amap_client import get_amap_client, is_amap_available
    
    # 如果没有 API Key，返回空结果
    if not is_amap_available():
        return json.dumps({
            "success": True,
            "results": [],
            "message": "周边搜索服务暂不可用"
        }, ensure_ascii=False)
    
    try:
        client = get_amap_client()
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
        # API 调用失败，返回空结果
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
        args["city"] = city or _user_city
    if location:
        args["location"] = location
    if radius != 1000:
        args["radius"] = radius

    agent = _get_world_knowledge_agent()
    result = agent.generate_result(
        "query_traffic", args, get_current_time(),
        user_city=_user_city, scenario_description=_scenario_description,
        conversation_history=_recent_conversation,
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
        user_city=_user_city, scenario_description=_scenario_description,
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

    # 支持的状态项白名单
    SUPPORTED_ITEMS = {
        "airconditioner", "speed", "navigation_status", "fuel", "battery",
        "tire_pressure", "door_status", "window_status", "seat_status", "media_status"
    }
    
    # 过滤不支持的状态项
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
    
    agent = _get_world_knowledge_agent()
    result = agent.generate_result(
        "get_system_status", {"items": valid_items}, get_current_time(),
        user_city=_user_city, scenario_description=_scenario_description,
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
        user_city=_user_city, scenario_description=_scenario_description,
    )
    return json.dumps(result, ensure_ascii=False)


@tool
def get_current_location() -> str:
    """
    获取车辆当前位置信息。
    
    无需输入参数，直接返回车辆当前的地理位置。
    
    Returns:
        当前位置信息（JSON格式），包含地址、经纬度等
    """
    # 首先尝试从位置状态管理器获取（基于导航模拟）
    from miletalk.core.amap_client import (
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
    
    # 导航未初始化，返回默认位置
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
        user_city=_user_city, scenario_description=_scenario_description,
    )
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
    name = _normalize_text(name)
    relationship = _normalize_text(relationship) or None

    err = _validate_non_empty_string(name, "name", "联系人姓名")
    if err:
        return err

    if not phone and not wechat:
        return json.dumps({
            "success": False,
            "message": "请至少提供电话号码或微信号"
        }, ensure_ascii=False)

    if phone:
        err = _validate_phone_number(phone, "phone")
        if err:
            return err
        phone = phone.strip()
    if wechat:
        err = _validate_wechat_id(wechat, "wechat")
        if err:
            return err
        wechat = wechat.strip()
    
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
    contact_name = _normalize_text(contact_name)
    contact_id = _normalize_text(contact_id) or None

    err = _validate_non_empty_string(contact_name, "contact_name", "联系人姓名")
    if err:
        return err
    if phone_number:
        err = _validate_phone_number(phone_number, "phone_number")
        if err:
            return err
        phone_number = phone_number.strip()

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
            return _error_response(
                "未找到对应联系人",
                field="contact_id",
                value=contact_id,
                error_code="NOT_FOUND",
            )
    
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
    contact_name = _normalize_text(contact_name)
    content = _normalize_text(content)
    contact_id = _normalize_text(contact_id) or None

    err = _validate_non_empty_string(contact_name, "contact_name", "联系人姓名")
    if err:
        return err
    err = _validate_non_empty_string(content, "content", "消息内容")
    if err:
        return err
    if app not in {"wechat", "sms"}:
        return _error_response(
            "消息渠道无效",
            field="app",
            value=app,
            suggestion="请使用 wechat 或 sms",
        )
    if phone_number:
        err = _validate_phone_number(phone_number, "phone_number")
        if err:
            return err
        phone_number = phone_number.strip()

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
    result = agent.generate_result(
        "read_latest_message", {}, get_current_time(),
        user_city=_user_city, scenario_description=_scenario_description,
    )
    return json.dumps(result, ensure_ascii=False)


@tool
def order_takeout(
    item_name: str,
    quantity: int = 1,
    merchant: Optional[str] = None,
    options: Optional[Dict[str, Any]] = None,
    delivery_address: Optional[str] = None,
    scheduled_time: Optional[str] = None,
    provider: str = "meituan",
) -> str:
    """
    创建虚拟外卖下单请求。

    当前用于 benchmark 中的饮品/奶茶偏好执行，默认 provider 为美团。
    该工具不接入真实平台，只返回结构化的虚拟下单结果，便于评估动作执行链路。

    Args:
        item_name: 商品名称，如"黑糖珍珠奶茶"
        quantity: 数量，默认 1
        merchant: 商家名称（可选）
        options: 商品选项，如甜度、冰度、加料等
        delivery_address: 配送地址（可选）
        scheduled_time: 预约送达时间（可选）
        provider: 平台提供方，当前仅支持 meituan

    Returns:
        虚拟下单结果（JSON格式）
    """
    item_name = _normalize_text(item_name)
    merchant = _normalize_text(merchant) or None
    delivery_address = _normalize_text(delivery_address) or None
    scheduled_time = _normalize_text(scheduled_time) or None
    provider = _normalize_text(provider) or "meituan"

    err = _validate_non_empty_string(item_name, "item_name", "商品名称")
    if err:
        return err
    err = _validate_integer_range(quantity, "quantity", 1, 20, label="商品数量")
    if err:
        return err
    if merchant is not None and not merchant:
        return _error_response("商家名称不能为空", field="merchant")
    if delivery_address is not None and not delivery_address:
        return _error_response("配送地址不能为空", field="delivery_address")
    if scheduled_time is not None and not scheduled_time:
        return _error_response("预约时间不能为空", field="scheduled_time")
    if options is not None and not isinstance(options, dict):
        return _error_response(
            "options 必须是对象字典",
            field="options",
            value=options,
        )
    if provider != "meituan":
        return _error_response(
            "当前仅支持 meituan 作为 provider",
            field="provider",
            value=provider,
        )

    order_id = f"virtual_{get_current_time().strftime('%Y%m%d%H%M%S')}"
    order_payload: Dict[str, Any] = {
        "order_id": order_id,
        "provider": provider,
        "item_name": item_name,
        "quantity": quantity,
        "status": "created",
    }
    if merchant:
        order_payload["merchant"] = merchant
    if options:
        order_payload["options"] = options
    if delivery_address:
        order_payload["delivery_address"] = delivery_address
    if scheduled_time:
        order_payload["scheduled_time"] = scheduled_time

    return json.dumps({
        "success": True,
        "action": "order_created",
        "provider": provider,
        "mode": "virtual",
        "order": order_payload,
        "message": f"已创建虚拟外卖订单：{item_name}",
    }, ensure_ascii=False)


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
    err = _validate_non_empty_string(purpose, "purpose", "拍照目的")
    if err:
        return err
    purpose = purpose.strip()

    # 由 WorldKnowledgeAgent 生成模拟的识别结果
    agent = _get_world_knowledge_agent()
    result = agent.generate_result(
        "take_picture", {"purpose": purpose}, get_current_time(),
        user_city=_user_city, scenario_description=_scenario_description,
    )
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

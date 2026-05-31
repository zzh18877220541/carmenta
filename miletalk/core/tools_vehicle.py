"""
tools 子模块 — 车辆控制类工具
"""

import json
from typing import Optional, List, Dict
from langchain_core.tools import tool

from miletalk.core.tools_runtime import (
    _normalize_text,
    _error_response,
    _validate_non_empty_string,
    _validate_integer_range,
    _validate_string_list,
    get_vehicle_state,
)


DOMAIN_ACTION_MAP: Dict[str, set] = {
    "left_front_window":  {"open", "close", "set_level"},
    "right_front_window": {"open", "close", "set_level"},
    "left_rear_window":   {"open", "close", "set_level"},
    "right_rear_window":  {"open", "close", "set_level"},
    "sunroof": {"open", "close", "set_level"},
    "door_lock":  {"lock", "unlock"},
    "child_lock": {"lock", "unlock"},
    "tailgate": {"open", "close"},
    "trunk": {"open", "close"},
    "headlights":      {"turn_on", "turn_off", "set_level"},
    "fog_lights":      {"turn_on", "turn_off"},
    "interior_lights": {"turn_on", "turn_off", "set_level"},
    "hazard_lights":   {"turn_on", "turn_off"},
    "airconditioner": {"turn_on", "turn_off", "set_temp", "set_level"},
    "left_mirror":  {"open", "close", "adjust"},
    "right_mirror": {"open", "close", "adjust"},
    "wipers": {"turn_on", "turn_off", "set_level"},
    "radar_warning": {"turn_on", "turn_off"},
    "lane_assist":   {"turn_on", "turn_off"},
    "auto_hold":     {"turn_on", "turn_off"},
    "parking_sensor": {"turn_on", "turn_off"},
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
    get_vehicle_state().apply_car_control(
        domain=domain,
        action=action,
        param=param,
        zone=zone,
    )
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
        get_vehicle_state().apply_seat_control(
            position=position,
            function=function,
            action=action,
            preset=preset,
        )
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
    get_vehicle_state().apply_seat_control(
        position=position,
        function=function,
        action=action,
        level=level,
    )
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
    get_vehicle_state().apply_music_play(
        singer=singer,
        song=song,
        playlist=playlist,
    )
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
    get_vehicle_state().apply_media_control(
        action=action,
        volume=volume,
        source=source,
        content=content,
    )
    return json.dumps(result, ensure_ascii=False)

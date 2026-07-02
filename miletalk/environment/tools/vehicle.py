"""
tools 子模块 — 车辆控制类工具
"""

import json
from typing import Optional, List, Dict
from langchain_core.tools import tool

from miletalk.environment.tools.context import (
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
    General vehicle control tool for controlling various devices and functions.

    Each domain can only be combined with specific actions:

    - Windows (left_front_window, right_front_window, left_rear_window, right_rear_window):
      open | close | set_level (param: {"level": 1-100} opening percentage)
    - Sunroof (sunroof):
      open | close | set_level (param: {"level": 1-100} opening percentage)
    - Door lock (door_lock):
      lock | unlock
    - Child lock (child_lock):
      lock | unlock
    - Headlights (headlights) / Ambient lights (interior_lights):
      turn_on | turn_off | set_level (param: {"level": 1-5} brightness)
    - Fog lights (fog_lights) / Hazard lights (hazard_lights):
      turn_on | turn_off
    - Air conditioning (airconditioner):
      turn_on | turn_off | set_temp (param: {"temperature": 16-32}) | set_level (param: {"level": 1-7} fan speed)
      zone parameter only for AC: driver | passenger | rear | all
    - Mirrors (left_mirror, right_mirror):
      open (unfold) | close (fold) | adjust (param: {"direction": "up|down|left|right"})
    - Wipers (wipers):
      turn_on | turn_off | set_level (param: {"level": 1-3} speed)
    - Safety assist (radar_warning, lane_assist, auto_hold, parking_sensor):
      turn_on | turn_off
    - Drive mode (drive_mode):
      adjust (param: {"mode": "eco|sport|comfort|snow"})

    Args:
        domain: Vehicle control component (must be one of the values listed above)
        action: Action to execute (must be a valid action for this domain)
        param: Optional parameters depending on domain+action combination (see above)
        zone: AC zone (only valid when domain=airconditioner)

    Returns:
        Execution result or error message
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
            "error": "Unsupported device",
            "unsupported_domain": domain,
            "supported_domains": sorted(DOMAIN_ACTION_MAP.keys()),
        }, ensure_ascii=False)

    valid_actions = DOMAIN_ACTION_MAP[domain]
    if action not in valid_actions:
        return json.dumps({
            "error": f"Device '{domain}' does not support action '{action}'",
            "domain": domain,
            "invalid_action": action,
            "valid_actions_for_this_domain": sorted(valid_actions),
        }, ensure_ascii=False)

    if action == "set_temp":
        if not isinstance(param, dict):
            return _error_response("param is required when setting temperature", field="param")
        err = _validate_integer_range(
            param.get("temperature"),
            "param.temperature",
            16,
            32,
            label="temperature",
        )
        if err:
            return err

    if action == "set_level":
        if not isinstance(param, dict):
            return _error_response("param is required when setting level", field="param")
        level = param.get("level")
        if domain in {"left_front_window", "right_front_window", "left_rear_window", "right_rear_window", "sunroof"}:
            err = _validate_integer_range(level, "param.level", 1, 100, label="opening")
        elif domain in {"headlights", "interior_lights"}:
            err = _validate_integer_range(level, "param.level", 1, 5, label="brightness level")
        elif domain == "wipers":
            err = _validate_integer_range(level, "param.level", 1, 3, label="wiper speed")
        elif domain == "airconditioner":
            err = _validate_integer_range(level, "param.level", 1, 7, label="fan speed level")
        else:
            err = None
        if err:
            return err

    if action == "adjust" and domain in {"left_mirror", "right_mirror"}:
        if not isinstance(param, dict):
            return _error_response("param is required when adjusting mirror", field="param")
        direction = _normalize_text(param.get("direction"))
        if direction not in {"up", "down", "left", "right"}:
            return _error_response(
                "Invalid mirror adjustment direction",
                field="param.direction",
                value=param.get("direction"),
                suggestion="Use up/down/left/right",
            )

    if action == "adjust" and domain == "drive_mode":
        if not isinstance(param, dict):
            return _error_response("param is required when switching drive mode", field="param")
        mode = _normalize_text(param.get("mode"))
        if mode not in {"eco", "sport", "comfort", "snow"}:
            return _error_response(
                "Invalid drive mode",
                field="param.mode",
                value=param.get("mode"),
                suggestion="Use eco/sport/comfort/snow",
            )

    if zone and domain != "airconditioner":
        return json.dumps({
            "error": "The zone parameter is only valid when domain='airconditioner'",
            "domain": domain,
            "invalid_param": "zone",
        }, ensure_ascii=False)
    if zone and zone not in {"driver", "passenger", "rear", "all"}:
        return _error_response(
            "Invalid AC zone",
            field="zone",
            value=zone,
            suggestion="Use driver/passenger/rear/all",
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
    Control seat functions including heating, ventilation, massage, and position presets.

    Args:
        position: Seat position (driver, passenger_front, left_rear, right_rear)
        function: Function type (heat, ventilation, massage, position)
        action: Action
            - heat / ventilation / massage: on, off
            - position: set_preset
        level: Level (1-3)
        preset: Position preset (only for function=position): upright / relax / flat

    Returns:
        Execution result or error message
    """
    position = _normalize_text(position)
    function = _normalize_text(function)
    action = _normalize_text(action)
    preset = _normalize_text(preset) or None

    supported_positions = {"driver", "passenger_front", "left_rear", "right_rear"}
    supported_functions = {"heat", "ventilation", "massage", "position"}

    if position not in supported_positions:
        return json.dumps({
            "error": "Unsupported seat position",
            "unsupported_position": position,
            "suggestion": f"Supported positions: {', '.join(sorted(supported_positions))}"
        }, ensure_ascii=False)

    if function not in supported_functions:
        return json.dumps({
            "error": "Unsupported seat function",
            "unsupported_function": function,
            "suggestion": f"Supported functions: {', '.join(sorted(supported_functions))}"
        }, ensure_ascii=False)

    if function == "position":
        if action != "set_preset":
            return _error_response(
                "Seat position only supports set_preset action",
                field="action",
                value=action,
                suggestion="Use set_preset",
            )
        if level is not None:
            return _error_response(
                "Position preset does not support the level parameter",
                field="level",
                value=level,
            )
        if preset not in {"upright", "relax", "flat"}:
            return _error_response(
                "Invalid seat position preset",
                field="preset",
                value=preset,
                suggestion="Use upright/relax/flat",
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
            "error": "Unsupported action",
            "unsupported_action": action,
            "suggestion": f"Supported actions: {', '.join(sorted(supported_actions))}"
        }, ensure_ascii=False)

    if level is not None:
        err = _validate_integer_range(level, "level", 1, 3, label="seat level")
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
    Play music. You can specify the artist, songs, or playlist.

    Args:
        singer: Artist name
        song: List of songs
        playlist: Playlist name

    Returns:
        Execution result
    """
    singer = _normalize_text(singer) or None
    playlist = _normalize_text(playlist) or None

    if song is not None:
        err = _validate_string_list(song, "song")
        if err:
            return err

    if not singer and not song and not playlist:
        return _error_response(
            "At least one of singer, song, or playlist must be provided",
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
    Control the multimedia system, including playback, volume, source switching, and Bluetooth/podcast operations.

    Args:
        action: Action type
            - Basic media: play, pause, stop, next, previous
            - Volume control: volume_set, volume_up, volume_down, mute, unmute
            - Source switch: switch_source
            - Bluetooth: bluetooth_on, bluetooth_off
        volume: Volume value (0-100), used when action is volume_set
        source: Audio source (bluetooth, usb, radio, online, podcast), used for switch_source or podcast playback
        content: Media content name. Mainly used for `source=podcast` to specify the podcast name

    Returns:
        Execution result or error message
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
            "error": "Unsupported media action",
            "unsupported_action": action,
            "suggestion": f"Supported actions: {', '.join(sorted(supported_actions))}"
        }, ensure_ascii=False)

    if source and source not in supported_sources:
        return json.dumps({
            "error": "Unsupported audio source",
            "unsupported_source": source,
            "suggestion": f"Supported sources: {', '.join(sorted(supported_sources))}"
        }, ensure_ascii=False)

    if action == "volume_set":
        if volume is None:
            return _error_response("volume is required when setting volume", field="volume")
        err = _validate_integer_range(volume, "volume", 0, 100, label="volume")
        if err:
            return err

    if action in {"volume_up", "volume_down"} and volume is not None:
        err = _validate_integer_range(volume, "volume", 1, 100, label="volume change")
        if err:
            return err

    if action == "switch_source" and not source:
        return _error_response("source is required when switching audio source", field="source")

    if source == "podcast" and action == "play" and not content:
        return _error_response(
            "content is required when playing a podcast",
            field="content",
            suggestion="Provide the podcast name or episode title",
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

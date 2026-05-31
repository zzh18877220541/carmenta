"""
Deterministic session-level vehicle state.
"""

from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, Mapping, Optional, Sequence


SUPPORTED_STATUS_ITEMS = {
    "airconditioner",
    "speed",
    "navigation_status",
    "fuel",
    "battery",
    "tire_pressure",
    "door_status",
    "window_status",
    "seat_status",
    "media_status",
}

WINDOW_DOMAINS = {
    "left_front_window": "front_left",
    "right_front_window": "front_right",
    "left_rear_window": "rear_left",
    "right_rear_window": "rear_right",
    "sunroof": "sunroof",
}

SEAT_POSITIONS = ("driver", "passenger_front", "left_rear", "right_rear")


def _default_airconditioner() -> Dict[str, Any]:
    return {
        "mode": "auto",
        "temperature": 24,
        "fan_speed": 0,
        "status": "off",
        "cabin_temperature_c": 24,
    }


def _default_speed() -> Dict[str, Any]:
    return {"current_speed_kmh": 0, "unit": "km/h"}


def _default_navigation_status() -> Dict[str, Any]:
    return {
        "navigating": False,
        "destination": "",
        "remaining_km": 0.0,
        "remaining_min": 0,
    }


def _default_fuel() -> Dict[str, Any]:
    return {"level_percent": 68, "remaining_km": 480}


def _default_battery() -> Dict[str, Any]:
    return {"level_percent": 82, "remaining_km": 360}


def _default_tire_pressure() -> Dict[str, Any]:
    return {
        "front_left": 240,
        "front_right": 240,
        "rear_left": 240,
        "rear_right": 240,
        "unit": "kPa",
        "status": "normal",
    }


def _default_door_status() -> Dict[str, Any]:
    return {
        "all_closed": True,
        "locked": True,
        "tailgate": "closed",
        "trunk": "closed",
        "child_lock": "unlocked",
    }


def _default_window_status() -> Dict[str, Any]:
    return {
        "front_left": "closed",
        "front_right": "closed",
        "rear_left": "closed",
        "rear_right": "closed",
        "sunroof": "closed",
    }


def _default_window_levels() -> Dict[str, int]:
    return {key: 0 for key in _default_window_status()}


def _default_seat_status() -> Dict[str, Dict[str, Any]]:
    return {
        position: {
            "heating": "off",
            "heating_level": 0,
            "ventilation": "off",
            "ventilation_level": 0,
            "massage": "off",
            "massage_level": 0,
            "position": "normal",
        }
        for position in SEAT_POSITIONS
    }


def _default_media_status() -> Dict[str, Any]:
    return {
        "playing": False,
        "source": "online",
        "title": "",
        "artist": "",
        "volume": 30,
        "muted": False,
        "bluetooth": True,
    }


def _condition_texts(conditions: Optional[Iterable[Any]]) -> set[str]:
    texts: set[str] = set()
    if not conditions:
        return texts
    for condition in conditions:
        if isinstance(condition, str):
            texts.add(condition.strip().lower())
            continue
        if isinstance(condition, Mapping):
            values = [
                condition.get("id"),
                condition.get("name"),
                condition.get("description"),
            ]
        else:
            values = [
                getattr(condition, "id", None),
                getattr(condition, "name", None),
                getattr(condition, "description", None),
            ]
        for value in values:
            if isinstance(value, str) and value.strip():
                texts.add(value.strip().lower())
    return texts


def _matches_condition(texts: set[str], condition_id: str, keywords: Sequence[str]) -> bool:
    if condition_id in texts:
        return True
    return any(keyword.lower() in text for text in texts for keyword in keywords)


def _clamp(value: int, minimum: int, maximum: int) -> int:
    return max(minimum, min(maximum, value))


@dataclass
class VehicleState:
    """Mutable state for one vehicle session."""

    airconditioner: Dict[str, Any] = field(default_factory=_default_airconditioner)
    speed: Dict[str, Any] = field(default_factory=_default_speed)
    navigation_status: Dict[str, Any] = field(default_factory=_default_navigation_status)
    fuel: Dict[str, Any] = field(default_factory=_default_fuel)
    battery: Dict[str, Any] = field(default_factory=_default_battery)
    tire_pressure: Dict[str, Any] = field(default_factory=_default_tire_pressure)
    door_status: Dict[str, Any] = field(default_factory=_default_door_status)
    window_status: Dict[str, Any] = field(default_factory=_default_window_status)
    window_levels: Dict[str, int] = field(default_factory=_default_window_levels)
    seat_status: Dict[str, Dict[str, Any]] = field(default_factory=_default_seat_status)
    media_status: Dict[str, Any] = field(default_factory=_default_media_status)
    vehicle_alerts: list[str] = field(default_factory=list)
    misc_controls: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    last_car_control: Dict[str, Any] = field(default_factory=dict)

    def reset(self, conditions: Optional[Iterable[Any]] = None) -> "VehicleState":
        self.airconditioner = _default_airconditioner()
        self.speed = _default_speed()
        self.navigation_status = _default_navigation_status()
        self.fuel = _default_fuel()
        self.battery = _default_battery()
        self.tire_pressure = _default_tire_pressure()
        self.door_status = _default_door_status()
        self.window_status = _default_window_status()
        self.window_levels = _default_window_levels()
        self.seat_status = _default_seat_status()
        self.media_status = _default_media_status()
        self.vehicle_alerts = []
        self.misc_controls = {}
        self.last_car_control = {}
        self.apply_conditions(conditions)
        return self

    def apply_conditions(self, conditions: Optional[Iterable[Any]]) -> None:
        texts = _condition_texts(conditions)
        if not texts:
            return
        if _matches_condition(texts, "cond_hot_cabin", ("暴晒高温车舱", "高温车舱", "暴晒", "车内温度极高")):
            self.airconditioner.update({
                "mode": "cooling",
                "temperature": 24,
                "fan_speed": 0,
                "status": "off",
                "cabin_temperature_c": 43,
            })
            self.vehicle_alerts.append("hot_cabin")
        if _matches_condition(texts, "cond_vehicle_alert", ("车辆故障预警", "胎压报警", "故障灯", "胎压")):
            self.tire_pressure.update({
                "front_right": 185,
                "status": "warning",
                "warning_tire": "front_right",
            })
            self.vehicle_alerts.append("tire_pressure_low")

    def get_system_status(self, items: Sequence[str]) -> Dict[str, Any]:
        status: Dict[str, Any] = {}
        for item in items:
            if item not in SUPPORTED_STATUS_ITEMS:
                raise ValueError(f"unsupported vehicle status item: {item}")
            status[item] = deepcopy(getattr(self, item))
        return status

    def apply_car_control(
        self,
        *,
        domain: str,
        action: str,
        param: Optional[Mapping[str, Any]] = None,
        zone: Optional[str] = None,
    ) -> None:
        params = dict(param or {})
        command = {"domain": domain, "action": action}
        if params:
            command["param"] = params
        if zone:
            command["zone"] = zone
        self.last_car_control = command
        if domain == "airconditioner":
            self._apply_airconditioner(action, params, zone=zone)
            return
        if domain in WINDOW_DOMAINS:
            self._apply_window(domain, action, params)
            return
        if domain in {"door_lock", "child_lock", "tailgate", "trunk"}:
            self._apply_door(domain, action)
            return
        self.misc_controls[domain] = command

    def apply_seat_control(
        self,
        *,
        position: str,
        function: str,
        action: str,
        level: Optional[int] = None,
        preset: Optional[str] = None,
    ) -> None:
        seat = self.seat_status[position]
        if function == "position":
            seat["position"] = preset or "normal"
            return

        status_key = {
            "heat": "heating",
            "ventilation": "ventilation",
            "massage": "massage",
        }[function]
        level_key = f"{status_key}_level"
        seat[status_key] = "on" if action == "on" else "off"
        seat[level_key] = (level or 1) if action == "on" else 0

    def apply_music_play(
        self,
        *,
        singer: Optional[str] = None,
        song: Optional[Sequence[str]] = None,
        playlist: Optional[str] = None,
    ) -> None:
        self.media_status["playing"] = True
        self.media_status["source"] = "online"
        if singer:
            self.media_status["artist"] = singer
        if song:
            self.media_status["title"] = song[0]
        elif playlist:
            self.media_status["title"] = playlist
            self.media_status["playlist"] = playlist

    def apply_media_control(
        self,
        *,
        action: str,
        volume: Optional[int] = None,
        source: Optional[str] = None,
        content: Optional[str] = None,
    ) -> None:
        if action == "play":
            self.media_status["playing"] = True
            if source:
                self.media_status["source"] = source
            if content:
                self.media_status["title"] = content
            return
        if action in {"pause", "stop"}:
            self.media_status["playing"] = False
            return
        if action in {"next", "previous"}:
            self.media_status["playing"] = True
            return
        if action == "volume_set" and volume is not None:
            self.media_status["volume"] = volume
            self.media_status["muted"] = False
            return
        if action == "volume_up":
            step = volume if volume is not None else 5
            self.media_status["volume"] = _clamp(self.media_status["volume"] + step, 0, 100)
            self.media_status["muted"] = False
            return
        if action == "volume_down":
            step = volume if volume is not None else 5
            self.media_status["volume"] = _clamp(self.media_status["volume"] - step, 0, 100)
            return
        if action == "mute":
            self.media_status["muted"] = True
            return
        if action == "unmute":
            self.media_status["muted"] = False
            return
        if action == "switch_source" and source:
            self.media_status["source"] = source
            return
        if action == "bluetooth_on":
            self.media_status["bluetooth"] = True
            return
        if action == "bluetooth_off":
            self.media_status["bluetooth"] = False
            if self.media_status.get("source") == "bluetooth":
                self.media_status["playing"] = False

    def _apply_airconditioner(
        self,
        action: str,
        params: Mapping[str, Any],
        *,
        zone: Optional[str],
    ) -> None:
        if action == "turn_on":
            self.airconditioner["status"] = "on"
            self.airconditioner["fan_speed"] = max(1, self.airconditioner["fan_speed"] or 3)
        elif action == "turn_off":
            self.airconditioner["status"] = "off"
            self.airconditioner["fan_speed"] = 0
        elif action == "set_temp":
            temperature = params["temperature"]
            self.airconditioner["status"] = "on"
            self.airconditioner["temperature"] = temperature
            self.airconditioner["mode"] = "cooling" if temperature <= 24 else "heating"
            if self.airconditioner["fan_speed"] == 0:
                self.airconditioner["fan_speed"] = 3
        elif action == "set_level":
            self.airconditioner["status"] = "on"
            self.airconditioner["fan_speed"] = params["level"]
        if zone:
            zones = self.airconditioner.setdefault("zones", {})
            zones[zone] = {
                "temperature": self.airconditioner["temperature"],
                "fan_speed": self.airconditioner["fan_speed"],
                "status": self.airconditioner["status"],
            }

    def _apply_window(self, domain: str, action: str, params: Mapping[str, Any]) -> None:
        status_key = WINDOW_DOMAINS[domain]
        if action == "open":
            self.window_status[status_key] = "open"
            self.window_levels[status_key] = 100
        elif action == "close":
            self.window_status[status_key] = "closed"
            self.window_levels[status_key] = 0
        elif action == "set_level":
            level = params["level"]
            self.window_levels[status_key] = level
            self.window_status[status_key] = "closed" if level == 0 else "open"

    def _apply_door(self, domain: str, action: str) -> None:
        if domain == "door_lock":
            self.door_status["locked"] = action == "lock"
        elif domain == "child_lock":
            self.door_status["child_lock"] = "locked" if action == "lock" else "unlocked"
        elif domain in {"tailgate", "trunk"}:
            self.door_status[domain] = "open" if action == "open" else "closed"
            self.door_status["all_closed"] = (
                self.door_status["tailgate"] == "closed"
                and self.door_status["trunk"] == "closed"
            )

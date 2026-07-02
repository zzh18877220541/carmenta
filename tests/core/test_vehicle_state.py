import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from miletalk.environment.tools import catalog as tools
from miletalk.environment.tools.context import (
    get_vehicle_state,
    get_vehicle_system_status,
    reset_vehicle_state,
)


def _parse_json(result: str) -> dict:
    data = json.loads(result)
    assert isinstance(data, dict)
    return data


def test_vehicle_state_condition_initialization():
    reset_vehicle_state(conditions=["cond_hot_cabin", {"id": "cond_vehicle_alert"}])

    status = get_vehicle_system_status(["airconditioner", "tire_pressure"])

    assert status["airconditioner"]["status"] == "off"
    assert status["airconditioner"]["mode"] == "cooling"
    assert status["airconditioner"]["cabin_temperature_c"] == 43
    assert status["tire_pressure"]["status"] == "warning"
    assert status["tire_pressure"]["front_right"] == 185


def test_car_control_success_updates_state_and_validation_failure_does_not():
    reset_vehicle_state()

    result = tools.car_control.func(
        domain="airconditioner",
        action="set_temp",
        param={"temperature": 20},
        zone="driver",
    )
    data = _parse_json(result)
    assert data["success"] is True

    status = get_vehicle_system_status(["airconditioner"])
    assert status["airconditioner"]["status"] == "on"
    assert status["airconditioner"]["mode"] == "cooling"
    assert status["airconditioner"]["temperature"] == 20
    assert status["airconditioner"]["zones"]["driver"]["temperature"] == 20

    before = get_vehicle_system_status(["airconditioner"])
    result = tools.car_control.func(
        domain="airconditioner",
        action="set_temp",
        param={"temperature": 99},
    )
    data = _parse_json(result)
    assert data["success"] is False
    assert get_vehicle_system_status(["airconditioner"]) == before


def test_car_control_updates_window_and_door_status():
    reset_vehicle_state()

    tools.car_control.func(domain="left_front_window", action="open")
    tools.car_control.func(domain="tailgate", action="open")
    tools.car_control.func(domain="door_lock", action="unlock")
    tools.car_control.func(domain="headlights", action="set_level", param={"level": 3})

    status = get_vehicle_system_status(["window_status", "door_status"])
    assert status["window_status"]["front_left"] == "open"
    assert status["door_status"]["tailgate"] == "open"
    assert status["door_status"]["all_closed"] is False
    assert status["door_status"]["locked"] is False
    assert get_vehicle_state().misc_controls["headlights"]["param"] == {"level": 3}


def test_seat_control_success_updates_state_and_validation_failure_does_not():
    reset_vehicle_state()

    tools.control_seat.func(position="driver", function="heat", action="on", level=3)
    tools.control_seat.func(
        position="driver",
        function="position",
        action="set_preset",
        preset="flat",
    )

    status = get_vehicle_system_status(["seat_status"])
    assert status["seat_status"]["driver"]["heating"] == "on"
    assert status["seat_status"]["driver"]["heating_level"] == 3
    assert status["seat_status"]["driver"]["position"] == "flat"

    before = get_vehicle_system_status(["seat_status"])
    result = tools.control_seat.func(position="driver", function="heat", action="on", level=5)
    data = _parse_json(result)
    assert data["success"] is False
    assert get_vehicle_system_status(["seat_status"]) == before


def test_music_and_media_controls_update_media_status():
    reset_vehicle_state()

    tools.music_play.func(singer="陈粒", song=["奇妙能力歌"])
    tools.control_media.func(action="volume_set", volume=45)
    tools.control_media.func(action="pause")

    status = get_vehicle_system_status(["media_status"])
    assert status["media_status"]["title"] == "奇妙能力歌"
    assert status["media_status"]["artist"] == "陈粒"
    assert status["media_status"]["volume"] == 45
    assert status["media_status"]["playing"] is False

    before = get_vehicle_system_status(["media_status"])
    result = tools.control_media.func(action="volume_set")
    data = _parse_json(result)
    assert data["success"] is False
    assert get_vehicle_system_status(["media_status"]) == before


def test_get_system_status_tool_reads_vehicle_state():
    reset_vehicle_state(conditions=["cond_hot_cabin"])

    data = _parse_json(tools.get_system_status.func(items=["airconditioner"]))

    assert data["airconditioner"]["cabin_temperature_c"] == 43
    assert data["airconditioner"]["status"] == "off"

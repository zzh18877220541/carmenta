import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from miletalk.core import tools


def _parse_json(result: str) -> dict:
    data = json.loads(result)
    assert isinstance(data, dict)
    return data


def test_car_control_rejects_out_of_range_temperature():
    result = tools.car_control.func(
        domain="airconditioner",
        action="set_temp",
        param={"temperature": 99},
    )
    data = _parse_json(result)
    assert data["success"] is False
    assert data["error_code"] == "INVALID_ARGUMENT"
    assert data["field"] == "param.temperature"


def test_control_seat_rejects_invalid_level():
    result = tools.control_seat.func(
        position="driver",
        function="heat",
        action="on",
        level=5,
    )
    data = _parse_json(result)
    assert data["success"] is False
    assert data["error_code"] == "INVALID_ARGUMENT"
    assert data["field"] == "level"


def test_control_seat_supports_position_preset():
    result = tools.control_seat.func(
        position="driver",
        function="position",
        action="set_preset",
        preset="flat",
    )
    data = _parse_json(result)
    assert data["success"] is True
    assert data["function"] == "position"
    assert data["preset"] == "flat"


def test_music_play_requires_at_least_one_selector():
    result = tools.music_play.func()
    data = _parse_json(result)
    assert data["success"] is False
    assert data["error_code"] == "INVALID_ARGUMENT"
    assert data["field"] == "singer|song|playlist"


def test_control_media_requires_volume_for_volume_set():
    result = tools.control_media.func(action="volume_set")
    data = _parse_json(result)
    assert data["success"] is False
    assert data["error_code"] == "INVALID_ARGUMENT"
    assert data["field"] == "volume"


def test_control_media_supports_bluetooth_off():
    result = tools.control_media.func(action="bluetooth_off")
    data = _parse_json(result)
    assert data["success"] is True
    assert data["action"] == "bluetooth_off"


def test_control_media_requires_content_for_podcast_play():
    result = tools.control_media.func(action="play", source="podcast")
    data = _parse_json(result)
    assert data["success"] is False
    assert data["error_code"] == "INVALID_ARGUMENT"
    assert data["field"] == "content"


def test_control_media_supports_podcast_playback():
    result = tools.control_media.func(
        action="play",
        source="podcast",
        content="随机波动",
    )
    data = _parse_json(result)
    assert data["success"] is True
    assert data["source"] == "podcast"
    assert data["content"] == "随机波动"


def test_start_navigation_rejects_unknown_route_preference():
    result = tools.start_navigation.func(
        destination="杭州东站",
        route_preference="avoid_school",
    )
    data = _parse_json(result)
    assert data["success"] is False
    assert data["error_code"] == "INVALID_ARGUMENT"
    assert data["field"] == "route_preference"


def test_car_control_supports_tailgate_open():
    result = tools.car_control.func(domain="tailgate", action="open")
    data = _parse_json(result)
    assert data["success"] is True
    assert data["domain"] == "tailgate"
    assert data["action"] == "open"


def test_search_poi_rejects_blank_keywords():
    result = tools.search_poi.func(keywords="  ", city="杭州", limit=5)
    data = _parse_json(result)
    assert data["success"] is False
    assert data["error_code"] == "INVALID_ARGUMENT"
    assert data["field"] == "keywords"


def test_search_poi_around_rejects_invalid_location():
    result = tools.search_poi_around.func(location="not-a-coordinate")
    data = _parse_json(result)
    assert data["success"] is False
    assert data["error_code"] == "INVALID_ARGUMENT"
    assert data["field"] == "location"


def test_query_traffic_rejects_invalid_radius():
    result = tools.query_traffic.func(location="120.1,30.2", radius=6000)
    data = _parse_json(result)
    assert data["success"] is False
    assert data["error_code"] == "INVALID_ARGUMENT"
    assert data["field"] == "radius"


def test_get_weather_rejects_invalid_days_for_daily_forecast():
    result = tools.get_weather.func(location="杭州", forecast_type="daily", days=0)
    data = _parse_json(result)
    assert data["success"] is False
    assert data["error_code"] == "INVALID_ARGUMENT"
    assert data["field"] == "days"


def test_get_system_status_returns_structured_error_for_empty_items():
    result = tools.get_system_status.func(items=[])
    data = _parse_json(result)
    assert data["success"] is False
    assert data["error_code"] == "INVALID_ARGUMENT"
    assert data["field"] == "items"


def test_express_tracking_rejects_blank_tracking_number():
    result = tools.express_tracking.func(tracking_number="  ")
    data = _parse_json(result)
    assert data["success"] is False
    assert data["error_code"] == "INVALID_ARGUMENT"
    assert data["field"] == "tracking_number"


def test_ip_location_rejects_invalid_ip():
    result = tools.ip_location.func(ip="999.999.999.999")
    data = _parse_json(result)
    assert data["success"] is False
    assert data["error_code"] == "INVALID_ARGUMENT"
    assert data["field"] == "ip"


def test_calculate_date_returns_structured_error_for_blank_expression():
    result = tools.calculate_date.func(reference_date="2026-01-10", time_expression="  ")
    data = _parse_json(result)
    assert data["success"] is False
    assert data["error_code"] == "INVALID_ARGUMENT"
    assert data["field"] == "time_expression"


def test_query_navigation_by_date_returns_structured_error_for_invalid_date():
    result = tools.query_navigation_by_date.func(target_date="2026/01/10")
    data = _parse_json(result)
    assert data["success"] is False
    assert data["error_code"] == "INVALID_ARGUMENT"
    assert data["field"] == "target_date"


def test_query_navigation_by_destination_rejects_blank_keyword():
    result = tools.query_navigation_by_destination.func(destination_keyword="  ")
    data = _parse_json(result)
    assert data["success"] is False
    assert data["error_code"] == "INVALID_ARGUMENT"
    assert data["field"] == "destination_keyword"


def test_add_contact_rejects_invalid_phone_number():
    result = tools.add_contact.func(name="小王", phone="12345")
    data = _parse_json(result)
    assert data["success"] is False
    assert data["error_code"] == "INVALID_ARGUMENT"
    assert data["field"] == "phone"


def test_make_phone_call_rejects_invalid_phone_number():
    result = tools.make_phone_call.func(contact_name="小王", phone_number="123")
    data = _parse_json(result)
    assert data["success"] is False
    assert data["error_code"] == "INVALID_ARGUMENT"
    assert data["field"] == "phone_number"


def test_send_message_rejects_blank_content():
    result = tools.send_message.func(contact_name="小王", content="   ")
    data = _parse_json(result)
    assert data["success"] is False
    assert data["error_code"] == "INVALID_ARGUMENT"
    assert data["field"] == "content"


def test_send_message_rejects_invalid_phone_number():
    result = tools.send_message.func(
        contact_name="小王",
        content="今晚六点见",
        phone_number="12345",
    )
    data = _parse_json(result)
    assert data["success"] is False
    assert data["error_code"] == "INVALID_ARGUMENT"
    assert data["field"] == "phone_number"


def test_take_picture_rejects_blank_purpose():
    result = tools.take_picture.func(purpose="   ")
    data = _parse_json(result)
    assert data["success"] is False
    assert data["error_code"] == "INVALID_ARGUMENT"
    assert data["field"] == "purpose"


def test_order_takeout_tool_exists_and_supports_virtual_meituan_orders():
    order_tool = tools.get_tool_by_name("order_takeout")
    assert order_tool is not None

    result = order_tool.func(
        item_name="黑糖珍珠奶茶",
        quantity=1,
        merchant="喜茶",
        options={"sugar": "三分糖", "ice": "去冰", "toppings": ["椰果"]},
    )
    data = _parse_json(result)
    assert data["success"] is True
    assert data["provider"] == "meituan"
    assert data["mode"] == "virtual"

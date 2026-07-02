import json
import sys
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from miletalk.environment.tools import catalog as tools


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


def test_start_navigation_prefers_canonical_resolved_destination_over_fuzzy_poi():
    from miletalk.core.models import Location
    from miletalk.environment.state.navigation_state import reset_navigation_state, set_stage_locations
    from miletalk.environment.tools import context

    reset_navigation_state()
    context.set_world_context(user_city="costermere", user_profile={})
    context.set_canonical_navigation_targets([
        {
            "name": "Melvridge Grillhouse",
            "address": "403 Jessamy Avenue, Dunholt District, Costermere",
            "coordinates": [121.467452, 31.211492],
            "type": "destination",
        }
    ])
    set_stage_locations([
        Location(
            type="random",
            name="Origin",
            coordinates=(121.476775, 31.255786),
        )
    ])

    result = tools.start_navigation.func(destination="Melvridge Grillhouse")
    data = _parse_json(result)

    assert data["success"] is True
    assert data["destination"] == "Melvridge Grillhouse"
    assert data["address"] == "403 Jessamy Avenue, Dunholt District, Costermere"


def test_start_navigation_matches_canonical_destination_by_address_substring():
    from miletalk.core.models import Location
    from miletalk.environment.state.navigation_state import reset_navigation_state, set_stage_locations
    from miletalk.environment.tools import context

    reset_navigation_state()
    context.set_world_context(user_city="aldermere", user_profile={})
    context.set_canonical_navigation_targets([
        {
            "name": "Home",
            "address": "Thistledown Crestwood Quarter (490 Briar Boulevard, Othenby District, Aldermere)",
            "coordinates": [116.439501, 39.930649],
            "type": "home",
        }
    ])
    set_stage_locations([
        Location(
            type="random",
            name="Origin",
            coordinates=(116.431395, 39.88722),
        )
    ])

    result = tools.start_navigation.func(destination="490 Briar Boulevard, Othenby District")
    data = _parse_json(result)

    assert data["success"] is True
    assert data["destination"] == "Home"
    assert "Thistledown Crestwood Quarter" in data["address"]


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


def test_query_traffic_uses_current_sandbox_route_roads():
    from miletalk.environment.tools import context

    context.set_current_time(datetime(2024, 6, 19, 8, 15))
    context.set_world_context(user_city="bramleigh", user_profile={})
    context.set_current_route_roads(["Mosswell Way", "Grington Street", "Bexworth Lane"])

    result = tools.query_traffic.func(location="120.136022,30.277537")
    data = _parse_json(result)

    assert data["success"] is True
    assert [road["name"] for road in data["roads"]] == [
        "Mosswell Way",
        "Grington Street",
        "Bexworth Lane",
    ]
    assert "M25" not in data["description"]
    assert "A41" not in data["description"]


def test_query_traffic_road_name_is_deterministic_without_world_agent():
    from miletalk.environment.tools import context

    context.set_current_time(datetime(2024, 6, 19, 8, 15))
    context.set_world_context(user_city="bramleigh", user_profile={})

    first = _parse_json(tools.query_traffic.func(road_name="Mosswell Way", city="bramleigh"))
    second = _parse_json(tools.query_traffic.func(road_name="Mosswell Way", city="bramleigh"))

    assert first == second
    assert first["success"] is True
    assert first["roads"][0]["name"] == "Mosswell Way"
    assert "M25" not in first["description"]
    assert "A41" not in first["description"]


def test_query_traffic_without_route_uses_synthetic_sandbox_roads():
    from miletalk.environment.tools import context

    context.set_current_time(datetime(2024, 6, 19, 13, 20))
    context.set_world_context(user_city="bramleigh", user_profile={})

    result = tools.query_traffic.func(location="120.136022,30.277537")
    data = _parse_json(result)

    assert data["success"] is True
    assert data["roads"]
    assert all(road["name"].startswith("Bramleigh Sandbox") for road in data["roads"])
    assert "M25" not in data["description"]
    assert "A41" not in data["description"]


def test_get_weather_rejects_invalid_days_for_daily_forecast():
    result = tools.get_weather.func(location="杭州", forecast_type="daily", days=0)
    data = _parse_json(result)
    assert data["success"] is False
    assert data["error_code"] == "INVALID_ARGUMENT"
    assert data["field"] == "days"


def test_get_weather_is_deterministic_and_uses_sandbox_location():
    from miletalk.environment.tools import context

    context.set_current_time(datetime(2024, 6, 19, 9, 30))
    context.set_world_context(user_city="bramleigh", user_profile={})

    first = _parse_json(tools.get_weather.func(forecast_type="current"))
    second = _parse_json(tools.get_weather.func(forecast_type="current"))

    assert first == second
    assert first["location"] == "bramleigh"
    assert "temperature" in first
    assert "humidity" in first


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


def test_express_tracking_uses_virtual_deterministic_route():
    from miletalk.environment.tools import context

    context.set_current_time(datetime(2024, 6, 19, 15, 45))
    context.set_world_context(user_city="bramleigh", user_profile={})

    first = _parse_json(tools.express_tracking.func(tracking_number="987654321"))
    second = _parse_json(tools.express_tracking.func(tracking_number="987654321"))

    assert first == second
    assert first["tracking_number"] == "987654321"
    assert first["carrier"] in {"MileExpress", "Aurora Parcel", "Cedar Logistics", "LoopShip"}
    assert "Shanghai" not in json.dumps(first)
    assert "Beijing" not in json.dumps(first)


def test_ip_location_rejects_invalid_ip():
    result = tools.ip_location.func(ip="999.999.999.999")
    data = _parse_json(result)
    assert data["success"] is False
    assert data["error_code"] == "INVALID_ARGUMENT"
    assert data["field"] == "ip"


def test_ip_location_uses_synthetic_network_for_public_ip():
    from miletalk.environment.tools import context

    context.set_current_time(datetime(2024, 6, 19, 15, 45))
    context.set_world_context(user_city="bramleigh", user_profile={})

    data = _parse_json(tools.ip_location.func(ip="8.8.8.8"))

    assert data["ip"] == "8.8.8.8"
    assert data["country"] == "SyntheticNet"
    assert data["city"] == "bramleigh"
    assert data["isp"] in {"MileNet", "Sandbox Telecom", "RouteLink ISP"}
    assert "China" not in json.dumps(data)


def test_read_latest_message_is_profile_safe_and_deterministic_for_single_user():
    from miletalk.environment.tools import context

    profile = {
        "name": "Callum Reed",
        "metadata": {"family_status": "Single, no children"},
    }
    context.set_current_time(datetime(2024, 6, 19, 18, 15))
    context.set_world_context(
        user_city="bramleigh",
        user_profile=profile,
        scenario_description="Commute Home",
    )

    first = _parse_json(tools.read_latest_message.func())
    second = _parse_json(tools.read_latest_message.func())
    payload = json.dumps(first, ensure_ascii=False).lower()

    assert first == second
    assert first["unread_count"] == len(first["messages"])
    assert first["messages"]
    assert "wife" not in payload
    assert "mom" not in payload
    assert "dad" not in payload
    assert "son" not in payload
    assert "daughter" not in payload


def test_calculate_date_returns_structured_error_for_blank_expression():
    result = tools.calculate_date.func(reference_date="2026-01-10", time_expression="  ")
    data = _parse_json(result)
    assert data["success"] is False
    assert data["error_code"] == "INVALID_ARGUMENT"
    assert data["field"] == "time_expression"


def test_calculate_date_handles_day_after_tomorrow_without_article():
    result = tools.calculate_date.func(
        reference_date="2024-06-18",
        time_expression="day after tomorrow",
    )

    assert result == "2024-06-20 (Thursday)"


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


def test_make_phone_call_accepts_virtual_local_phone_number():
    result = tools.make_phone_call.func(
        contact_name="Oliver Bennett",
        phone_number="555-0198",
        save_to_contacts=False,
    )
    data = _parse_json(result)
    assert data["success"] is True
    assert data["action"] == "calling"
    assert data["contact"]["phone"] == "555-0198"


def test_make_phone_call_saves_virtual_number_when_contacts_file_missing(tmp_path, monkeypatch):
    from miletalk.environment.tools import context

    contacts_file = tmp_path / "runtime" / "contacts.json"
    monkeypatch.setattr(context, "_contacts_file_path", contacts_file)
    monkeypatch.setattr(context, "_contacts_data", None)

    result = tools.make_phone_call.func(
        contact_name="Oliver Bennett",
        phone_number="555-0198",
    )
    data = _parse_json(result)

    assert data["success"] is True
    saved = json.loads(contacts_file.read_text(encoding="utf-8"))
    assert saved["contacts"][0]["name"] == "Oliver Bennett"
    assert saved["contacts"][0]["phone"] == "555-0198"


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


def test_take_picture_tool_is_not_exposed():
    assert tools.get_tool_by_name("take_picture") is None
    assert all(tool.name != "take_picture" for tool in tools.get_all_tools())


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

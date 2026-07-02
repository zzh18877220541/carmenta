"""Deterministic sandbox results for environment query tools."""
from __future__ import annotations

import hashlib
import ipaddress
import json
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional


def stable_int(*parts: Any) -> int:
    data = "|".join(str(part) for part in parts)
    return int(hashlib.sha256(data.encode("utf-8")).hexdigest()[:12], 16)


def display_city(value: Optional[str]) -> str:
    text = (value or "").strip()
    if not text or text.lower() in {"unknown", "未知"}:
        return "Sandbox City"
    return " ".join(part.capitalize() for part in text.replace("_", " ").split())


def _traffic_status_for_time(current_time: datetime, road: str, idx: int) -> tuple[int, str, int]:
    hour = current_time.hour
    if 7 <= hour <= 9:
        base = 2
    elif 17 <= hour <= 19:
        base = 3
    elif hour <= 5 or hour >= 22:
        base = 1
    else:
        base = 1

    jitter = stable_int(road, current_time.strftime("%Y-%m-%d"), idx) % 3
    status = min(4, base + 1) if base >= 2 and jitter == 2 else base
    status_text = {
        1: "Clear",
        2: "Slow",
        3: "Congested",
        4: "Severely congested",
    }[status]
    speed_by_status = {
        1: 54 + jitter * 4,
        2: 28 + jitter * 3,
        3: 13 + jitter * 2,
        4: 5 + jitter,
    }
    return status, status_text, speed_by_status[status]


def _traffic_percentages(status: int) -> tuple[str, str, str]:
    if status <= 1:
        return "84%", "12%", "4%"
    if status == 2:
        return "62%", "33%", "5%"
    if status == 3:
        return "38%", "52%", "10%"
    return "20%", "63%", "17%"


def build_traffic_result(roads: List[str], current_time: datetime, city: Optional[str] = None) -> Dict[str, Any]:
    road_details = []
    for idx, road in enumerate(roads):
        status, status_text, speed = _traffic_status_for_time(current_time, road, idx)
        road_details.append({
            "name": road,
            "direction": ["northbound", "eastbound", "southbound", "westbound"][idx % 4],
            "status": status,
            "status_text": status_text,
            "speed_kmh": speed,
            "speed": speed,
        })

    overall_status = max((road["status"] for road in road_details), default=1)
    status_text = {
        1: "Clear",
        2: "Slow",
        3: "Congested",
        4: "Severely congested",
    }[overall_status]
    expedite, congested, blocked = _traffic_percentages(overall_status)
    road_summary = ", ".join(f"{road['name']} {road['status_text'].lower()}" for road in road_details)
    place = display_city(city)
    return {
        "success": True,
        "description": f"Traffic around {place} is {status_text.lower()}: {road_summary}.",
        "status": overall_status,
        "status_text": status_text,
        "expedite": expedite,
        "congested": congested,
        "blocked": blocked,
        "roads": road_details,
    }


def sandbox_traffic_roads(city: Optional[str], seed: str, count: int = 3) -> List[str]:
    place = display_city(city)
    suffixes = ["Road", "Avenue", "Way", "Street", "Lane"]
    offset = stable_int(place, seed) % len(suffixes)
    return [
        f"{place} Sandbox {suffixes[(offset + idx) % len(suffixes)]} {idx + 1}"
        for idx in range(count)
    ]


def _weather_seed(location: str, when: datetime, offset: int = 0) -> int:
    return stable_int(location, when.strftime("%Y-%m-%d"), offset)


def _weather_for_day(location: str, when: datetime, offset: int = 0) -> Dict[str, Any]:
    seed = _weather_seed(location, when, offset)
    month = when.month
    if month in {12, 1, 2}:
        base_low, base_high = -2, 8
        conditions = ["clear", "cloudy", "fog", "light snow"]
    elif month in {3, 4, 5}:
        base_low, base_high = 10, 23
        conditions = ["sunny", "partly cloudy", "overcast", "light rain"]
    elif month in {6, 7, 8}:
        base_low, base_high = 23, 34
        conditions = ["sunny", "partly cloudy", "overcast", "thunderstorm"]
    else:
        base_low, base_high = 12, 25
        conditions = ["sunny", "partly cloudy", "overcast", "light rain"]

    weather = conditions[seed % len(conditions)]
    high = base_high + (seed % 5) - 2
    low = min(high - 4, base_low + ((seed // 7) % 6))
    humidity_base = 72 if "rain" in weather or "storm" in weather or "snow" in weather else 48
    humidity = max(35, min(92, humidity_base + ((seed // 13) % 18) - 6))
    wind = f"{['northwest', 'northeast', 'southwest', 'southeast'][seed % 4]} wind level {1 + (seed % 4)}"
    air_quality = ["excellent", "good", "light pollution"][(seed // 19) % 3]
    return {
        "weather": weather,
        "high": high,
        "low": low,
        "temperature": low + ((high - low) // 2),
        "humidity": humidity,
        "wind": wind,
        "air_quality": air_quality,
    }


def build_weather_result(location: str, forecast_type: str, days: Optional[int], current_time: datetime) -> Dict[str, Any]:
    weather = _weather_for_day(location, current_time)
    if forecast_type == "current":
        return {
            "location": location,
            "weather": weather["weather"],
            "temperature": weather["temperature"],
            "humidity": weather["humidity"],
            "wind": weather["wind"],
            "air_quality": weather["air_quality"],
        }

    if forecast_type == "daily":
        forecast_days = days or 3
        forecasts = []
        for offset in range(forecast_days):
            day = current_time + timedelta(days=offset)
            day_weather = _weather_for_day(location, day, offset)
            forecasts.append({
                "date": day.strftime("%Y-%m-%d"),
                "weather": day_weather["weather"],
                "high": day_weather["high"],
                "low": day_weather["low"],
                "wind": day_weather["wind"],
            })
        return {"location": location, "forecasts": forecasts}

    hourly = []
    for offset in range(6):
        hour_time = current_time + timedelta(hours=offset)
        hour_weather = _weather_for_day(location, hour_time, offset)
        hourly.append({
            "time": hour_time.strftime("%H:00"),
            "weather": hour_weather["weather"],
            "temperature": hour_weather["temperature"] + ((hour_time.hour - 12) // 6),
            "wind": hour_weather["wind"],
        })
    return {"location": location, "hourly": hourly}


def build_ip_location_result(ip: str, user_city: str) -> Dict[str, Any]:
    address = ipaddress.ip_address(ip)
    if address.is_private or address.is_loopback or address.is_link_local:
        return {
            "ip": ip,
            "country": "LAN",
            "province": "Local Network",
            "city": "LAN address",
            "district": "local",
            "isp": "Private network",
        }

    city = user_city or "Sandbox City"
    isps = ["MileNet", "Sandbox Telecom", "RouteLink ISP"]
    return {
        "ip": ip,
        "country": "SyntheticNet",
        "province": "Sandbox Region",
        "city": city,
        "district": f"{display_city(city)} District",
        "isp": isps[stable_int(ip, city) % len(isps)],
    }


def build_express_tracking_result(
    tracking_number: str,
    carrier: Optional[str],
    current_time: datetime,
    user_city: str,
) -> Dict[str, Any]:
    carriers = ["MileExpress", "Aurora Parcel", "Cedar Logistics", "LoopShip"]
    carrier_name = carrier if carrier in carriers else carriers[stable_int(tracking_number) % len(carriers)]
    city = display_city(user_city)
    hub_prefixes = ["Bramleigh West Hub", "Northline Transfer Hub", "Cedarfield Sorting Center"]
    origin_hub = hub_prefixes[stable_int(tracking_number, "hub") % len(hub_prefixes)]
    local_depot = f"{city} Local Depot"
    event_times = [
        current_time - timedelta(days=2, hours=5),
        current_time - timedelta(days=1, hours=10),
        current_time - timedelta(hours=7),
        current_time - timedelta(hours=1),
    ]
    traces = [
        {"time": event_times[0].strftime("%Y-%m-%d %H:%M"), "info": "Shipment picked up at Mossfield Fulfillment Center"},
        {"time": event_times[1].strftime("%Y-%m-%d %H:%M"), "info": f"Arrived at {origin_hub}"},
        {"time": event_times[2].strftime("%Y-%m-%d %H:%M"), "info": f"Departed {origin_hub} toward {local_depot}"},
        {"time": event_times[3].strftime("%Y-%m-%d %H:%M"), "info": f"Arrived at {local_depot}"},
    ]
    status = "Out for Delivery" if 8 <= current_time.hour <= 20 else "In Transit"
    if status == "Out for Delivery":
        latest_info = f"Package is being prepared for delivery from {local_depot}"
        estimated_delivery = (current_time + timedelta(hours=3)).strftime("%Y-%m-%d %H:%M")
    else:
        latest_info = traces[-1]["info"]
        estimated_delivery = (current_time + timedelta(days=1)).strftime("%Y-%m-%d 12:00")
    return {
        "tracking_number": tracking_number,
        "carrier": carrier_name,
        "status": status,
        "latest_info": latest_info,
        "estimated_delivery": estimated_delivery,
        "traces": traces,
    }


def build_latest_messages(current_time: datetime, user_city: str, user_profile: Dict[str, Any]) -> Dict[str, Any]:
    city_name = display_city(user_city)
    profile_summary = json.dumps(user_profile or {}, ensure_ascii=False).lower()

    if any(marker in profile_summary for marker in ["single", "no children", "no child"]):
        personal_sender = "Maya Chen"
        personal_content = "Running ten minutes late, but I can still meet after you park."
    else:
        personal_sender = "Sam Patel"
        personal_content = "I moved our catch-up back by fifteen minutes. Drive safe."

    messages = [
        {
            "sender": personal_sender,
            "content": personal_content,
            "time": (current_time - timedelta(minutes=38)).strftime("%H:%M"),
            "app": "wechat",
        },
        {
            "sender": f"{city_name} Property Desk",
            "content": "A package notice is waiting at the front desk. You can collect it when convenient.",
            "time": (current_time - timedelta(minutes=74)).strftime("%H:%M"),
            "app": "sms",
        },
    ]
    return {"unread_count": len(messages), "messages": messages}

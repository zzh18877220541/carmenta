from pathlib import Path
import sys

from fastapi import FastAPI
from fastapi.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from datetime import datetime

from miletalk.assistants.protocol_server import register_common_protocol_routes, sync_runtime_context


def test_register_common_protocol_routes_mounts_protocol_endpoints():
    app = FastAPI()

    def health_handler():
        return {"status": "ok", "version": "9.9.9"}

    def reset_handler(request):
        return {"success": True, "target": request.target}

    def session_start_handler(request):
        return {"success": True, "session_id": request.session_id}

    def session_end_handler(request):
        return {"success": True, "session_summary": f"bye:{request.user_id}"}

    def capabilities_handler():
        return {"protocol_version": "1.1"}

    register_common_protocol_routes(
        app,
        health_handler=health_handler,
        reset_handler=reset_handler,
        session_start_handler=session_start_handler,
        session_end_handler=session_end_handler,
        capabilities_handler=capabilities_handler,
    )

    client = TestClient(app)

    assert client.get("/health").json() == {"status": "ok", "version": "9.9.9"}
    assert client.post("/reset", json={"user_id": "u1", "target": "memory"}).json() == {
        "success": True,
        "target": "memory",
    }
    assert client.post("/session/start", json={"user_id": "u1", "session_id": "s1"}).json() == {
        "success": True,
        "session_id": "s1",
    }
    assert client.post("/session/end", json={"user_id": "u1", "session_id": "s1"}).json() == {
        "success": True,
        "session_summary": "bye:u1",
    }
    assert client.get("/capabilities").json() == {"protocol_version": "1.1"}


def test_sync_runtime_context_overwrites_stale_external_location():
    from miletalk.environment.state.navigation_state import (
        get_current_location,
        reset_navigation_state,
        set_stage_locations,
    )
    from miletalk.core.models import Location

    reset_navigation_state()
    set_stage_locations([
        Location(type="origin", name="old session", coordinates=(1.0, 2.0)),
        Location(type="destination", name="old destination", coordinates=(3.0, 4.0)),
    ])

    sync_runtime_context(
        current_time=datetime(2024, 6, 19, 13, 8),
        user_city="bramleigh",
        current_location={"name": "current session", "coordinates": [120.1, 30.2]},
    )

    loc = get_current_location()
    assert loc is not None
    assert loc.name == "current session"
    assert loc.coordinates == (120.1, 30.2)


def test_mem0_messages_include_session_history_without_location_or_city():
    from miletalk.assistants.mem0.server import _build_llm_messages

    messages = _build_llm_messages(
        system_prompt="system",
        user_message="current question",
        recent_conversation="user: first\nassistant: second",
    )

    assert messages == [
        {"role": "system", "content": "system"},
        {"role": "user", "content": "<turns>\nuser: first\nassistant: second\n</turns>"},
        {"role": "user", "content": "current question"},
    ]
    rendered = "\n".join(message["content"] for message in messages)
    assert "bramleigh" not in rendered
    assert "coordinates" not in rendered
    assert "Current location" not in rendered

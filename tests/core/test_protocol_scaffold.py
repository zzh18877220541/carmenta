from pathlib import Path
import sys

from fastapi import FastAPI
from fastapi.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from miletalk.assistants.protocol_server import register_common_protocol_routes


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

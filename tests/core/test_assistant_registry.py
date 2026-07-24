from pathlib import Path
import sys
from datetime import datetime

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from miletalk.assistants import AssistantType, create_assistant
from miletalk.assistants.interface import AssistantContext
from miletalk.assistants.generic.adapter import GenericAPIAdapter
from miletalk.assistants.oracle.assistant import OracleAssistant
from miletalk.core.models import Turn, UserProfile
from miletalk.configs.assistant import get_assistant_config


def _capabilities():
    return {
        "response_format": {
            "text_field": "reply",
            "tool_calls": {
                "enabled": True,
                "field": "function_calls",
                "structure": {
                    "name_field": "type",
                    "args_fields": ["domain", "action", "param"],
                    "result_field": "output",
                },
                "name_mapping": {
                    "CarControl": "car_control",
                },
            },
            "memory_operations": {
                "enabled": False,
            },
        },
        "features": {
            "time_injection": True,
            "session_management": True,
        },
    }


def test_get_assistant_config_supports_generic_api():
    config = get_assistant_config(AssistantType.GENERIC_API.value)

    assert config["assistant_name"] == "generic"
    assert config["api_endpoint"].startswith("http")
    assert config["timeout"] > 0


def test_get_assistant_config_defaults_carmenta_to_benchmark_mode():
    config = get_assistant_config(AssistantType.CARMENTA.value)

    assert config["enable_skills"] is False


def test_get_assistant_config_defaults_carmenta_enum_to_benchmark_mode():
    config = get_assistant_config(AssistantType.CARMENTA)

    assert config["enable_skills"] is False


def test_get_assistant_config_supports_all_registered_assistant_types():
    supported = {
        AssistantType.CARMENTA.value,
        AssistantType.GENERIC_API.value,
        AssistantType.MEM0.value,
        AssistantType.RAG.value,
        AssistantType.LETTA.value,
        AssistantType.FULL_CONTEXT.value,
        AssistantType.ORACLE.value,
    }

    for assistant_type in supported:
        config = get_assistant_config(assistant_type)
        if assistant_type == AssistantType.CARMENTA.value:
            assert config["enable_skills"] is False
        elif config:
            assert config["assistant_name"]


def test_create_assistant_supports_independent_oracle():
    assistant = create_assistant(AssistantType.ORACLE)

    assert isinstance(assistant, OracleAssistant)
    assert assistant.assistant_type == "oracle"


def test_create_assistant_uses_carmenta_benchmark_defaults(monkeypatch):
    import miletalk.assistants.carmenta as carmenta_module

    captured = {}

    class DummyCarmentaAssistant:
        def __init__(self, **kwargs):
            captured["kwargs"] = kwargs

    monkeypatch.setattr(carmenta_module, "CarmentaAssistant", DummyCarmentaAssistant)

    assistant = create_assistant(AssistantType.CARMENTA)

    assert isinstance(assistant, DummyCarmentaAssistant)
    assert captured["kwargs"]["enable_skills"] is False


def test_create_assistant_allows_carmenta_skill_override(monkeypatch):
    import miletalk.assistants.carmenta as carmenta_module

    captured = {}

    class DummyCarmentaAssistant:
        def __init__(self, **kwargs):
            captured["kwargs"] = kwargs

    monkeypatch.setattr(carmenta_module, "CarmentaAssistant", DummyCarmentaAssistant)

    assistant = create_assistant(AssistantType.CARMENTA, enable_skills=True)

    assert isinstance(assistant, DummyCarmentaAssistant)
    assert captured["kwargs"]["enable_skills"] is True


def test_generic_adapter_initialization_uses_full_capabilities_mapping(monkeypatch):
    adapter = GenericAPIAdapter(api_endpoint="http://example.com")

    monkeypatch.setattr(adapter, "health_check", lambda: True)
    monkeypatch.setattr(adapter, "get_capabilities", _capabilities)

    adapter.initialize()

    response = adapter._transform_response(
        {
            "success": True,
            "reply": "done",
            "function_calls": [
                {
                    "type": "CarControl",
                    "domain": "airconditioner",
                    "action": "set_temp",
                    "param": {"temperature": 22},
                    "output": {"success": True},
                }
            ],
        }
    )

    assert response.text == "done"
    assert response.tool_calls == [
        {
            "name": "car_control",
            "args": {
                "domain": "airconditioner",
                "action": "set_temp",
                "param": {"temperature": 22},
            },
            "result": {"success": True},
        }
    ]


def test_generic_adapter_unwraps_protocol_arguments_field(monkeypatch):
    adapter = GenericAPIAdapter(api_endpoint="http://example.com")

    monkeypatch.setattr(adapter, "health_check", lambda: True)
    monkeypatch.setattr(adapter, "get_capabilities", lambda: {
        "response_format": {
            "text_field": "response",
            "tool_calls": {
                "enabled": True,
                "field": "tool_calls",
                "structure": {
                    "name_field": "name",
                    "args_fields": ["arguments"],
                    "result_field": "result",
                },
                "name_mapping": {},
            },
            "memory_operations": {"enabled": False},
        },
        "features": {},
    })

    adapter.initialize()

    response = adapter._transform_response(
        {
            "success": True,
            "response": "done",
            "tool_calls": [
                {
                    "name": "start_navigation",
                    "arguments": {"destination": "Oakmere Pavilion"},
                    "result": {"success": True},
                }
            ],
        }
    )

    assert response.tool_calls == [
        {
            "name": "start_navigation",
            "args": {"destination": "Oakmere Pavilion"},
            "result": {"success": True},
        }
    ]


def test_generic_adapter_reset_reports_protocol_errors(capsys):
    adapter = GenericAPIAdapter(api_endpoint="http://example.com")

    class DummyResponse:
        status_code = 200
        text = ""

        def json(self):
            return {
                "success": False,
                "message": "Reset incomplete",
                "errors": ["mem0 client not initialized"],
            }

    class DummySession:
        def post(self, *args, **kwargs):
            return DummyResponse()

    adapter._session = DummySession()

    assert adapter.reset_user_data() is False
    captured = capsys.readouterr()
    assert "Reset incomplete: mem0 client not initialized" in captured.out


def test_generic_adapter_sends_full_current_session_history():
    adapter = GenericAPIAdapter(api_endpoint="http://example.com")
    context = AssistantContext(
        current_time=datetime(2024, 6, 17, 10, 40),
        turns=[
            Turn(id=1, speaker="user", text="first user"),
            Turn(id=1, speaker="assistant", text="first assistant"),
            Turn(id=2, speaker="user", text="second user"),
            Turn(id=2, speaker="assistant", text="second assistant"),
            Turn(id=3, speaker="user", text="third user"),
            Turn(id=3, speaker="assistant", text="third assistant"),
        ],
        user_profile=UserProfile(
            name="Callum",
            gender="male",
            age=27,
            city="bramleigh",
            home_address="Home",
        ),
        current_location={"name": "Current Place", "coordinates": [120.1, 30.2]},
    )

    payload = adapter._build_chat_request("current message", context)

    assert payload["recent_conversation"].splitlines() == [
        "user: first user",
        "assistant: first assistant",
        "user: second user",
        "assistant: second assistant",
        "user: third user",
        "assistant: third assistant",
    ]

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from miletalk.assistants import AssistantType, create_assistant
from miletalk.assistants.generic.adapter import GenericAPIAdapter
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
    }

    for assistant_type in supported:
        config = get_assistant_config(assistant_type)
        if assistant_type == AssistantType.CARMENTA.value:
            assert config["enable_skills"] is False
        else:
            assert config["assistant_name"]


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

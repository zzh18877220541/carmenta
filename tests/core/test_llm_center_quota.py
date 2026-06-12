from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langchain_openai import ChatOpenAI

from miletalk.llm import get_llm
from miletalk.llm_center import (
    QuotaAwareChatOpenAI,
    _disable_llm_center_until_next_beijing_day,
    _is_llm_center_disabled,
    _is_llm_center_quota_error,
    _next_beijing_midnight,
    _normalize_openai_base_url,
)


def test_next_beijing_midnight_uses_next_calendar_day():
    now = datetime(2026, 5, 8, 23, 30, tzinfo=ZoneInfo("Asia/Shanghai"))

    assert _next_beijing_midnight(now) == datetime(
        2026, 5, 9, 0, 0, tzinfo=ZoneInfo("Asia/Shanghai")
    )


def test_quota_state_disables_until_future_midnight(tmp_path, monkeypatch):
    monkeypatch.setenv("LLM_CENTER_STATE_PATH", str(tmp_path / "state.json"))

    disabled_until = _disable_llm_center_until_next_beijing_day("quota exceeded")

    assert disabled_until.tzinfo == ZoneInfo("Asia/Shanghai")
    assert _is_llm_center_disabled(disabled_until - timedelta(seconds=1))
    assert not _is_llm_center_disabled(disabled_until)


def test_quota_error_detection_includes_daily_limit_signals():
    assert _is_llm_center_quota_error(RuntimeError("daily quota exceeded"))
    assert _is_llm_center_quota_error(RuntimeError("额度已用尽"))
    assert not _is_llm_center_quota_error(RuntimeError("temporary network failure"))


def test_normalize_openai_base_url_accepts_platform_or_protocol_url():
    assert _normalize_openai_base_url("https://example.com/llm") == "https://example.com/llm/v1"
    assert (
        _normalize_openai_base_url("https://example.com/llm/v1/chat/completions")
        == "https://example.com/llm/v1"
    )


def test_get_llm_prefers_llm_center_when_configured(tmp_path, monkeypatch):
    monkeypatch.setenv("API_KEY", "test-fallback-key")
    monkeypatch.setenv("BASE_URL", "https://fallback.example/v1")
    monkeypatch.setenv("DEEPSEEK", "fallback-model")
    monkeypatch.setenv("LLM_CENTER_API_KEY", "test-center-key")
    monkeypatch.setenv("LLM_CENTER_BASE_URL", "https://center.example/llm/v1")
    monkeypatch.setenv("LLM_CENTER_MODEL", "center-model")
    # Remove provider-specific override so LLM_CENTER_MODEL is used
    monkeypatch.delenv("LLM_CENTER_DEEPSEEK", raising=False)
    monkeypatch.setenv("LLM_CENTER_STATE_PATH", str(tmp_path / "state.json"))

    llm = get_llm("DEEPSEEK")

    assert isinstance(llm, QuotaAwareChatOpenAI)
    assert llm.model_name == "center-model"
    assert llm.fallback_llm.model_name == "fallback-model"


def test_get_llm_accepts_lowercase_provider_env_fallback(monkeypatch):
    monkeypatch.setenv("API_KEY", "test-fallback-key")
    monkeypatch.setenv("BASE_URL", "https://fallback.example/v1")
    monkeypatch.setenv("DEEPSEEK", "fallback-model")
    monkeypatch.delenv("LLM_CENTER_API_KEY", raising=False)

    llm = get_llm("deepseek")

    assert isinstance(llm, ChatOpenAI)
    assert llm.model_name == "fallback-model"


def test_llm_center_quota_error_falls_back_and_persists_state(tmp_path, monkeypatch):
    monkeypatch.setenv("LLM_CENTER_STATE_PATH", str(tmp_path / "state.json"))
    calls = []

    def fake_generate(self, *args, **kwargs):
        if isinstance(self, QuotaAwareChatOpenAI):
            calls.append("center")
            raise RuntimeError("quota exceeded")
        calls.append("fallback")
        return ChatResult(generations=[ChatGeneration(message=AIMessage(content="ok"))])

    monkeypatch.setattr(ChatOpenAI, "_generate", fake_generate)

    fallback = ChatOpenAI(
        model="fallback-model",
        api_key="test-fallback-key",
        base_url="https://fallback.example/v1",
    )
    llm = QuotaAwareChatOpenAI(
        model="center-model",
        api_key="test-center-key",
        base_url="https://center.example/llm/v1",
        fallback_llm=fallback,
    )

    result = llm.invoke([HumanMessage(content="hello")])

    assert result.content == "ok"
    assert calls == ["center", "fallback"]
    assert _is_llm_center_disabled()

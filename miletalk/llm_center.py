"""
LLM Center quota guard and fallback integration.

This module keeps provider-specific quota state out of the public LLM factory.
"""
from __future__ import annotations

import json
import logging
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Optional
from zoneinfo import ZoneInfo

from langchain_core.callbacks import AsyncCallbackManagerForLLMRun, CallbackManagerForLLMRun
from langchain_core.outputs import ChatResult
from langchain_openai import ChatOpenAI
from pydantic import ConfigDict


logger = logging.getLogger(__name__)

BEIJING_TZ = ZoneInfo("Asia/Shanghai")
LLM_CENTER_DEFAULT_BASE_URL = "https://llm-center.ali.modelbest.cn/llm/v1"
LLM_CENTER_INTERNAL_BASE_URL = "https://llm-center.ali.modelbest.co/llm/v1"
LLM_CENTER_STATE_FILE = "llm_center_quota_state.json"
LLM_CENTER_QUOTA_KEYWORDS = (
    "quota",
    "insufficient_quota",
    "rate limit",
    "rate_limit",
    "429",
    "限额",
    "额度",
    "余额",
    "用量",
)


def _llm_center_state_path() -> Path:
    """Return the persisted quota state path without exposing any secret."""
    configured = os.getenv("LLM_CENTER_STATE_PATH")
    if configured:
        return Path(configured)

    from miletalk.configs.paths import RUNTIME_DIR

    return Path(RUNTIME_DIR) / LLM_CENTER_STATE_FILE


def _read_llm_center_state() -> dict[str, Any]:
    path = _llm_center_state_path()
    if not path.exists():
        return {}

    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        logger.warning("LLM Center quota state unreadable, ignoring it: %s", exc)
        return {}


def _write_llm_center_state(state: dict[str, Any]) -> None:
    path = _llm_center_state_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(state, ensure_ascii=False, indent=2, sort_keys=True),
        encoding="utf-8",
    )


def _next_beijing_midnight(now: Optional[datetime] = None) -> datetime:
    current = now.astimezone(BEIJING_TZ) if now else datetime.now(BEIJING_TZ)
    tomorrow = current.date() + timedelta(days=1)
    return datetime.combine(tomorrow, datetime.min.time(), tzinfo=BEIJING_TZ)


def _is_llm_center_disabled(now: Optional[datetime] = None) -> bool:
    state = _read_llm_center_state()
    disabled_until = state.get("disabled_until")
    if not disabled_until:
        return False

    try:
        until = datetime.fromisoformat(disabled_until)
    except ValueError:
        return False

    current = now.astimezone(BEIJING_TZ) if now else datetime.now(BEIJING_TZ)
    return current < until.astimezone(BEIJING_TZ)


def _disable_llm_center_until_next_beijing_day(reason: str) -> datetime:
    disabled_until = _next_beijing_midnight()
    _write_llm_center_state({
        "disabled_until": disabled_until.isoformat(),
        "disabled_reason": reason[:300],
    })
    logger.warning("LLM Center disabled until %s after quota error", disabled_until.isoformat())
    return disabled_until


def _is_llm_center_quota_error(exc: BaseException) -> bool:
    status_code = getattr(exc, "status_code", None)
    error_text = str(exc).lower()
    if status_code == 429:
        return True
    return any(keyword in error_text for keyword in LLM_CENTER_QUOTA_KEYWORDS)


def _env_flag_enabled(name: str, default: bool = False) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def _normalize_openai_base_url(base_url: str) -> str:
    stripped = base_url.rstrip("/")
    if stripped.endswith("/chat/completions"):
        stripped = stripped[: -len("/chat/completions")]
    if stripped.endswith("/llm"):
        return f"{stripped}/v1"
    return stripped


def _llm_center_base_url() -> str:
    configured = os.getenv("LLM_CENTER_BASE_URL")
    if configured:
        return _normalize_openai_base_url(configured)
    if _env_flag_enabled("LLM_CENTER_USE_INTERNAL"):
        return LLM_CENTER_INTERNAL_BASE_URL
    return LLM_CENTER_DEFAULT_BASE_URL


def _llm_center_model(provider: str, fallback_model: str) -> str:
    provider_key = f"LLM_CENTER_{provider.upper()}"
    return (
        os.getenv(provider_key)
        or os.getenv("LLM_CENTER_MODEL")
        or fallback_model
    )


class QuotaAwareChatOpenAI(ChatOpenAI):
    """ChatOpenAI variant that falls back after LLM Center daily quota is exhausted."""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    fallback_llm: Optional[ChatOpenAI] = None
    fallback_label: str = "fallback"

    def _fallback_generate(
        self,
        messages,
        stop: Optional[list[str]] = None,
        run_manager: Optional[CallbackManagerForLLMRun] = None,
        **kwargs: Any,
    ) -> ChatResult:
        if self.fallback_llm is None:
            raise RuntimeError("fallback_llm is not configured")
        return self.fallback_llm._generate(
            messages,
            stop=stop,
            run_manager=run_manager,
            **kwargs,
        )

    async def _fallback_agenerate(
        self,
        messages,
        stop: Optional[list[str]] = None,
        run_manager: Optional[AsyncCallbackManagerForLLMRun] = None,
        **kwargs: Any,
    ) -> ChatResult:
        if self.fallback_llm is None:
            raise RuntimeError("fallback_llm is not configured")
        return await self.fallback_llm._agenerate(
            messages,
            stop=stop,
            run_manager=run_manager,
            **kwargs,
        )

    def _generate(
        self,
        messages,
        stop: Optional[list[str]] = None,
        run_manager: Optional[CallbackManagerForLLMRun] = None,
        **kwargs: Any,
    ) -> ChatResult:
        if self.fallback_llm is not None and _is_llm_center_disabled():
            return self._fallback_generate(messages, stop=stop, run_manager=run_manager, **kwargs)

        try:
            return super()._generate(messages, stop=stop, run_manager=run_manager, **kwargs)
        except Exception as exc:
            if self.fallback_llm is not None and _is_llm_center_quota_error(exc):
                _disable_llm_center_until_next_beijing_day(str(exc))
                return self._fallback_generate(messages, stop=stop, run_manager=run_manager, **kwargs)
            raise

    async def _agenerate(
        self,
        messages,
        stop: Optional[list[str]] = None,
        run_manager: Optional[AsyncCallbackManagerForLLMRun] = None,
        **kwargs: Any,
    ) -> ChatResult:
        if self.fallback_llm is not None and _is_llm_center_disabled():
            return await self._fallback_agenerate(messages, stop=stop, run_manager=run_manager, **kwargs)

        try:
            return await super()._agenerate(messages, stop=stop, run_manager=run_manager, **kwargs)
        except Exception as exc:
            if self.fallback_llm is not None and _is_llm_center_quota_error(exc):
                _disable_llm_center_until_next_beijing_day(str(exc))
                return await self._fallback_agenerate(messages, stop=stop, run_manager=run_manager, **kwargs)
            raise


def build_llm_center_chat_model(
    *,
    provider: str,
    fallback_model: str,
    fallback_llm: ChatOpenAI,
    temperature: float,
    max_tokens: int,
    model_kwargs: dict[str, Any],
    max_retries: int,
    timeout: int,
) -> Optional[QuotaAwareChatOpenAI]:
    center_api_key = os.getenv("LLM_CENTER_API_KEY")
    if not center_api_key or _env_flag_enabled("LLM_CENTER_DISABLED"):
        return None

    return QuotaAwareChatOpenAI(
        model=_llm_center_model(provider, fallback_model),
        api_key=center_api_key,
        base_url=_llm_center_base_url(),
        temperature=temperature,
        max_completion_tokens=max_tokens,
        model_kwargs=model_kwargs,
        max_retries=max_retries,
        timeout=timeout,
        fallback_llm=fallback_llm,
    )

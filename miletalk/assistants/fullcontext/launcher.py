# miletalk/assistants/fullcontext/launcher.py
"""
Full Context 服务器自动启动器（委托给通用 server_launcher）
"""
from pathlib import Path
from miletalk.assistants.server_launcher import (
    ensure_server_running as _ensure,
    shutdown_server as _shutdown,
)

_SERVER_SCRIPT = Path(__file__).parent / "server.py"
_ENV_FILE = Path(__file__).resolve().parents[3] / ".env.fullcontext"
_NAME = "fullcontext"


def ensure_server_running(
    endpoint: str = "http://localhost:8004",
    startup_timeout: float = 30.0,
) -> bool:
    return _ensure(
        name=_NAME,
        server_script=_SERVER_SCRIPT,
        endpoint=endpoint,
        env_file=_ENV_FILE,
        startup_timeout=startup_timeout,
    )


def shutdown_server():
    _shutdown(_NAME)

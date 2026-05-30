# miletalk/assistants/server_launcher.py
"""
通用服务器自动启动器

当外部助手类型（mem0 / letta / rag）需要本地服务器时，
如果服务器未运行，自动在后台启动子进程。
Pipeline 退出时自动关闭所有子进程。
"""
import atexit
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Optional, Dict

import requests


# 项目根目录
_PROJECT_ROOT = Path(__file__).resolve().parents[2]

# 全局子进程注册表：{name: Popen}
_server_processes: Dict[str, subprocess.Popen] = {}

# 是否已注册 atexit
_atexit_registered = False


def _is_server_running(endpoint: str, timeout: float = 3.0) -> bool:
    """检查服务器是否在运行（通过 /health 端点）"""
    try:
        resp = requests.get(f"{endpoint}/health", timeout=timeout)
        return resp.status_code == 200 and resp.json().get("status") == "ok"
    except Exception:
        return False


def _load_env_file(env_path: Path) -> dict:
    """从 .env 文件加载环境变量（不覆盖已有的）"""
    env_vars = {}
    if not env_path.exists():
        return env_vars
    with open(env_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" in line:
                key, _, value = line.partition("=")
                key = key.strip()
                value = value.strip()
                env_vars[key] = value
    return env_vars


def _shutdown_all():
    """关闭所有自动启动的服务器子进程"""
    for name in list(_server_processes.keys()):
        shutdown_server(name)


def shutdown_server(name: str):
    """关闭指定名称的自动启动的服务器子进程"""
    proc = _server_processes.get(name)
    if proc is not None and proc.poll() is None:
        print(f"🛑 [{name}] 正在关闭自动启动的服务器 (pid={proc.pid})...")
        proc.terminate()
        try:
            proc.wait(timeout=5)
            print(f"🛑 [{name}] 服务器已关闭")
        except subprocess.TimeoutExpired:
            proc.kill()
            print(f"🛑 [{name}] 服务器已强制终止")
    _server_processes.pop(name, None)


def ensure_server_running(
    name: str,
    server_script: Path,
    endpoint: str,
    env_file: Optional[Path] = None,
    startup_timeout: float = 30.0,
    poll_interval: float = 1.0,
) -> bool:
    """
    确保指定服务器正在运行，如果没有则自动启动。
    
    Args:
        name: 服务器名称（用于日志和进程管理）
        server_script: 服务器脚本路径
        endpoint: 服务器健康检查端点（如 http://localhost:8001）
        env_file: 可选的 .env 文件路径
        startup_timeout: 等待启动的超时时间（秒）
        poll_interval: 轮询间隔（秒）
        
    Returns:
        bool: 服务器是否就绪
    """
    global _atexit_registered

    # 1) 已经在运行
    if _is_server_running(endpoint):
        return True

    # 2) 尝试启动
    print(f"🚀 [{name}] 服务器未运行，正在自动启动...")
    print(f"   脚本: {server_script}")

    # 构建环境变量
    env = os.environ.copy()
    existing_pp = env.get("PYTHONPATH", "")
    project_root = str(_PROJECT_ROOT)
    if project_root not in existing_pp.split(os.pathsep):
        env["PYTHONPATH"] = f"{project_root}{os.pathsep}{existing_pp}" if existing_pp else project_root
    if env_file and env_file.exists():
        file_vars = _load_env_file(env_file)
        for k, v in file_vars.items():
            if k not in env:
                env[k] = v
        print(f"   环境: 已加载 {env_file.name} ({len(file_vars)} 个变量)")
    elif env_file:
        print(f"   ⚠️  未找到 {env_file}，使用当前环境变量")

    try:
        proc = subprocess.Popen(
            [sys.executable, str(server_script)],
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
        )
    except Exception as e:
        print(f"   ❌ 启动失败: {e}")
        return False

    _server_processes[name] = proc

    # 注册退出时自动关闭（只注册一次）
    if not _atexit_registered:
        atexit.register(_shutdown_all)
        _atexit_registered = True

    print(f"   pid={proc.pid}，等待就绪 (最多 {startup_timeout:.0f}s)...")

    # 3) 等待就绪
    elapsed = 0.0
    while elapsed < startup_timeout:
        if proc.poll() is not None:
            stdout_data = proc.stdout.read().decode("utf-8", errors="replace") if proc.stdout else ""
            print(f"   ❌ 服务器进程已退出 (exit_code={proc.returncode})")
            if stdout_data:
                lines = stdout_data.strip().split("\n")
                for line in lines[-10:]:
                    print(f"      {line}")
            _server_processes.pop(name, None)
            return False

        if _is_server_running(endpoint, timeout=2.0):
            print(f"   ✅ [{name}] 服务器已就绪 ({elapsed:.1f}s)")
            return True

        time.sleep(poll_interval)
        elapsed += poll_interval

    # 超时
    print(f"   ❌ 等待超时 ({startup_timeout:.0f}s)，服务器未就绪")
    shutdown_server(name)
    return False

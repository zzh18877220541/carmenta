"""
全局配置模块 - 向后兼容 shim

所有配置已迁移至 miletalk/configs/ 子模块。
此文件保留以确保 `from miletalk.config import XXX` 的旧写法仍然可用。
"""
from miletalk.configs import *  # noqa: F401,F403

"""Backward-compat shim. Canonical location: miletalk.world.sandbox_map.

Re-exports from miletalk.world.sandbox_map during the build/runtime
layering refactor. New code should import from miletalk.world.sandbox_map
directly.
"""

from miletalk.world.sandbox_map import (  # noqa: F401
    SandboxMapClient,
    get_sandbox_map_client,
)

__all__ = ["SandboxMapClient", "get_sandbox_map_client"]

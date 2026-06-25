"""Backward-compat shim. Canonical location: miletalk.world.map_provider.

Re-exports from miletalk.world.map_provider during the build/runtime
layering refactor. New code should import from miletalk.world.map_provider
directly.
"""

from miletalk.world.map_provider import (  # noqa: F401
    get_map_provider,
    is_map_available,
)

__all__ = ["get_map_provider", "is_map_available"]

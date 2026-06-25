"""Backward-compat shim. Canonical location: miletalk.world.map_types.

Re-exports from miletalk.world.map_types during the build/runtime layering
refactor. New code should import from miletalk.world.map_types directly.
"""

from miletalk.world.map_types import POIResult, RouteResult  # noqa: F401

__all__ = ["POIResult", "RouteResult"]

"""Synthetic world static data generation and schemas."""
from miletalk.data_catalog.world.schema import (
    CITY_REGISTRY,
    SUPPORTED_SLUGS,
    World,
    resolve_city,
)
from miletalk.data_catalog.world.generator import generate_world, world_dir_for

__all__ = [
    "CITY_REGISTRY",
    "SUPPORTED_SLUGS",
    "World",
    "resolve_city",
    "generate_world",
    "world_dir_for",
]

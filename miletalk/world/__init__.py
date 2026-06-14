"""离线世界沙盒 - 合成虚拟城市的生成与静态数据

对外入口：
    from miletalk.world import generate_world, World, resolve_city
"""

from miletalk.world.schema import (
    CITY_REGISTRY,
    SUPPORTED_SLUGS,
    AnchorEntry,
    CityInfo,
    RoadEdge,
    RoadNode,
    World,
    WorldMeta,
    WorldPOI,
    resolve_city,
)
from miletalk.world.generator import generate_world, world_dir_for
from miletalk.world.name_validator import (
    BLOCKING_LEVELS,
    build_collision_report,
    collect_world_names,
    scan_gazetteers,
    validate_candidates,
)
from miletalk.world.lexicon_builder import LexiconBuilder, StemGenerator

__all__ = [
    "CITY_REGISTRY",
    "SUPPORTED_SLUGS",
    "AnchorEntry",
    "CityInfo",
    "RoadEdge",
    "RoadNode",
    "World",
    "WorldMeta",
    "WorldPOI",
    "generate_world",
    "resolve_city",
    "world_dir_for",
    # name validation & lexicon building
    "BLOCKING_LEVELS",
    "build_collision_report",
    "collect_world_names",
    "scan_gazetteers",
    "validate_candidates",
    "LexiconBuilder",
    "StemGenerator",
]

"""离线世界沙盒 - 静态数据模型与读写

合成虚拟城市的数据 schema（OSM-like 三表精简版）：

- WorldMeta:   世界元信息（seed / 版本 / content hash，复现治理）
- RoadNode:    路网节点（交叉口）
- RoadEdge:    路网边（带道路名 / 等级 / 限速）
- WorldPOI:    兴趣点（锚定到路网边，带别名 / 品牌 / 评分等检索字段）
- AnchorEntry: 记忆锚点（可混淆 POI 对，供 screenwriter 绑定测试链）
- World:       以上数据的内存容器，负责目录级读写

产物目录结构（data/world/<city_slug>/）：
    world_meta.json   元信息
    roads.json        {"nodes": [...], "edges": [...]}
    pois.json         {"pois": [...]}
    anchors.json      {"confusable_pairs": [...], "road_names": [...]}
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple

SCHEMA_VERSION = "1"
# 词库碰撞校验后替换 89 条脏词 + 城市名修正（Wrenfield→Presfield, Sedgemoor→Dunhallow）
GENERATOR_VERSION = "2.1.0"


# ============================================================
# 城市注册表
# ============================================================

@dataclass(frozen=True)
class CityInfo:
    """支持的城市（纯虚构英文城市名，内容全合成，防预训练污染）"""
    name: str             # 虚构英文城市名（展示名 / 地址拼接用）
    slug: str             # 目录名 = 城市名小写
    center: Tuple[float, float]  # (lng, lat) 仅用于生成合理坐标，不对应真实城市
    area_code: str        # 电话区号（生成 POI 电话用）
    tier: str = "main"    # main=评测主城（全量 POI）| hometown=老家城（缩量 POI）


# 旧中文 slug → 新虚构英文城市名 的迁移映射（仅供文档/追溯，运行时用 CITY_REGISTRY）：
#   hangzhou → Bramleigh    shanghai → Costermere   beijing  → Aldermere
#   shenzhen → Veldpost     guangzhou→ Marrowden    chengdu  → Pellmont
#   nanjing  → Thornwick    dalian   → Caldwater    shantou  → Dunhallow (slug=sedgemoor)
#   xian     → Hollantry    yichang  → Presfield    (slug=wrenfield)
#   luoyang  → Ostmere      yangzhou → Quillborough yibin    → Larkholt
CITY_REGISTRY: Dict[str, CityInfo] = {
    # 评测主城（用户档案 city 字段）
    "bramleigh": CityInfo("Bramleigh", "bramleigh", (120.155, 30.274), "0571"),
    "costermere": CityInfo("Costermere", "costermere", (121.474, 31.230), "021"),
    "aldermere": CityInfo("Aldermere", "aldermere", (116.397, 39.908), "010"),
    "veldpost": CityInfo("Veldpost", "veldpost", (114.058, 22.543), "0755"),
    "marrowden": CityInfo("Marrowden", "marrowden", (113.264, 23.129), "020"),
    "pellmont": CityInfo("Pellmont", "pellmont", (104.066, 30.573), "028"),
    # 老家城市（用户档案 hometown_city 字段，回老家场景的终点城）
    "thornwick": CityInfo("Thornwick", "thornwick", (118.797, 32.060), "025", tier="hometown"),
    "caldwater": CityInfo("Caldwater", "caldwater", (121.614, 38.914), "0411", tier="hometown"),
    "sedgemoor": CityInfo("Dunhallow", "sedgemoor", (116.682, 23.354), "0754", tier="hometown"),
    "hollantry": CityInfo("Hollantry", "hollantry", (108.940, 34.341), "029", tier="hometown"),
    "wrenfield": CityInfo("Presfield", "wrenfield", (111.286, 30.692), "0717", tier="hometown"),
    "ostmere": CityInfo("Ostmere", "ostmere", (112.454, 34.620), "0379", tier="hometown"),
    "quillborough": CityInfo("Quillborough", "quillborough", (119.413, 32.394), "0514", tier="hometown"),
    "larkholt": CityInfo("Larkholt", "larkholt", (104.643, 28.752), "0831", tier="hometown"),
}

_SLUG_TO_CITY = {info.slug: info for info in CITY_REGISTRY.values()}
_NAME_TO_CITY = {info.name.lower(): info for info in CITY_REGISTRY.values()}

# 旧 6 个评测主城 (hangzhou/shanghai/beijing/shenzhen/guangzhou/chengdu) 映射到的新 slug。
# 其他模块（如 address_provider）import 此列表确定全量 POI 主城集合。
SUPPORTED_SLUGS: List[str] = [
    "bramleigh",   # ← hangzhou
    "costermere",  # ← shanghai
    "aldermere",   # ← beijing
    "veldpost",    # ← shenzhen
    "marrowden",   # ← guangzhou
    "pellmont",    # ← chengdu
]


def resolve_city(city: str) -> CityInfo:
    """按英文城市名或 slug 解析城市（大小写不敏感）"""
    key = city.strip().lower()
    if key in _SLUG_TO_CITY:
        return _SLUG_TO_CITY[key]
    if key in _NAME_TO_CITY:
        return _NAME_TO_CITY[key]
    raise ValueError(f"未注册的城市: {city}（支持: {', '.join(_SLUG_TO_CITY)}）")


# ============================================================
# 路网
# ============================================================

@dataclass
class RoadNode:
    """路网节点（交叉口）"""
    id: str
    lng: float
    lat: float


@dataclass
class RoadEdge:
    """路网边：两个节点之间的直线路段，同名边连成一条道路"""
    id: str
    start_node: str
    end_node: str
    name: str             # 道路名（确定性生成 = 记忆锚点）
    road_class: str       # "avenue"(主干道) | "street"(次干道)
    speed_kmh: int        # 自由流限速
    length_m: float


# ============================================================
# POI
# ============================================================

@dataclass
class WorldPOI:
    """合成 POI（字段面向 POIResult 的消费需求设计）"""
    id: str
    name: str
    category: str                 # 框架内类型键（residential/office/gym/...）
    type_name: str                # 中文分类显示名（对齐 POIResult.type_name）
    district: str                 # 合成区名（展示形式 "{Stem} District"）
    address: str                  # "{number} {RoadName}, {DistrictName} District, {CityName}"
    lng: float
    lat: float
    edge_id: str                  # 锚定的路网边
    road_name: str
    aliases: List[str] = field(default_factory=list)  # 检索别名（品牌/品类/子类型关键词）
    subtype: Optional[str] = None  # 细分（学校学段 / 餐厅菜系等）
    brand: Optional[str] = None
    tel: Optional[str] = None
    rating: Optional[str] = None
    cost: Optional[str] = None


# ============================================================
# 记忆锚点
# ============================================================

@dataclass
class AnchorEntry:
    """一组可混淆 POI（同品牌多分店 / 近似名），供测试链构造干扰项"""
    kind: str                     # "same_brand" | "similar_name"
    poi_ids: List[str]
    names: List[str]


# ============================================================
# 世界容器与读写
# ============================================================

@dataclass
class WorldMeta:
    city_name: str
    city_slug: str
    center: Tuple[float, float]
    world_seed: int
    semantic_seed: int
    generator_version: str
    schema_version: str
    content_hash: str
    counts: Dict[str, int] = field(default_factory=dict)
    bbox: Optional[List[float]] = None  # [min_lng, min_lat, max_lng, max_lat]


@dataclass
class World:
    """一座城市的完整离线世界数据"""
    meta: WorldMeta
    nodes: List[RoadNode]
    edges: List[RoadEdge]
    pois: List[WorldPOI]
    anchors: List[AnchorEntry]

    # ---- 派生索引（运行时构建，不落盘） ----
    def node_by_id(self) -> Dict[str, RoadNode]:
        return {n.id: n for n in self.nodes}

    def poi_by_id(self) -> Dict[str, WorldPOI]:
        return {p.id: p for p in self.pois}

    # ---- content hash ----
    def compute_content_hash(self) -> str:
        """对全部世界内容（不含 meta.content_hash 自身）做 sha256，用于复现校验"""
        payload = {
            "city": self.meta.city_slug,
            "world_seed": self.meta.world_seed,
            "semantic_seed": self.meta.semantic_seed,
            "generator_version": self.meta.generator_version,
            "schema_version": self.meta.schema_version,
            "nodes": [asdict(n) for n in self.nodes],
            "edges": [asdict(e) for e in self.edges],
            "pois": [asdict(p) for p in self.pois],
            "anchors": [asdict(a) for a in self.anchors],
        }
        blob = json.dumps(payload, ensure_ascii=False, sort_keys=True)
        return hashlib.sha256(blob.encode("utf-8")).hexdigest()

    # ---- 落盘 / 加载 ----
    def save(self, world_dir: Path) -> None:
        world_dir.mkdir(parents=True, exist_ok=True)
        self.meta.content_hash = self.compute_content_hash()
        _dump_json(world_dir / "world_meta.json", asdict(self.meta))
        _dump_json(world_dir / "roads.json", {
            "nodes": [asdict(n) for n in self.nodes],
            "edges": [asdict(e) for e in self.edges],
        })
        _dump_json(world_dir / "pois.json", {"pois": [asdict(p) for p in self.pois]})
        _dump_json(world_dir / "anchors.json", {
            "confusable_pairs": [asdict(a) for a in self.anchors],
            "road_names": sorted({e.name for e in self.edges}),
        })

    @classmethod
    def load(cls, world_dir: Path) -> "World":
        meta_raw = _load_json(world_dir / "world_meta.json")
        meta_raw["center"] = tuple(meta_raw["center"])
        meta = WorldMeta(**meta_raw)
        roads_raw = _load_json(world_dir / "roads.json")
        pois_raw = _load_json(world_dir / "pois.json")
        anchors_raw = _load_json(world_dir / "anchors.json")
        return cls(
            meta=meta,
            nodes=[RoadNode(**n) for n in roads_raw["nodes"]],
            edges=[RoadEdge(**e) for e in roads_raw["edges"]],
            pois=[WorldPOI(**p) for p in pois_raw["pois"]],
            anchors=[AnchorEntry(**a) for a in anchors_raw["confusable_pairs"]],
        )


def _dump_json(path: Path, data: dict) -> None:
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True),
        encoding="utf-8",
    )


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))

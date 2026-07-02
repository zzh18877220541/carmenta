"""离线世界沙盒 - 程序化城市生成器

两段式生成（参照 DeliveryBench 的 geometry → semantic 流水线）：

- Stage 1 geometry：扰动网格路网（主干道 + 次干道），确定性道路命名
- Stage 2 semantic：分区模型放置 POI（住宅/商务/混合/城郊四类分区），
  词库组合命名（零 LLM），并构造 anchor manifest（可混淆 POI 对）

全面英文化（防预训练污染）：城市名、路名、区名、POI 名均为纯虚构英文，
词库切换为 en_lexicon.yaml。地址格式固定为跨模块契约：
    "{number} {RoadName}, {DistrictName} District, {CityName}"
路名格式："{Stem} Avenue"（主干道，后缀取 road_suffixes_avenue）/
         "{Stem} Street"（普通街，后缀取 road_suffixes_street）。
区名以 stem 存储于 _District.name，展示与落盘（WorldPOI.district）均为
"{Stem} District"——保证 POI 名 / 地址 / 区字段三者一致（midpoint cell 决定 edge_district）。

确定性保证：
- world_seed 决定路网几何，semantic_seed 决定 POI / 命名
- 词库（data/world/lexicons/en_lexicon.yaml）属于世界版本的一部分
- 同 (city, world_seed, semantic_seed, lexicon, generator_version) → 字节级一致产物

使用：
    from miletalk.data_catalog.world.generator import generate_world
    world = generate_world("Bramleigh", world_seed=42, semantic_seed=43)
    world.save(Path("data/world/bramleigh"))
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import yaml

from miletalk.configs import DATA_DIR
from miletalk.data_catalog.world.schema import (
    GENERATOR_VERSION,
    SCHEMA_VERSION,
    AnchorEntry,
    CityInfo,
    RoadEdge,
    RoadNode,
    World,
    WorldMeta,
    WorldPOI,
    resolve_city,
)

LEXICON_PATH = DATA_DIR / "world" / "lexicons" / "en_lexicon.yaml"

# ============================================================
# 生成参数（属于 generator_version 的一部分，改动需升版本号）
# ============================================================

GRID_LINES = 12            # 每个走向的道路条数（12×12 网格）
SPACING_M = 700.0          # 相邻道路基准间距（米）
SPACING_JITTER_M = 150.0   # 道路位置抖动
NODE_JITTER_M = 50.0       # 交叉口抖动
ARTERIAL_EVERY = 3         # 每隔几条是主干道
AVENUE_SPEED = 60          # 主干道限速 km/h
STREET_SPEED = 40          # 次干道限速 km/h
EDGE_DROP_RATE = 0.06      # 随机去边比例（制造非完美网格）

# 每类 POI 的基准数量（scale=1.0 时）
CATEGORY_COUNTS: Dict[str, int] = {
    "residential": 60,
    "office": 60,
    "restaurant": 78,
    "cafe": 30,
    "supermarket": 30,
    "mall": 18,
    "gym": 25,
    "hospital": 14,
    "pharmacy": 28,
    "school": 36,          # 按学段细分：幼儿园/小学/初级中学/高级中学
    "training": 22,
    "cinema": 14,
    "park": 18,
    "bank": 24,
    "car_dealer": 24,
    "gas_station": 24,
    "charging_station": 18,
    "scenic": 10,
    "hotel": 12,
    "airport": 1,
    "railway_station": 2,
}

# 英文分类显示名（对齐 POIResult.type_name 的消费习惯）
CATEGORY_TYPE_NAMES: Dict[str, str] = {
    "residential": "Residential Complex",
    "office": "Office Building",
    "restaurant": "Restaurant",
    "cafe": "Cafe",
    "supermarket": "Supermarket",
    "mall": "Shopping Mall",
    "gym": "Fitness Center",
    "hospital": "Hospital",
    "pharmacy": "Pharmacy",
    "school": "School",
    "training": "Training Center",
    "cinema": "Cinema",
    "park": "Park",
    "bank": "Bank",
    "car_dealer": "Auto Dealership",
    "gas_station": "Gas Station",
    "charging_station": "Charging Station",
    "scenic": "Scenic Spot",
    "hotel": "Hotel",
    "airport": "Airport",
    "railway_station": "Railway Station",
}

# 分区 → 各类 POI 的放置权重（0 表示不放）
ZONE_AFFINITY: Dict[str, Dict[str, float]] = {
    "business": {
        "office": 5.0, "restaurant": 2.5, "cafe": 3.0, "mall": 2.5, "bank": 3.0,
        "gym": 2.0, "cinema": 1.5, "hotel": 2.5, "supermarket": 1.0, "pharmacy": 1.0,
        "charging_station": 1.5, "hospital": 0.5, "residential": 0.5, "training": 1.0,
        "park": 0.5, "school": 0.3, "gas_station": 0.5, "car_dealer": 0.2, "scenic": 0.2,
        "airport": 0.0, "railway_station": 1.0,
    },
    "residential": {
        "residential": 5.0, "school": 4.0, "pharmacy": 3.0, "supermarket": 3.0,
        "training": 3.0, "park": 2.0, "restaurant": 2.0, "cafe": 1.5, "gym": 1.5,
        "bank": 1.5, "hospital": 1.5, "cinema": 1.0, "mall": 1.0, "office": 0.5,
        "gas_station": 1.0, "charging_station": 1.0, "hotel": 0.5, "car_dealer": 0.3,
        "scenic": 0.3, "airport": 0.0, "railway_station": 0.3,
    },
    "mixed": {
        "residential": 2.0, "office": 2.0, "restaurant": 2.0, "cafe": 2.0,
        "supermarket": 2.0, "mall": 1.5, "gym": 2.0, "hospital": 1.5, "pharmacy": 2.0,
        "school": 1.5, "training": 2.0, "cinema": 1.5, "park": 1.5, "bank": 2.0,
        "car_dealer": 1.0, "gas_station": 2.0, "charging_station": 1.5,
        "scenic": 0.5, "hotel": 1.5, "airport": 0.0, "railway_station": 1.0,
    },
    "suburban": {
        "car_dealer": 4.0, "gas_station": 3.0, "charging_station": 2.5, "scenic": 4.0,
        "park": 2.0, "residential": 2.0, "school": 1.0, "supermarket": 1.0,
        "restaurant": 1.0, "hospital": 0.5, "pharmacy": 0.8, "hotel": 1.5,
        "office": 0.3, "cafe": 0.5, "gym": 0.5, "mall": 0.3, "training": 0.5,
        "cinema": 0.3, "bank": 0.5, "airport": 1.0, "railway_station": 1.0,
    },
}

SCHOOL_SUBTYPE_PLAN: List[Tuple[str, int]] = [
    ("Kindergarten", 12),
    ("Primary School", 10),
    ("Middle School", 8),
    ("High School", 6),
]

# 同品牌多分店连锁计划：category → (品牌数, 每品牌分店数)
CHAIN_PLAN: Dict[str, Tuple[int, int]] = {
    "gym": (2, 3),
    "cafe": (3, 3),
    "supermarket": (3, 3),
    "pharmacy": (2, 3),
    "restaurant": (2, 3),
}

SIMILAR_NAME_PAIRS = 6     # 近似名小区对数量
COST_RANGES: Dict[str, Tuple[int, int]] = {
    "restaurant": (35, 220),
    "cafe": (25, 60),
    "cinema": (40, 80),
    "hotel": (260, 900),
}
RATED_CATEGORIES = {"restaurant", "cafe", "cinema", "hotel", "scenic", "gym", "mall"}


# ============================================================
# 几何工具
# ============================================================

def _meters_to_lnglat(center: Tuple[float, float], dx_m: float, dy_m: float) -> Tuple[float, float]:
    """以城市中心为原点，把米偏移转为 (lng, lat)"""
    lng0, lat0 = center
    dlng = dx_m / (111320.0 * math.cos(math.radians(lat0)))
    dlat = dy_m / 110540.0
    return (round(lng0 + dlng, 6), round(lat0 + dlat, 6))


def _dist_m(a: Tuple[float, float], b: Tuple[float, float], lat0: float) -> float:
    """两个 (lng, lat) 间的近似距离（米，等矩形投影）"""
    kx = 111320.0 * math.cos(math.radians(lat0))
    ky = 110540.0
    return math.hypot((a[0] - b[0]) * kx, (a[1] - b[1]) * ky)


# ============================================================
# 词库
# ============================================================

def load_lexicon(path: Optional[Path] = None) -> dict:
    lex_path = path or LEXICON_PATH
    with open(lex_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


# ============================================================
# Stage 1: geometry
# ============================================================

@dataclass
class _Geometry:
    nodes: List[RoadNode]
    edges: List[RoadEdge]
    # 网格辅助信息（semantic 阶段分区用）
    line_pos_x: List[float]   # 各 NS 道路的 x（米）
    line_pos_y: List[float]   # 各 EW 道路的 y（米）
    node_grid: Dict[Tuple[int, int], str]  # (ix, iy) → node_id


def _gen_line_positions(rng: random.Random, count: int) -> List[float]:
    """生成一组道路位置（米），围绕 0 居中，间距带抖动"""
    gaps = [SPACING_M + rng.uniform(-SPACING_JITTER_M, SPACING_JITTER_M) for _ in range(count - 1)]
    positions = [0.0]
    for g in gaps:
        positions.append(positions[-1] + g)
    offset = positions[-1] / 2
    return [p - offset for p in positions]


def _build_geometry(rng: random.Random, city: CityInfo, road_names: Dict[str, List[str]]) -> _Geometry:
    xs = _gen_line_positions(rng, GRID_LINES)
    ys = _gen_line_positions(rng, GRID_LINES)

    nodes: List[RoadNode] = []
    node_grid: Dict[Tuple[int, int], str] = {}
    coord: Dict[str, Tuple[float, float]] = {}
    for ix, x in enumerate(xs):
        for iy, y in enumerate(ys):
            jx = x + rng.uniform(-NODE_JITTER_M, NODE_JITTER_M)
            jy = y + rng.uniform(-NODE_JITTER_M, NODE_JITTER_M)
            lng, lat = _meters_to_lnglat(city.center, jx, jy)
            nid = f"n{ix}_{iy}"
            nodes.append(RoadNode(id=nid, lng=lng, lat=lat))
            node_grid[(ix, iy)] = nid
            coord[nid] = (lng, lat)

    ns_names = road_names["ns"]
    ew_names = road_names["ew"]
    lat0 = city.center[1]

    edges: List[RoadEdge] = []
    eid = 0
    for ix in range(GRID_LINES):           # 纵向（NS）道路：固定 ix，沿 iy 连
        arterial = ix % ARTERIAL_EVERY == 0
        for iy in range(GRID_LINES - 1):
            a, b = node_grid[(ix, iy)], node_grid[(ix, iy + 1)]
            edges.append(RoadEdge(
                id=f"e{eid}", start_node=a, end_node=b, name=ns_names[ix],
                road_class="avenue" if arterial else "street",
                speed_kmh=AVENUE_SPEED if arterial else STREET_SPEED,
                length_m=round(_dist_m(coord[a], coord[b], lat0), 1),
            ))
            eid += 1
    for iy in range(GRID_LINES):           # 横向（EW）道路：固定 iy，沿 ix 连
        arterial = iy % ARTERIAL_EVERY == 0
        for ix in range(GRID_LINES - 1):
            a, b = node_grid[(ix, iy)], node_grid[(ix + 1, iy)]
            edges.append(RoadEdge(
                id=f"e{eid}", start_node=a, end_node=b, name=ew_names[iy],
                road_class="avenue" if arterial else "street",
                speed_kmh=AVENUE_SPEED if arterial else STREET_SPEED,
                length_m=round(_dist_m(coord[a], coord[b], lat0), 1),
            ))
            eid += 1

    edges = _drop_edges_keep_connected(rng, nodes, edges)
    return _Geometry(nodes=nodes, edges=edges, line_pos_x=xs, line_pos_y=ys, node_grid=node_grid)


def _drop_edges_keep_connected(
    rng: random.Random, nodes: List[RoadNode], edges: List[RoadEdge]
) -> List[RoadEdge]:
    """随机去掉部分次干道边制造不规则感，但保持全图连通"""
    target_drop = int(len(edges) * EDGE_DROP_RATE)
    kept = list(edges)
    candidates = [e for e in kept if e.road_class == "street"]
    rng.shuffle(candidates)
    dropped = 0
    for cand in candidates:
        if dropped >= target_drop:
            break
        trial = [e for e in kept if e.id != cand.id]
        if _is_connected(nodes, trial):
            kept = trial
            dropped += 1
    return kept


def _is_connected(nodes: Sequence[RoadNode], edges: Sequence[RoadEdge]) -> bool:
    adj: Dict[str, List[str]] = {n.id: [] for n in nodes}
    for e in edges:
        adj[e.start_node].append(e.end_node)
        adj[e.end_node].append(e.start_node)
    start = nodes[0].id
    seen = {start}
    stack = [start]
    while stack:
        cur = stack.pop()
        for nxt in adj[cur]:
            if nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
    return len(seen) == len(nodes)


# ============================================================
# Stage 2: semantic
# ============================================================

@dataclass
class _District:
    name: str               # 区名 stem（展示 / 落盘为 "{name} District"）
    zone: str               # business | residential | mixed | suburban
    cell_range: Tuple[int, int, int, int]  # (ix_min, ix_max, iy_min, iy_max) 含端点，按"格"计


def _make_road_names(rng: random.Random, lexicon: dict) -> Dict[str, List[str]]:
    """为 NS / EW 两个走向生成不重复道路名；主干道倾向用大道后缀。

    路名格式："{Stem} {Suffix}"（如 "Ashby Avenue" / "Briar Street"）。
    """
    stems = list(lexicon["road_stems"])
    rng.shuffle(stems)
    if len(stems) < GRID_LINES * 2:
        raise ValueError("road_stems 词库不足以命名全部道路")
    av_sfx = lexicon["road_suffixes_avenue"]
    st_sfx = lexicon["road_suffixes_street"]

    names: List[str] = []
    for i in range(GRID_LINES * 2):
        arterial = (i % GRID_LINES) % ARTERIAL_EVERY == 0
        sfx = rng.choice(av_sfx) if arterial and rng.random() < 0.6 else rng.choice(st_sfx)
        names.append(f"{stems[i]} {sfx}")
    return {"ns": names[:GRID_LINES], "ew": names[GRID_LINES:]}


def _district_display(stem: str) -> str:
    """区名展示/落盘形式（与地址模板共用，保证三者一致）"""
    return f"{stem} District"


def _format_address(city: CityInfo, district_stem: str, road_name: str, number: int) -> str:
    """跨模块地址契约：'{number} {RoadName}, {DistrictName} District, {CityName}'"""
    return f"{number} {road_name}, {_district_display(district_stem)}, {city.name}"


def _make_districts(rng: random.Random, lexicon: dict, city_ordinal: int) -> List[_District]:
    """网格切五区：中央商务区 + 四个象限。

    区名 stem 跨城零重复：用固定 seed 打乱全池后，按城市在注册表中的序号
    切出互不相交的 5 个 stem（city_ordinal*5 起的连续块）。池容量需 ≥ 城市数*5。
    """
    pool = list(lexicon["district_stems"])
    # 固定 seed 打乱（与 city/semantic_seed 无关），保证切块顺序稳定且确定性
    random.Random("district_pool:v2").shuffle(pool)
    base = city_ordinal * 5
    if base + 5 > len(pool):
        raise ValueError("district_stems 词库不足以为所有城市分配互不相交的区名")
    stems = pool[base:base + 5]
    rng.shuffle(stems)                      # 城内顺序（决定哪个 stem 落到哪个 zone）随 semantic rng
    n = GRID_LINES - 1                     # 格数
    mid_lo, mid_hi = n // 2 - 2, n // 2 + 1
    quadrant_zones = ["residential", "residential", "mixed", "suburban"]
    rng.shuffle(quadrant_zones)
    half = n // 2
    quads = [
        (0, half, 0, half), (half + 1, n - 1, 0, half),
        (0, half, half + 1, n - 1), (half + 1, n - 1, half + 1, n - 1),
    ]
    districts = [_District(name=stems[0], zone="business",
                           cell_range=(mid_lo, mid_hi, mid_lo, mid_hi))]
    for i, quad in enumerate(quads):
        districts.append(_District(name=stems[i + 1], zone=quadrant_zones[i], cell_range=quad))
    return districts


def _cell_of_point(geo: _Geometry, x_m: float, y_m: float) -> Tuple[int, int]:
    def locate(pos: float, lines: List[float]) -> int:
        for i in range(len(lines) - 1):
            if pos <= lines[i + 1]:
                return i
        return len(lines) - 2
    return (locate(x_m, geo.line_pos_x), locate(y_m, geo.line_pos_y))


def _district_of_cell(districts: List[_District], cell: Tuple[int, int]) -> _District:
    cx, cy = cell
    for d in districts:                    # business 区在前，优先命中
        x0, x1, y0, y1 = d.cell_range
        if x0 <= cx <= x1 and y0 <= cy <= y1:
            return d
    return districts[-1]


class _SemanticStage:
    """POI 放置 + 命名 + anchor manifest"""

    def __init__(self, rng: random.Random, city: CityInfo, geo: _Geometry,
                 districts: List[_District], lexicon: dict):
        self.rng = rng
        self.city = city
        self.geo = geo
        self.districts = districts
        self.lexicon = lexicon
        self.node_coord = {n.id: (n.lng, n.lat) for n in geo.nodes}
        self.used_names: set = set()
        self.pois: List[WorldPOI] = []
        self.anchors: List[AnchorEntry] = []
        self._poi_seq = 0
        # 边 → 所属区（按中点格归属）
        self.edge_district: Dict[str, _District] = {}
        lng0, lat0 = city.center
        kx = 111320.0 * math.cos(math.radians(lat0))
        ky = 110540.0
        for e in geo.edges:
            ax, ay = self.node_coord[e.start_node]
            bx, by = self.node_coord[e.end_node]
            mx_m = ((ax + bx) / 2 - lng0) * kx
            my_m = ((ay + by) / 2 - lat0) * ky
            cell = _cell_of_point(geo, mx_m, my_m)
            self.edge_district[e.id] = _district_of_cell(districts, cell)
        self.edges_by_zone: Dict[str, List[RoadEdge]] = {}
        for e in geo.edges:
            self.edges_by_zone.setdefault(self.edge_district[e.id].zone, []).append(e)

    # ---- 名称 ----
    def _imagery(self) -> str:
        return self.rng.choice(self.lexicon["imagery"])

    def _name_for(self, category: str, subtype: Optional[str], road_name: str,
                  district: _District, brand: Optional[str]) -> str:
        lex = self.lexicon
        rng = self.rng
        # 路名形如 "{Stem} {Suffix}"，店名锚定取 stem（后缀均为单词）
        road_stem = road_name.rsplit(" ", 1)[0]
        district_stem = district.name
        if brand:                          # 连锁分店：Brand (Road Branch)
            return f"{brand} ({road_stem} Branch)"
        if category == "residential":
            r = lex["residential"]
            if rng.random() < 0.45:
                return f"{rng.choice(r['developers'])} {self._imagery()} {rng.choice(r['suffixes'])}"
            return f"{self._imagery()} {rng.choice(r['suffixes'])}"
        if category == "office":
            return f"{self._imagery()} {rng.choice(lex['office']['suffixes'])}"
        if category == "school":
            if subtype == "Kindergarten":
                return f"{self._imagery()} Kindergarten"
            if subtype == "Primary School":
                if rng.random() < 0.5:
                    return f"{district_stem} No.{rng.randint(1, 9)} Primary School"
                return f"{self._imagery()} Primary School"
            base = district_stem if rng.random() < 0.5 else self._imagery()
            return f"{base} {subtype}"
        if category == "restaurant":
            r = lex["restaurant"]
            cuisine = subtype or rng.choice(r["cuisines"])
            prefix = rng.choice(r["prefixes"])
            return f"{prefix} {cuisine}"
        if category == "hospital":
            roll = rng.random()
            if roll < 0.3:
                return f"{district_stem} People's Hospital"
            if roll < 0.5:
                return f"{district_stem} No.{rng.randint(1, 9)} Hospital"
            specialty = rng.choice(["", "", "Dental", "Orthopedic", "Wellness", "Maternity", "Eye", "Pediatrics"])
            brand_name = rng.choice(lex['brands']['hospital'])
            return f"{brand_name} {specialty} Hospital".replace("  ", " ")
        if category == "park":
            return f"{self._imagery()} Park"
        if category == "scenic":
            kind = rng.choice(["Hills", "Lake", "Old Town", "Wetlands", "Glen"])
            return f"{self._imagery()} {kind}"
        if category == "bank":
            return f"{rng.choice(lex['brands']['bank'])} ({road_stem} Branch)"
        if category == "car_dealer":
            return f"{rng.choice(lex['brands']['car_dealer'])} Auto Dealership ({road_stem})"
        if category == "gas_station":
            return f"{rng.choice(lex['brands']['gas_station'])} ({road_stem} Station)"
        if category == "charging_station":
            return f"{rng.choice(lex['brands']['charging_station'])} ({road_stem} Station)"
        if category == "training":
            return f"{rng.choice(lex['brands']['training'])} ({road_stem} Campus)"
        if category == "airport":
            return f"{self.city.name} {self._imagery()} International Airport"
        if category == "railway_station":
            return f"{self.city.name} {rng.choice(['East', 'South', 'West', 'North'])} Station"
        if category in lex["brands"]:      # mall/cinema/gym/cafe/supermarket/pharmacy/hotel 单店
            return f"{rng.choice(lex['brands'][category])} ({road_stem})"
        return f"{self._imagery()} {CATEGORY_TYPE_NAMES[category]}"

    # ---- 放置 ----
    def _pick_edge(self, category: str) -> RoadEdge:
        weights = []
        zones = list(self.edges_by_zone.keys())
        for z in zones:
            weights.append(ZONE_AFFINITY[z].get(category, 0.1))
        zone = self.rng.choices(zones, weights=weights, k=1)[0]
        return self.rng.choice(self.edges_by_zone[zone])

    def _place_on_edge(self, edge: RoadEdge) -> Tuple[float, float, int]:
        """返回 (lng, lat, 门牌号)：沿边取点 + 垂直偏移"""
        rng = self.rng
        ax, ay = self.node_coord[edge.start_node]
        bx, by = self.node_coord[edge.end_node]
        t = rng.uniform(0.12, 0.88)
        px, py = ax + (bx - ax) * t, ay + (by - ay) * t
        # 垂直方向偏移 25-80 米
        lat0 = self.city.center[1]
        kx = 111320.0 * math.cos(math.radians(lat0))
        ky = 110540.0
        dxm, dym = (bx - ax) * kx, (by - ay) * ky
        norm = math.hypot(dxm, dym) or 1.0
        perp = (-dym / norm, dxm / norm)
        side = 1 if rng.random() < 0.5 else -1
        off = rng.uniform(25.0, 80.0) * side
        lng = px + (perp[0] * off) / kx
        lat = py + (perp[1] * off) / ky
        number = max(1, int(t * 600))
        if (number % 2 == 0) != (side > 0):
            number += 1
        return (round(lng, 6), round(lat, 6), number)

    def _add_poi(self, category: str, subtype: Optional[str] = None,
                 brand: Optional[str] = None) -> WorldPOI:
        rng = self.rng
        # 名称冲突时连同选边一起重试（连锁分店名由 品牌+路名 决定，必须换路才能去重）
        for _ in range(300):
            edge = self._pick_edge(category)
            district = self.edge_district[edge.id]
            name = self._name_for(category, subtype, edge.name, district, brand)
            if name not in self.used_names:
                break
        else:
            raise RuntimeError(f"命名空间耗尽（category={category}）：请扩充词库或降低数量")
        self.used_names.add(name)
        lng, lat, number = self._place_on_edge(edge)
        aliases = list(self.lexicon["category_aliases"].get(category, []))
        if subtype:
            aliases.append(subtype)
        if brand:
            aliases.append(brand)
        rating = None
        cost = None
        if category in RATED_CATEGORIES:
            rating = f"{rng.uniform(3.6, 4.9):.1f}"
        if category in COST_RANGES:
            lo, hi = COST_RANGES[category]
            cost = str(rng.randint(lo, hi))
        self._poi_seq += 1
        poi = WorldPOI(
            id=f"poi_{self.city.slug}_{self._poi_seq:05d}",
            name=name,
            category=category,
            type_name=CATEGORY_TYPE_NAMES[category],
            district=_district_display(district.name),
            address=_format_address(self.city, district.name, edge.name, number),
            lng=lng, lat=lat,
            edge_id=edge.id, road_name=edge.name,
            aliases=aliases, subtype=subtype, brand=brand,
            tel=f"{self.city.area_code}-{rng.randint(20000000, 89999999)}",
            rating=rating, cost=cost,
        )
        self.pois.append(poi)
        return poi

    # ---- 主流程 ----
    def run(self, scale: float) -> None:
        counts = {c: (n if c in ("airport", "railway_station") else max(1, round(n * scale)))
                  for c, n in CATEGORY_COUNTS.items()}

        # 1) 连锁品牌（同品牌多分店 → anchor manifest）
        for category, (brand_n, branch_n) in CHAIN_PLAN.items():
            pool = (self.lexicon["restaurant"]["chain_brands"] if category == "restaurant"
                    else self.lexicon["brands"][category])
            brands = self.rng.sample(pool, min(brand_n, len(pool)))
            for brand in brands:
                branch_pois = [self._add_poi(category, brand=brand) for _ in range(branch_n)]
                counts[category] -= len(branch_pois)
                self.anchors.append(AnchorEntry(
                    kind="same_brand",
                    poi_ids=[p.id for p in branch_pois],
                    names=[p.name for p in branch_pois],
                ))

        # 2) 近似名小区对（共享前缀词 → anchor manifest）
        res_lex = self.lexicon["residential"]
        imagery_pool = list(self.lexicon["imagery"])
        self.rng.shuffle(imagery_pool)
        for i in range(SIMILAR_NAME_PAIRS):
            shared = imagery_pool[i]
            sfx_a, sfx_b = self.rng.sample(res_lex["suffixes"], 2)
            tail_a, tail_b = self.rng.sample(imagery_pool[SIMILAR_NAME_PAIRS:], 2)
            pair = []
            for tail, sfx in ((tail_a, sfx_a), (tail_b, sfx_b)):
                name = f"{shared} {tail} {sfx}"
                if name in self.used_names:
                    continue
                self.used_names.add(name)
                edge = self._pick_edge("residential")
                district = self.edge_district[edge.id]
                lng, lat, number = self._place_on_edge(edge)
                self._poi_seq += 1
                poi = WorldPOI(
                    id=f"poi_{self.city.slug}_{self._poi_seq:05d}",
                    name=name, category="residential",
                    type_name=CATEGORY_TYPE_NAMES["residential"],
                    district=_district_display(district.name),
                    address=_format_address(self.city, district.name, edge.name, number),
                    lng=lng, lat=lat, edge_id=edge.id, road_name=edge.name,
                    aliases=list(self.lexicon["category_aliases"]["residential"]),
                    tel=f"{self.city.area_code}-{self.rng.randint(20000000, 89999999)}",
                )
                self.pois.append(poi)
                pair.append(poi)
                counts["residential"] -= 1
            if len(pair) == 2:
                self.anchors.append(AnchorEntry(
                    kind="similar_name",
                    poi_ids=[p.id for p in pair],
                    names=[p.name for p in pair],
                ))

        # 3) 学校按学段
        school_total = counts.pop("school")
        plan_total = sum(n for _, n in SCHOOL_SUBTYPE_PLAN)
        for subtype, base_n in SCHOOL_SUBTYPE_PLAN:
            n = max(1, round(school_total * base_n / plan_total))
            for _ in range(n):
                self._add_poi("school", subtype=subtype)

        # 4) 餐厅带菜系
        rest_n = counts.pop("restaurant")
        cuisines = self.lexicon["restaurant"]["cuisines"]
        for _ in range(max(0, rest_n)):
            self._add_poi("restaurant", subtype=self.rng.choice(cuisines))

        # 5) 其余类别
        for category in sorted(counts):
            for _ in range(max(0, counts[category])):
                self._add_poi(category)


# ============================================================
# 入口
# ============================================================

def generate_world(
    city: str,
    world_seed: int = 42,
    semantic_seed: Optional[int] = None,
    scale: float = 1.0,
    lexicon_path: Optional[Path] = None,
) -> World:
    """生成一座城市的离线世界（确定性）

    Args:
        city: 虚构英文城市名或 slug（见 CITY_REGISTRY，大小写不敏感）
        world_seed: 路网几何 seed
        semantic_seed: POI/命名 seed，默认 world_seed + 1
        scale: POI 数量缩放系数
        lexicon_path: 自定义词库路径（默认 data/world/lexicons/en_lexicon.yaml）
    """
    info = resolve_city(city)
    semantic_seed = world_seed + 1 if semantic_seed is None else semantic_seed
    lexicon = load_lexicon(lexicon_path)

    # 城市在注册表中的序号 → 区名词池的互不相交切块（跨城零重名）
    from miletalk.data_catalog.world.schema import CITY_REGISTRY
    slug_order = [v.slug for v in CITY_REGISTRY.values()]
    city_ordinal = slug_order.index(info.slug)

    # seed 带城市盐：同一 seed 下不同城市的路网与命名彼此独立，
    # 避免「每座城都长一样 / 道路同名」的跨城污染
    geo_rng = random.Random(f"{world_seed}:{info.slug}:geometry")
    sem_rng = random.Random(f"{semantic_seed}:{info.slug}:semantic")

    road_names = _make_road_names(sem_rng, lexicon)
    geo = _build_geometry(geo_rng, info, road_names)
    districts = _make_districts(sem_rng, lexicon, city_ordinal)

    sem = _SemanticStage(sem_rng, info, geo, districts, lexicon)
    sem.run(scale)

    lngs = [n.lng for n in geo.nodes]
    lats = [n.lat for n in geo.nodes]
    meta = WorldMeta(
        city_name=info.name,
        city_slug=info.slug,
        center=info.center,
        world_seed=world_seed,
        semantic_seed=semantic_seed,
        generator_version=GENERATOR_VERSION,
        schema_version=SCHEMA_VERSION,
        content_hash="",  # save() 时计算
        counts={
            "nodes": len(geo.nodes),
            "edges": len(geo.edges),
            "pois": len(sem.pois),
            "anchors": len(sem.anchors),
        },
        bbox=[round(min(lngs), 6), round(min(lats), 6), round(max(lngs), 6), round(max(lats), 6)],
    )
    return World(meta=meta, nodes=geo.nodes, edges=geo.edges, pois=sem.pois, anchors=sem.anchors)


def world_dir_for(city: str) -> Path:
    """返回某城市世界数据的标准目录"""
    return DATA_DIR / "world" / resolve_city(city).slug

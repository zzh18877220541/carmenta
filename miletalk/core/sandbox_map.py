"""离线沙盒地图客户端 - 基于合成世界数据的本地地图服务

与 AMapClient 暴露相同的方法面（4 查询 + 1 路由），返回相同的
POIResult / RouteResult 契约类型，可经 miletalk.core.map_provider
工厂直接替换高德客户端，全程零网络。

能力对应：
- search_poi          关键字搜索（名称/地址/别名倒排 + 字符 bigram 模糊兜底）
- search_poi_by_type  分类搜索（POI_TYPES 键与高德客户端一致）
- search_poi_around   周边搜索（网格空间索引 + 距离排序）
- geocode             地址→坐标（即 search_poi 第一条）
- plan_driving_route  驾车路由（路网 Dijkstra；polyline 为真实边序列坐标，
                      支持任意中途坐标起终点——CAR-bench 式查表做不到这一点）

多城市：按需懒加载 data/world/<slug>/；查询不指定城市时检索全部已生成城市。
确定性：同一世界数据 + 同一查询 → 同一结果（排序键固定，无随机性）。
"""

from __future__ import annotations

import heapq
import logging
import math
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

from miletalk.configs import DATA_DIR
from miletalk.core.map_types import POIResult, RouteResult
from miletalk.world.schema import (
    CITY_REGISTRY,
    RoadEdge,
    World,
    WorldPOI,
    resolve_city,
)

logger = logging.getLogger(__name__)

WORLD_ROOT = DATA_DIR / "world"

# 高德 POI 分类编码 → 沙盒 category（覆盖代码库内实际传入的编码）
AMAP_CODE_TO_CATEGORY = {
    "120000": "residential",
    "120201": "office",
    "080302": "gym",
    "060100": "mall",          # 高德同码映射 mall/supermarket，沙盒取 mall + supermarket 双类
    "050000": "restaurant",
    "090000": "hospital",
    "141200": "school",
    "080600": "cinema",
    "110100": "park",
    "160000": "bank",
    "050500": "cafe",
    "010700": "car_dealer",
    "010100": "gas_station",
    "011100": "charging_station",
}

# 与 AMapClient.POI_TYPES 同键，便于 search_poi_by_type 行为对齐
POI_TYPE_KEYS = {
    "residential", "office", "gym", "supermarket", "restaurant", "hospital",
    "school", "mall", "cinema", "park", "bank", "cafe", "car_dealer",
    # 沙盒扩展类型
    "pharmacy", "gas_station", "charging_station", "training", "scenic",
    "hotel", "airport", "railway_station",
}

# 城市内连接段（POI 到路网的垂直接入）默认速度
CONNECTOR_SPEED_KMH = 30
# 自由流 → 城市实际 ETA 的固定折算系数（Phase 4 将升级为时变拥堵场）
URBAN_FACTOR = 1.3
# 跨城高速参数（回老家等长途场景）
HIGHWAY_SPEED_KMH = 100
HIGHWAY_DETOUR_FACTOR = 1.25       # 直线距离 → 高速里程的折算
HIGHWAY_SAMPLE_M = 10000.0         # 高速段 polyline 采样间距

_GRID_CELL_DEG = 0.005     # 空间索引格边长（约 500m）


def _haversine_m(a: Tuple[float, float], b: Tuple[float, float]) -> float:
    """球面距离（米），用于跨城长距离"""
    lng1, lat1, lng2, lat2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = (math.sin((lat2 - lat1) / 2) ** 2
         + math.cos(lat1) * math.cos(lat2) * math.sin((lng2 - lng1) / 2) ** 2)
    return 6371000.0 * 2 * math.asin(math.sqrt(h))


def _bigrams(text: str) -> set:
    t = text.strip()
    return {t[i:i + 2] for i in range(len(t) - 1)} if len(t) >= 2 else {t} if t else set()


class _CityIndex:
    """单城市的查询索引：POI 列表 + 空间网格 + 路网图"""

    def __init__(self, world: World):
        self.world = world
        self.city_name = world.meta.city_name
        self.pois: List[WorldPOI] = world.pois
        self.node_coord: Dict[str, Tuple[float, float]] = {
            n.id: (n.lng, n.lat) for n in world.nodes
        }
        self.edge_by_id: Dict[str, RoadEdge] = {e.id: e for e in world.edges}
        # 邻接表：node → [(neighbor, edge)]
        self.adj: Dict[str, List[Tuple[str, RoadEdge]]] = {n.id: [] for n in world.nodes}
        for e in world.edges:
            self.adj[e.start_node].append((e.end_node, e))
            self.adj[e.end_node].append((e.start_node, e))
        # 空间网格索引
        self.grid: Dict[Tuple[int, int], List[WorldPOI]] = {}
        for p in self.pois:
            self.grid.setdefault(self._cell(p.lng, p.lat), []).append(p)
        lat0 = world.meta.center[1]
        self._kx = 111320.0 * math.cos(math.radians(lat0))
        self._ky = 110540.0

    @staticmethod
    def _cell(lng: float, lat: float) -> Tuple[int, int]:
        return (int(lng / _GRID_CELL_DEG), int(lat / _GRID_CELL_DEG))

    def dist_m(self, a: Tuple[float, float], b: Tuple[float, float]) -> float:
        return math.hypot((a[0] - b[0]) * self._kx, (a[1] - b[1]) * self._ky)

    def pois_within(self, center: Tuple[float, float], radius_m: float) -> List[Tuple[WorldPOI, float]]:
        """半径检索，返回 (poi, distance) 列表"""
        cell_r = int(radius_m / (_GRID_CELL_DEG * self._ky)) + 1
        cx, cy = self._cell(*center)
        found: List[Tuple[WorldPOI, float]] = []
        for ix in range(cx - cell_r, cx + cell_r + 1):
            for iy in range(cy - cell_r, cy + cell_r + 1):
                for poi in self.grid.get((ix, iy), ()):
                    d = self.dist_m(center, (poi.lng, poi.lat))
                    if d <= radius_m:
                        found.append((poi, d))
        return found

    # ---- 路由 ----
    def project_to_edge(self, point: Tuple[float, float]) -> Tuple[RoadEdge, float, Tuple[float, float]]:
        """把任意坐标投影到最近的边，返回 (edge, t, 投影点坐标)"""
        best: Optional[Tuple[float, RoadEdge, float, Tuple[float, float]]] = None
        for e in self.world.edges:
            a = self.node_coord[e.start_node]
            b = self.node_coord[e.end_node]
            ax, ay = (point[0] - a[0]) * self._kx, (point[1] - a[1]) * self._ky
            bx, by = (b[0] - a[0]) * self._kx, (b[1] - a[1]) * self._ky
            seg_len_sq = bx * bx + by * by or 1.0
            t = max(0.0, min(1.0, (ax * bx + ay * by) / seg_len_sq))
            proj = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            d = self.dist_m(point, proj)
            if best is None or d < best[0]:
                best = (d, e, t, proj)
        assert best is not None, "世界路网为空"
        return best[1], best[2], best[3]

    def shortest_path(
        self, origin: Tuple[float, float], destination: Tuple[float, float]
    ) -> Tuple[List[Tuple[float, float]], float, float, List[str]]:
        """
        任意两坐标间最短路（时间加权 Dijkstra）

        Returns:
            (polyline, distance_m, duration_s_freeflow, via_roads)
            polyline 含 origin / 投影点 / 节点序列 / 投影点 / destination
        """
        e0, t0, p0 = self.project_to_edge(origin)
        e1, t1, p1 = self.project_to_edge(destination)

        conn_origin = self.dist_m(origin, p0)
        conn_dest = self.dist_m(destination, p1)
        conn_time = (conn_origin + conn_dest) / (CONNECTOR_SPEED_KMH / 3.6)

        # 同一条边：直接沿边走
        if e0.id == e1.id:
            seg = abs(t1 - t0) * e0.length_m
            duration = seg / (e0.speed_kmh / 3.6) + conn_time
            polyline = [origin, p0, p1, destination]
            return polyline, seg + conn_origin + conn_dest, duration, [e0.name]

        # 多源 Dijkstra：起点边两端为种子，终点边两端为汇
        def seed_costs(edge: RoadEdge, t: float) -> Dict[str, float]:
            per_m = 1.0 / (edge.speed_kmh / 3.6)   # 秒/米
            return {
                edge.start_node: t * edge.length_m * per_m,
                edge.end_node: (1 - t) * edge.length_m * per_m,
            }

        seeds = seed_costs(e0, t0)
        sinks = seed_costs(e1, t1)          # 注意：sink 成本是从节点走到投影点

        dist: Dict[str, float] = dict(seeds)
        prev: Dict[str, Tuple[Optional[str], Optional[RoadEdge]]] = {n: (None, None) for n in seeds}
        pq = [(c, n) for n, c in seeds.items()]
        heapq.heapify(pq)
        visited: set = set()
        while pq:
            cost, node = heapq.heappop(pq)
            if node in visited:
                continue
            visited.add(node)
            for neighbor, edge in self.adj[node]:
                new_cost = cost + edge.length_m / (edge.speed_kmh / 3.6)
                if new_cost < dist.get(neighbor, math.inf):
                    dist[neighbor] = new_cost
                    prev[neighbor] = (node, edge)
                    heapq.heappush(pq, (new_cost, neighbor))

        # 选最优汇节点
        best_sink = None
        best_total = math.inf
        for sink_node, sink_extra in sinks.items():
            total = dist.get(sink_node, math.inf) + sink_extra
            if total < best_total:
                best_total = total
                best_sink = sink_node
        if best_sink is None or math.isinf(best_total):
            raise RuntimeError("路网不可达")

        # 回溯路径
        path_nodes: List[str] = []
        path_edges: List[RoadEdge] = []
        cur = best_sink
        while cur is not None:
            path_nodes.append(cur)
            parent, via_edge = prev.get(cur, (None, None))
            if via_edge is not None:
                path_edges.append(via_edge)
            cur = parent
        path_nodes.reverse()
        path_edges.reverse()

        polyline: List[Tuple[float, float]] = [origin, p0]
        polyline += [self.node_coord[n] for n in path_nodes]
        polyline += [p1, destination]

        # 距离：起点边部分 + 中间边 + 终点边部分 + 接入段
        first_node = path_nodes[0]
        last_node = path_nodes[-1]
        d_origin_part = (t0 if first_node == e0.start_node else (1 - t0)) * e0.length_m
        d_dest_part = (t1 if last_node == e1.start_node else (1 - t1)) * e1.length_m
        d_mid = sum(e.length_m for e in path_edges)
        distance = d_origin_part + d_mid + d_dest_part + conn_origin + conn_dest
        duration = best_total + conn_time

        via_roads: List[str] = []
        for name in [e0.name] + [e.name for e in path_edges] + [e1.name]:
            if name and (not via_roads or via_roads[-1] != name):
                via_roads.append(name)
        # 去重保序
        seen: set = set()
        via_roads = [r for r in via_roads if not (r in seen or seen.add(r))]

        return polyline, distance, duration, via_roads


class SandboxMapClient:
    """离线沙盒地图客户端（方法面与 AMapClient 对齐）"""

    # 与 AMapClient.POI_TYPES 保持同键（值在沙盒中即 category 本身）
    POI_TYPES = {k: k for k in POI_TYPE_KEYS}

    def __init__(self, world_root: Optional[Path] = None):
        self._world_root = world_root or WORLD_ROOT
        self._cities: Dict[str, _CityIndex] = {}      # slug → index

    # ------------------------------------------------------------
    # 世界加载
    # ------------------------------------------------------------

    def available_city_slugs(self) -> List[str]:
        if not self._world_root.exists():
            return []
        return sorted(
            d.name for d in self._world_root.iterdir()
            if d.is_dir() and (d / "world_meta.json").exists()
        )

    def _get_index(self, city: str = "") -> List[_CityIndex]:
        """解析城市参数为索引列表；空城市 = 全部已生成城市"""
        if city:
            try:
                slug = resolve_city(city).slug
            except ValueError:
                # 对齐高德对无效 region 的宽容行为：未注册城市名退化为全城检索
                logger.debug(f"沙盒地图未注册的城市: {city}，退化为全城检索")
                slug = ""
            if slug:
                return [self._load(slug)] if self._has_world(slug) else []
        return [self._load(slug) for slug in self.available_city_slugs()]

    def _has_world(self, slug: str) -> bool:
        return (self._world_root / slug / "world_meta.json").exists()

    def _load(self, slug: str) -> _CityIndex:
        if slug not in self._cities:
            world = World.load(self._world_root / slug)
            self._cities[slug] = _CityIndex(world)
            logger.debug(f"沙盒世界已加载: {slug} ({world.meta.counts})")
        return self._cities[slug]

    def _index_for_point(self, point: Tuple[float, float]) -> Optional[_CityIndex]:
        """按坐标找所属城市（bbox 含 margin 优先，否则最近中心）"""
        candidates = [self._load(s) for s in self.available_city_slugs()]
        if not candidates:
            return None
        for idx in candidates:
            bbox = idx.world.meta.bbox
            if bbox:
                margin = 0.05
                if (bbox[0] - margin <= point[0] <= bbox[2] + margin
                        and bbox[1] - margin <= point[1] <= bbox[3] + margin):
                    return idx
        return min(candidates, key=lambda i: i.dist_m(point, i.world.meta.center))

    # ------------------------------------------------------------
    # 检索打分
    # ------------------------------------------------------------

    @staticmethod
    def _score(poi: WorldPOI, keyword: str) -> float:
        if not keyword:
            return 1.0
        kw = keyword.strip()
        if not kw:
            return 1.0
        if poi.name == kw:
            return 100.0
        if kw in poi.name:
            return 80.0 + 10.0 * len(kw) / len(poi.name)
        if poi.name in kw:
            return 75.0
        if kw in poi.address or poi.address in kw:
            return 70.0
        for alias in poi.aliases:
            if alias == kw:
                return 65.0
            if alias and (alias in kw or kw in alias):
                return 55.0
        if poi.subtype and (poi.subtype in kw or kw in poi.subtype):
            return 55.0
        if poi.type_name and (poi.type_name in kw or kw in poi.type_name):
            return 50.0
        # bigram 模糊兜底
        kb, nb = _bigrams(kw), _bigrams(poi.name)
        if kb and nb:
            overlap = len(kb & nb) / len(kb | nb)
            if overlap >= 0.34:
                return 30.0 * overlap
        return 0.0

    @staticmethod
    def _categories_from_types(types: str) -> Optional[set]:
        """高德编码或沙盒 category 字符串 → category 集合"""
        if not types:
            return None
        cats: set = set()
        for token in types.split("|"):
            token = token.strip()
            if not token:
                continue
            if token in POI_TYPE_KEYS:
                cats.add(token)
            elif token in AMAP_CODE_TO_CATEGORY:
                cats.add(AMAP_CODE_TO_CATEGORY[token])
                if token == "060100":
                    cats.add("supermarket")   # 高德同码覆盖商场/超市
        return cats or None

    def _to_result(self, idx: _CityIndex, poi: WorldPOI,
                   distance: Optional[int] = None) -> POIResult:
        return POIResult(
            name=poi.name,
            address=poi.address,
            city=idx.city_name,
            district=poi.district,
            type_name=poi.type_name,
            location=(poi.lng, poi.lat),
            tel=poi.tel,
            poi_id=poi.id,
            typecode=poi.category,
            distance=distance,
            business_area=poi.district,
            rating=poi.rating,
            cost=poi.cost,
        )

    # ------------------------------------------------------------
    # 公开方法（与 AMapClient 对齐）
    # ------------------------------------------------------------

    def search_poi(
        self,
        keywords: str = "",
        city: str = "",
        types: str = "",
        offset: int = 20,
        page: int = 1,
        extensions: str = "all",
        region: str = "",
        city_limit: bool = False,
        show_fields: str = "business",
    ) -> List[POIResult]:
        """POI 关键字搜索（行为对齐 AMapClient.search_poi）"""
        effective_region = region or city
        cats = self._categories_from_types(types)
        if not keywords and cats is None:
            return []

        scored: List[Tuple[float, str, _CityIndex, WorldPOI]] = []
        for idx in self._get_index(effective_region):
            for poi in idx.pois:
                if cats is not None and poi.category not in cats:
                    continue
                s = self._score(poi, keywords)
                if s > 0:
                    scored.append((s, poi.id, idx, poi))
        scored.sort(key=lambda x: (-x[0], x[1]))

        page_size = max(1, min(offset, 25))
        start = (max(1, page) - 1) * page_size
        return [self._to_result(idx, poi) for _, _, idx, poi in scored[start:start + page_size]]

    def search_poi_by_type(
        self,
        city: str,
        poi_type: str,
        keywords: str = "",
        limit: int = 20,
    ) -> List[POIResult]:
        """按类型搜索 POI（行为对齐 AMapClient.search_poi_by_type）"""
        category = poi_type if poi_type in POI_TYPE_KEYS else ""
        if not category and poi_type:
            for key in POI_TYPE_KEYS:
                if key in poi_type or poi_type in key:
                    category = key
                    break
        return self.search_poi(
            keywords=keywords,
            city=city,
            types=category,
            offset=limit,
        )

    def search_poi_around(
        self,
        location: str,
        radius: int = 5000,
        keywords: str = "",
        types: str = "",
        region: str = "",
        city_limit: bool = False,
        page_size: int = 20,
        page_num: int = 1,
        sortrule: str = "distance",
        show_fields: str = "business",
    ) -> List[POIResult]:
        """周边搜索（行为对齐 AMapClient.search_poi_around）"""
        try:
            lng, lat = (float(x) for x in location.split(","))
        except (ValueError, AttributeError):
            logger.warning(f"周边搜索坐标格式无效: {location}")
            return []
        center = (lng, lat)
        idx = self._index_for_point(center)
        if idx is None:
            return []

        cats = self._categories_from_types(types)
        radius = max(1, min(radius, 50000))
        hits: List[Tuple[float, float, str, WorldPOI]] = []  # (sort1, dist, id, poi)
        for poi, d in idx.pois_within(center, float(radius)):
            if cats is not None and poi.category not in cats:
                continue
            score = self._score(poi, keywords)
            if keywords and score <= 0:
                continue
            primary = d if sortrule == "distance" else -score
            hits.append((primary, d, poi.id, poi))
        hits.sort(key=lambda x: (x[0], x[1], x[2]))

        size = max(1, min(page_size, 25))
        start = (max(1, page_num) - 1) * size
        return [
            self._to_result(idx, poi, distance=int(d))
            for _, d, _, poi in hits[start:start + size]
        ]

    def geocode(self, address: str, city: str = "") -> Optional[Tuple[float, float]]:
        """地理编码（行为对齐 AMapClient.geocode：取第一条搜索结果的坐标）"""
        pois = self.search_poi(keywords=address, city=city, offset=1)
        if pois and pois[0].location:
            return pois[0].location
        return None

    def plan_driving_route(
        self,
        origin: str,
        destination: str,
        strategy: int = 32,
        waypoints: Optional[List[str]] = None,
    ) -> Optional[RouteResult]:
        """驾车路径规划（行为对齐 AMapClient.plan_driving_route）

        说明：沙盒路网只有一套权重，strategy 参数仅保留签名兼容。
        """
        def parse(s: str) -> Optional[Tuple[float, float]]:
            try:
                lng, lat = (float(x) for x in s.split(","))
                return (lng, lat)
            except (ValueError, AttributeError):
                return None

        o = parse(origin)
        d = parse(destination)
        if o is None or d is None:
            logger.warning(f"路径规划坐标格式无效: {origin} → {destination}")
            return None

        points: List[Tuple[float, float]] = [o]
        for wp in (waypoints or [])[:16]:
            parsed = parse(wp)
            if parsed:
                points.append(parsed)
        points.append(d)

        polyline: List[Tuple[float, float]] = []
        total_dist = 0.0
        total_dur = 0.0
        via_roads: List[str] = []
        try:
            for a, b in zip(points, points[1:]):
                seg_poly, seg_dist, seg_dur, seg_roads = self._route_leg(a, b)
                polyline += seg_poly if not polyline else seg_poly[1:]
                total_dist += seg_dist
                total_dur += seg_dur
                for r in seg_roads:
                    if not via_roads or via_roads[-1] != r:
                        via_roads.append(r)
        except RuntimeError as e:
            logger.warning(f"沙盒路径规划失败: {e}")
            return None

        seen: set = set()
        via_roads = [r for r in via_roads if not (r in seen or seen.add(r))]

        return RouteResult(
            destination_name="",
            destination_address="",
            destination_location=destination,
            origin_location=origin,
            distance_meters=int(total_dist),
            duration_seconds=int(total_dur),
            via_roads=via_roads,
            polyline=[(round(p[0], 6), round(p[1], 6)) for p in polyline],
        )

    def _route_leg(
        self, a: Tuple[float, float], b: Tuple[float, float]
    ) -> Tuple[List[Tuple[float, float]], float, float, List[str]]:
        """单段路由：同城走路网，跨城走「本地段 + 合成高速 + 本地段」

        Returns:
            (polyline, distance_m, duration_s)（duration 已含城市拥堵系数）
        """
        idx_a = self._index_for_point(a)
        idx_b = self._index_for_point(b)
        if idx_a is None or idx_b is None:
            raise RuntimeError("沙盒世界数据不存在")

        if idx_a.world.meta.city_slug == idx_b.world.meta.city_slug:
            poly, dist, dur, roads = idx_a.shortest_path(a, b)
            return poly, dist, dur * URBAN_FACTOR, roads

        # ---- 跨城：出城节点 = 起点城中朝目的地方向最近的节点 ----
        exit_node = min(idx_a.world.nodes, key=lambda n: _haversine_m((n.lng, n.lat), b))
        entry_node = min(idx_b.world.nodes, key=lambda n: _haversine_m((n.lng, n.lat), a))
        exit_coord = (exit_node.lng, exit_node.lat)
        entry_coord = (entry_node.lng, entry_node.lat)

        leg1 = idx_a.shortest_path(a, exit_coord)
        leg3 = idx_b.shortest_path(entry_coord, b)

        hw_straight = _haversine_m(exit_coord, entry_coord)
        hw_dist = hw_straight * HIGHWAY_DETOUR_FACTOR
        hw_dur = hw_dist / (HIGHWAY_SPEED_KMH / 3.6)
        hw_name = f"{idx_a.city_name}{idx_b.city_name}高速"
        # 高速段 polyline：直线均匀采样
        n_samples = max(2, int(hw_straight / HIGHWAY_SAMPLE_M))
        hw_poly = [
            (
                exit_coord[0] + (entry_coord[0] - exit_coord[0]) * i / n_samples,
                exit_coord[1] + (entry_coord[1] - exit_coord[1]) * i / n_samples,
            )
            for i in range(n_samples + 1)
        ]

        polyline = leg1[0] + hw_poly[1:] + leg3[0][1:]
        distance = leg1[1] + hw_dist + leg3[1]
        duration = leg1[2] * URBAN_FACTOR + hw_dur + leg3[2] * URBAN_FACTOR
        roads = leg1[3] + [hw_name] + leg3[3]
        return polyline, distance, duration, roads


# ============================================================
# 单例
# ============================================================

_sandbox_client: Optional[SandboxMapClient] = None


def get_sandbox_map_client() -> SandboxMapClient:
    """获取沙盒地图客户端单例"""
    global _sandbox_client
    if _sandbox_client is None:
        _sandbox_client = SandboxMapClient()
    return _sandbox_client

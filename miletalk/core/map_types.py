"""地图数据类型 - 与具体地图后端（高德 / 离线沙盒）解耦的公共返回结构

POIResult / RouteResult 是全框架消费的契约类型；
TrafficResult / TrafficRoadInfo 目前仅路况链路使用。

历史上这些类型定义在 miletalk.core.amap_client 中，
为了让离线沙盒不依赖高德客户端而迁移至此；amap_client 保留 re-export。
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple


@dataclass
class POIResult:
    """POI 搜索结果（兼容 v5 API）"""
    name: str               # 地点名称
    address: str            # 完整地址
    city: str               # 城市
    district: str           # 区县
    type_name: str          # 类型名称
    location: Optional[Tuple[float, float]] = None  # 经纬度 (lng, lat)
    tel: Optional[str] = None  # 电话
    # v5 API 新增字段
    poi_id: Optional[str] = None        # POI 唯一标识
    typecode: Optional[str] = None      # POI 分类编码
    distance: Optional[int] = None      # 距离（周边搜索时返回，单位：米）
    business_area: Optional[str] = None # 商圈
    rating: Optional[str] = None        # 评分（餐饮、酒店、景点、影院类 POI）
    cost: Optional[str] = None          # 人均消费（餐饮、酒店、景点、影院类 POI）

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        result = {
            "name": self.name,
            "address": self.address,
            "city": self.city,
            "district": self.district,
            "type": self.type_name,
        }
        if self.location:
            result["longitude"] = self.location[0]
            result["latitude"] = self.location[1]
        if self.tel:
            result["tel"] = self.tel
        if self.poi_id:
            result["poi_id"] = self.poi_id
        if self.typecode:
            result["typecode"] = self.typecode
        if self.distance is not None:
            result["distance"] = self.distance
        if self.business_area:
            result["business_area"] = self.business_area
        if self.rating:
            result["rating"] = self.rating
        if self.cost:
            result["cost"] = self.cost
        return result


@dataclass
class RouteResult:
    """
    路径规划结果

    Attributes:
        destination_name: 目的地名称
        destination_address: 目的地地址
        destination_location: 目的地经纬度 "lng,lat"
        distance_meters: 距离（米）
        duration_seconds: 时长（秒）
        via_roads: 途经道路列表
        polyline: 路线坐标点列表 [(lng, lat), ...]，用于位置模拟
        origin_location: 起点经纬度 "lng,lat"
    """
    destination_name: str
    destination_address: str
    destination_location: str
    distance_meters: int
    duration_seconds: int
    via_roads: List[str]
    polyline: List[Tuple[float, float]] = None  # 路线坐标点列表
    origin_location: str = None  # 起点经纬度

    def __post_init__(self):
        if self.polyline is None:
            self.polyline = []

    @property
    def distance_km(self) -> float:
        """距离（公里）"""
        return round(self.distance_meters / 1000, 1)

    @property
    def duration_min(self) -> int:
        """时长（分钟）"""
        return round(self.duration_seconds / 60)

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "destination": self.destination_name,
            "address": self.destination_address,
            "distance_km": self.distance_km,
            "duration_min": self.duration_min,
            "via_roads": self.via_roads[:3] if self.via_roads else None,
        }

    def sample_waypoints(self, count: int) -> List[Tuple[float, float]]:
        """
        从路线 polyline 中均匀采样途径点

        Args:
            count: 需要采样的点数

        Returns:
            采样的坐标点列表 [(lng, lat), ...]
        """
        if not self.polyline or count <= 0:
            return []

        n = len(self.polyline)
        if count >= n:
            return self.polyline.copy()

        # 均匀采样，不包括起点和终点
        step = n / (count + 1)
        waypoints = []
        for i in range(1, count + 1):
            idx = int(i * step)
            if idx < n:
                waypoints.append(self.polyline[idx])

        return waypoints


@dataclass
class TrafficRoadInfo:
    """单条道路的路况信息"""
    name: str               # 道路名称
    status: int             # 0=未知, 1=畅通, 2=缓行, 3=拥堵
    direction: str          # 方向描述（如 "从留泗路到富春路"）
    speed: Optional[int] = None  # 平均速度 km/h

    STATUS_MAP = {0: "未知", 1: "畅通", 2: "缓行", 3: "拥堵"}

    @property
    def status_text(self) -> str:
        return self.STATUS_MAP.get(self.status, "未知")

    def to_dict(self) -> Dict[str, Any]:
        result: Dict[str, Any] = {
            "name": self.name,
            "status": self.status,
            "status_text": self.status_text,
            "direction": self.direction,
        }
        if self.speed is not None:
            result["speed_kmh"] = self.speed
        return result


@dataclass
class TrafficResult:
    """
    交通态势查询结果

    Attributes:
        description: 路况综述（如 "之江路：双向畅通。"）
        status: 总体路况 0=未知, 1=畅通, 2=缓行, 3=拥堵
        expedite: 畅通百分比（如 "99.11%"）
        congested: 缓行百分比
        blocked: 拥堵百分比
        roads: 各路段详细信息
    """
    description: str
    status: int
    expedite: str
    congested: str
    blocked: str
    roads: List[TrafficRoadInfo]

    STATUS_MAP = {0: "未知", 1: "畅通", 2: "缓行", 3: "拥堵"}

    @property
    def status_text(self) -> str:
        return self.STATUS_MAP.get(self.status, "未知")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "description": self.description,
            "status": self.status,
            "status_text": self.status_text,
            "expedite": self.expedite,
            "congested": self.congested,
            "blocked": self.blocked,
            "roads": [r.to_dict() for r in self.roads],
        }

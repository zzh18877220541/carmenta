"""
高德地图 API 客户端 - 统一封装所有高德地图 API 调用

API 文档：https://lbs.amap.com/api/webservice/guide/api/search
免费额度：每日 30 万次

需要设置环境变量：AMAP_API_KEY
"""

from __future__ import annotations

import os
import json
import hashlib
import logging
from pathlib import Path
from typing import Optional, List, Dict, Any, Tuple
from dataclasses import dataclass

import requests

from miletalk.configs import DATA_DIR


logger = logging.getLogger(__name__)


# ============================================================
# 数据模型
# ============================================================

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
            
        Example:
            >>> route = client.plan_driving_route(origin, destination)
            >>> waypoints = route.sample_waypoints(5)  # 采样 5 个途径点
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


# ============================================================
# 高德地图 API 客户端
# ============================================================

class AMapClient:
    """
    高德地图 API 客户端
    
    统一封装所有高德地图 API 调用，包括：
    - POI 搜索（文本搜索）
    - 驾车路径规划
    - 交通态势查询
    
    使用方式：
        from miletalk.core.amap_client import get_amap_client
        
        client = get_amap_client()
        
        # POI 搜索
        pois = client.search_poi(city="杭州", keywords="星巴克")
        
        # 路径规划
        route = client.plan_driving_route(
            origin="120.153576,30.287459",
            destination="120.21,30.25"
        )
    """
    
    # API 端点
    # POI 搜索 v5 API
    BASE_URL_POI_TEXT = "https://restapi.amap.com/v5/place/text"      # 关键字搜索
    BASE_URL_POI_AROUND = "https://restapi.amap.com/v5/place/around"  # 周边搜索
    # 驾车路径规划 v5 API
    BASE_URL_DRIVING_V5 = "https://restapi.amap.com/v5/direction/driving"
    # 交通态势查询 v3 API
    BASE_URL_TRAFFIC_ROAD = "https://restapi.amap.com/v3/traffic/status/road"
    BASE_URL_TRAFFIC_CIRCLE = "https://restapi.amap.com/v3/traffic/status/circle"
    
    # POI 类型编码（高德地图分类）
    # 参考：https://lbs.amap.com/api/webservice/download
    POI_TYPES = {
        "residential": "120000",      # 商务住宅
        "office": "120201",           # 写字楼
        "gym": "080302",              # 健身中心
        "supermarket": "060100",      # 购物中心/超市
        "restaurant": "050000",       # 餐饮服务
        "hospital": "090000",         # 医疗保健
        "school": "141200",           # 中小学校
        "mall": "060100",             # 购物中心
        "cinema": "080600",           # 电影院
        "park": "110100",             # 公园广场
        "bank": "160000",             # 银行
        "cafe": "050500",             # 咖啡厅
        "car_dealer": "010700",       # 汽车销售/4S店
    }
    
    def __init__(
        self, 
        api_key: Optional[str] = None, 
        cache_dir: Optional[Path] = None,
        enable_cache: bool = False,
        timeout: int = 10,
    ):
        """
        初始化高德地图客户端
        
        Args:
            api_key: 高德地图 API Key，默认从环境变量 AMAP_API_KEY 获取
            cache_dir: 缓存目录，默认为 data/address_cache
            enable_cache: 是否启用缓存，默认 False
            timeout: 请求超时时间（秒），默认 10
            
        Raises:
            ValueError: 如果 API Key 未配置
        """
        self.api_key = api_key or os.environ.get("AMAP_API_KEY")
        if not self.api_key:
            raise ValueError(
                "高德地图 API Key 未配置。"
                "请设置环境变量 AMAP_API_KEY 或在初始化时传入 api_key 参数。"
            )
        
        self.cache_dir = cache_dir or (DATA_DIR / "address_cache")
        self.enable_cache = enable_cache
        if self.enable_cache:
            self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.timeout = timeout
    
    # ============================================================
    # 缓存管理
    # ============================================================
    
    def _get_cache_key(self, prefix: str, **params) -> str:
        """
        生成缓存键
        
        Args:
            prefix: 缓存前缀（如 "poi", "route"）
            **params: 参数字典
            
        Returns:
            16 位 MD5 哈希值
        """
        key_str = f"{prefix}_{json.dumps(params, sort_keys=True)}"
        return hashlib.md5(key_str.encode()).hexdigest()[:16]
    
    def _load_cache(self, cache_key: str) -> Optional[Any]:
        """
        加载缓存
        
        Args:
            cache_key: 缓存键
            
        Returns:
            缓存数据，如果不存在或读取失败则返回 None
        """
        if not self.enable_cache:
            return None
            
        cache_file = self.cache_dir / f"{cache_key}.json"
        if cache_file.exists():
            try:
                with open(cache_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                pass
        return None
    
    def _save_cache(self, cache_key: str, data: Any) -> None:
        """
        保存缓存
        
        Args:
            cache_key: 缓存键
            data: 要缓存的数据
        """
        if not self.enable_cache:
            return
            
        cache_file = self.cache_dir / f"{cache_key}.json"
        try:
            with open(cache_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception:
            pass
    
    # ============================================================
    # POI 搜索 API
    # ============================================================
    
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
        """
        POI 关键字搜索（v5 API）
        
        通过关键字、城市、类型等条件搜索兴趣点（POI）。
        
        API 文档：https://lbs.amap.com/api/webservice/guide/api-advanced/newpoisearch
        
        Args:
            keywords: 搜索关键字（如 "星巴克"、"肯德基"），文本总长度不可超过80字符
            city: 城市名称（已弃用，请使用 region），保留用于向后兼容
            types: POI 类型编码（如 "050000" 表示餐饮），可用 POI_TYPES 字典查询，
                   多个类型用 "|" 分隔
            offset: 每页返回数量，范围 1-25，默认 20（映射到 v5 的 page_size）
            page: 页码，默认 1（映射到 v5 的 page_num）
            extensions: 已弃用，v5 使用 show_fields
            region: 搜索区划，可输入 citycode、adcode 或城市名称（如 "北京市"）
            city_limit: 是否严格限制在 region 区域内召回数据，默认 False
            show_fields: 返回结果控制，可选值：children, business, indoor, navi, photos
                         多个用逗号分隔，默认 "business"（获取电话、评分等商业信息）
            
        Returns:
            POIResult 列表，每个包含：
            - name: 地点名称
            - address: 完整地址
            - city: 城市
            - district: 区县
            - type_name: 类型名称
            - location: 经纬度元组 (lng, lat)
            - tel: 电话（可选）
            - poi_id: POI 唯一标识
            - typecode: POI 分类编码
            - business_area: 商圈
            - rating: 评分
            - cost: 人均消费
            
        Example:
            >>> client = get_amap_client()
            >>> pois = client.search_poi(keywords="星巴克", region="杭州市", offset=5)
            >>> for poi in pois:
            ...     print(f"{poi.name} - {poi.address}")
        """
        # 向后兼容：如果传了 city 但没传 region，使用 city 作为 region
        effective_region = region or city
        
        # 检查缓存
        cache_key = self._get_cache_key("poi_v5", keywords=keywords, region=effective_region, types=types)
        cached = self._load_cache(cache_key)
        if cached:
            return self._parse_poi_response(cached)
        
        # 构建 v5 API 参数
        params = {
            "key": self.api_key,
            "page_size": min(offset, 25),  # v5 范围是 1-25
            "page_num": page,
        }
        
        if keywords:
            params["keywords"] = keywords
        if types:
            params["types"] = types
        if effective_region:
            params["region"] = effective_region
        if city_limit:
            params["city_limit"] = "true"
        if show_fields:
            params["show_fields"] = show_fields
        
        try:
            response = requests.get(
                self.BASE_URL_POI_TEXT, 
                params=params, 
                timeout=self.timeout
            )
            response.raise_for_status()
            data = response.json()
            
            if data.get("status") == "1" and data.get("pois"):
                pois = data["pois"]
                # 保存缓存
                self._save_cache(cache_key, pois)
                return self._parse_poi_response(pois)
            
        except Exception as e:
            logger.warning(f"高德地图 POI 搜索失败: {e}")
        
        return []
    
    def search_poi_by_type(
        self,
        city: str,
        poi_type: str,
        keywords: str = "",
        limit: int = 20,
    ) -> List[POIResult]:
        """
        按类型搜索 POI
        
        便捷方法，通过预定义的类型名称搜索 POI。
        
        Args:
            city: 城市名称（必填）
            poi_type: POI 类型名称，可选值：
                - "residential": 住宅小区
                - "office": 写字楼
                - "gym": 健身房
                - "supermarket": 超市
                - "restaurant": 餐厅
                - "hospital": 医院
                - "school": 学校
                - "mall": 商场
                - "cinema": 电影院
                - "park": 公园
                - "bank": 银行
                - "cafe": 咖啡厅
            keywords: 额外的搜索关键字（可选）
            limit: 返回数量限制，默认 20
            
        Returns:
            POIResult 列表
            
        Example:
            >>> client = get_amap_client()
            >>> gyms = client.search_poi_by_type("杭州", "gym", limit=5)
            >>> offices = client.search_poi_by_type("上海", "office", keywords="科技园")
        """
        type_code = self.POI_TYPES.get(poi_type, "")
        if not type_code and poi_type:
            # 尝试模糊匹配
            for key, code in self.POI_TYPES.items():
                if key in poi_type or poi_type in key:
                    type_code = code
                    break
        
        return self.search_poi(
            keywords=keywords,
            city=city,
            types=type_code,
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
        """
        周边搜索（v5 API）
        
        根据中心点坐标和半径搜索周边的兴趣点（POI）。
        
        API 文档：https://lbs.amap.com/api/webservice/guide/api-advanced/newpoisearch
        
        Args:
            location: 中心点坐标，格式 "经度,纬度"（如 "116.473168,39.993015"）
            radius: 搜索半径（米），范围 0-50000，默认 5000
            keywords: 搜索关键字（可选），文本总长度不可超过80字符
            types: POI 类型编码（可选），多个类型用 "|" 分隔
                   默认搜索：050000（餐饮）、070000（生活服务）、120000（商务住宅）
            region: 搜索区划（可选），增加指定区域内数据召回权重
            city_limit: 是否严格限制在 region 区域内，默认 False
            page_size: 每页返回数量，范围 1-25，默认 20
            page_num: 页码，默认 1
            sortrule: 排序规则，"distance"（按距离）或 "weight"（综合排序），默认按距离
            show_fields: 返回结果控制，默认 "business"
            
        Returns:
            POIResult 列表，每个包含：
            - name: 地点名称
            - address: 完整地址
            - city: 城市
            - district: 区县
            - type_name: 类型名称
            - location: 经纬度元组 (lng, lat)
            - distance: 距离中心点的距离（米）
            - tel: 电话（可选）
            - poi_id: POI 唯一标识
            - business_area: 商圈
            - rating: 评分
            - cost: 人均消费
            
        Example:
            >>> client = get_amap_client()
            >>> # 搜索当前位置 5km 内的加油站
            >>> pois = client.search_poi_around(
            ...     location="116.473168,39.993015",
            ...     radius=5000,
            ...     types="010100",  # 加油站
            ...     page_size=10
            ... )
            >>> for poi in pois:
            ...     print(f"{poi.name} - {poi.distance}米")
        """
        # 检查缓存
        cache_key = self._get_cache_key(
            "poi_around_v5", 
            location=location, 
            radius=radius, 
            keywords=keywords, 
            types=types
        )
        cached = self._load_cache(cache_key)
        if cached:
            return self._parse_poi_response(cached)
        
        # 构建 v5 API 参数
        params = {
            "key": self.api_key,
            "location": location,
            "radius": min(radius, 50000),
            "page_size": min(page_size, 25),
            "page_num": page_num,
            "sortrule": sortrule,
        }
        
        if keywords:
            params["keywords"] = keywords
        if types:
            params["types"] = types
        if region:
            params["region"] = region
        if city_limit:
            params["city_limit"] = "true"
        if show_fields:
            params["show_fields"] = show_fields
        
        try:
            response = requests.get(
                self.BASE_URL_POI_AROUND, 
                params=params, 
                timeout=self.timeout
            )
            response.raise_for_status()
            data = response.json()
            
            if data.get("status") == "1" and data.get("pois"):
                pois = data["pois"]
                # 保存缓存
                self._save_cache(cache_key, pois)
                return self._parse_poi_response(pois)
            
        except Exception as e:
            logger.warning(f"高德地图周边搜索失败: {e}")
        
        return []
    
    def geocode(self, address: str, city: str = "") -> Optional[Tuple[float, float]]:
        """
        地理编码（地址转经纬度）
        
        通过地址文本搜索获取经纬度坐标。
        
        Args:
            address: 地址文本或地点名称
            city: 城市名称（可选，提高准确度）
            
        Returns:
            经纬度元组 (longitude, latitude)，如果未找到则返回 None
            
        Example:
            >>> client = get_amap_client()
            >>> location = client.geocode("西湖", "杭州")
            >>> print(location)  # (120.148732, 30.242411)
        """
        pois = self.search_poi(keywords=address, city=city, offset=1)
        if pois and pois[0].location:
            return pois[0].location
        return None
    
    def _parse_poi_response(self, pois: List[Dict]) -> List[POIResult]:
        """
        解析 POI API 响应（兼容 v5 API）
        
        Args:
            pois: API 返回的 POI 列表
            
        Returns:
            POIResult 列表
        """
        results = []
        for poi in pois:
            location = None
            if poi.get("location"):
                try:
                    lng, lat = poi["location"].split(",")
                    location = (float(lng), float(lat))
                except Exception:
                    pass
            
            # 构建地址
            address = poi.get("address", "")
            if not address:
                address = f"{poi.get('cityname', '')}{poi.get('adname', '')}{poi.get('name', '')}"
            
            # 解析 v5 business 字段（show_fields=business 时返回）
            business = poi.get("business", {})
            tel = poi.get("tel") or business.get("tel") or None
            business_area = business.get("business_area") or None
            rating = business.get("rating") or None
            cost = business.get("cost") or None
            
            # 解析距离（周边搜索时返回）
            distance = None
            if poi.get("distance"):
                try:
                    distance = int(poi["distance"])
                except (ValueError, TypeError):
                    pass
            
            results.append(POIResult(
                name=poi.get("name", ""),
                address=address,
                city=poi.get("cityname", ""),
                district=poi.get("adname", ""),
                type_name=poi.get("type", "").split(";")[0] if poi.get("type") else "",
                location=location,
                tel=tel,
                # v5 新增字段
                poi_id=poi.get("id") or None,
                typecode=poi.get("typecode") or None,
                distance=distance,
                business_area=business_area,
                rating=rating,
                cost=cost,
            ))
        
        return results
    
    # ============================================================
    # 路径规划 API
    # ============================================================
    
    def plan_driving_route(
        self,
        origin: str,
        destination: str,
        strategy: int = 32,
        waypoints: Optional[List[str]] = None,
    ) -> Optional[RouteResult]:
        """
        驾车路径规划（使用 v5 API，支持返回路线坐标点）
        
        计算从起点到终点的驾车路线，返回距离、时长、途经道路和完整路线坐标点。
        
        API 文档：https://lbs.amap.com/api/webservice/guide/api/newroute
        
        Args:
            origin: 起点经纬度，格式 "经度,纬度"（如 "120.153576,30.287459"）
            destination: 终点经纬度，格式同上
            strategy: 驾车算路策略，可选值：
                - 32: 默认，高德推荐（同高德地图APP）
                - 33: 躲避拥堵
                - 34: 高速优先
                - 35: 不走高速
                - 36: 少收费
                - 37: 大路优先
                - 38: 速度最快
                - 39~45: 组合策略（如 39=躲避拥堵+高速优先）
            waypoints: 途经点坐标列表，每个元素格式 "经度,纬度"。
                       路线会按顺序经过这些点。最多支持 16 个途经点。
                
        Returns:
            RouteResult 对象，包含：
            - destination_name: 目的地名称（需调用方填充）
            - destination_address: 目的地地址（需调用方填充）
            - destination_location: 目的地经纬度
            - origin_location: 起点经纬度
            - distance_meters: 距离（米）
            - duration_seconds: 时长（秒）
            - via_roads: 途经道路列表
            - polyline: 路线坐标点列表 [(lng, lat), ...]
            
            如果规划失败则返回 None
            
        Example:
            >>> client = get_amap_client()
            >>> route = client.plan_driving_route(
            ...     origin="120.153576,30.287459",
            ...     destination="120.21,30.25",
            ...     waypoints=["120.18,30.27"],  # 途经某个点
            ... )
            >>> if route:
            ...     print(f"距离: {route.distance_km}km, 时长: {route.duration_min}分钟")
            ...     print(f"路线共 {len(route.polyline)} 个坐标点")
        """
        params = {
            "key": self.api_key,
            "origin": origin,
            "destination": destination,
            "strategy": strategy,
            "show_fields": "polyline,cost",
        }
        if waypoints:
            params["waypoints"] = ";".join(waypoints[:16])
        
        try:
            response = requests.get(
                self.BASE_URL_DRIVING_V5,
                params=params,
                timeout=self.timeout
            )
            response.raise_for_status()
            data = response.json()
            
            if data.get("status") != "1" or not data.get("route"):
                logger.warning(f"v5 路径规划失败: {data.get('info', '未知错误')}")
                return None
            
            route_info = data["route"]
            paths = route_info.get("paths", [])
            
            if not paths:
                return None
            
            path = paths[0]  # 取第一条推荐路线
            
            # 提取途经道路
            steps = path.get("steps", [])
            roads = []
            polyline_points = []
            
            for step in steps:
                # 提取道路名称
                road = step.get("road_name", "") or step.get("road", "")
                if road and road not in roads:
                    roads.append(road)
                
                # 提取 polyline 坐标点
                step_polyline = step.get("polyline", "")
                if step_polyline:
                    # polyline 格式: "lng1,lat1;lng2,lat2;..."
                    for point_str in step_polyline.split(";"):
                        try:
                            lng, lat = point_str.split(",")
                            polyline_points.append((float(lng), float(lat)))
                        except (ValueError, IndexError):
                            continue
            
            # 提取耗时（v5 API 在 cost 字段中）
            cost = path.get("cost", {})
            duration_seconds = int(cost.get("duration", 0))
            
            return RouteResult(
                destination_name="",
                destination_address="",
                destination_location=destination,
                origin_location=origin,
                distance_meters=int(path.get("distance", 0)),
                duration_seconds=duration_seconds,
                via_roads=roads,
                polyline=polyline_points,
            )
            
        except Exception as e:
            logger.warning(f"高德地图路径规划失败: {e}")
            return None
    
    # ============================================================
    # 交通态势查询 API
    # ============================================================
    
    def query_traffic_road(
        self,
        name: str,
        city: str = "",
        adcode: str = "",
        level: int = 5,
    ) -> Optional[TrafficResult]:
        """
        指定道路交通态势查询（v3 API）
        
        查询指定道路的实时路况，包括畅通/缓行/拥堵比例和各路段平均速度。
        
        API 文档：https://developer.amap.com/api/webservice/guide/api-advanced/traffic-situation-inquiry
        
        Args:
            name: 道路名称（如 "之江路"、"西湖大道"）
            city: 城市名称（如 "杭州市"），city 和 adcode 二选一
            adcode: 城市编码（如 "330100"），优先级高于 city
            level: 道路等级，1-6。值为包含关系，如 5 包含 1-5 级道路。
                   1=高速, 2=城市快速路/国道, 3=高速辅路, 4=主要道路, 5=一般道路, 6=无名道路
                
        Returns:
            TrafficResult 对象，API 成功但无路况数据时返回 None
            
        Raises:
            ValueError: API 返回错误状态或参数缺失
            RuntimeError: 网络请求失败
            
        Example:
            >>> client = get_amap_client()
            >>> traffic = client.query_traffic_road("之江路", city="杭州市")
            >>> if traffic:
            ...     print(traffic.description)  # "之江路：双向畅通。"
            ...     print(traffic.status_text)  # "畅通"
        """
        params: Dict[str, Any] = {
            "key": self.api_key,
            "name": name,
            "level": level,
            "extensions": "all",
        }
        if adcode:
            params["adcode"] = adcode
        elif city:
            params["city"] = city
        else:
            raise ValueError("query_traffic_road: city 和 adcode 至少需要提供一个")
        
        try:
            response = requests.get(
                self.BASE_URL_TRAFFIC_ROAD,
                params=params,
                timeout=self.timeout,
            )
            response.raise_for_status()
            data = response.json()
            
            if data.get("status") != "1":
                error_msg = f"路况查询失败: {data.get('info', '未知错误')}"
                logger.warning(error_msg)
                raise ValueError(error_msg)
            
            return self._parse_traffic_response(data.get("trafficinfo", {}))
            
        except ValueError:
            raise
        except Exception as e:
            error_msg = f"高德地图路况查询失败: {e}"
            logger.warning(error_msg)
            raise RuntimeError(error_msg) from e
    
    def query_traffic_circle(
        self,
        location: str,
        radius: int = 1000,
        level: int = 5,
    ) -> Optional[TrafficResult]:
        """
        圆形区域交通态势查询（v3 API）
        
        查询指定坐标周围圆形范围内的实时路况。
        
        Args:
            location: 中心点坐标，格式 "经度,纬度"（如 "120.153576,30.287459"）
            radius: 搜索半径（米），最大 4999，默认 1000
            level: 道路等级，同 query_traffic_road
                
        Returns:
            TrafficResult 对象，API 成功但无路况数据时返回 None
            
        Raises:
            ValueError: API 返回错误状态
            RuntimeError: 网络请求失败
            
        Example:
            >>> client = get_amap_client()
            >>> traffic = client.query_traffic_circle("120.153576,30.287459", radius=2000)
            >>> if traffic:
            ...     for road in traffic.roads:
            ...         print(f"{road.name} {road.status_text} {road.speed}km/h")
        """
        params: Dict[str, Any] = {
            "key": self.api_key,
            "location": location,
            "radius": min(radius, 4999),
            "level": level,
            "extensions": "all",
        }
        
        try:
            response = requests.get(
                self.BASE_URL_TRAFFIC_CIRCLE,
                params=params,
                timeout=self.timeout,
            )
            response.raise_for_status()
            data = response.json()
            
            if data.get("status") != "1":
                error_msg = f"圆形区域路况查询失败: {data.get('info', '未知错误')}"
                logger.warning(error_msg)
                raise ValueError(error_msg)
            
            return self._parse_traffic_response(data.get("trafficinfo", {}))
            
        except ValueError:
            raise
        except Exception as e:
            error_msg = f"高德地图圆形区域路况查询失败: {e}"
            logger.warning(error_msg)
            raise RuntimeError(error_msg) from e
    
    def _parse_traffic_response(self, trafficinfo: Dict) -> Optional[TrafficResult]:
        """解析交通态势查询的响应数据"""
        if not trafficinfo:
            return None
        
        evaluation = trafficinfo.get("evaluation", {})
        
        roads = []
        for road_data in trafficinfo.get("roads", []):
            speed = None
            if road_data.get("speed"):
                try:
                    speed = int(road_data["speed"])
                except (ValueError, TypeError):
                    pass
            roads.append(TrafficRoadInfo(
                name=road_data.get("name", ""),
                status=int(road_data.get("status", 0)),
                direction=road_data.get("direction", ""),
                speed=speed,
            ))
        
        return TrafficResult(
            description=trafficinfo.get("description", ""),
            status=int(evaluation.get("status", 0)),
            expedite=evaluation.get("expedite", ""),
            congested=evaluation.get("congested", ""),
            blocked=evaluation.get("blocked", ""),
            roads=roads,
        )


# ============================================================
# 全局实例
# ============================================================

_amap_client: Optional[AMapClient] = None


def get_amap_client() -> AMapClient:
    """
    获取高德地图客户端单例
    
    Returns:
        AMapClient 实例
        
    Raises:
        ValueError: 如果 AMAP_API_KEY 环境变量未设置
    """
    global _amap_client
    if _amap_client is None:
        _amap_client = AMapClient()
    return _amap_client


def is_amap_available() -> bool:
    """
    检查高德地图 API 是否可用
    
    Returns:
        True 如果 AMAP_API_KEY 已配置，否则 False
    """
    return bool(os.environ.get("AMAP_API_KEY"))


# ============================================================
# 位置状态管理（用于模拟车辆在导航过程中的位置变化）
# ============================================================

# 导入 Location 模型（延迟导入避免循环依赖）
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from miletalk.core.models import Location

# 模块级状态变量
_current_stage_index: int = 0
_stage_locations: List[Any] = []  # List[Location]
_navigation_initialized: bool = False  # 是否已设置起点（set_stage_locations 被调用过）
_waypoints_filled: bool = False         # 途径点是否已填充（首次导航后填充）


def set_stage_locations(locations: List[Any]) -> None:
    """
    设置各阶段的位置信息
    
    两种调用场景：
    1. Session 开始时：只设置起点（1 个元素），_waypoints_filled = False
    2. 首次导航后：填充全部途径点（N 个元素），_waypoints_filled = True
    
    Args:
        locations: Location 对象列表，与 script.stages 一一对应
    """
    global _stage_locations, _current_stage_index, _navigation_initialized, _waypoints_filled
    
    # 如果之前只有起点，现在传入完整列表，说明途径点已填充
    if _navigation_initialized and len(locations) > 1 and len(_stage_locations) <= 1:
        _waypoints_filled = True
    
    _stage_locations = locations
    # 途径点填充时不重置 index（保持当前阶段）
    if not _navigation_initialized:
        _current_stage_index = 0
    _navigation_initialized = True
    logger.debug(f"设置 {len(locations)} 个阶段位置 (waypoints_filled={_waypoints_filled})")


def get_stage_locations() -> List[Any]:
    """
    获取所有阶段的位置信息
    
    Returns:
        Location 对象列表
    """
    return _stage_locations


def get_current_stage_index() -> int:
    """
    获取当前阶段索引
    
    Returns:
        当前阶段索引（从 0 开始）
    """
    return _current_stage_index


def set_current_stage_index(index: int) -> None:
    """
    设置当前阶段索引
    
    Args:
        index: 阶段索引
    """
    global _current_stage_index
    _current_stage_index = max(0, min(index, len(_stage_locations) - 1) if _stage_locations else 0)


def advance_stage() -> None:
    """
    推进到下一个阶段
    
    当 Director 判断阶段变化时调用此函数。
    如果途径点尚未填充，不推进位置（保持在起点）。
    """
    global _current_stage_index
    if not _waypoints_filled:
        # 途径点未填充，保持在起点不动
        logger.debug(f"途径点未填充，位置保持在起点 (stage_index={_current_stage_index})")
        return
    if _stage_locations and _current_stage_index < len(_stage_locations) - 1:
        _current_stage_index += 1
        logger.debug(f"位置推进到阶段 {_current_stage_index}")


def get_current_location() -> Optional[Any]:
    """
    获取当前位置
    
    逻辑：
    - 如果途径点未填充，始终返回起点（index 0）
    - 如果途径点已填充，返回当前 stage 对应的位置
    - 索引越界时返回最后一个有效位置（不返回 None）
    
    Returns:
        当前阶段的 Location 对象，如果完全未初始化则返回 None
    """
    if not _stage_locations:
        return None
    
    if not _waypoints_filled:
        # 途径点未填充，始终返回起点
        return _stage_locations[0]
    
    if 0 <= _current_stage_index < len(_stage_locations):
        return _stage_locations[_current_stage_index]
    
    # 索引越界：返回最后一个有效位置
    return _stage_locations[-1]


def is_navigation_initialized() -> bool:
    """
    检查导航是否已初始化（起点已设置）
    
    Returns:
        True 如果已调用 set_stage_locations，否则 False
    """
    return _navigation_initialized


def are_waypoints_filled() -> bool:
    """
    检查途径点是否已填充（首次导航已完成）
    
    Returns:
        True 如果途径点已通过 _fill_navigation_waypoints 填充
    """
    return _waypoints_filled


def reset_navigation_state() -> None:
    """
    重置导航状态
    
    在新的 session 开始时调用，清空位置信息。
    """
    global _current_stage_index, _stage_locations, _navigation_initialized, _waypoints_filled
    _current_stage_index = 0
    _stage_locations = []
    _navigation_initialized = False
    _waypoints_filled = False
    logger.debug("导航状态已重置")


def build_stage_locations_from_route(
    origin_location: Tuple[float, float],
    origin_name: str,
    origin_type: str,
    route: RouteResult,
    stage_count: int,
) -> List:
    """
    从路线信息构建各阶段的位置
    
    根据起点、终点和路线 polyline，为每个 stage 生成对应的位置信息。
    
    Args:
        origin_location: 起点坐标 (lng, lat)
        origin_name: 起点名称（如 "家"、"公司"）
        origin_type: 起点类型（"home" | "work" | "random"）
        route: 路径规划结果（包含 polyline）
        stage_count: 总阶段数
        
    Returns:
        Location 对象列表，长度等于 stage_count
    """
    from miletalk.core.models import Location
    
    locations = []
    
    # 第一个 stage：起点
    locations.append(Location(
        type=origin_type,
        name=origin_name,
        coordinates=origin_location,
    ))
    
    if stage_count <= 1:
        return locations
    
    # 中间 stages：途径点（从 polyline 采样）
    waypoint_count = stage_count - 2  # 排除起点和终点
    if waypoint_count > 0 and route.polyline:
        waypoints = route.sample_waypoints(waypoint_count)
        for i, coords in enumerate(waypoints):
            locations.append(Location(
                type="waypoint",
                name=f"途中{i + 1}",
                coordinates=coords,
            ))
    
    # 补齐中间位置（如果 polyline 采样不足）
    while len(locations) < stage_count - 1:
        locations.append(Location(
            type="waypoint",
            name="途中",
            coordinates=None,
        ))
    
    # 最后一个 stage：终点
    dest_coords = None
    if route.destination_location:
        try:
            lng, lat = route.destination_location.split(",")
            dest_coords = (float(lng), float(lat))
        except (ValueError, AttributeError):
            pass
    
    locations.append(Location(
        type="destination",
        name=route.destination_name or "目的地",
        address=route.destination_address,
        coordinates=dest_coords,
    ))
    
    return locations

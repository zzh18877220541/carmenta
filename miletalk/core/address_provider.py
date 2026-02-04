"""
地址提供者模块 - 提供真实、多样化的地址数据

使用高德地图 API 获取真实 POI 数据。

使用方式：
    from miletalk.core.address_provider import get_address_provider
    
    provider = get_address_provider()
    home = provider.get_residential_address("杭州")
    work = provider.get_office_address("杭州")
    places = provider.get_frequent_places("杭州", count=3)
"""

from __future__ import annotations

import random
import logging
from typing import Optional, List, Tuple
from dataclasses import dataclass
from abc import ABC, abstractmethod

from miletalk.core.amap_client import get_amap_client, POIResult


logger = logging.getLogger(__name__)


# ============================================================
# 数据模型
# ============================================================

@dataclass
class Address:
    """
    地址数据模型
    
    Attributes:
        name: 地点名称（如 "绿城西溪诚园"）
        address: 完整地址（如 "杭州市西湖区文三路199号"）
        city: 城市名称
        district: 区县名称
        type_name: 类型名称（如 "住宅小区"、"写字楼"）
        location: 经纬度元组 (lng, lat)，可选
    """
    name: str
    address: str
    city: str
    district: str
    type_name: str
    location: Optional[Tuple[float, float]] = None
    
    def to_full_address(self) -> str:
        """
        返回完整地址字符串
        
        Returns:
            完整地址，如果 address 为空则拼接 city + district + name
        """
        return self.address if self.address else f"{self.city}{self.district}{self.name}"
    
    def to_named_address(self) -> str:
        """
        返回带名称的地址字符串
        
        Returns:
            格式：名称（地址），如 "西溪花园（凌波路5号）"
        """
        addr = self.address if self.address else f"{self.city}{self.district}"
        return f"{self.name}（{addr}）"
    
    def to_dict(self) -> dict:
        """
        转换为字典格式
        
        Returns:
            包含 name 和 address 的字典
        """
        return {
            "name": self.name,
            "address": self.address if self.address else f"{self.city}{self.district}",
        }


# ============================================================
# 抽象基类
# ============================================================

class AddressProviderInterface(ABC):
    """地址提供者接口"""
    
    @abstractmethod
    def get_residential_address(self, city: str) -> Optional[Address]:
        """
        获取住宅地址
        
        Args:
            city: 城市名称
            
        Returns:
            Address 对象，如果未找到则返回 None
        """
        pass
    
    @abstractmethod
    def get_office_address(self, city: str) -> Optional[Address]:
        """
        获取办公地址
        
        Args:
            city: 城市名称
            
        Returns:
            Address 对象，如果未找到则返回 None
        """
        pass
    
    @abstractmethod
    def get_frequent_places(self, city: str, count: int = 3) -> List[Address]:
        """
        获取常去地点列表
        
        Args:
            city: 城市名称
            count: 返回数量
            
        Returns:
            Address 列表
        """
        pass
    
    @abstractmethod
    def search_poi_candidates(
        self,
        city: str,
        category: str = "",
        keywords: str = "",
        limit: int = 5,
    ) -> List[Address]:
        """
        搜索 POI 候选列表
        
        Args:
            city: 城市名称
            category: POI 类别（如 gym, restaurant, supermarket）
            keywords: 搜索关键词
            limit: 返回数量限制
            
        Returns:
            Address 列表
        """
        pass


# ============================================================
# 高德地图地址提供者
# ============================================================

class AMapAddressProvider(AddressProviderInterface):
    """
    高德地图地址提供者
    
    使用高德地图 POI 搜索 API 获取真实地址数据。
    
    使用方式：
        provider = AMapAddressProvider()
        
        # 获取住宅地址
        home = provider.get_residential_address("杭州")
        
        # 获取办公地址
        office = provider.get_office_address("上海")
        
        # 获取常去地点
        places = provider.get_frequent_places("北京", count=5)
        
        # 搜索 POI
        restaurants = provider.search_poi_candidates(
            city="深圳",
            category="restaurant",
            keywords="火锅",
            limit=10
        )
    """
    
    # 常去地点类型池
    FREQUENT_PLACE_TYPES = [
        ("gym", "健身房"),
        ("supermarket", "超市"),
        ("restaurant", "餐厅"),
        ("cafe", "咖啡厅"),
        ("mall", "商场"),
        ("cinema", "电影院"),
        ("park", "公园"),
        ("hospital", "医院"),
        ("bank", "银行"),
    ]
    
    def __init__(self):
        """初始化高德地图地址提供者"""
        self._client = get_amap_client()
        # 标记 API 是否可用（用于显示数据源）
        self.api_available = self._client is not None
    
    def _poi_to_address(self, poi: POIResult, type_name: str = "") -> Address:
        """
        将 POIResult 转换为 Address 对象
        
        Args:
            poi: POIResult 对象
            type_name: 类型名称覆盖（可选）
            
        Returns:
            Address 对象
        """
        return Address(
            name=poi.name,
            address=poi.address,
            city=poi.city,
            district=poi.district,
            type_name=type_name or poi.type_name,
            location=poi.location,
        )
    
    def get_residential_address(self, city: str) -> Optional[Address]:
        """
        获取住宅地址
        
        从高德地图搜索住宅小区，随机返回一个。
        
        Args:
            city: 城市名称（如 "杭州"、"北京"）
            
        Returns:
            Address 对象，包含：
            - name: 小区名称
            - address: 完整地址
            - city: 城市
            - district: 区县
            - type_name: "住宅小区"
            - location: 经纬度
            
            如果未找到则返回 None
        """
        pois = self._client.search_poi_by_type(city, "residential", limit=50)
        if pois:
            poi = random.choice(pois)
            return self._poi_to_address(poi, "住宅小区")
        return None
    
    def get_office_address(self, city: str) -> Optional[Address]:
        """
        获取办公地址
        
        从高德地图搜索写字楼，随机返回一个。
        
        Args:
            city: 城市名称（如 "杭州"、"上海"）
            
        Returns:
            Address 对象，包含：
            - name: 写字楼名称
            - address: 完整地址
            - city: 城市
            - district: 区县
            - type_name: "写字楼"
            - location: 经纬度
            
            如果未找到则返回 None
        """
        pois = self._client.search_poi_by_type(city, "office", limit=50)
        if pois:
            poi = random.choice(pois)
            return self._poi_to_address(poi, "写字楼")
        return None
    
    def get_frequent_places(self, city: str, count: int = 3) -> List[Address]:
        """
        获取常去地点列表
        
        从多种类型（健身房、超市、餐厅、咖啡厅等）中随机选择，
        并从高德地图获取真实 POI。
        
        Args:
            city: 城市名称
            count: 返回数量，默认 3
            
        Returns:
            Address 列表，每个包含：
            - name: 地点名称（真实 POI 名称）
            - address: 完整地址
            - city: 城市
            - district: 区县
            - type_name: 类型名称（如 "健身房"、"餐厅"）
            - location: 经纬度
        """
        # 随机选择地点类型
        selected_types = random.sample(
            self.FREQUENT_PLACE_TYPES, 
            min(count, len(self.FREQUENT_PLACE_TYPES))
        )
        
        places = []
        for type_key, type_name in selected_types:
            pois = self._client.search_poi_by_type(city, type_key, limit=20)
            if pois:
                poi = random.choice(pois)
                places.append(self._poi_to_address(poi, type_name))
        
        return places
    
    def search_poi_candidates(
        self,
        city: str,
        category: str = "",
        keywords: str = "",
        limit: int = 5,
    ) -> List[Address]:
        """
        搜索 POI 候选列表
        
        根据类别和关键词搜索 POI，用于用户选择目的地。
        
        Args:
            city: 城市名称（必填）
            category: POI 类别，可选值：
                - "gym": 健身房
                - "supermarket": 超市
                - "restaurant": 餐厅
                - "cafe": 咖啡厅
                - "mall": 商场
                - "cinema": 电影院
                - "park": 公园
                - "hospital": 医院
                - "bank": 银行
            keywords: 额外的搜索关键词（如 "火锅"、"星巴克"）
            limit: 返回数量，默认 5，最大 10
            
        Returns:
            Address 列表，每个包含：
            - name: 地点名称
            - address: 完整地址
            - city: 城市
            - district: 区县
            - type_name: 类型名称
            - location: 经纬度
        """
        limit = max(1, min(limit, 10))
        
        if category:
            pois = self._client.search_poi_by_type(city, category, keywords, limit)
        else:
            pois = self._client.search_poi(keywords=keywords, city=city, offset=limit)
        
        results = []
        for poi in pois[:limit]:
            type_name = get_category_display_name(category) if category else poi.type_name
            results.append(self._poi_to_address(poi, type_name))
        
        return results


# ============================================================
# 全局实例
# ============================================================

_address_provider: Optional[AMapAddressProvider] = None


def get_address_provider() -> AMapAddressProvider:
    """
    获取地址提供者单例
    
    Returns:
        AMapAddressProvider 实例
        
    Raises:
        ValueError: 如果 AMAP_API_KEY 环境变量未设置
    """
    global _address_provider
    if _address_provider is None:
        _address_provider = AMapAddressProvider()
    return _address_provider


# ============================================================
# 辅助函数
# ============================================================

# 支持的城市列表
SUPPORTED_CITIES = ["杭州", "上海", "北京", "深圳", "广州", "成都"]


def get_random_city() -> str:
    """
    获取随机城市
    
    Returns:
        随机城市名称
    """
    return random.choice(SUPPORTED_CITIES)


# 类别显示名称映射
CATEGORY_DISPLAY_NAMES = {
    "gym": "健身房",
    "supermarket": "超市",
    "restaurant": "餐厅",
    "cafe": "咖啡厅",
    "mall": "商场",
    "cinema": "电影院",
    "park": "公园",
    "hospital": "医院",
    "bank": "银行",
    "food": "餐饮",
    "shopping": "购物",
    "entertainment": "娱乐",
    "residential": "住宅",
    "office": "办公",
}


def get_category_display_name(category: str) -> str:
    """
    获取类别的中文显示名称
    
    Args:
        category: 类别英文名
        
    Returns:
        中文显示名称，如果未找到则返回原值
    """
    return CATEGORY_DISPLAY_NAMES.get(category, category)

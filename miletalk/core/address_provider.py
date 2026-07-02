"""
地址提供者模块 - 提供真实、多样化的地址数据

通过 map_provider 工厂获取 POI 数据（基于离线世界沙盒）。

使用方式：
    from miletalk.core.address_provider import get_address_provider

    provider = get_address_provider()
    home = provider.get_residential_address("bramleigh")
    work = provider.get_office_address("bramleigh")
"""

from __future__ import annotations

import random
import logging
from typing import Optional, Tuple
from dataclasses import dataclass

from miletalk.environment.map.provider import get_map_provider
from miletalk.environment.map.types import POIResult
from miletalk.data_catalog.world.schema import SUPPORTED_SLUGS


logger = logging.getLogger(__name__)


# ============================================================
# 数据模型
# ============================================================

@dataclass
class Address:
    """
    地址数据模型

    Attributes:
        name: 地点名称
        address: 完整地址（英文格式，如 "180 Garrowby Boulevard, Roxholme District, Bramleigh"）
        city: 城市 slug
        district: 区县名称
        type_name: 类型名称（如 "residential", "office"）
        location: 经纬度元组 (lng, lat)，可选
    """
    name: str
    address: str
    city: str
    district: str
    type_name: str
    location: Optional[Tuple[float, float]] = None

    def to_named_address(self) -> str:
        """
        返回带名称的地址字符串

        Returns:
            格式：{name} ({address})
        """
        addr = self.address if self.address else f"{self.district}, {self.city}"
        return f"{self.name} ({addr})"


# ============================================================
# 沙盒地址提供者
# ============================================================

class SandboxAddressProvider:
    """
    沙盒地址提供者

    通过 map_provider 工厂搜索 POI（基于 data/world/ 离线沙盒）。

    使用方式：
        provider = SandboxAddressProvider()

        # 获取住宅地址
        home = provider.get_residential_address("bramleigh")

        # 获取办公地址
        office = provider.get_office_address("costermere")
    """
    
    def __init__(self):
        """初始化地址提供者"""
        self._client = get_map_provider()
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

        从地图服务搜索住宅小区，随机返回一个。

        Args:
            city: 城市 slug 或英文名

        Returns:
            Address 对象；如果未找到则返回 None
        """
        pois = self._client.search_poi_by_type(city, "residential", limit=50)
        if pois:
            poi = random.choice(pois)
            return self._poi_to_address(poi, "residential")
        return None

    def get_office_address(self, city: str) -> Optional[Address]:
        """
        获取办公地址

        从地图服务搜索写字楼，随机返回一个。

        Args:
            city: 城市 slug 或英文名

        Returns:
            Address 对象；如果未找到则返回 None
        """
        pois = self._client.search_poi_by_type(city, "office", limit=50)
        if pois:
            poi = random.choice(pois)
            return self._poi_to_address(poi, "office")
        return None


# ============================================================
# 全局实例
# ============================================================

_address_provider: Optional[SandboxAddressProvider] = None


def get_address_provider() -> SandboxAddressProvider:
    """
    获取地址提供者单例
    
    Returns:
        SandboxAddressProvider 实例（基于离线世界沙盒）
    """
    global _address_provider
    if _address_provider is None:
        _address_provider = SandboxAddressProvider()
    return _address_provider


# ============================================================
# 辅助函数
# ============================================================

# 支持的城市 slug 列表（主城，来自 world.schema.SUPPORTED_SLUGS）
SUPPORTED_CITIES = SUPPORTED_SLUGS


def get_random_city() -> str:
    """
    获取随机城市 slug

    Returns:
        随机城市 slug
    """
    return random.choice(SUPPORTED_CITIES)


# 类别显示名称映射
CATEGORY_DISPLAY_NAMES = {
    "gym": "Gym",
    "supermarket": "Supermarket",
    "restaurant": "Restaurant",
    "cafe": "Cafe",
    "mall": "Shopping Mall",
    "cinema": "Cinema",
    "park": "Park",
    "hospital": "Hospital",
    "bank": "Bank",
    "food": "Food & Dining",
    "shopping": "Shopping",
    "entertainment": "Entertainment",
    "residential": "Residential",
    "office": "Office",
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

"""地图服务工厂 - 离线沙盒（默认）与高德 API 的统一接入点

所有业务代码应通过本模块获取地图客户端，不要直接实例化
SandboxMapClient / AMapClient：

    from miletalk.core.map_provider import get_map_provider, is_map_available

    if is_map_available():
        client = get_map_provider()
        pois = client.search_poi(keywords="健身房", city="杭州")

切换后端（环境变量）：
    MILETALK_MAP_PROVIDER=sandbox   # 默认：离线世界沙盒（data/world/）
    MILETALK_MAP_PROVIDER=amap      # 旧路径：高德 API（需 AMAP_API_KEY；过渡期保留）

两个后端方法面一致（search_poi / search_poi_by_type / search_poi_around /
geocode / plan_driving_route），返回相同的 POIResult / RouteResult。
"""

from __future__ import annotations

import logging
import os

logger = logging.getLogger(__name__)

ENV_KEY = "MILETALK_MAP_PROVIDER"
PROVIDER_SANDBOX = "sandbox"
PROVIDER_AMAP = "amap"


def get_provider_name() -> str:
    """当前地图后端名（sandbox | amap）"""
    name = os.environ.get(ENV_KEY, PROVIDER_SANDBOX).strip().lower()
    if name not in (PROVIDER_SANDBOX, PROVIDER_AMAP):
        logger.warning(f"未知的 {ENV_KEY}={name}，回退 sandbox")
        return PROVIDER_SANDBOX
    return name


def get_map_provider():
    """获取地图客户端（按 MILETALK_MAP_PROVIDER 选择后端）

    Returns:
        SandboxMapClient 或 AMapClient（方法面一致）

    Raises:
        ValueError: amap 后端且 AMAP_API_KEY 未配置
    """
    if get_provider_name() == PROVIDER_AMAP:
        from miletalk.core.amap_client import get_amap_client
        return get_amap_client()
    from miletalk.core.sandbox_map import get_sandbox_map_client
    return get_sandbox_map_client()


def is_map_available() -> bool:
    """检查当前地图后端是否可用

    - sandbox：data/world/ 下存在至少一个已生成城市
    - amap：AMAP_API_KEY 已配置
    """
    if get_provider_name() == PROVIDER_AMAP:
        return bool(os.environ.get("AMAP_API_KEY"))
    from miletalk.core.sandbox_map import get_sandbox_map_client
    return bool(get_sandbox_map_client().available_city_slugs())

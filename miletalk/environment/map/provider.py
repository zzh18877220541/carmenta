"""地图服务入口 - 离线沙盒地图客户端

历史曾支持高德 API 后端（环境变量 MILETALK_MAP_PROVIDER 切换），
Phase 6 已移除高德路径，本仓库只走离线沙盒（data/world/）。

所有业务代码应通过本模块获取地图客户端：

    from miletalk.environment.map.provider import get_map_provider, is_map_available

    if is_map_available():
        client = get_map_provider()
        pois = client.search_poi(keywords="gym", city="bramleigh")

客户端方法面：search_poi / search_poi_by_type / search_poi_around /
geocode / plan_driving_route，返回 POIResult / RouteResult。
"""

from __future__ import annotations


def get_map_provider():
    """获取沙盒地图客户端（单例）"""
    from miletalk.environment.map.sandbox_client import get_sandbox_map_client
    return get_sandbox_map_client()


def is_map_available() -> bool:
    """检查 data/world/ 下是否存在至少一个已生成城市"""
    from miletalk.environment.map.sandbox_client import get_sandbox_map_client
    return bool(get_sandbox_map_client().available_city_slugs())

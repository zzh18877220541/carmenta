"""导航与起点位置相关方法 — NavigationRuntimeMixin"""
from __future__ import annotations

from typing import Optional, Tuple

from miletalk.core.models import Script, UserProfile, Location
from miletalk.core.address_provider import SUPPORTED_CITIES, get_random_city
from miletalk.environment.map.provider import is_map_available
from miletalk.environment.state.navigation_state import (
    set_stage_locations,
    build_stage_locations_from_route,
)
from miletalk.evaluation.runtime.helpers import _pipeline_log


def _city_center_fallback(city: Optional[str]) -> Tuple[float, float]:
    """地图查询失败时的兜底坐标 = 该城市世界中心点（沙盒注册表）

    未识别城市退回第一个注册主城中心。
    """
    from miletalk.data_catalog.world.schema import CITY_REGISTRY, SUPPORTED_SLUGS, resolve_city
    if city:
        try:
            info = resolve_city(city)
            return info.center
        except ValueError:
            pass
    # 退回第一个主城
    fallback_slug = SUPPORTED_SLUGS[0]
    return CITY_REGISTRY[fallback_slug].center


class NavigationRuntimeMixin:
    """导航运行时：起点选择、途径点填充"""

    def _infer_city_from_profile(self, user_profile: Optional[UserProfile]) -> str:
        """从用户档案中推断城市 slug"""
        if not user_profile:
            return get_random_city()

        if user_profile.city and user_profile.city in SUPPORTED_CITIES:
            return user_profile.city

        candidates = [
            user_profile.home_address or "",
            user_profile.work_address or "",
        ]

        # 地址文本中按 slug（英文）匹配
        for slug in SUPPORTED_CITIES:
            for text in candidates:
                if slug and slug.lower() in text.lower():
                    return slug

        return get_random_city()
    
    def _get_origin_info(
        self, 
        origin_type: str, 
        user_profile: Optional[UserProfile]
    ) -> Tuple[Optional[Tuple[float, float]], str]:
        """
        根据起点类型获取起点坐标和名称
        
        Returns:
            元组 (coordinates, name)
        """
        # 记录会话城市，供后续终点搜索做城市作用域（防跨城同名 POI 误命中）
        self._session_city = self._infer_city_from_profile(user_profile)

        if origin_type == "random":
            return self._get_random_origin(user_profile)
        
        if origin_type == "nearby_4s":
            return self._get_nearby_4s_origin(user_profile)
        
        if not user_profile:
            return None, "起点"
        
        address = None
        name = "起点"
        
        if origin_type == "home" and user_profile.home_address:
            address = user_profile.home_address
            name = "家"
        elif origin_type == "work" and user_profile.work_address:
            address = user_profile.work_address
            name = "公司"
        elif origin_type == "hometown" and user_profile.hometown_address:
            address = user_profile.hometown_address
            name = "老家"
        else:
            _pipeline_log(f"origin_type '{origin_type}' 无法匹配用户档案地址，使用随机地址", "warning")
            return self._get_random_origin(user_profile)
        
        if not address:
            return None, name
        
        if is_map_available():
            try:
                from miletalk.environment.map.provider import get_map_provider
                client = get_map_provider()
                lookup_city = user_profile.hometown_city if origin_type == "hometown" else self._session_city
                coords = client.geocode(address, city=lookup_city)
                if coords:
                    return coords, name
            except Exception as e:
                _pipeline_log(f"地理编码失败: {e}", "warning")
        
        return _city_center_fallback(self._session_city), name
    
    def _get_nearby_4s_origin(
        self,
        user_profile: Optional[UserProfile]
    ) -> Tuple[Optional[Tuple[float, float]], str]:
        """在用户家附近搜索 4S 店作为起点。"""
        city = self._infer_city_from_profile(user_profile)
        if not is_map_available():
            _pipeline_log("地图服务不可用，无法搜索附近 4S 店", "warning")
            return _city_center_fallback(city), "4S店"
        
        try:
            from miletalk.environment.map.provider import get_map_provider
            import random
            
            client = get_map_provider()
            
            home_coords = None
            if user_profile and user_profile.home_address:
                try:
                    home_coords = client.geocode(user_profile.home_address, city=city)
                except Exception:
                    pass
            
            if home_coords:
                location_str = f"{home_coords[0]},{home_coords[1]}"
                pois = client.search_poi_around(
                    location=location_str,
                    radius=10000,
                    types="010700",
                    page_size=10,
                )
                if pois:
                    poi = random.choice(pois)
                    if poi.location:
                        _pipeline_log(f"家附近 4S 店起点: {poi.name} ({city})", "detail")
                        return poi.location, poi.name
            
            pois = client.search_poi_by_type(city=city, poi_type="car_dealer", limit=10)
            if pois:
                poi = random.choice(pois)
                if poi.location:
                    _pipeline_log(f"城市 4S 店起点: {poi.name} ({city})", "detail")
                    return poi.location, poi.name
                    
        except Exception as e:
            _pipeline_log(f"搜索附近 4S 店失败: {e}", "warning")
        
        return _city_center_fallback(city), "4S店"
    
    def _get_random_origin(
        self, 
        user_profile: Optional[UserProfile]
    ) -> Tuple[Optional[Tuple[float, float]], str]:
        """通过地图服务随机获取市内地址作为起点"""
        city = self._infer_city_from_profile(user_profile)
        if not is_map_available():
            _pipeline_log("地图服务不可用，使用默认起点", "warning")
            return _city_center_fallback(city), "当前位置"
        
        try:
            from miletalk.environment.map.provider import get_map_provider
            import random
            
            client = get_map_provider()
            
            poi_types = ["mall", "cafe", "restaurant", "park", "cinema", "supermarket"]
            poi_type = random.choice(poi_types)
            
            pois = client.search_poi_by_type(city=city, poi_type=poi_type, limit=10)
            
            if pois:
                poi = random.choice(pois)
                if poi.location:
                    _pipeline_log(f"随机起点: {poi.name} ({city})", "detail")
                    return poi.location, poi.name
            
            pois = client.search_poi(keywords=city, city=city, offset=5)
            if pois and pois[0].location:
                return pois[0].location, pois[0].name
                
        except Exception as e:
            _pipeline_log(f"随机获取起点失败: {e}", "warning")
        
        return _city_center_fallback(city), "当前位置"

    def _fill_navigation_waypoints(
        self,
        script: Script,
        destination: str,
        origin_location: Tuple[float, float],
        origin_type: str,
        origin_name: str,
    ) -> bool:
        """填充导航途径点"""
        if not is_map_available():
            _pipeline_log("地图服务不可用，跳过途径点填充", "warning")
            return False
        
        try:
            from miletalk.environment.map.provider import get_map_provider
            
            client = get_map_provider()
            origin_str = f"{origin_location[0]},{origin_location[1]}"
            
            city = getattr(self, "_session_city", "")
            pois = client.search_poi(keywords=destination, city=city, offset=1)
            if not pois:
                _pipeline_log(f"未找到目的地: {destination}", "warning")
                return False
            
            dest_poi = pois[0]
            if not dest_poi.location:
                _pipeline_log(f"目的地无坐标信息: {destination}", "warning")
                return False
            
            dest_location = f"{dest_poi.location[0]},{dest_poi.location[1]}"
            
            route = client.plan_driving_route(
                origin=origin_str,
                destination=dest_location,
            )
            
            if not route:
                _pipeline_log(f"导航路线规划失败: {destination}", "warning")
                return False
            
            route.destination_name = dest_poi.name
            route.destination_address = dest_poi.address
            
            stage_count = len(script.stages)
            locations = build_stage_locations_from_route(
                origin_location=origin_location,
                origin_name=origin_name,
                origin_type=origin_type,
                route=route,
                stage_count=stage_count,
            )
            
            for i, location in enumerate(locations):
                if i < len(script.stages):
                    script.stages[i].location = location
            
            set_stage_locations(locations)
            
            _pipeline_log(f"途径点填充完成: {len(locations)} 个位置", "success")
            for i, loc in enumerate(locations):
                coord_str = f"({loc.coordinates[0]:.6f}, {loc.coordinates[1]:.6f})" if loc.coordinates else "无坐标"
                _pipeline_log(f"  [{i}] {loc.name or '?'} {coord_str} (type={loc.type})", "detail")
            return True
            
        except Exception as e:
            _pipeline_log(f"途径点填充失败: {e}", "error")
            return False

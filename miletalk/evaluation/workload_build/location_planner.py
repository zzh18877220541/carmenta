"""
LocationPlanner Agent - 位置规划智能体

负责根据场景和用户档案，使用 LLM 智能判断出行的起点和终点，并填充到 Script 中。

工作流程：
1. 调用 LLM 分析场景、时间、用户档案
2. 获取 origin_type 和 destination_type
3. 使用地图服务获取实际坐标
4. 填充到 Script 的 stages 中
"""

from __future__ import annotations

import json
import logging
import random
from datetime import datetime
from typing import Optional, Tuple, TYPE_CHECKING

from langchain_core.output_parsers import JsonOutputParser

from miletalk.configs import get_prompts_dir
from miletalk.data_catalog.world.schema import SUPPORTED_SLUGS
from miletalk.llm import get_llm, load_prompt_with_kvcache
from miletalk.core.models import (
    UserProfile, 
    Script, 
    Scenario, 
    Location,
    Stage,
)
from miletalk.core.output_patches import fix_json_output

if TYPE_CHECKING:
    pass


logger = logging.getLogger(__name__)
PROMPTS_DIR = get_prompts_dir("LocationPlanner")

_DESTINATION_POI_TYPE_ALIASES = {
    "shopping mall": "mall",
    "railway station": "railway_station",
    "train station": "railway_station",
    "charging station": "charging_station",
    "gas station": "gas_station",
    "dealership": "car_dealer",
    "car dealership": "car_dealer",
    "tutoring center": "training",
    "scenic spot": "scenic",
    "parcel pickup point": "supermarket",
    "car wash": "car_dealer",
    "stadium": "gym",
}


def _location_from_poi(poi, *, location_type: str = "destination") -> Location:
    return Location(
        type=location_type,
        name=poi.name,
        address=poi.address,
        coordinates=poi.location,
    )


class LocationPlannerAgent:
    """
    位置规划智能体
    
    使用 LLM 智能判断起点和终点类型，然后获取实际坐标。
    """
    
    def __init__(self, llm):
        """
        初始化位置规划智能体
        
        Args:
            llm: LangChain LLM 实例
        """
        self.llm = llm
        self.output_parser = JsonOutputParser()
        
        # 加载 prompt（使用 KVCache 优化）
        self.prompt = load_prompt_with_kvcache(PROMPTS_DIR / "location_planner.md")
        self.chain = self._create_chain()
    
    def _create_chain(self):
        """创建 LangChain 链"""
        return (
            {
                "scenario": lambda x: json.dumps(x.get("scenario", {}), ensure_ascii=False),
                "start_time": lambda x: self._format_time(x.get("start_time")),
                "user_profile": lambda x: self._format_user_profile(x.get("user_profile")),
                "stages": lambda x: json.dumps(x.get("stages", []), ensure_ascii=False),
            }
            | self.prompt
            | self.llm
            | fix_json_output
            | self.output_parser
        )
    
    def _format_time(self, dt) -> str:
        """格式化时间"""
        if dt is None:
            return "Not specified"
        if hasattr(dt, 'strftime'):
            return dt.strftime("%Y-%m-%d %H:%M:%S (%A)")
        return str(dt)
    
    def _format_user_profile(self, user_profile: Optional[UserProfile]) -> str:
        """格式化用户档案（只包含地址相关信息）"""
        if not user_profile:
            return "{}"
        
        profile_info = {
            "city": user_profile.city,
            "home_address": user_profile.home_address,
            "work_address": user_profile.work_address,
        }
        
        # 添加可选地址
        if user_profile.child_school_address:
            profile_info["child_school_address"] = user_profile.child_school_address
            profile_info["child_school_type"] = user_profile.child_school_type
        
        if user_profile.hometown_address:
            profile_info["hometown_city"] = user_profile.hometown_city
            profile_info["hometown_address"] = user_profile.hometown_address
        
        return json.dumps(profile_info, ensure_ascii=False)
    
    def plan_locations(
        self,
        scenario: Scenario,
        script: Script,
        user_profile: UserProfile,
        callbacks: list = None,
    ) -> Script:
        """根据场景和用户档案，使用 LLM 判断起点和终点，填充到 Script 中。"""
        scenario_origin = getattr(scenario, 'origin', None)
        scenario_destination = getattr(scenario, 'destination', None)

        _PROFILE_KEYS = {"home", "work", "school", "hometown"}

        origin_type = scenario_origin or "home"
        destination_type = None
        destination_query = None

        if scenario_destination and scenario_destination not in ("historical_poi", "random"):
            if scenario_destination in _PROFILE_KEYS:
                destination_type = scenario_destination
            else:
                destination_query = scenario_destination
            logger.info(
                f"位置规划(scenario直接): origin={origin_type}, "
                f"dest_type={destination_type}, dest_query={destination_query}"
            )
        elif scenario_destination == "random":
            logger.info(f"位置规划(scenario随机): origin={origin_type}, dest=random")
        else:
            start_time = script.schedule.start_time if script.schedule else None
            stages_desc = [s.description for s in script.stages] if script.stages else []
            payload = {
                "scenario": {
                    "name": scenario.name,
                    "description": scenario.description or "",
                    "origin": scenario_origin,
                    "destination": scenario_destination,
                },
                "start_time": start_time,
                "user_profile": user_profile,
                "stages": stages_desc,
            }
            config = {}
            if callbacks:
                config["callbacks"] = callbacks
            try:
                result = self.chain.invoke(payload, config=config if config else None)
                origin_type = scenario_origin or result.get("origin_type", "home")
                destination_type = result.get("destination_type")
                destination_query = result.get("destination_query")
                reasoning = result.get("reasoning", "")
                timestamp = datetime.now().strftime("%H:%M:%S")
                logger.info(
                    f"[{timestamp}] 位置规划(LLM): origin={origin_type}, "
                    f"dest_type={destination_type}, dest_query={destination_query}"
                )
                if reasoning:
                    logger.debug(f"[{timestamp}] 理由: {reasoning}")
            except Exception as e:
                logger.warning(f"LLM 位置规划失败，使用默认值: {e}")
                origin_type = scenario_origin or "home"

        script.origin_type = origin_type

        origin_location = self._get_origin_location(origin_type, user_profile)

        if scenario_destination == "random":
            destination_location = self._get_random_location(
                user_profile.city or SUPPORTED_SLUGS[0]
            )
        else:
            destination_location = self._get_destination_location(
                destination_type, user_profile,
            )
        if destination_location is None and destination_query:
            destination_location = self._search_poi_destination(
                destination_query, user_profile,
            )

        if script.stages and len(script.stages) > 0:
            script.stages[0].origin_type = origin_type
            if origin_location:
                script.stages[0].location = origin_location

            if destination_location and len(script.stages) > 1:
                script.stages[-1].location = destination_location

        if destination_location:
            script.resolved_destination = destination_location

        logger.info(
            f"位置规划完成: origin={origin_type}, "
            f"dest_type={destination_type}, dest_query={destination_query}, "
            f"场景={scenario.name}"
        )
        return script
    
    def _get_origin_location(
        self, 
        origin_type: str, 
        user_profile: UserProfile
    ) -> Optional[Location]:
        """
        根据起点类型获取起点位置
        
        Args:
            origin_type: 起点类型
            user_profile: 用户档案
            
        Returns:
            Location 对象
        """
        if origin_type == "home" and user_profile.home_address:
            coords = self._geocode_address(user_profile.home_address, user_profile.city)
            return Location(
                type="home",
                name="Home",
                address=user_profile.home_address,
                coordinates=coords,
            )

        elif origin_type == "work" and user_profile.work_address:
            coords = self._geocode_address(user_profile.work_address, user_profile.city)
            return Location(
                type="work",
                name="Work",
                address=user_profile.work_address,
                coordinates=coords,
            )

        elif origin_type == "hometown" and user_profile.hometown_address:
            coords = self._geocode_address(
                user_profile.hometown_address,
                user_profile.hometown_city or user_profile.city,
            )
            return Location(
                type="hometown",
                name="Hometown",
                address=user_profile.hometown_address,
                coordinates=coords,
            )
        
        elif origin_type == "nearby_4s":
            return self._get_nearby_4s_location(user_profile)
        
        elif origin_type == "random":
            return self._get_random_location(user_profile.city or SUPPORTED_SLUGS[0])
        
        # default: return home location
        if user_profile.home_address:
            coords = self._geocode_address(user_profile.home_address, user_profile.city)
            return Location(
                type="home",
                name="Home",
                address=user_profile.home_address,
                coordinates=coords,
            )
        
        return None
    
    def _get_destination_location(
        self, 
        destination_type: Optional[str], 
        user_profile: UserProfile
    ) -> Optional[Location]:
        """
        根据终点类型获取终点位置
        
        Args:
            destination_type: 终点类型
            user_profile: 用户档案
            
        Returns:
            Location 对象，如果无法确定则返回 None
        """
        if not destination_type:
            return None
        
        if destination_type == "school" and user_profile.child_school_address:
            coords = self._geocode_address(user_profile.child_school_address, user_profile.city)
            return Location(
                type="destination",
                name=f"the child's {user_profile.child_school_type or 'school'}",
                address=user_profile.child_school_address,
                coordinates=coords,
            )

        elif destination_type == "hometown" and user_profile.hometown_address:
            coords = self._geocode_address(user_profile.hometown_address, user_profile.hometown_city)
            return Location(
                type="destination",
                name="Hometown",
                address=user_profile.hometown_address,
                coordinates=coords,
            )

        elif destination_type == "home" and user_profile.home_address:
            coords = self._geocode_address(user_profile.home_address, user_profile.city)
            return Location(
                type="destination",
                name="Home",
                address=user_profile.home_address,
                coordinates=coords,
            )

        elif destination_type == "work" and user_profile.work_address:
            coords = self._geocode_address(user_profile.work_address, user_profile.city)
            return Location(
                type="destination",
                name="Work",
                address=user_profile.work_address,
                coordinates=coords,
            )
        
        return None
    
    def _geocode_address(
        self, 
        address: str, 
        city: Optional[str] = None
    ) -> Optional[Tuple[float, float]]:
        """
        将地址转换为坐标
        
        Args:
            address: 地址字符串
            city: 城市（可选，用于提高准确性）
            
        Returns:
            经纬度元组 (lng, lat)，失败时返回 None
        """
        try:
            from miletalk.environment.map.provider import get_map_provider, is_map_available
            
            if not is_map_available():
                return None
            
            client = get_map_provider()
            coords = client.geocode(address, city=city)
            return coords
            
        except Exception as e:
            logger.warning(f"地理编码失败: {address}, 错误: {e}")
            return None
    
    def _get_nearby_4s_location(self, user_profile: UserProfile) -> Optional[Location]:
        """在用户家附近搜索 4S 店作为起点"""
        try:
            from miletalk.environment.map.provider import get_map_provider, is_map_available
            
            if not is_map_available():
                return None
            
            client = get_map_provider()
            city = user_profile.city or SUPPORTED_SLUGS[0]
            
            # 优先：基于用户家的坐标做周边搜索
            if user_profile.home_address:
                home_coords = self._geocode_address(user_profile.home_address, city)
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
                        return Location(
                            type="nearby_4s",
                            name=poi.name,
                            address=poi.address,
                            coordinates=poi.location,
                        )
            
            # 回退：按城市搜索 4S 店
            pois = client.search_poi_by_type(city=city, poi_type="car_dealer", limit=10)
            if pois:
                poi = random.choice(pois)
                return Location(
                    type="nearby_4s",
                    name=poi.name,
                    address=poi.address,
                    coordinates=poi.location,
                )
            
        except Exception as e:
            logger.warning(f"搜索附近 4S 店失败: {e}")
        
        return None
    
    def _get_random_location(self, city: str) -> Optional[Location]:
        """获取随机位置"""
        try:
            from miletalk.environment.map.provider import get_map_provider, is_map_available
            
            if not is_map_available():
                return None
            
            client = get_map_provider()
            
            poi_types = ["mall", "cafe", "restaurant", "park", "cinema", "supermarket"]
            poi_type = random.choice(poi_types)
            
            pois = client.search_poi_by_type(city=city, poi_type=poi_type, limit=10)
            
            if pois:
                poi = random.choice(pois)
                return Location(
                    type="current",
                    name=poi.name,
                    address=poi.address,
                    coordinates=poi.location,
                )
            
        except Exception as e:
            logger.warning(f"获取随机位置失败: {e}")
        
        return None

    def _search_poi_destination(
        self,
        query: str,
        user_profile: UserProfile,
    ) -> Optional[Location]:
        """通过地图 POI 搜索定位任意终点（药店、商场、餐厅等）。"""
        try:
            from miletalk.environment.map.provider import get_map_provider, is_map_available

            if not is_map_available():
                return None

            client = get_map_provider()
            city = user_profile.city or SUPPORTED_SLUGS[0]
            normalized_query = query.strip().lower()

            alias_type = _DESTINATION_POI_TYPE_ALIASES.get(normalized_query)
            if alias_type:
                pois = client.search_poi_by_type(city=city, poi_type=alias_type, limit=10)
                if pois:
                    poi = random.choice(pois[:5])
                    return _location_from_poi(poi)

            named_pois = client.search_poi(keywords=query, city=city, offset=10)
            exact_matches = [
                poi for poi in named_pois
                if poi.name.strip().lower() == normalized_query
            ]
            if exact_matches:
                return _location_from_poi(exact_matches[0])

            if user_profile.home_address:
                home_coords = self._geocode_address(user_profile.home_address, city)
                if home_coords:
                    location_str = f"{home_coords[0]},{home_coords[1]}"
                    pois = client.search_poi_around(
                        location=location_str,
                        radius=15000,
                        keywords=query,
                        page_size=10,
                    )
                    if pois:
                        poi = random.choice(pois[:5])
                        return _location_from_poi(poi)

            if named_pois:
                poi = random.choice(named_pois[:5])
                return _location_from_poi(poi)

        except Exception as e:
            logger.warning(f"POI 搜索终点失败 ({query}): {e}")

        return None


# 全局实例
_location_planner: Optional[LocationPlannerAgent] = None


def get_location_planner() -> LocationPlannerAgent:
    """
    获取位置规划智能体单例
    
    Returns:
        LocationPlannerAgent 实例
    """
    global _location_planner
    if _location_planner is None:
        from miletalk.configs import get_agent_model, get_agent_temperature
        llm = get_llm(
            get_agent_model("location_planner"), 
            temperature=get_agent_temperature("location_planner"),
            other_kwargs={"response_format": {"type": "json_object"}}
        )
        _location_planner = LocationPlannerAgent(llm)
    return _location_planner

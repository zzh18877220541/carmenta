"""
地址提供者模块 - 提供真实、多样化的地址数据

支持多种数据源：
1. 高德地图 API（推荐）：获取真实 POI 数据
2. 本地缓存：缓存 API 结果，减少调用次数
3. 回退机制：当 API 不可用时使用预置数据

使用方式：
    from miletalk.core.address_provider import get_address_provider
    
    provider = get_address_provider()
    home = provider.get_residential_address("杭州")
    work = provider.get_office_address("杭州")
    places = provider.get_frequent_places("杭州", count=3)
"""

from __future__ import annotations

import os
import json
import random
import hashlib
import logging
from pathlib import Path
from typing import Optional, List, Dict, Any, Tuple
from dataclasses import dataclass
from abc import ABC, abstractmethod

import requests

from miletalk.config import DATA_DIR

# 模块级 logger
logger = logging.getLogger(__name__)


# ============================================================
# 数据模型
# ============================================================

@dataclass
class Address:
    """地址数据模型"""
    name: str           # 地点名称（如：绿城西溪诚园）
    address: str        # 完整地址（如：杭州市西湖区文三路199号绿城西溪诚园）
    city: str           # 城市
    district: str       # 区县
    type_name: str      # 类型名称（如：住宅小区、写字楼）
    location: Optional[Tuple[float, float]] = None  # 经纬度 (lng, lat)
    
    def to_full_address(self) -> str:
        """返回完整地址字符串（仅地址）"""
        return self.address if self.address else f"{self.city}{self.district}{self.name}"
    
    def to_named_address(self) -> str:
        """返回带名称的地址字符串，格式：名称（地址）
        
        例如：西溪花园（凌波路5号）
        """
        addr = self.address if self.address else f"{self.city}{self.district}"
        return f"{self.name}（{addr}）"
    
    def to_dict(self) -> Dict[str, str]:
        """转换为字典格式（用于 frequent_places）"""
        return {
            "name": self.name,       # 名称（如：CGV影城）
            "address": self.address if self.address else f"{self.city}{self.district}",  # 地址
        }


# ============================================================
# 抽象基类
# ============================================================

class AddressProviderInterface(ABC):
    """地址提供者接口"""
    
    @abstractmethod
    def get_residential_address(self, city: str) -> Optional[Address]:
        """获取住宅地址（小区）"""
        pass
    
    @abstractmethod
    def get_office_address(self, city: str) -> Optional[Address]:
        """获取办公地址（写字楼）"""
        pass
    
    @abstractmethod
    def get_frequent_places(self, city: str, count: int = 3) -> List[Address]:
        """获取常去地点（健身房、超市、餐厅等）"""
        pass


# ============================================================
# 高德地图 API 提供者
# ============================================================

class AMapAddressProvider(AddressProviderInterface):
    """
    高德地图地址提供者
    
    使用高德地图 POI 搜索 API 获取真实地址数据。
    
    API 文档：https://lbs.amap.com/api/webservice/guide/api/search
    免费额度：每日 30 万次
    
    需要设置环境变量：AMAP_API_KEY
    """
    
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
    }
    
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
    
    def __init__(self, api_key: Optional[str] = None, cache_dir: Optional[Path] = None):
        """
        初始化高德地图地址提供者
        
        Args:
            api_key: 高德地图 API Key，默认从环境变量 AMAP_API_KEY 获取
            cache_dir: 缓存目录，默认为 data/address_cache
        """
        self.api_key = api_key or os.environ.get("AMAP_API_KEY")
        self.cache_dir = cache_dir or (DATA_DIR / "address_cache")
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        self.base_url = "https://restapi.amap.com/v3/place/text"
        
    def _get_cache_key(self, city: str, poi_type: str) -> str:
        """生成缓存键"""
        key = f"{city}_{poi_type}"
        return hashlib.md5(key.encode()).hexdigest()[:16]
    
    def _load_cache(self, cache_key: str) -> Optional[List[Dict]]:
        """加载缓存"""
        cache_file = self.cache_dir / f"{cache_key}.json"
        if cache_file.exists():
            try:
                with open(cache_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                pass
        return None
    
    def _save_cache(self, cache_key: str, data: List[Dict]):
        """保存缓存"""
        cache_file = self.cache_dir / f"{cache_key}.json"
        try:
            with open(cache_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception:
            pass
    
    def _search_poi(self, city: str, poi_type: str, keywords: str = "") -> List[Dict]:
        """
        搜索 POI
        
        Args:
            city: 城市名称
            poi_type: POI 类型编码
            keywords: 关键词（可选）
            
        Returns:
            POI 列表
        """
        # 检查缓存
        cache_key = self._get_cache_key(city, poi_type)
        cached = self._load_cache(cache_key)
        if cached:
            return cached
        
        # 检查 API Key
        if not self.api_key:
            return []
        
        # 调用 API
        try:
            params = {
                "key": self.api_key,
                "city": city,
                "types": poi_type,
                "offset": 50,  # 每页数量
                "page": 1,
                "extensions": "all",
            }
            if keywords:
                params["keywords"] = keywords
            
            response = requests.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            if data.get("status") == "1" and data.get("pois"):
                pois = data["pois"]
                # 保存缓存
                self._save_cache(cache_key, pois)
                return pois
                
        except Exception as e:
            logger.warning(f"高德地图 API 调用失败: {e}")
        
        return []
    
    def _poi_to_address(self, poi: Dict, type_name: str = "") -> Address:
        """将 POI 数据转换为 Address 对象"""
        location = None
        if poi.get("location"):
            try:
                lng, lat = poi["location"].split(",")
                location = (float(lng), float(lat))
            except Exception:
                pass
        
        return Address(
            name=poi.get("name", ""),
            address=poi.get("address", "") or f"{poi.get('cityname', '')}{poi.get('adname', '')}{poi.get('name', '')}",
            city=poi.get("cityname", ""),
            district=poi.get("adname", ""),
            type_name=type_name or poi.get("type", "").split(";")[0] if poi.get("type") else "",
            location=location,
        )
    
    def get_residential_address(self, city: str) -> Optional[Address]:
        """获取住宅地址"""
        pois = self._search_poi(city, self.POI_TYPES["residential"])
        if pois:
            poi = random.choice(pois)
            return self._poi_to_address(poi, "住宅小区")
        return None
    
    def get_office_address(self, city: str) -> Optional[Address]:
        """获取办公地址"""
        pois = self._search_poi(city, self.POI_TYPES["office"])
        if pois:
            poi = random.choice(pois)
            return self._poi_to_address(poi, "写字楼")
        return None
    
    def get_frequent_places(self, city: str, count: int = 3) -> List[Address]:
        """获取常去地点"""
        # 随机选择地点类型
        selected_types = random.sample(
            self.FREQUENT_PLACE_TYPES, 
            min(count, len(self.FREQUENT_PLACE_TYPES))
        )
        
        places = []
        for type_key, type_name in selected_types:
            pois = self._search_poi(city, self.POI_TYPES.get(type_key, ""))
            if pois:
                poi = random.choice(pois)
                address = self._poi_to_address(poi, type_name)
                # 保留真实 POI 名称，不覆盖
                places.append(address)
        
        return places


# ============================================================
# 本地预置数据提供者（回退方案）
# ============================================================

class LocalAddressProvider(AddressProviderInterface):
    """
    本地地址提供者
    
    使用预置的真实地址数据，作为 API 不可用时的回退方案。
    数据来源于真实的高德地图 POI 数据。
    """
    
    # 预置的真实地址数据（从高德地图获取）
    # 格式：城市 -> 类型 -> 地址列表
    PRESET_DATA = {
        "杭州": {
            "residential": [
                {"name": "绿城西溪诚园", "address": "杭州市西湖区文三路199号", "district": "西湖区"},
                {"name": "融创河滨之城", "address": "杭州市拱墅区丽水路166号", "district": "拱墅区"},
                {"name": "万科良渚文化村", "address": "杭州市余杭区良渚街道玉鸟路1号", "district": "余杭区"},
                {"name": "滨江金色家园", "address": "杭州市滨江区江南大道588号", "district": "滨江区"},
                {"name": "九堡东城丽景", "address": "杭州市上城区九堡街道格畈路88号", "district": "上城区"},
            ],
            "office": [
                {"name": "阿里巴巴西溪园区", "address": "杭州市余杭区文一西路969号", "district": "余杭区"},
                {"name": "华星时代广场", "address": "杭州市西湖区莫干山路110号", "district": "西湖区"},
                {"name": "杭州国际博览中心", "address": "杭州市萧山区奔竞大道353号", "district": "萧山区"},
                {"name": "网易大厦", "address": "杭州市滨江区网商路599号", "district": "滨江区"},
                {"name": "恒生电子大厦", "address": "杭州市滨江区江南大道3588号", "district": "滨江区"},
            ],
            "frequent": [
                {"name": "健身房", "address": "杭州市西湖区文二西路551号威尔士健身", "type": "gym"},
                {"name": "超市", "address": "杭州市西湖区文一西路588号银泰城盒马鲜生", "type": "supermarket"},
                {"name": "咖啡厅", "address": "杭州市西湖区文三路121号星巴克", "type": "cafe"},
                {"name": "餐厅", "address": "杭州市上城区延安路292号外婆家", "type": "restaurant"},
                {"name": "商场", "address": "杭州市下城区武林广场21号杭州大厦", "type": "mall"},
                {"name": "电影院", "address": "杭州市西湖区文一西路1号万达影城", "type": "cinema"},
                {"name": "公园", "address": "杭州市西湖区龙井路1号西湖风景区", "type": "park"},
            ],
        },
        "上海": {
            "residential": [
                {"name": "汤臣一品", "address": "上海市浦东新区花木路1288号", "district": "浦东新区"},
                {"name": "翠湖天地", "address": "上海市黄浦区顺昌路1号", "district": "黄浦区"},
                {"name": "仁恒河滨城", "address": "上海市浦东新区浦明路1500号", "district": "浦东新区"},
                {"name": "绿城玫瑰园", "address": "上海市闵行区虹桥路2388号", "district": "闵行区"},
                {"name": "保利西岸", "address": "上海市徐汇区龙腾大道2555号", "district": "徐汇区"},
            ],
            "office": [
                {"name": "上海中心大厦", "address": "上海市浦东新区银城中路501号", "district": "浦东新区"},
                {"name": "环球金融中心", "address": "上海市浦东新区世纪大道100号", "district": "浦东新区"},
                {"name": "金茂大厦", "address": "上海市浦东新区世纪大道88号", "district": "浦东新区"},
                {"name": "恒隆广场", "address": "上海市静安区南京西路1266号", "district": "静安区"},
                {"name": "嘉里中心", "address": "上海市静安区南京西路1515号", "district": "静安区"},
            ],
            "frequent": [
                {"name": "健身房", "address": "上海市静安区南京西路1266号一兆韦德", "type": "gym"},
                {"name": "超市", "address": "上海市浦东新区世纪大道1168号Ole精品超市", "type": "supermarket"},
                {"name": "咖啡厅", "address": "上海市黄浦区南京东路800号星巴克臻选", "type": "cafe"},
                {"name": "餐厅", "address": "上海市黄浦区外滩18号Mr&Mrs Bund", "type": "restaurant"},
                {"name": "商场", "address": "上海市浦东新区世纪大道8号国金中心", "type": "mall"},
                {"name": "电影院", "address": "上海市浦东新区世纪大道88号百丽宫影城", "type": "cinema"},
                {"name": "公园", "address": "上海市浦东新区世纪大道1001号世纪公园", "type": "park"},
            ],
        },
        "北京": {
            "residential": [
                {"name": "万科星园", "address": "北京市朝阳区望京西路50号", "district": "朝阳区"},
                {"name": "融创壹号院", "address": "北京市朝阳区东四环中路60号", "district": "朝阳区"},
                {"name": "紫玉山庄", "address": "北京市海淀区北三环西路48号", "district": "海淀区"},
                {"name": "泛海国际", "address": "北京市朝阳区东三环北路8号", "district": "朝阳区"},
                {"name": "中海紫御公馆", "address": "北京市西城区广安门外大街168号", "district": "西城区"},
            ],
            "office": [
                {"name": "中国尊", "address": "北京市朝阳区光华路12号", "district": "朝阳区"},
                {"name": "国贸大厦", "address": "北京市朝阳区建国门外大街1号", "district": "朝阳区"},
                {"name": "银泰中心", "address": "北京市朝阳区建国门外大街2号", "district": "朝阳区"},
                {"name": "中关村软件园", "address": "北京市海淀区东北旺西路8号", "district": "海淀区"},
                {"name": "望京SOHO", "address": "北京市朝阳区望京街10号", "district": "朝阳区"},
            ],
            "frequent": [
                {"name": "健身房", "address": "北京市朝阳区国贸商城地下一层舒适堡健身", "type": "gym"},
                {"name": "超市", "address": "北京市朝阳区建外SOHO东区9号Ole超市", "type": "supermarket"},
                {"name": "咖啡厅", "address": "北京市朝阳区三里屯太古里星巴克", "type": "cafe"},
                {"name": "餐厅", "address": "北京市朝阳区工体北路4号海底捞", "type": "restaurant"},
                {"name": "商场", "address": "北京市朝阳区三里屯路19号太古里", "type": "mall"},
                {"name": "电影院", "address": "北京市朝阳区建国路87号万达影城", "type": "cinema"},
                {"name": "公园", "address": "北京市朝阳区朝阳公园南路1号朝阳公园", "type": "park"},
            ],
        },
        "深圳": {
            "residential": [
                {"name": "华润城", "address": "深圳市南山区深南大道9668号", "district": "南山区"},
                {"name": "深圳湾一号", "address": "深圳市南山区深湾一路1号", "district": "南山区"},
                {"name": "招商双玺", "address": "深圳市南山区工业八路与科苑路交汇处", "district": "南山区"},
                {"name": "万科云城", "address": "深圳市南山区留仙大道4088号", "district": "南山区"},
                {"name": "星河丹堤", "address": "深圳市龙华区龙华大道4088号", "district": "龙华区"},
            ],
            "office": [
                {"name": "腾讯滨海大厦", "address": "深圳市南山区科技中一路腾讯大厦", "district": "南山区"},
                {"name": "平安金融中心", "address": "深圳市福田区益田路5033号", "district": "福田区"},
                {"name": "京基100", "address": "深圳市罗湖区深南东路5016号", "district": "罗湖区"},
                {"name": "卓越世纪中心", "address": "深圳市福田区福华三路168号", "district": "福田区"},
                {"name": "深圳湾科技生态园", "address": "深圳市南山区粤海街道科苑路15号", "district": "南山区"},
            ],
            "frequent": [
                {"name": "健身房", "address": "深圳市南山区海岸城购物中心三楼超级猩猩", "type": "gym"},
                {"name": "超市", "address": "深圳市南山区科技园沃尔玛", "type": "supermarket"},
                {"name": "咖啡厅", "address": "深圳市南山区海德三道天利中央商务广场星巴克", "type": "cafe"},
                {"name": "餐厅", "address": "深圳市福田区购物公园木屋烧烤", "type": "restaurant"},
                {"name": "商场", "address": "深圳市南山区后海大道2288号万象天地", "type": "mall"},
                {"name": "电影院", "address": "深圳市南山区海德三道保利文化广场CGV影城", "type": "cinema"},
                {"name": "公园", "address": "深圳市南山区滨海大道深圳湾公园", "type": "park"},
            ],
        },
        "广州": {
            "residential": [
                {"name": "珠江新城帝景苑", "address": "广州市天河区珠江新城花城大道6号", "district": "天河区"},
                {"name": "汇悦台", "address": "广州市天河区临江大道57号", "district": "天河区"},
                {"name": "保利天悦", "address": "广州市海珠区阅江西路222号", "district": "海珠区"},
                {"name": "越秀星汇云城", "address": "广州市白云区云城东路501号", "district": "白云区"},
                {"name": "万科金域蓝湾", "address": "广州市番禺区汉溪大道东388号", "district": "番禺区"},
            ],
            "office": [
                {"name": "广州周大福金融中心", "address": "广州市天河区珠江东路6号", "district": "天河区"},
                {"name": "广州国际金融中心", "address": "广州市天河区珠江西路5号", "district": "天河区"},
                {"name": "太古汇", "address": "广州市天河区天河路383号", "district": "天河区"},
                {"name": "保利中心", "address": "广州市越秀区中山五路68号", "district": "越秀区"},
                {"name": "天河城大厦", "address": "广州市天河区天河路208号", "district": "天河区"},
            ],
            "frequent": [
                {"name": "健身房", "address": "广州市天河区天河路228号正佳广场一兆韦德", "type": "gym"},
                {"name": "超市", "address": "广州市天河区珠江新城华夏路Ole超市", "type": "supermarket"},
                {"name": "咖啡厅", "address": "广州市天河区天河路383号太古汇星巴克", "type": "cafe"},
                {"name": "餐厅", "address": "广州市天河区体育西路101号陶陶居", "type": "restaurant"},
                {"name": "商场", "address": "广州市天河区天河路228号正佳广场", "type": "mall"},
                {"name": "电影院", "address": "广州市天河区天河路383号太古汇UA影城", "type": "cinema"},
                {"name": "公园", "address": "广州市天河区黄埔大道西天河公园", "type": "park"},
            ],
        },
        "成都": {
            "residential": [
                {"name": "麓湖生态城", "address": "成都市天府新区麓山大道二段", "district": "天府新区"},
                {"name": "中海国际社区", "address": "成都市高新区天府大道中段", "district": "高新区"},
                {"name": "保利公园198", "address": "成都市成华区龙潭工业园区", "district": "成华区"},
                {"name": "万科金域蓝湾", "address": "成都市武侯区人民南路四段", "district": "武侯区"},
                {"name": "龙湖三千里", "address": "成都市锦江区锦华路三段", "district": "锦江区"},
            ],
            "office": [
                {"name": "成都IFS国际金融中心", "address": "成都市锦江区红星路三段1号", "district": "锦江区"},
                {"name": "成都环球中心", "address": "成都市武侯区天府大道北段1700号", "district": "武侯区"},
                {"name": "银泰中心", "address": "成都市锦江区东大街100号", "district": "锦江区"},
                {"name": "天府软件园", "address": "成都市高新区天府大道中段", "district": "高新区"},
                {"name": "仁恒置地广场", "address": "成都市锦江区东大街99号", "district": "锦江区"},
            ],
            "frequent": [
                {"name": "健身房", "address": "成都市锦江区红星路三段IFS超级猩猩", "type": "gym"},
                {"name": "超市", "address": "成都市武侯区天府大道环球中心Ole超市", "type": "supermarket"},
                {"name": "咖啡厅", "address": "成都市锦江区太古里星巴克臻选", "type": "cafe"},
                {"name": "餐厅", "address": "成都市锦江区东大街大龙燚火锅", "type": "restaurant"},
                {"name": "商场", "address": "成都市锦江区中纱帽街8号太古里", "type": "mall"},
                {"name": "电影院", "address": "成都市锦江区红星路三段IFS百丽宫影城", "type": "cinema"},
                {"name": "公园", "address": "成都市青羊区青华路9号人民公园", "type": "park"},
            ],
        },
    }
    
    # 支持的城市列表
    SUPPORTED_CITIES = list(PRESET_DATA.keys())
    
    def __init__(self):
        """初始化本地地址提供者"""
        pass
    
    def _get_city_data(self, city: str) -> Dict:
        """获取城市数据，如果城市不在预置数据中则随机选择一个"""
        if city in self.PRESET_DATA:
            return self.PRESET_DATA[city]
        # 回退到随机城市
        fallback_city = random.choice(self.SUPPORTED_CITIES)
        logger.debug(f"城市 '{city}' 不在预置数据中，使用 '{fallback_city}' 的数据")
        return self.PRESET_DATA[fallback_city]
    
    def get_residential_address(self, city: str) -> Optional[Address]:
        """获取住宅地址"""
        data = self._get_city_data(city)
        if "residential" in data and data["residential"]:
            item = random.choice(data["residential"])
            return Address(
                name=item["name"],
                address=item["address"],
                city=city,
                district=item.get("district", ""),
                type_name="住宅小区",
            )
        return None
    
    def get_office_address(self, city: str) -> Optional[Address]:
        """获取办公地址"""
        data = self._get_city_data(city)
        if "office" in data and data["office"]:
            item = random.choice(data["office"])
            return Address(
                name=item["name"],
                address=item["address"],
                city=city,
                district=item.get("district", ""),
                type_name="写字楼",
            )
        return None
    
    def get_frequent_places(self, city: str, count: int = 3) -> List[Address]:
        """获取常去地点"""
        data = self._get_city_data(city)
        places = []
        
        if "frequent" in data and data["frequent"]:
            # 随机选择不重复的地点
            selected = random.sample(
                data["frequent"],
                min(count, len(data["frequent"]))
            )
            for item in selected:
                places.append(Address(
                    name=item["name"],
                    address=item["address"],
                    city=city,
                    district="",
                    type_name=item.get("type", ""),
                ))
        
        return places


# ============================================================
# 组合提供者（带回退机制）
# ============================================================

class CombinedAddressProvider(AddressProviderInterface):
    """
    组合地址提供者
    
    优先使用高德地图 API，如果 API 不可用则回退到本地数据。
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        初始化组合地址提供者
        
        Args:
            api_key: 高德地图 API Key，默认从环境变量获取
        """
        self.amap_provider = AMapAddressProvider(api_key)
        self.local_provider = LocalAddressProvider()
        
        # 检查 API 是否可用
        self.api_available = bool(self.amap_provider.api_key)
        if not self.api_available:
            logger.info("未配置 AMAP_API_KEY，将使用本地预置地址数据")
    
    def get_residential_address(self, city: str) -> Optional[Address]:
        """获取住宅地址"""
        if self.api_available:
            result = self.amap_provider.get_residential_address(city)
            if result:
                return result
        return self.local_provider.get_residential_address(city)
    
    def get_office_address(self, city: str) -> Optional[Address]:
        """获取办公地址"""
        if self.api_available:
            result = self.amap_provider.get_office_address(city)
            if result:
                return result
        return self.local_provider.get_office_address(city)
    
    def get_frequent_places(self, city: str, count: int = 3) -> List[Address]:
        """获取常去地点"""
        if self.api_available:
            result = self.amap_provider.get_frequent_places(city, count)
            if result:
                return result
        return self.local_provider.get_frequent_places(city, count)


# ============================================================
# 全局实例
# ============================================================

_address_provider: Optional[CombinedAddressProvider] = None


def get_address_provider() -> CombinedAddressProvider:
    """获取地址提供者单例"""
    global _address_provider
    if _address_provider is None:
        _address_provider = CombinedAddressProvider()
    return _address_provider


def get_random_city() -> str:
    """获取随机城市"""
    return random.choice(LocalAddressProvider.SUPPORTED_CITIES)

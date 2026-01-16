"""
ProfileGenerator Agent - 用户档案生成智能体

采用两阶段生成策略：
1. LLM 生成基本信息（姓名、年龄、职业、偏好等）和选择城市
2. AddressProvider 提供真实地址数据（家庭住址、工作地址、常去地点）

这样既保证了人物设定的多样性和一致性，又确保了地址的真实性。
"""

from __future__ import annotations

from typing import Optional, TYPE_CHECKING

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

from miletalk.config import get_prompts_dir
from miletalk.llm import get_llm, load_prompt_with_kvcache
from miletalk.core.models import UserProfile
from miletalk.core.output_patches import fix_json_output
from miletalk.core.address_provider import get_address_provider, get_random_city

if TYPE_CHECKING:
    from miletalk.presentation.formatters.base import OutputFormatter

PROMPTS_DIR = get_prompts_dir("ProfileGenerator")


class ProfileGeneratorAgent:
    """
    用户档案生成智能体
    
    采用两阶段生成策略：
    1. 第一阶段：LLM 生成基本信息和选择城市
    2. 第二阶段：AddressProvider 填充真实地址
    
    这样既保证了人物设定的多样性，又确保了地址的真实性。
    """
    
    def __init__(self, llm, use_real_addresses: bool = True):
        """
        初始化用户档案生成智能体
        
        参数:
            llm: LangChain LLM 实例
            use_real_addresses: 是否使用真实地址（默认 True）
                - True: 使用 AddressProvider 获取真实地址
                - False: 完全依赖 LLM 生成（可能不真实）
        """
        self.llm = llm
        self.use_real_addresses = use_real_addresses
        self.output_parser = JsonOutputParser()
        self.address_provider = get_address_provider() if use_real_addresses else None
        
        # 使用 KVCache 优化的 prompt 加载
        self.prompt = load_prompt_with_kvcache(PROMPTS_DIR / "profile_generator.md")
        self.chain = self._create_chain(self.prompt)
    
    def _load_prompt_from_file(self, filename: str) -> str:
        """从 markdown 文件加载提示词"""
        prompt_path = PROMPTS_DIR / filename
        with open(prompt_path, 'r', encoding='utf-8') as f:
            return f.read()
    
    def _create_chain(self, prompt: ChatPromptTemplate):
        """创建 LangChain 链"""
        return (
            prompt
            | self.llm
            | fix_json_output  # 应用输出修复
            | self.output_parser
        )
    
    def _fill_real_addresses(
        self, 
        profile_data: dict, 
        city: str,
        formatter: Optional["OutputFormatter"] = None,
    ) -> dict:
        """
        使用 AddressProvider 填充真实地址
        
        Args:
            profile_data: LLM 生成的档案数据
            city: 目标城市
            formatter: 输出格式化器（可选）
            
        Returns:
            填充了真实地址的档案数据
        """
        if not self.address_provider:
            return profile_data
        
        # 判断是否使用 API
        use_api = getattr(self.address_provider, 'api_available', False)
        
        # 输出地址选取开始
        if formatter and hasattr(formatter, 'address_selection_start'):
            formatter.address_selection_start(city, use_api)
        
        address_count = 0
        
        # 获取住宅地址
        home = self.address_provider.get_residential_address(city)
        if home:
            # 使用 名称（地址）格式，如：西溪花园（凌波路5号）
            profile_data["home_address"] = home.to_named_address()
            address_count += 1
            if formatter and hasattr(formatter, 'address_selection_result'):
                formatter.address_selection_result(
                    address_type="住宅",
                    name=home.name,
                    address=home.to_named_address(),
                )
        
        # 获取办公地址（如果有工作）
        has_job = profile_data.get("metadata", {}).get("occupation") not in [None, "", "无业", "退休", "自由职业"]
        if has_job:
            office = self.address_provider.get_office_address(city)
            if office:
                # 使用 名称（地址）格式，如：阿里巴巴西溪园区（文一西路969号）
                profile_data["work_address"] = office.to_named_address()
                address_count += 1
                if formatter and hasattr(formatter, 'address_selection_result'):
                    formatter.address_selection_result(
                        address_type="办公",
                        name=office.name,
                        address=office.to_named_address(),
                    )
        
        # 获取常去地点
        frequent_count = len(profile_data.get("frequent_places", [])) or 3
        places = self.address_provider.get_frequent_places(city, count=frequent_count)
        if places:
            profile_data["frequent_places"] = [p.to_dict() for p in places]
            for place in places:
                address_count += 1
                if formatter and hasattr(formatter, 'address_selection_result'):
                    formatter.address_selection_result(
                        address_type=place.type_name,  # 类型名称（如：电影院）
                        name=place.name,               # POI 名称（如：CGV影城）
                        address=place.to_full_address(),
                    )
        
        # 输出地址选取完成
        if formatter and hasattr(formatter, 'address_selection_complete'):
            formatter.address_selection_complete(address_count)
        
        return profile_data
    
    def _extract_city_from_address(self, address: str) -> str:
        """从地址中提取城市名"""
        # 支持的城市列表
        from miletalk.core.address_provider import LocalAddressProvider
        supported_cities = LocalAddressProvider.SUPPORTED_CITIES
        
        for city in supported_cities:
            if city in address:
                return city
        
        # 如果没有匹配，返回随机城市
        return get_random_city()
    
    def generate_profile(
        self, 
        callbacks: list = None,
        formatter: Optional["OutputFormatter"] = None,
    ) -> UserProfile:
        """
        生成用户档案
        
        生成流程：
        1. 调用 LLM 生成基本信息（包含一个参考城市）
        2. 从 LLM 输出中提取城市
        3. 使用 AddressProvider 获取该城市的真实地址
        4. 合并生成最终的 UserProfile
        
        Args:
            callbacks: LangChain 回调列表（可选）
            formatter: 输出格式化器（可选），用于输出地址选取过程
        
        返回:
            UserProfile: 生成的用户档案对象
        """
        # 构建 config，支持回调
        config = {}
        if callbacks:
            config["callbacks"] = callbacks
        
        # 第一阶段：调用 LLM 生成基本信息
        profile_data = self.chain.invoke({}, config=config if config else None)
        
        # 第二阶段：使用真实地址替换 LLM 生成的地址
        if self.use_real_addresses:
            # 从 LLM 生成的地址中提取城市
            city = self._extract_city_from_address(
                profile_data.get("home_address", "") or 
                profile_data.get("work_address", "")
            )
            
            # 填充真实地址
            profile_data = self._fill_real_addresses(profile_data, city, formatter)
        
        # 创建 UserProfile 对象
        profile = UserProfile(**profile_data)
        
        return profile


# 创建全局实例
from miletalk.config import get_agent_model, get_agent_temperature
llm = get_llm(get_agent_model("profile"), temperature=get_agent_temperature("profile"))
profile_generator = ProfileGeneratorAgent(llm, use_real_addresses=True)

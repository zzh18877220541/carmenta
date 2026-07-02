"""
ProfileGenerator Agent - 用户档案生成智能体

采用两阶段生成策略：
1. LLM 生成基本信息（姓名、年龄、职业、偏好等）和选择城市
2. AddressProvider 提供真实地址数据（家庭住址、工作地址）

这样既保证了人物设定的多样性和一致性，又确保了地址的真实性。
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Optional, TYPE_CHECKING

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

import random

from miletalk.configs import get_prompts_dir
from miletalk.llm import get_llm, load_prompt_with_kvcache
from miletalk.i18n import t
from miletalk.core.models import UserProfile, get_school_type_by_age, SCHOOL_TYPE_KEYWORDS
from miletalk.core.output_patches import fix_json_output
from miletalk.core.address_provider import get_address_provider, get_random_city, SUPPORTED_CITIES

if TYPE_CHECKING:
    from miletalk.presentation.formatters.base import OutputFormatter


logger = logging.getLogger(__name__)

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
        
        # 保存城市信息到档案
        profile_data["city"] = city
        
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
                    address_type=t("addr_residential"),
                    name=home.name,
                    address=home.to_named_address(),
                )
        
        # 获取办公地址（如果有工作）
        has_job = profile_data.get("metadata", {}).get("occupation") not in [None, "", *t("no_job_values")]
        if has_job:
            office = self.address_provider.get_office_address(city)
            if office:
                # 使用 名称（地址）格式，如：阿里巴巴西溪园区（文一西路969号）
                profile_data["work_address"] = office.to_named_address()
                address_count += 1
                if formatter and hasattr(formatter, 'address_selection_result'):
                    formatter.address_selection_result(
                        address_type=t("addr_office"),
                        name=office.name,
                        address=office.to_named_address(),
                    )
        
        # 获取孩子学校地址（如果有孩子）
        child_age = profile_data.get("child_age")
        if child_age:
            school_address = self._get_school_address(city, child_age, formatter)
            if school_address:
                profile_data["child_school_address"] = school_address["address"]
                profile_data["child_school_type"] = school_address["type"]
                address_count += 1
        
        # 获取老家地址
        hometown_city = profile_data.get("hometown_city")
        if hometown_city:
            hometown_address = self._get_hometown_address(hometown_city, formatter)
            if hometown_address:
                profile_data["hometown_address"] = hometown_address
                address_count += 1
        
        # 输出地址选取完成
        if formatter and hasattr(formatter, 'address_selection_complete'):
            formatter.address_selection_complete(address_count)
        
        return profile_data
    
    def _extract_city_from_address(self, address: str) -> str:
        """从地址中提取城市 slug（按 slug 关键字匹配英文地址）"""
        for slug in SUPPORTED_CITIES:
            if slug.lower() in address.lower():
                return slug

        # 如果没有匹配，返回随机城市
        return get_random_city()
    
    def _get_school_address(
        self, 
        city: str, 
        child_age: int,
        formatter: Optional["OutputFormatter"] = None,
    ) -> Optional[dict]:
        """
        根据孩子年龄获取对应学校地址
        
        Args:
            city: 城市
            child_age: 孩子年龄
            formatter: 输出格式化器
            
        Returns:
            包含学校类型和地址的字典，如果无法获取则返回 None
        """
        school_type = get_school_type_by_age(child_age)
        if not school_type:
            return None
        
        try:
            from miletalk.environment.map.provider import get_map_provider
            client = get_map_provider()
            
            # 根据学校类型搜索 POI
            keywords = SCHOOL_TYPE_KEYWORDS.get(school_type, school_type)
            pois = client.search_poi(keywords=keywords, city=city, offset=10)
            
            if pois:
                # 随机选择一个学校
                school = random.choice(pois)
                school_address = f"{school.name} ({school.address})"
                
                if formatter and hasattr(formatter, 'address_selection_result'):
                    formatter.address_selection_result(
                        address_type=t("addr_child_school", school_type=school_type),
                        name=school.name,
                        address=school_address,
                    )
                
                return {
                    "type": school_type,
                    "address": school_address,
                }
        except Exception as e:
            import logging
            logging.warning(f"获取学校地址失败: {e}")
        
        return None
    
    def _get_hometown_address(
        self, 
        hometown_city: str,
        formatter: Optional["OutputFormatter"] = None,
    ) -> Optional[str]:
        """
        获取老家地址
        
        Args:
            hometown_city: 老家城市
            formatter: 输出格式化器
            
        Returns:
            老家地址字符串，如果无法获取则返回 None
        """
        try:
            # 使用 AddressProvider 获取住宅地址
            home = self.address_provider.get_residential_address(hometown_city)
            if home:
                hometown_address = home.to_named_address()
                
                if formatter and hasattr(formatter, 'address_selection_result'):
                    formatter.address_selection_result(
                        address_type=t("addr_hometown"),
                        name=home.name,
                        address=hometown_address,
                    )
                
                return hometown_address
        except Exception as e:
            import logging
            logging.warning(f"获取老家地址失败: {e}")
        
        return None
    
    def generate_profile(
        self,
        callbacks: list = None,
        formatter: Optional["OutputFormatter"] = None,
        diversity_hint: Optional[str] = None,
        persona_seed: Optional[str] = None,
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
            diversity_hint: 多样性约束提示（可选），用于批量生成时控制分布。
                例如 "请生成一个 男性、eldoria、无孩子、燃油车 用户"（城市用 slug）。
            persona_seed: Persona-Hub persona 文本（可选），作为人物背景 seed 注入 LLM，
                LLM 会生成与该 persona 一致的 UserProfile。与 diversity_hint 可同时使用。

        返回:
            UserProfile: 生成的用户档案对象
        """
        from langchain_core.messages import HumanMessage

        config = {}
        if callbacks:
            config["callbacks"] = callbacks

        # 第一阶段：调用 LLM 生成基本信息
        # 如果有 persona_seed 或 diversity_hint，在原 prompt messages 后追加 HumanMessage 注入，
        # 避免修改 prompt 模板本身（保持 KVCache 友好）。
        extra_messages: list[HumanMessage] = []
        if persona_seed:
            extra_messages.append(HumanMessage(content=(
                "Seed persona — generate a UserProfile consistent with this person's background, "
                "occupation, and interests. Adapt the persona into the fictional sandbox world "
                "(fictional cities, fictional car brands) while keeping the core identity realistic:\n\n"
                f"{persona_seed}"
            )))
        if diversity_hint:
            extra_messages.append(HumanMessage(content=diversity_hint))

        if extra_messages:
            base_messages = self.prompt.format_messages()
            base_messages.extend(extra_messages)
            raw = self.llm.invoke(base_messages, **(config or {}))
            from miletalk.core.output_patches import fix_json_output
            profile_data = self.output_parser.invoke(fix_json_output(raw))
        else:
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
from miletalk.configs import get_agent_model, get_agent_temperature
llm = get_llm(get_agent_model("profile"), temperature=get_agent_temperature("profile"))
profile_generator = ProfileGeneratorAgent(llm, use_real_addresses=True)

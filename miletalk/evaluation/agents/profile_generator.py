"""
ProfileGenerator Agent - 用户档案生成智能体

采用两阶段生成策略：
1. LLM 生成基本信息（姓名、年龄、职业、偏好等）和选择城市
2. AddressProvider 提供真实地址数据（家庭住址、工作地址、常去地点）

这样既保证了人物设定的多样性和一致性，又确保了地址的真实性。
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Optional, Tuple, TYPE_CHECKING

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

import random

from miletalk.config import get_prompts_dir
from miletalk.llm import get_llm, load_prompt_with_kvcache
from miletalk.i18n import t
from miletalk.core.models import UserProfile, Session, get_school_type_by_age, SCHOOL_TYPE_KEYWORDS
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
        """从地址中提取城市名"""
        for city in SUPPORTED_CITIES:
            if city in address:
                return city
        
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
            from miletalk.core.amap_client import get_amap_client
            client = get_amap_client()
            
            # 根据学校类型搜索 POI
            keywords = SCHOOL_TYPE_KEYWORDS.get(school_type, school_type)
            pois = client.search_poi(keywords=keywords, city=city, offset=10)
            
            if pois:
                # 随机选择一个学校
                school = random.choice(pois)
                school_address = f"{school.name}（{school.address}）"
                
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
    
    def check_and_update_profile(
        self,
        session: Session,
        user_profile: UserProfile,
        runtime_path: Optional[Path] = None,
        callbacks: list = None,
    ) -> Tuple[bool, Optional[UserProfile]]:
        """
        检查对话中是否有档案变更信息，如有变更则更新档案文件
        
        Args:
            session: 刚结束的会话
            user_profile: 当前用户档案
            runtime_path: 档案文件路径（可选）
            callbacks: LangChain 回调列表（可选）
            
        Returns:
            (changed: bool, updated_profile: Optional[UserProfile])
            - changed: 档案是否发生变更
            - updated_profile: 更新后的档案（如果变更），否则为 None
        """
        # 构建对话文本
        conversation_text = self._format_session_for_analysis(session)
        
        if not conversation_text.strip():
            return False, None
        
        # 加载变更检测 prompt
        try:
            change_prompt = load_prompt_with_kvcache(PROMPTS_DIR / "profile_change_detector.md")
        except Exception as e:
            logger.warning(f"加载变更检测 prompt 失败: {e}")
            return False, None
        
        # 创建变更检测链
        change_chain = (
            change_prompt
            | self.llm
            | fix_json_output
            | self.output_parser
        )
        
        # 准备输入
        current_profile_json = json.dumps(
            user_profile.model_dump(mode="json"),
            ensure_ascii=False,
            indent=2
        )
        
        # 构建 config
        config = {}
        if callbacks:
            config["callbacks"] = callbacks
        
        try:
            # 调用 LLM 分析变更
            result = change_chain.invoke({
                "current_profile": current_profile_json,
                "conversation": conversation_text,
            }, config=config if config else None)
            
            has_changes = result.get("has_changes", False)
            
            if not has_changes:
                logger.info("档案无变更")
                return False, None
            
            # 解析更新后的档案
            updated_profile_data = result.get("updated_profile")
            if not updated_profile_data:
                logger.warning("检测到变更但无更新后的档案数据")
                return False, None
            
            # 创建新的 UserProfile（过滤掉 LLM 可能幻想出的未知字段）
            known_fields = set(UserProfile.model_fields.keys())
            extra_fields = set(updated_profile_data.keys()) - known_fields
            if extra_fields:
                # 将未知字段移入 metadata
                metadata = updated_profile_data.get("metadata", {})
                for f in extra_fields:
                    metadata[f] = updated_profile_data.pop(f)
                updated_profile_data["metadata"] = metadata
                logger.info(f"档案更新：将 LLM 新增的未知字段移入 metadata: {extra_fields}")
            updated_profile = UserProfile.model_validate(updated_profile_data)
            
            # 记录变更内容
            changes = result.get("changes", [])
            for change in changes:
                logger.info(f"档案变更: {change.get('field')} = {change.get('new_value')} (原因: {change.get('evidence', 'N/A')})")
            
            # 保存到文件（如果提供了路径）
            if runtime_path:
                self._save_profile_to_file(updated_profile, runtime_path)
            
            return True, updated_profile
            
        except Exception as e:
            logger.error(f"档案变更检测失败: {e}")
            return False, None
    
    def _format_session_for_analysis(self, session: Session) -> str:
        """
        将会话格式化为用于分析的文本
        
        Args:
            session: 会话对象
            
        Returns:
            格式化的对话文本
        """
        lines = []
        for turn in session.turns:
            speaker = t("speaker_user") if turn.speaker == "user" else t("speaker_assistant")
            text = turn.text or ""
            if text:
                lines.append(f"{speaker}: {text}")
        
        return "\n".join(lines)
    
    def _save_profile_to_file(self, profile: UserProfile, path: Path) -> None:
        """
        保存档案到文件
        
        Args:
            profile: 用户档案
            path: 文件路径
        """
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                json.dump(
                    profile.model_dump(mode="json"),
                    f,
                    ensure_ascii=False,
                    indent=2
                )
            logger.info(f"档案已保存: {path}")
        except Exception as e:
            logger.error(f"保存档案失败: {e}")


# 创建全局实例
from miletalk.config import get_agent_model, get_agent_temperature
llm = get_llm(get_agent_model("profile"), temperature=get_agent_temperature("profile"))
profile_generator = ProfileGeneratorAgent(llm, use_real_addresses=True)

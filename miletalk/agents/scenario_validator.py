# src/agents/scenario_validator.py
"""
场景验证智能体 - 负责判断场景是否适合当前用户

职责：
- 根据用户档案判断随机选取的场景是否合适
- 返回验证结果和原因
"""
from __future__ import annotations
from typing import Optional
import json
from pathlib import Path
from dotenv import load_dotenv

from langchain_core.output_parsers import JsonOutputParser

from miletalk.llmconfig import get_llm, get_agent_model, get_agent_temperature, load_prompt_with_kvcache
from miletalk.core.models import Scenario, UserProfile
from miletalk.core.output_patches import fix_json_output

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(dotenv_path=ENV_FILE, override=False)

# 提示词目录
PROMPTS_DIR = Path(__file__).resolve().parents[2] / "prompts" / "ScenarioValidator"


class ScenarioValidatorAgent:
    """
    场景验证智能体
    
    负责判断给定的场景是否适合当前用户档案。
    """
    
    def __init__(self, llm):
        self.llm = llm
        self.output_parser = JsonOutputParser()
        self.prompt = self._create_prompt()
        self.chain = self._create_chain()
    
    def _create_prompt(self) -> ChatPromptTemplate:
        """创建场景验证提示词"""
        prompt_path = PROMPTS_DIR / "scenario_validator.md"
        # 使用 KVCache 优化的 prompt 加载
        return load_prompt_with_kvcache(prompt_path)
    
    def _format_user_profile(self, user_profile: UserProfile) -> str:
        """格式化用户档案为提示词友好的格式"""
        lines = []
        lines.append(f"- 姓名: {user_profile.name}")
        lines.append(f"- 性别: {user_profile.gender}")
        if user_profile.age:
            lines.append(f"- 年龄: {user_profile.age}")
        # 车辆信息（重要：用于判断能源类型匹配）
        if user_profile.car_model:
            lines.append(f"- 车型: {user_profile.car_model}")
        if user_profile.plate_number:
            lines.append(f"- 车牌: {user_profile.plate_number}")
        if user_profile.home_address:
            lines.append(f"- 家庭住址: {user_profile.home_address}")
        if user_profile.work_address:
            lines.append(f"- 工作地址: {user_profile.work_address}")
        if user_profile.music_preference:
            lines.append(f"- 音乐偏好: {user_profile.music_preference}")
        if user_profile.driving_style:
            lines.append(f"- 驾驶风格: {user_profile.driving_style}")
        if user_profile.metadata:
            for key, value in user_profile.metadata.items():
                lines.append(f"- {key}: {value}")
        
        return "\n".join(lines)
    
    def _create_chain(self):
        """创建 LangChain 链"""
        return (
            {
                "user_profile": lambda x: self._format_user_profile(x["user_profile"]),
                "scenario": lambda x: json.dumps(
                    {
                        "id": x["scenario"].id,
                        "name": x["scenario"].name,
                        "description": x["scenario"].description,
                    },
                    ensure_ascii=False,
                    indent=2
                ),
            }
            | self.prompt
            | self.llm
            | fix_json_output
            | self.output_parser
        )
    
    def validate(
        self,
        scenario: Scenario,
        user_profile: UserProfile,
        callbacks: list = None,
    ) -> tuple[bool, str]:
        """
        验证场景是否适合用户
        
        Args:
            scenario: 待验证的场景
            user_profile: 用户档案
            callbacks: LangChain 回调列表
            
        Returns:
            元组 (is_valid, reason): 是否有效及原因
        """
        payload = {
            "scenario": scenario,
            "user_profile": user_profile,
        }
        
        # 构建 config，支持回调
        config = {}
        if callbacks:
            config["callbacks"] = callbacks
        
        result = self.chain.invoke(payload, config=config if config else None)
        
        is_valid = result.get("is_valid", True)
        reason = result.get("reason", "")
        
        return is_valid, reason


# 创建全局实例
other_kwargs = {
    "response_format": {
        "type": "json_object"
    },
}
llm = get_llm(
    get_agent_model("scenario_validator"),
    temperature=get_agent_temperature("scenario_validator"),
    other_kwargs=other_kwargs
)
scenario_validator = ScenarioValidatorAgent(llm)


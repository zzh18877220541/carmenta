"""
ProfileGenerator Agent - 用户档案生成智能体
"""

from __future__ import annotations
from pathlib import Path
from dotenv import load_dotenv

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

from miletalk.llmconfig import get_llm, load_prompt_with_kvcache
from miletalk.core.models import UserProfile
from miletalk.core.output_patches import fix_json_output

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(dotenv_path=ENV_FILE, override=False)

PROMPTS_DIR = Path(__file__).resolve().parents[2] / "prompts" / "ProfileGenerator"


class ProfileGeneratorAgent:
    """
    用户档案生成智能体，负责生成多样化的用户档案
    """
    
    def __init__(self, llm):
        """
        初始化用户档案生成智能体
        
        参数:
            llm: LangChain LLM 实例
        """
        self.llm = llm
        self.output_parser = JsonOutputParser()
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
    
    def generate_profile(self, callbacks: list = None) -> UserProfile:
        """
        生成用户档案
        
        Args:
            callbacks: LangChain 回调列表（可选）
        
        返回:
            UserProfile: 生成的用户档案对象
        """
        # 构建 config，支持回调
        config = {}
        if callbacks:
            config["callbacks"] = callbacks
        
        # 调用 LLM 生成档案
        profile_data = self.chain.invoke({}, config=config if config else None)
        
        # 创建 UserProfile 对象
        profile = UserProfile(**profile_data)
        
        return profile


# 创建全局实例
from miletalk.llmconfig import get_agent_model, get_agent_temperature
llm = get_llm(get_agent_model("profile"), temperature=get_agent_temperature("profile"))
profile_generator = ProfileGeneratorAgent(llm)


# miletalk/evaluation/agents/session_quality.py
"""
会话质量检测智能体 - 检测角色互换

通过 LLM 进行语义判断，检测对话中是否出现角色互换问题：
- 用户说出助手该说的话（如"我来帮你查询"）
- 助手说出用户该说的话（如"请问你能帮我吗"）
"""
from __future__ import annotations
from typing import List, Tuple, Optional
import json

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.exceptions import OutputParserException

from miletalk.config import get_prompts_dir
from miletalk.llm import get_llm, load_prompt_with_kvcache
from miletalk.core.models import Turn
from miletalk.core.output_patches import fix_json_output

PROMPTS_DIR = get_prompts_dir("SessionQuality")


class SessionQualityAgent:
    """
    会话质量检测智能体
    
    主要功能：检测角色互换问题
    """

    def __init__(self, llm):
        self.llm = llm
        self.output_parser = JsonOutputParser()
        
        # 加载提示词
        self.prompt = load_prompt_with_kvcache(PROMPTS_DIR / "session_quality.md")
        
        # 创建 chain
        self.chain = self._create_chain()
    
    def _create_chain(self):
        """创建 LangChain 链"""
        return (
            {
                "recent_turns": lambda x: json.dumps(
                    [
                        {"speaker": turn.speaker, "text": turn.text or ""}
                        for turn in x["recent_turns"]
                    ],
                    ensure_ascii=False
                ),
            }
            | self.prompt
            | self.llm
            | fix_json_output
            | self.output_parser
        )
    
    def check_role_swap(
        self,
        recent_turns: List[Turn],
        callbacks: Optional[list] = None,
    ) -> Tuple[bool, str]:
        """
        检测角色互换
        
        Args:
            recent_turns: 最近的对话轮次（建议 4-6 轮）
            callbacks: LangChain 回调列表
            
        Returns:
            (has_role_swap, reasoning) 元组：
            - has_role_swap: 是否检测到角色互换
            - reasoning: 判断理由
        """
        if len(recent_turns) < 2:
            return False, "对话轮次不足，无法判断"
        
        payload = {"recent_turns": recent_turns}
        
        try:
            config = {}
            if callbacks:
                config["callbacks"] = callbacks
            
            result = self.chain.invoke(payload, config=config if config else None)
            
            has_role_swap = result.get("has_role_swap", False)
            reasoning = result.get("reasoning", "")
            
            return has_role_swap, reasoning
            
        except OutputParserException as exc:
            print(f"[SessionQualityAgent] JSON 解析失败: {exc}")
            return False, "解析失败"
        except Exception as exc:
            print(f"[SessionQualityAgent] 调用失败: {exc}")
            return False, f"调用失败: {exc}"


# 创建全局实例
other_kwargs = {
    "response_format": {
        "type": "json_object"
    },
}
from miletalk.config import get_agent_model, get_agent_temperature
llm = get_llm(
    get_agent_model("session_quality"), 
    temperature=get_agent_temperature("session_quality"), 
    other_kwargs=other_kwargs
)
session_quality_agent = SessionQualityAgent(llm=llm)

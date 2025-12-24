"""
ManagerAgent - 记忆管理智能体

"""

from __future__ import annotations
from typing import Any, Dict, List
from pathlib import Path
from dotenv import load_dotenv
from datetime import datetime
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser  # 字符串输出解析器

from miletalk.llmconfig import get_llm
from miletalk.core.models import Turn, Memory

import json

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(dotenv_path=ENV_FILE, override=False)

PROMPTS_DIR = Path(__file__).resolve().parents[2] / "prompts" / "Manager"


class ManagerAgent:
    """
    记忆管理智能体，负责分析对话并管理记忆
    
    LangChain 重构要点：
    1. 使用 ChatPromptTemplate 管理超长提示词
    2. 使用 StrOutputParser 保持原有输出格式
    3. 提示词作为类属性，便于维护和修改
    """
    
    def __init__(self, llm):
        """
        初始化记忆管理智能体
        
        参数:
            llm: LangChain LLM 实例（默认使用 deepseek）
        """
        self.llm = llm
        self.output_parser = StrOutputParser()
        self.prompt = ChatPromptTemplate.from_template(self._load_prompt_from_file("manager.md"))
        self.chain = self._create_chain(self.prompt)

    def _load_prompt_from_file(self, filename: str) -> str:
        """从 markdown 文件加载提示词"""
        prompt_path = PROMPTS_DIR / filename
        with open(prompt_path, 'r', encoding='utf-8') as f:
            return f.read()

    def _create_chain(self, prompt: ChatPromptTemplate):
        return (
            {
                "user_turn": lambda x: json.dumps(
                    x["user_turn"].model_dump(mode="json")
                ),
                "assistant_turn": lambda x: json.dumps(
                    x["assistant_turn"].model_dump(mode="json")
                ),
                "prev_user_turn": lambda x: json.dumps(
                    x["prev_user_turn"].model_dump(mode="json") if x.get("prev_user_turn") else None
                ),
                "prev_assistant_turn": lambda x: json.dumps(
                    x["prev_assistant_turn"].model_dump(mode="json") if x.get("prev_assistant_turn") else None
                ),
                "memories": lambda x: json.dumps(
                    [memory.model_dump(mode="json") for memory in x["memories"]]
                ),
                "timestamp": lambda x: x["timestamp"].isoformat()
            }
            | prompt
            | self.llm
            | self.output_parser
        )
    
    def run(
        self, 
        user_turn: Turn, 
        assistant_turn: Turn, 
        memories: List[Memory], 
        timestamp: datetime,
        prev_user_turn: Turn = None,
        prev_assistant_turn: Turn = None
    ) -> str:
        """
        执行记忆管理分析
        
        参数:
            user_turn: 用户的对话内容
            assistant_turn: 助手的回复内容
            memories: 当前的记忆列
            timestamp: 当前时间戳
            prev_user_turn: 上一轮用户对话（可选，用于提供上下文）
            prev_assistant_turn: 上一轮助手对话（可选，用于提供上下文）
        返回:
            str: 记忆操作指令（多行文本）
        
        示例返回值:
            AddMemory(content="...", retention_type="episodic", reason="...")
            UpdateMemory(memory_id="...", content="...", retention_type="semantic", reason="...")
        """
        payload = {
            "user_turn": user_turn,
            "assistant_turn": assistant_turn,
            "prev_user_turn": prev_user_turn,
            "prev_assistant_turn": prev_assistant_turn,
            "memories": memories,
            "timestamp": timestamp
        }
        response = self.chain.invoke(payload)
        return response

other_kwargs = {
    "response_format": {
        "type": "json_object"
    },
    # "reasoning": {
    #     "effort": "low",
    # }
}

from miletalk.llmconfig import get_agent_model, get_agent_temperature
llm = get_llm(get_agent_model("manager"), temperature=get_agent_temperature("manager"), other_kwargs=other_kwargs)

memagent = ManagerAgent(llm)
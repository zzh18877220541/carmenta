"""
ManagerAgent - 记忆管理智能体

"""

from __future__ import annotations
from typing import Any, Dict, List
from pathlib import Path
from dotenv import load_dotenv
from datetime import datetime
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

from miletalk.llmconfig import get_llm, load_prompt_with_kvcache
from miletalk.core.models import Turn, Memory
from miletalk.core.output_patches import fix_json_output

import json

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(dotenv_path=ENV_FILE, override=False)

PROMPTS_DIR = Path(__file__).resolve().parents[2] / "prompts" / "Manager"


class ManagerAgent:
    """
    记忆管理智能体，负责分析对话并管理记忆
    
    输出格式：JSON
    {
      "operations": [
        {"type": "add", "content": "...", "retention_type": "...", "reason": "...", ...},
        {"type": "update", "memory_id": "...", "content": "...", ...},
        {"type": "delete", "memory_id": "...", "reason": "..."},
        {"type": "noop", "reason": "..."}
      ]
    }
    """
    
    def __init__(self, llm):
        """
        初始化记忆管理智能体
        
        参数:
            llm: LangChain LLM 实例
        """
        self.llm = llm
        self.output_parser = JsonOutputParser()
        # 使用 KVCache 优化的 prompt 加载
        self.prompt = load_prompt_with_kvcache(PROMPTS_DIR / "manager.md")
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
                    x["user_turn"].model_dump(mode="json"), ensure_ascii=False
                ),
                "assistant_turn": lambda x: json.dumps(
                    x["assistant_turn"].model_dump(mode="json"), ensure_ascii=False
                ),
                "prev_user_turn": lambda x: json.dumps(
                    x["prev_user_turn"].model_dump(mode="json") if x.get("prev_user_turn") else None, ensure_ascii=False
                ),
                "prev_assistant_turn": lambda x: json.dumps(
                    x["prev_assistant_turn"].model_dump(mode="json") if x.get("prev_assistant_turn") else None, ensure_ascii=False
                ),
                "memories": lambda x: json.dumps(
                    [memory.model_dump(mode="json") for memory in x["memories"]], ensure_ascii=False
                ),
                "timestamp": lambda x: x["timestamp"].isoformat()
            }
            | prompt
            | self.llm
            | fix_json_output
            | self.output_parser
        )
    
    def run(
        self, 
        user_turn: Turn, 
        assistant_turn: Turn, 
        memories: List[Memory], 
        timestamp: datetime,
        prev_user_turn: Turn = None,
        prev_assistant_turn: Turn = None,
        callbacks: list = None
    ) -> Dict[str, Any]:
        """
        执行记忆管理分析
        
        参数:
            user_turn: 用户的对话内容
            assistant_turn: 助手的回复内容
            memories: 当前的记忆列表
            timestamp: 当前时间戳
            prev_user_turn: 上一轮用户对话（可选，用于提供上下文）
            prev_assistant_turn: 上一轮助手对话（可选，用于提供上下文）
            callbacks: LangChain 回调
            
        返回:
            Dict: 记忆操作字典
            {
                "operations": [
                    {"type": "add", ...},
                    {"type": "update", ...},
                    {"type": "delete", ...},
                    {"type": "noop", ...}
                ]
            }
        """
        payload = {
            "user_turn": user_turn,
            "assistant_turn": assistant_turn,
            "prev_user_turn": prev_user_turn,
            "prev_assistant_turn": prev_assistant_turn,
            "memories": memories,
            "timestamp": timestamp
        }
        
        # 构建 config，支持回调
        config = {}
        if callbacks:
            config["callbacks"] = callbacks
        
        response = self.chain.invoke(payload, config=config if config else None)
        return response


other_kwargs = {
    "response_format": {
        "type": "json_object"
    },
}

from miletalk.llmconfig import get_agent_model, get_agent_temperature
llm = get_llm(get_agent_model("manager"), temperature=get_agent_temperature("manager"), other_kwargs=other_kwargs)

memagent = ManagerAgent(llm)

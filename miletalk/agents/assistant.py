# src/agents/assistant.py
from __future__ import annotations
from typing import List, Union, Optional
from datetime import datetime
import re
import json
from pathlib import Path
from dotenv import load_dotenv
from queue import Queue

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.runnables import RunnablePassthrough
from langchain_core.exceptions import OutputParserException


from miletalk.llmconfig import get_llm
from miletalk.core.models import (
    ScriptSchedule, StandardSchedule, MemorySchedule, 
    PreSchedule, Script, Turn, Session, ToolCall, Memory, UserProfile
)
from miletalk.core.output_patches import fix_json_output

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(dotenv_path=ENV_FILE, override=False)

PROMPTS_DIR = Path(__file__).resolve().parents[2] / "prompts" / "Assistant"

class AssistantAgent:
    """
    助手智能体，负责根据脚本计划生成具体对话内容
    """

    def __init__(self, llm):
        
        self.llm = llm
        self.output_parser = JsonOutputParser()
        self.prompt = ChatPromptTemplate.from_template(self._load_prompt_from_file("assistant.md"))
        self.chain = self._create_chain(self.prompt)

    
    def _load_prompt_from_file(self, filename: str) -> str:
        """从 markdown 文件加载提示词"""
        prompt_path = PROMPTS_DIR / filename
        with open(prompt_path, 'r', encoding='utf-8') as f:
            return f.read()
        
    def _create_chain(self, prompt: ChatPromptTemplate):
        """创建 LangChain 链"""
        return (
            {
                "script": lambda x: json.dumps(
                    x["script"].model_dump(mode="json")
                ),
                "turns": lambda x: json.dumps(
                    [turn.model_dump(mode="json") for turn in x["session"].turns]
                ),
                "tools": lambda x: json.dumps(
                    [tool.model_dump(mode="json") for tool in x["tools"]]
                ),
                "memories": lambda x: json.dumps(
                    [memory.model_dump(mode="json") for memory in x["memories"]]
                ),
                "user_profile": lambda x: json.dumps(
                    x["user_profile"].model_dump(mode="json")
                ),
            }
            | prompt
            | self.llm
            | fix_json_output  # 应用输出修复
            | self.output_parser
        )    

    def _print_chain_error(self, error: Exception):
        timestamp = datetime.now().isoformat()
        print(f"[{timestamp}] AssistantAgent 调用失败: {error}")
        raw_output = getattr(error, "llm_output", None)
        if raw_output:
            print(f"[{timestamp}] AssistantAgent 原始输出:\n{raw_output}")
    
    def generate_turn(self, script: Script, session: Session, tools: List[ToolCall], memories: List[Memory], user_profile: UserProfile, turn_id: int) -> Turn:
        """
        根据脚本、会话、记忆和用户档案生成助手发言
        """
        payload = {
            "script": script,
            "session": session,
            "tools": tools,
            "memories": memories,
            "user_profile": user_profile
        }
        try:
            assistant_turn_data = self.chain.invoke(payload)
        except OutputParserException as exc:
            self._print_chain_error(exc)
            raise
        except Exception as exc:
            self._print_chain_error(exc)
            raise

        assistant_turn = Turn(
            id=turn_id,
            speaker="assistant",
            text=assistant_turn_data["text"],
            query=assistant_turn_data["query"],
            tool_call=assistant_turn_data["tool_call"],
            end=assistant_turn_data["end"]
        )
        return assistant_turn

other_kwargs = {
    "response_format": {
        "type": "json_object"
    },
    # "reasoning": {
    #     "effort": "low",
    # }
}

llm = get_llm("CLAUDE", other_kwargs=other_kwargs)
assistant = AssistantAgent(llm)

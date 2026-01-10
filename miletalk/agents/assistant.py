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


from miletalk.llmconfig import get_llm, load_prompt_with_kvcache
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
        # 使用 KVCache 优化的 prompt 加载
        self.prompt = load_prompt_with_kvcache(PROMPTS_DIR / "assistant.md")
        self.chain = self._create_chain(self.prompt)

    
    def _load_prompt_from_file(self, filename: str) -> str:
        """从 markdown 文件加载提示词"""
        prompt_path = PROMPTS_DIR / filename
        with open(prompt_path, 'r', encoding='utf-8') as f:
            return f.read()
        
    def _create_chain(self, prompt: ChatPromptTemplate):
        """创建 LangChain 链"""
        def format_time(dt):
            if dt is None:
                return "无"
            return dt.strftime("%Y-%m-%d %H:%M:%S") if hasattr(dt, 'strftime') else str(dt)
        
        return (
            {
                "turns": lambda x: json.dumps(
                    [turn.model_dump(mode="json") for turn in x["session"].turns], ensure_ascii=False
                ),
                "tools": lambda x: json.dumps(
                    [tool.model_dump(mode="json") for tool in x["tools"]], ensure_ascii=False
                ),
                "memories": lambda x: json.dumps(
                    [memory.model_dump(mode="json") for memory in x["memories"]], ensure_ascii=False
                ),
                "current_stage": lambda x: x.get("current_stage") or "",
                "stage_index": lambda x: x.get("stage_index", 0),
                "total_stages": lambda x: x.get("total_stages", 1),
                "start_time": lambda x: format_time(x.get("start_time")),
                "end_time": lambda x: format_time(x.get("end_time")),
                "scenario": lambda x: json.dumps(x.get("scenario") or {}, ensure_ascii=False),
                "needs_user_info": lambda x: x.get("needs_user_info", False),
                "missing_info": lambda x: x.get("missing_info") or "",
                "has_reminder": lambda x: x.get("has_reminder", False),
                "navigation_context": lambda x: x.get("navigation_context") or "",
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
    
    def generate_turn(
        self, 
        script: Script, 
        session: Session, 
        tools: List[ToolCall], 
        memories: List[Memory], 
        user_profile: UserProfile, 
        turn_id: int,
        current_stage: str,
        stage_index: int,
        start_time = None,
        end_time = None,
        scenario: dict = None,
        needs_user_info: bool = False,
        missing_info: str = "",
        has_reminder: bool = False,
        navigation_context: str = "",
        callbacks: list = None
    ) -> Turn:
        """
        根据脚本、会话、记忆、用户档案和当前阶段生成助手发言
        
        Args:
            script: 脚本对象
            session: 会话对象
            tools: 工具列表
            memories: 记忆列表（由 RecallerAgent 筛选后的相关记忆）
            user_profile: 用户档案
            turn_id: 轮次ID
            current_stage: 当前阶段（由 DirectorAgent 提供）
            stage_index: 当前阶段索引
            start_time: 剧本开始时间
            end_time: 剧本结束时间
            scenario: 场景信息（名称和描述）
            needs_user_info: 是否需要向用户询问信息
            missing_info: 缺失的信息描述
            has_reminder: 是否有需要提醒用户的记忆
            navigation_context: 导航上下文（导航场景 stage1 时提供）
            
        Returns:
            助手轮次对象
        """
        # 打印传入的阶段信息
        timestamp = datetime.now().strftime("%H:%M:%S")
        current_preview = current_stage[:50] + "..." if len(current_stage) > 50 else current_stage
        print(f"🤖 [{timestamp}] 助手响应阶段 [{stage_index + 1}/{len(script.stages)}]: \"{current_preview}\"")
        
        payload = {
            "session": session,
            "tools": tools,
            "memories": memories,
            "current_stage": current_stage,
            "stage_index": stage_index,
            "total_stages": len(script.stages),
            "start_time": start_time,
            "end_time": end_time,
            "scenario": scenario or {},
            "needs_user_info": needs_user_info,
            "missing_info": missing_info,
            "has_reminder": has_reminder,
            "navigation_context": navigation_context,
        }
        try:
            # 构建 config，支持回调
            config = {}
            if callbacks:
                config["callbacks"] = callbacks
            
            assistant_turn_data = self.chain.invoke(payload, config=config if config else None)
        except OutputParserException as exc:
            self._print_chain_error(exc)
            raise
        except Exception as exc:
            self._print_chain_error(exc)
            raise

        # answer 字段由 AnswerChecker 独立判断，assistant 不再输出
        # 处理 tool_call：可能是 dict、list[dict] 或 None
        raw_tool_call = assistant_turn_data.get("tool_call")
        tool_call_obj = None
        if raw_tool_call:
            if isinstance(raw_tool_call, list) and len(raw_tool_call) > 0:
                # 如果是列表，取第一个
                raw_tool_call = raw_tool_call[0]
            if isinstance(raw_tool_call, dict):
                tool_call_obj = ToolCall(**raw_tool_call)
        
        assistant_turn = Turn(
            id=turn_id,
            speaker="assistant",
            text=assistant_turn_data["text"],
            answer=False,  # 默认 False，由 AnswerChecker 覆盖
            tool_call=tool_call_obj,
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

from miletalk.llmconfig import get_agent_model, get_agent_temperature
llm = get_llm(get_agent_model("assistant"), temperature=get_agent_temperature("assistant"), other_kwargs=other_kwargs)
assistant = AssistantAgent(llm)

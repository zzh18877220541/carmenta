# src/agents/user.py
"""
用户智能体 - 负责根据脚本和阶段生成用户对话
"""
from __future__ import annotations
from typing import List, Optional
from datetime import datetime
import json
from pathlib import Path
from dotenv import load_dotenv

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.exceptions import OutputParserException

from miletalk.llmconfig import get_llm, load_prompt_with_kvcache
from miletalk.core.models import (
    Script, Turn, Session, Memory, UserProfile
)
from miletalk.core.output_patches import fix_json_output
from miletalk.core.time_utils import format_datetime_with_relative_weekday

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(dotenv_path=ENV_FILE, override=False)

PROMPTS_DIR = Path(__file__).resolve().parents[2] / "prompts" / "User"


class UserAgent:
    """
    用户智能体，负责根据脚本计划生成具体对话内容
    
    阶段管理由 DirectorAgent 负责，UserAgent 只负责根据传入的阶段生成对话
    
    提示词路由：
    - standard/memory/navigation → user_standard.md
    - pre → user_pre.md
    """

    def __init__(self, llm):
        self.llm = llm
        self.output_parser = JsonOutputParser()
        
        # 加载两种提示词（使用 KVCache 优化）
        self.prompts = {
            "standard": load_prompt_with_kvcache(PROMPTS_DIR / "user_standard.md"),
            "pre": load_prompt_with_kvcache(PROMPTS_DIR / "user_pre.md"),
        }
        
        # 创建对应的 chain
        self.chains = {
            schedule_type: self._create_chain(prompt)
            for schedule_type, prompt in self.prompts.items()
        }
    
    def _load_prompt_from_file(self, filename: str) -> str:
        """从 markdown 文件加载提示词"""
        prompt_path = PROMPTS_DIR / filename
        with open(prompt_path, 'r', encoding='utf-8') as f:
            return f.read()
        
    def _create_chain(self, prompt: ChatPromptTemplate):
        """创建 LangChain 链"""
        
        def format_time(dt):
            """格式化时间"""
            if dt is None:
                return "无"
            return dt.strftime("%Y-%m-%d %H:%M:%S") if hasattr(dt, 'strftime') else str(dt)
        
        def format_memory_topic_time(x):
            """格式化记忆话题时间，带相对周几信息"""
            memory_topic_time = x.get("memory_topic_time")
            start_time = x.get("start_time")
            
            if memory_topic_time is None:
                return "无"
            if not hasattr(memory_topic_time, 'strftime'):
                return str(memory_topic_time)
            
            # 使用 start_time 作为参考日期来计算相对周几
            if start_time and hasattr(start_time, 'strftime'):
                return format_datetime_with_relative_weekday(memory_topic_time, start_time)
            else:
                # 如果没有 start_time，使用当前时间作为参考
                return format_datetime_with_relative_weekday(memory_topic_time, datetime.now())
        
        return (
            {
                "turns": lambda x: json.dumps(
                    [turn.model_dump(mode="json") for turn in x["session"].turns], ensure_ascii=False
                ),
                "user_profile": lambda x: json.dumps(
                    x["user_profile"].model_dump(mode="json"), ensure_ascii=False
                ),
                "current_stage": lambda x: x.get("current_stage") or "",
                "stage_index": lambda x: x.get("stage_index", 0),
                "total_stages": lambda x: x.get("total_stages", 1),
                "start_time": lambda x: format_time(x.get("start_time")),
                "end_time": lambda x: format_time(x.get("end_time")),
                "scenario": lambda x: json.dumps(x.get("scenario") or {}, ensure_ascii=False),
                "schedule_type": lambda x: x.get("schedule_type") or "",
                "memory_topic_time": format_memory_topic_time,
                "pre_memories": lambda x: json.dumps(x.get("pre_memories") or [], ensure_ascii=False),
            }
            | prompt
            | self.llm
            | fix_json_output
            | self.output_parser
        )    

    def _print_chain_error(self, error: Exception):
        timestamp = datetime.now().isoformat()
        print(f"[{timestamp}] UserAgent 调用失败: {error}")
        raw_output = getattr(error, "llm_output", None)
        if raw_output:
            print(f"[{timestamp}] UserAgent 原始输出:\n{raw_output}")
    
    def generate_turn(
        self, 
        script: Script, 
        session: Session, 
        memories: List[Memory], 
        user_profile: UserProfile, 
        turn_id: int,
        current_stage: str,
        stage_index: int,
        start_time = None,
        end_time = None,
        scenario: dict = None,
        schedule_type: str = None,
        memory_topic_time = None,
        pre_memories: list = None,
        callbacks: list = None
    ) -> Turn:
        """
        根据脚本、会话、记忆、用户档案和当前阶段生成用户发言
        
        Args:
            script: 脚本对象
            session: 会话对象
            tools: 工具列表
            memories: 记忆列表
            user_profile: 用户档案
            turn_id: 轮次ID
            current_stage: 当前阶段（由 DirectorAgent 提供）
            stage_index: 当前阶段索引
            start_time: 剧本开始时间
            end_time: 剧本结束时间
            scenario: 场景信息（名称和描述）
            schedule_type: 场景类型（standard/pre/memory）
            memory_topic_time: 前置记忆的事件时间（仅 Pre 场景需要）
            pre_memories: 前置记忆列表（仅 Pre 场景需要）
            
        Returns:
            用户轮次对象
        """
        # 打印传入的阶段信息
        timestamp = datetime.now().strftime("%H:%M:%S")
        current_preview = current_stage[:50] + "..." if len(current_stage) > 50 else current_stage
        print(f"👤 [{timestamp}] 用户演绎阶段 [{stage_index + 1}/{len(script.stages)}]: \"{current_preview}\"")
        
        # 补丁：memory 脚本的第一个阶段（memory_topic）且是 session 的第一个 turn，用户直接说唤醒词
        # 后续 turn 即使 memory_topic 开头也让用户正常回答
        is_first_turn_of_session = len(session.turns) == 0
        if schedule_type == "memory" and stage_index == 0 and is_first_turn_of_session:
            print(f"👤 [{timestamp}] [memory脚本首阶段·首轮] 自动返回唤醒词: \"面壁同学。\"")
            return Turn(
                id=turn_id,
                speaker="user",
                text="面壁同学。",
            )
        
        payload = {
            "session": session,
            "user_profile": user_profile,
            "current_stage": current_stage,
            "stage_index": stage_index,
            "total_stages": len(script.stages),
            "start_time": start_time,
            "end_time": end_time,
            "scenario": scenario or {},
            "schedule_type": schedule_type,
            "memory_topic_time": memory_topic_time,
            "pre_memories": pre_memories or [],
        }
        
        try:
            # 构建 config，支持回调
            config = {}
            if callbacks:
                config["callbacks"] = callbacks
            
            # 根据 schedule_type 选择 chain（pre 用 pre，其他都用 standard）
            chain_key = "pre" if schedule_type == "pre" else "standard"
            user_turn_data = self.chains[chain_key].invoke(payload, config=config if config else None)
        except OutputParserException as exc:
            self._print_chain_error(exc)
            raise
        except Exception as exc:
            self._print_chain_error(exc)
            raise
        
        user_turn = Turn(
            id=turn_id,
            speaker="user",
            text=user_turn_data.get("text", None),
        )
        return user_turn
    

# 创建全局实例
other_kwargs = {
    "response_format": {
        "type": "json_object"
    },
}
from miletalk.llmconfig import get_agent_model, get_agent_temperature
llm = get_llm(get_agent_model("user"), temperature=get_agent_temperature("user"), other_kwargs=other_kwargs)
user = UserAgent(llm=llm)

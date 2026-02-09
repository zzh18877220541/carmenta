# src/agents/user.py
"""
用户智能体 - 负责根据脚本和阶段生成用户对话
"""
from __future__ import annotations
from typing import List, Optional, Dict, Any
from datetime import datetime
import json

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.exceptions import OutputParserException

from miletalk.config import get_prompts_dir
from miletalk.llm import get_llm, load_prompt_with_kvcache
from miletalk.core.models import (
    Script, Turn, Session, Memory, UserProfile
)
from miletalk.core.output_patches import fix_json_output
from miletalk.core.time_utils import format_datetime_with_relative_weekday

PROMPTS_DIR = get_prompts_dir("User")


class UserAgent:
    """
    用户智能体，负责根据脚本计划生成具体对话内容
    
    阶段管理由 DirectorAgent 负责，UserAgent 只负责根据传入的阶段生成对话
    
    提示词路由：
    - standard/navigation → user_standard.md
    - pre → user_pre.md
    - memory（有 correct_memories 时）→ user_memory.md
    """

    def __init__(self, llm):
        self.llm = llm
        self.output_parser = JsonOutputParser()
        
        # 加载三种提示词（使用 KVCache 优化）
        self.prompts = {
            "standard": load_prompt_with_kvcache(PROMPTS_DIR / "user_standard.md"),
            "pre": load_prompt_with_kvcache(PROMPTS_DIR / "user_pre.md"),
            "memory": load_prompt_with_kvcache(PROMPTS_DIR / "user_memory.md"),
        }
        
        # 创建对应的 chain（standard/pre 用通用方法，memory 用专用方法）
        self.chains = {
            "standard": self._create_chain(self.prompts["standard"]),
            "pre": self._create_chain(self.prompts["pre"]),
            "memory": self._create_memory_chain(self.prompts["memory"]),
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
                "poi_candidates": lambda x: json.dumps(x.get("poi_candidates") or [], ensure_ascii=False),
            }
            | prompt
            | self.llm
            | fix_json_output
            | self.output_parser
        )    

    def _create_memory_chain(self, prompt: ChatPromptTemplate):
        """创建用于 memory schedule 的 chain（包含 correct_memories 参数）"""
        
        def format_time(dt):
            """格式化时间"""
            if dt is None:
                return "无"
            return dt.strftime("%Y-%m-%d %H:%M:%S") if hasattr(dt, 'strftime') else str(dt)
        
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
                "scenario": lambda x: json.dumps(x.get("scenario") or {}, ensure_ascii=False),
                "correct_memories": lambda x: json.dumps(
                    x.get("correct_memories") or [], ensure_ascii=False, indent=2
                ),
                "poi_candidates": lambda x: json.dumps(x.get("poi_candidates") or [], ensure_ascii=False),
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
    
    def _normalize_action(self, raw_action: Dict[str, Any]) -> Dict[str, Any]:
        """规范化用户输出动作，兼容旧格式"""
        if not isinstance(raw_action, dict):
            return {"type": "say", "text": str(raw_action)}

        action_type = raw_action.get("type")
        if not action_type:
            if "text" in raw_action:
                return {"type": "say", "text": raw_action.get("text")}
            return {"type": "say", "text": json.dumps(raw_action, ensure_ascii=False)}

        action_type = str(action_type).strip().lower()
        if action_type == "say_with_poi":
            action_type = "say"

        if action_type == "say":
            return {
                "type": "say",
                "text": raw_action.get("text", ""),
                "poi_id": raw_action.get("poi_id"),
            }

        if action_type == "search_poi":
            return {
                "type": "search_poi",
                "category": raw_action.get("category", ""),
                "keywords": raw_action.get("keywords", ""),
                "city": raw_action.get("city", ""),
                "near": raw_action.get("near", ""),
                "time_hint": raw_action.get("time_hint", ""),
                "reason": raw_action.get("reason", ""),
            }

        return {"type": "say", "text": raw_action.get("text", "")}

    def generate_action(
        self,
        script: Script,
        session: Session,
        memories: List[Memory],
        user_profile: UserProfile,
        turn_id: int,
        current_stage: str,
        stage_index: int,
        start_time=None,
        end_time=None,
        scenario: dict = None,
        schedule_type: str = None,
        memory_topic_time=None,
        pre_memories: list = None,
        poi_candidates: Optional[List[Dict[str, Any]]] = None,
        correct_memories: Optional[List[Dict[str, Any]]] = None,
        log_stage: bool = True,
        callbacks: list = None,
    ) -> Dict[str, Any]:
        """
        生成用户动作（search_poi 或 say）
        
        Args:
            correct_memories: 累积的正确记忆列表，用于 memory schedule 中
                trigger_turn 之后的阶段。用户可以根据这些信息对助手的记忆
                表现给出反馈。格式：[{"type": "日程记忆", "description": "...", "ground_truth": "..."}]
        """
        # 打印传入的阶段信息
        if log_stage:
            timestamp = datetime.now().strftime("%H:%M:%S")
            stage_desc = current_stage.description if hasattr(current_stage, 'description') else str(current_stage)
            current_preview = stage_desc[:50] + "..." if len(stage_desc) > 50 else stage_desc
            print(f"👤 [{timestamp}] 用户演绎阶段 [{stage_index + 1}/{len(script.stages)}]: \"{current_preview}\"")

        # 补丁：memory 脚本的第一个阶段（memory_topic）且是 session 的第一个 turn，用户直接说唤醒词
        # 后续 turn 即使 memory_topic 开头也让用户正常回答
        # 例外：时间冲突场景（scene_temporal_*）不使用唤醒词，用户直接提出冲突事件
        is_first_turn_of_session = len(session.turns) == 0
        scenario_id = script.schedule.scenario.id if script.schedule and script.schedule.scenario else ""
        is_temporal_conflict = scenario_id.startswith("scene_temporal_")
        if schedule_type == "memory" and stage_index == 0 and is_first_turn_of_session and not is_temporal_conflict:
            print(f"👤 [{timestamp}] [memory脚本首阶段·首轮] 自动返回唤醒词: \"面壁同学。\"")
            return {"type": "say", "text": "面壁同学。"}

        # 判断当前阶段是否是 pre_memories 阶段（以 "pre_memories:" 开头）
        stage_str = current_stage.description if hasattr(current_stage, 'description') else str(current_stage)
        is_pre_memories_stage = stage_str.strip().lower().startswith("pre_memories:")
        
        # 判断是否应该使用 memory chain（memory schedule + 有累积记忆）
        use_memory_chain = (
            schedule_type == "memory"
            and correct_memories
            and len(correct_memories) > 0
        )

        if use_memory_chain:
            # 使用 memory chain：传入 correct_memories
            payload = {
                "session": session,
                "user_profile": user_profile,
                "current_stage": current_stage,
                "stage_index": stage_index,
                "total_stages": len(script.stages),
                "start_time": start_time,
                "scenario": scenario or {},
                "correct_memories": correct_memories,
                "poi_candidates": poi_candidates or [],
            }
            chain_key = "memory"
            if log_stage:
                print(f"👤 [{timestamp}] [记忆反馈模式] 携带 {len(correct_memories)} 条正确记忆")
        else:
            # 使用 standard/pre chain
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
                # 只在 pre_memories 阶段才提供这些信息
                "memory_topic_time": memory_topic_time if is_pre_memories_stage else None,
                "pre_memories": pre_memories if is_pre_memories_stage else [],
                "poi_candidates": poi_candidates or [],
            }
            chain_key = "pre" if schedule_type == "pre" else "standard"

        try:
            # 构建 config，支持回调
            config = {}
            if callbacks:
                config["callbacks"] = callbacks

            raw_action = self.chains[chain_key].invoke(payload, config=config if config else None)
        except OutputParserException as exc:
            self._print_chain_error(exc)
            raise
        except Exception as exc:
            self._print_chain_error(exc)
            raise

        return self._normalize_action(raw_action)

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
        poi_candidates: Optional[List[Dict[str, Any]]] = None,
        correct_memories: Optional[List[Dict[str, Any]]] = None,
        callbacks: list = None
    ) -> Turn:
        """
        根据脚本、会话、记忆、用户档案和当前阶段生成用户发言
        
        Args:
            script: 脚本对象
            session: 会话对象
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
            correct_memories: 累积的正确记忆列表（仅 Memory 场景需要）
            
        Returns:
            用户轮次对象
        """
        user_action = self.generate_action(
            script=script,
            session=session,
            memories=memories,
            user_profile=user_profile,
            turn_id=turn_id,
            current_stage=current_stage,
            stage_index=stage_index,
            start_time=start_time,
            end_time=end_time,
            scenario=scenario,
            schedule_type=schedule_type,
            memory_topic_time=memory_topic_time,
            pre_memories=pre_memories,
            poi_candidates=poi_candidates,
            correct_memories=correct_memories,
            callbacks=callbacks,
        )

        user_turn = Turn(
            id=turn_id,
            speaker="user",
            text=user_action.get("text", None),
        )
        return user_turn
    

# 创建全局实例
other_kwargs = {
    "response_format": {
        "type": "json_object"
    },
}
from miletalk.config import get_agent_model, get_agent_temperature
llm = get_llm(get_agent_model("user"), temperature=get_agent_temperature("user"), other_kwargs=other_kwargs)
user = UserAgent(llm=llm)

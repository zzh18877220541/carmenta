# miletalk/agents/reviewer.py
"""
审核智能体 - 负责评审助手回复中的记忆调用质量

调用时机：在每个 session 对话结束后调用
输入：
    - 完整对话历史
    - 用户档案
    - 当前记忆库
    - 导航信息（仅导航场景）
    - 本 session 中 answer=True 的助手回复
输出：
    - 每条回复的记忆调用正确性评分
    - 每条回复的记忆调用合理性评分
    - 总体评价和建议
"""
from __future__ import annotations
from typing import List, Dict, Any, Optional, TYPE_CHECKING
from datetime import datetime
import json

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.exceptions import OutputParserException

from miletalk.config import get_prompts_dir
from miletalk.llm import get_llm, load_prompt_with_kvcache
from miletalk.core.models import (
    UserProfile, Session, Turn, Conversation,
    NavigationSchedule, ScheduleType
)
from miletalk.core.output_patches import fix_json_output

if TYPE_CHECKING:
    from miletalk.presentation.formatters.console import ConsoleOutputFormatter

PROMPTS_DIR = get_prompts_dir("Reviewer")


class ReviewerAgent:
    """
    审核智能体，负责评审助手回复中的记忆调用质量
    
    职责：
    - 评估助手回复是否正确调用了记忆
    - 评估记忆调用是否合理可行
    - 提供改进建议
    """
    
    def __init__(self, llm):
        self.llm = llm
        self.output_parser = JsonOutputParser()
        # 使用 KVCache 优化的 prompt 加载
        self.prompt = load_prompt_with_kvcache(PROMPTS_DIR / "reviewer.md")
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
                "user_profile": lambda x: json.dumps(
                    x["user_profile"].model_dump(mode="json") if x.get("user_profile") else {},
                    ensure_ascii=False,
                    indent=2
                ),
                "conversation_history": lambda x: json.dumps(
                    x.get("conversation_history", []),
                    ensure_ascii=False,
                    indent=2
                ),
                "scenario_name": lambda x: x.get("scenario_name", "未知场景"),
                "scenario_description": lambda x: x.get("scenario_description", ""),
                "session_time": lambda x: format_time(x.get("session_time")),
                "navigation_context": lambda x: x.get("navigation_context", ""),
                "available_tools": lambda x: x.get("available_tools", ""),
                "answer_turns": lambda x: json.dumps(
                    x.get("answer_turns", []),
                    ensure_ascii=False,
                    indent=2
                ),
            }
            | prompt
            | self.llm
            | fix_json_output
            | self.output_parser
        )
    
    def _extract_all_assistant_turns(self, session: Session) -> List[Dict[str, Any]]:
        """从 session 中提取所有助手回复及对应的用户问题
        
        提取每一条助手回复，包括：
        - answer=True: 使用了记忆的回复
        - answer=False: 未使用记忆的回复
        - tool_calls: 所有工具调用记录
        """
        pairs = []
        turns = session.turns
        
        for i, turn in enumerate(turns):
            if turn.speaker == "assistant":
                # 找到对应的用户问题（前一个 turn）
                user_turn = None
                if i > 0 and turns[i - 1].speaker == "user":
                    user_turn = turns[i - 1]
                
                pair = {
                    "turn_id": turn.id,
                    "answer_flag": turn.answer,  # 是否使用了记忆
                    "user": {
                        "turn_id": user_turn.id if user_turn else None,
                        "text": user_turn.text if user_turn else "(无对应用户问题)",
                    },
                    "assistant": {
                        "turn_id": turn.id,
                        "text": turn.text,
                        "tool_calls": turn.tool_calls,  # 所有工具调用记录
                    }
                }
                pairs.append(pair)
        
        return pairs
    
    def _build_conversation_history(self, conversation: Conversation, current_session: Session) -> List[Dict[str, Any]]:
        """构建完整的对话历史（包括之前的 session 和当前 session）"""
        history = []
        
        # 添加之前的 sessions（简化版本）
        for session in conversation.sessions:
            if session.id == current_session.id:
                break
            session_summary = {
                "session_id": session.id,
                "scenario": session.script.schedule.scenario.name if session.script else "未知",
                "turns_count": len(session.turns),
                "summary": f"Session {session.id}: {len(session.turns)} 轮对话"
            }
            history.append(session_summary)
        
        # 添加当前 session 的完整对话
        current_turns = []
        for turn in current_session.turns:
            turn_data = {
                "turn_id": turn.id,
                "speaker": turn.speaker,
                "text": turn.text,
                "answer": turn.answer,
                "query": turn.query,
            }
            # 包含助手的工具调用信息
            if turn.speaker == "assistant" and turn.tool_calls:
                turn_data["tool_calls"] = turn.tool_calls
            current_turns.append(turn_data)
        
        history.append({
            "session_id": current_session.id,
            "scenario": current_session.script.schedule.scenario.name if current_session.script else "未知",
            "is_current": True,
            "turns": current_turns
        })
        
        return history
    
    def _build_navigation_context(self, session: Session, navigation_records: List = None) -> str:
        """构建导航场景上下文（仅在导航场景时）"""
        if not session.script:
            return ""
        
        schedule = session.script.schedule
        if schedule.schedule_type != ScheduleType.NAVIGATION:
            return ""
        
        if not isinstance(schedule, NavigationSchedule):
            return ""
        
        context = "### 导航场景信息\n"
        context += f"- 用户说的时间: {schedule.user_time_expression}\n"
        context += f"- 目的地: {schedule.destination or '未知'}\n"
        context += f"- 用户记忆是否正确: {'是' if schedule.correct else '否'}\n"
        
        if not schedule.correct:
            context += f"- 实际时间: {schedule.actual_time_expression}\n"
        
        if navigation_records:
            context += f"\n### 导航记录库\n"
            context += "```json\n"
            records_data = [r.model_dump(mode="json") for r in navigation_records[:10]]  # 限制数量
            context += json.dumps(records_data, ensure_ascii=False, indent=2)
            context += "\n```\n"
        
        return context
    
    def review(
        self,
        session: Session,
        conversation: Conversation,
        user_profile: UserProfile,
        navigation_records: List = None,
        available_tools: List = None,
        callbacks: list = None,
        formatter: Optional["ConsoleOutputFormatter"] = None,
        reasoning_max_length: int = 100,
    ) -> Dict[str, Any]:
        """
        审核一个 session 中的助手回复
        
        Args:
            session: 当前要审核的 session
            conversation: 完整的对话对象（包含历史 sessions）
            user_profile: 用户档案
            navigation_records: 导航记录（可选，用于导航场景）
            available_tools: 可用工具列表（用于判断工具调用是否合法）
            callbacks: LangChain 回调
            formatter: 控制台格式化器（可选，用于输出结果）
            reasoning_max_length: 推理文字显示的最大长度
            
        Returns:
            审核结果字典，包含每条回复的评审和总体评价
        """
        session_id = session.id if session else None
        
        # 提取所有助手回复
        turns_to_review = self._extract_all_assistant_turns(session)
        
        if not turns_to_review:
            if formatter:
                formatter.review_empty(session_id=session_id)
            return {
                "reviews": [],
                "session_summary": {
                    "total_turns_reviewed": 0,
                    "average_score": None,
                    "tool_hallucinations": 0,
                    "memory_errors": 0,
                    "common_issues": [],
                    "overall_assessment": "本 session 没有助手回复"
                }
            }
        
        if formatter:
            formatter.review_count(len(turns_to_review), session_id=session_id)
        
        # 构建上下文
        conversation_history = self._build_conversation_history(conversation, session)
        navigation_context = self._build_navigation_context(session, navigation_records)
        
        # 获取场景信息
        scenario_name = "未知场景"
        scenario_description = ""
        session_time = None
        
        if session.script:
            scenario = session.script.schedule.scenario
            scenario_name = scenario.name
            scenario_description = scenario.description or ""
            session_time = session.script.schedule.start_time
        
        # 构建可用工具描述
        tools_description = ""
        if available_tools:
            tools_list = []
            for tool in available_tools:
                tool_name = tool.name if hasattr(tool, 'name') else str(tool)
                tool_desc = tool.description if hasattr(tool, 'description') else ""
                tools_list.append(f"- {tool_name}: {tool_desc[:100]}..." if len(tool_desc) > 100 else f"- {tool_name}: {tool_desc}")
            tools_description = "\n".join(tools_list)
        
        # 构建 payload
        payload = {
            "user_profile": user_profile,
            "conversation_history": conversation_history,
            "scenario_name": scenario_name,
            "scenario_description": scenario_description,
            "session_time": session_time,
            "navigation_context": navigation_context,
            "available_tools": tools_description,
            "answer_turns": turns_to_review,
        }
        
        try:
            # 构建 config
            config = {}
            if callbacks:
                config["callbacks"] = callbacks
            
            result = self.chain.invoke(payload, config=config if config else None)
            
            # 通过 formatter 输出详细审核结果
            if formatter:
                formatter.review_output(result, reasoning_max_length=reasoning_max_length)
            
            return result
            
        except OutputParserException as exc:
            if formatter:
                formatter.review_error(f"解析失败: {exc}", session_id=session_id)
            return {
                "reviews": [],
                "session_summary": {
                    "total_turns_reviewed": len(turns_to_review),
                    "average_score": None,
                    "tool_hallucinations": 0,
                    "memory_errors": 0,
                    "common_issues": ["解析失败"],
                    "overall_assessment": f"审核结果解析失败: {str(exc)}"
                },
                "error": str(exc)
            }
        except Exception as exc:
            if formatter:
                formatter.review_error(f"调用失败: {exc}", session_id=session_id)
            return {
                "reviews": [],
                "session_summary": {
                    "total_turns_reviewed": len(turns_to_review),
                    "average_score": None,
                    "tool_hallucinations": 0,
                    "memory_errors": 0,
                    "common_issues": ["调用失败"],
                    "overall_assessment": f"审核调用失败: {str(exc)}"
                },
                "error": str(exc)
            }


# 创建全局实例
other_kwargs = {
    "response_format": {
        "type": "json_object"
    },
}

from miletalk.config import get_agent_model, get_agent_temperature
# Reviewer 需要更大的 max_tokens，因为推理模型会消耗大量 reasoning_tokens
llm = get_llm(get_agent_model("reviewer"), temperature=get_agent_temperature("reviewer"), max_tokens=65536, other_kwargs=other_kwargs)
reviewer = ReviewerAgent(llm)


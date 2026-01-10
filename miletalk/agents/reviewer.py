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
from typing import List, Dict, Any, Optional
from datetime import datetime
import json
from pathlib import Path
from dotenv import load_dotenv

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.exceptions import OutputParserException

from miletalk.llmconfig import get_llm
from miletalk.core.models import (
    Memory, UserProfile, Session, Turn, Conversation,
    NavigationSchedule, ScheduleType
)
from miletalk.core.output_patches import fix_json_output

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(dotenv_path=ENV_FILE, override=False)

PROMPTS_DIR = Path(__file__).resolve().parents[2] / "prompts" / "Reviewer"

RESET = "\033[0m"
COLORS = {
    "banner": "\033[95m",
    "title": "\033[94m",
    "info": "\033[96m",
    "success": "\033[92m",
    "detail": "\033[90m",
    "warning": "\033[93m",
    "error": "\033[91m",
}

def _colorize(text: str, tone: str) -> str:
    color = COLORS.get(tone, "")
    return f"{color}{text}{RESET if color else ''}"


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
        self.prompt = ChatPromptTemplate.from_template(self._load_prompt_from_file("reviewer.md"))
        self.chain = self._create_chain(self.prompt)
        
        print(_colorize("=" * 60, "banner"))
        print(_colorize(" 审核智能体初始化完成 ", "title"))
        print(_colorize("=" * 60, "banner"))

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
                "memories": lambda x: json.dumps(
                    [m.model_dump(mode="json") for m in x.get("memories", [])],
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
    
    def _extract_answer_turns(self, session: Session) -> List[Dict[str, Any]]:
        """从 session 中提取所有 answer=True 的用户-助手对话对
        
        当助手回复标记为 answer=True 时，表示该回复使用了记忆。
        我们需要提取该回复及其对应的用户问题，形成完整的对话对。
        """
        answer_pairs = []
        turns = session.turns
        
        for i, turn in enumerate(turns):
            if turn.speaker == "assistant" and turn.answer:
                # 找到对应的用户问题（前一个 turn）
                user_turn = None
                if i > 0 and turns[i - 1].speaker == "user":
                    user_turn = turns[i - 1]
                
                pair = {
                    "pair_id": len(answer_pairs) + 1,
                    "user": {
                        "turn_id": user_turn.id if user_turn else None,
                        "text": user_turn.text if user_turn else "(无对应用户问题)",
                    },
                    "assistant": {
                        "turn_id": turn.id,
                        "text": turn.text,
                        "tool_call": turn.tool_call.model_dump(mode="json") if turn.tool_call else None,
                    }
                }
                answer_pairs.append(pair)
        
        return answer_pairs
    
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
            current_turns.append({
                "turn_id": turn.id,
                "speaker": turn.speaker,
                "text": turn.text,
                "answer": turn.answer,
                "query": turn.query,
            })
        
        history.append({
            "session_id": current_session.id,
            "scenario": current_session.script.schedule.scenario.name if current_session.script else "未知",
            "is_current": True,
            "turns": current_turns
        })
        
        return history
    
    def _print_review_details(self, result: Dict[str, Any], timestamp: str) -> None:
        """打印详细的审核结果，包括思维链"""
        print(_colorize(f"\n{'='*60}", "banner"))
        print(_colorize(f"  📋 [{timestamp}] 审核结果详情", "title"))
        print(_colorize(f"{'='*60}", "banner"))
        
        # 打印每条评审
        reviews = result.get("reviews", [])
        for review in reviews:
            pair_id = review.get("pair_id", "?")
            user_q = review.get("user_question", "")[:50]
            assistant_a = review.get("assistant_answer", "")[:80]
            overall_score = review.get("overall_score", "?")
            
            # 评分颜色
            score_color = "success" if overall_score >= 4 else "warning" if overall_score >= 3 else "error"
            score_emoji = "🟢" if overall_score >= 4 else "🟡" if overall_score >= 3 else "🔴"
            
            print(_colorize(f"\n  ── 对话对 #{pair_id} ──", "info"))
            print(_colorize(f"  👤 用户: {user_q}...", "detail"))
            print(_colorize(f"  🤖 助手: {assistant_a}...", "detail"))
            print(_colorize(f"  {score_emoji} 评分: {overall_score}/5", score_color))
            
            # 记忆调用正确性
            correct = review.get("memory_usage_correct", {})
            correct_score = "✓" if correct.get("score") else "✗"
            used_memories = correct.get("used_memories", [])
            issues = correct.get("issues", [])
            
            print(_colorize(f"  📚 记忆正确性: {correct_score}", "info"))
            if used_memories:
                for mem in used_memories[:3]:
                    print(_colorize(f"     - {mem[:60]}...", "detail"))
            if issues:
                for issue in issues:
                    print(_colorize(f"     ⚠️  {issue}", "warning"))
            
            # 记忆调用合理性
            reasonable = review.get("memory_usage_reasonable", {})
            reasonable_score = "✓" if reasonable.get("score") else "✗"
            reasoning = reasonable.get("reasoning", "")
            missed = reasonable.get("missed_memories", [])
            unnecessary = reasonable.get("unnecessary_memories", [])
            
            print(_colorize(f"  🎯 记忆合理性: {reasonable_score}", "info"))
            if reasoning:
                print(_colorize(f"     💭 推理: {reasoning[:100]}...", "detail"))
            if missed:
                print(_colorize(f"     ❌ 遗漏: {', '.join(missed[:3])}", "warning"))
            if unnecessary:
                print(_colorize(f"     ❌ 多余: {', '.join(unnecessary[:3])}", "warning"))
            
            # 建议
            suggestions = review.get("suggestions", [])
            if suggestions:
                print(_colorize(f"  💡 建议:", "info"))
                for sug in suggestions[:2]:
                    print(_colorize(f"     - {sug}", "detail"))
        
        # 打印总结
        summary = result.get("session_summary", {})
        if summary:
            print(_colorize(f"\n  ── 总结 ──", "info"))
            avg_score = summary.get("average_score")
            if avg_score is not None:
                score_emoji = "🟢" if avg_score >= 4 else "🟡" if avg_score >= 3 else "🔴"
                print(_colorize(f"  {score_emoji} 平均分: {avg_score:.1f}/5", "success" if avg_score >= 4 else "warning"))
            
            common_issues = summary.get("common_issues", [])
            if common_issues:
                print(_colorize(f"  ⚠️  常见问题: {', '.join(common_issues)}", "warning"))
            
            assessment = summary.get("overall_assessment", "")
            if assessment:
                print(_colorize(f"  📝 总体评价: {assessment[:150]}...", "detail"))
        
        print(_colorize(f"{'='*60}\n", "banner"))
    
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
        memories: List[Memory],
        navigation_records: List = None,
        callbacks: list = None,
    ) -> Dict[str, Any]:
        """
        审核一个 session 中的助手回复
        
        Args:
            session: 当前要审核的 session
            conversation: 完整的对话对象（包含历史 sessions）
            user_profile: 用户档案
            memories: 当前记忆库
            navigation_records: 导航记录（可选，用于导航场景）
            callbacks: LangChain 回调
            
        Returns:
            审核结果字典，包含每条回复的评审和总体评价
        """
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # 提取需要评审的回复
        answer_turns = self._extract_answer_turns(session)
        
        if not answer_turns:
            print(f"📋 [{timestamp}] 审核: 本 session 没有需要评审的回复 (answer=True)")
            return {
                "reviews": [],
                "session_summary": {
                    "total_answers_reviewed": 0,
                    "average_score": None,
                    "common_issues": [],
                    "overall_assessment": "本 session 没有需要评审的回复"
                }
            }
        
        print(f"📋 [{timestamp}] 审核: 发现 {len(answer_turns)} 条需要评审的回复")
        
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
        
        # 构建 payload
        payload = {
            "user_profile": user_profile,
            "memories": memories,
            "conversation_history": conversation_history,
            "scenario_name": scenario_name,
            "scenario_description": scenario_description,
            "session_time": session_time,
            "navigation_context": navigation_context,
            "answer_turns": answer_turns,
        }
        
        try:
            # 构建 config
            config = {}
            if callbacks:
                config["callbacks"] = callbacks
            
            result = self.chain.invoke(payload, config=config if config else None)
            
            # 打印详细的审核结果
            self._print_review_details(result, timestamp)
            
            return result
            
        except OutputParserException as exc:
            print(f"📋 [{timestamp}] 审核解析失败: {exc}")
            return {
                "reviews": [],
                "session_summary": {
                    "total_answers_reviewed": len(answer_turns),
                    "average_score": None,
                    "common_issues": ["解析失败"],
                    "overall_assessment": f"审核结果解析失败: {str(exc)}"
                },
                "error": str(exc)
            }
        except Exception as exc:
            print(f"📋 [{timestamp}] 审核调用失败: {exc}")
            return {
                "reviews": [],
                "session_summary": {
                    "total_answers_reviewed": len(answer_turns),
                    "average_score": None,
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

from miletalk.llmconfig import get_agent_model, get_agent_temperature
llm = get_llm(get_agent_model("reviewer"), temperature=get_agent_temperature("reviewer"), other_kwargs=other_kwargs)
reviewer = ReviewerAgent(llm)


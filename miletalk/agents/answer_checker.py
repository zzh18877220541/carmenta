# miletalk/agents/answer_checker.py
"""
Answer 判断智能体 - 判断助手回复是否使用了记忆或导航查询信息

使用独立模型（DEEPSEEK）来判断 answer 值，而不是依赖 assistant 自行输出。
这样可以更准确地标记哪些回复真正使用了记忆。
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

from miletalk.llmconfig import get_llm, load_prompt_with_kvcache
from miletalk.core.models import Memory, Turn
from miletalk.core.output_patches import fix_json_output

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(dotenv_path=ENV_FILE, override=False)

PROMPTS_DIR = Path(__file__).resolve().parents[2] / "prompts" / "AnswerChecker"

RESET = "\033[0m"
COLORS = {
    "info": "\033[96m",
    "success": "\033[92m",
    "detail": "\033[90m",
    "warning": "\033[93m",
}

def _colorize(text: str, tone: str) -> str:
    color = COLORS.get(tone, "")
    return f"{color}{text}{RESET if color else ''}"


class AnswerCheckerAgent:
    """
    Answer 判断智能体
    
    职责：
    - 判断助手回复是否使用了召回的记忆
    - 判断助手回复是否使用了导航查询结果
    - 输出准确的 answer 布尔值
    """
    
    def __init__(self, llm):
        self.llm = llm
        self.output_parser = JsonOutputParser()
        # 使用 KVCache 优化的 prompt 加载
        self.prompt = load_prompt_with_kvcache(PROMPTS_DIR / "answer_checker.md")
        self.chain = self._create_chain(self.prompt)
        
        print(_colorize("✓ Answer 判断智能体初始化完成 (KVCache)", "success"))
    
    def _create_chain(self, prompt: ChatPromptTemplate):
        """创建 LangChain 链"""
        return (
            {
                "session_context": lambda x: x.get("session_context", "[]"),
                "recalled_memories": lambda x: json.dumps(
                    [m.model_dump(mode="json") for m in x.get("recalled_memories", [])],
                    ensure_ascii=False,
                    indent=2
                ),
                "user_text": lambda x: x.get("user_text", ""),
                "assistant_text": lambda x: x.get("assistant_text", ""),
                "navigation_query_results": lambda x: x.get("navigation_query_results", ""),
            }
            | prompt
            | self.llm
            | fix_json_output
            | self.output_parser
        )
    
    def _format_navigation_results(self, navigation_tool_results: List[Dict]) -> str:
        """格式化导航工具查询结果"""
        if not navigation_tool_results:
            return ""
        
        lines = ["### 导航历史查询结果"]
        for result in navigation_tool_results:
            tool_name = result.get("name", "")
            tool_args = result.get("args", {})
            tool_result = result.get("result", "")
            
            if tool_name == "query_navigation_by_date":
                date = tool_args.get("date", "未知日期")
                lines.append(f"\n**按日期查询 ({date})**:")
            elif tool_name == "query_navigation_by_destination":
                keyword = tool_args.get("destination_keyword", "未知关键字")
                lines.append(f"\n**按目的地查询 ({keyword})**:")
            
            lines.append(f"```\n{tool_result}\n```")
        
        return "\n".join(lines)
    
    def check(
        self,
        recalled_memories: List[Memory],
        user_text: str,
        assistant_text: str,
        session_context: List[Dict[str, Any]] = None,
        navigation_tool_results: List[Dict] = None,
        callbacks: list = None,
    ) -> bool:
        """
        判断助手回复是否使用了记忆或导航查询信息
        
        Args:
            recalled_memories: RecallerAgent 召回的记忆列表
            user_text: 用户本轮说的话
            assistant_text: 助手本轮的回复
            session_context: 本 session 截止到本轮之前的对话历史
            navigation_tool_results: 导航工具查询结果列表
            callbacks: LangChain 回调
            
        Returns:
            bool: True 表示使用了记忆或导航信息，False 表示没有使用
        """
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # 如果记忆为空且无导航查询结果，直接返回 False
        if not recalled_memories and not navigation_tool_results:
            print(f"🏷️  [{timestamp}] Answer检查: 无记忆无导航查询 → False")
            return False
        
        # 格式化导航查询结果
        nav_results_str = self._format_navigation_results(navigation_tool_results or [])
        
        # 构建 session 对话上下文
        session_context_str = "[]"
        if session_context:
            session_context_str = json.dumps(session_context, ensure_ascii=False, indent=2)
        
        payload = {
            "session_context": session_context_str,
            "recalled_memories": recalled_memories,
            "user_text": user_text,
            "assistant_text": assistant_text,
            "navigation_query_results": nav_results_str,
        }
        
        try:
            config = {}
            if callbacks:
                config["callbacks"] = callbacks
            
            result = self.chain.invoke(payload, config=config if config else None)
            
            answer = result.get("answer", False)
            reasoning = result.get("reasoning", "")
            
            # 处理可能的字符串值
            if isinstance(answer, str):
                answer = answer.lower() == "true"
            
            emoji = "✅" if answer else "❌"
            print(f"🏷️  [{timestamp}] Answer检查: {emoji} {answer} ({reasoning})")
            
            return answer
            
        except OutputParserException as exc:
            print(f"🏷️  [{timestamp}] Answer检查解析失败: {exc}")
            # 降级处理：如果有记忆或导航结果就返回 True
            return len(recalled_memories) > 0 or len(navigation_tool_results or []) > 0
        except Exception as exc:
            print(f"🏷️  [{timestamp}] Answer检查调用失败: {exc}")
            return len(recalled_memories) > 0 or len(navigation_tool_results or []) > 0


# 创建全局实例
other_kwargs = {
    "response_format": {
        "type": "json_object"
    },
}

from miletalk.llmconfig import get_agent_model, get_agent_temperature
llm = get_llm(get_agent_model("answer_checker"), temperature=get_agent_temperature("answer_checker"), other_kwargs=other_kwargs)
answer_checker = AnswerCheckerAgent(llm)

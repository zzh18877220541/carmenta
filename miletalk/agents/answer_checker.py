# miletalk/agents/answer_checker.py
"""
Answer 判断智能体 - 判断助手回复是否使用了记忆/导航信息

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
    - 判断助手回复是否使用了导航信息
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
                "navigation_context": lambda x: x.get("navigation_context", ""),
            }
            | prompt
            | self.llm
            | fix_json_output
            | self.output_parser
        )
    
    def check(
        self,
        recalled_memories: List[Memory],
        user_text: str,
        assistant_text: str,
        session_context: List[Dict[str, Any]] = None,
        navigation_context: str = "",
        callbacks: list = None,
    ) -> bool:
        """
        判断助手回复是否使用了记忆或导航信息
        
        Args:
            recalled_memories: RecallerAgent 召回的记忆列表
            user_text: 用户本轮说的话
            assistant_text: 助手本轮的回复
            session_context: 本 session 截止到本轮之前的对话历史
            navigation_context: 导航上下文（导航场景时提供）
            callbacks: LangChain 回调
            
        Returns:
            bool: True 表示使用了记忆/导航信息，False 表示没有使用
        """
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # 如果记忆为空且无导航信息，直接返回 False
        if not recalled_memories and not navigation_context:
            print(f"🏷️  [{timestamp}] Answer检查: 无记忆无导航 → False")
            return False
        
        # 构建导航上下文提示
        nav_prompt = ""
        if navigation_context:
            nav_prompt = f"\n### 导航信息\n```\n{navigation_context}\n```\n"
        
        # 构建 session 对话上下文
        session_context_str = "[]"
        if session_context:
            session_context_str = json.dumps(session_context, ensure_ascii=False, indent=2)
        
        payload = {
            "session_context": session_context_str,
            "recalled_memories": recalled_memories,
            "user_text": user_text,
            "assistant_text": assistant_text,
            "navigation_context": nav_prompt,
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
            # 降级处理：如果有记忆就返回 True
            return len(recalled_memories) > 0
        except Exception as exc:
            print(f"🏷️  [{timestamp}] Answer检查调用失败: {exc}")
            return len(recalled_memories) > 0


# 创建全局实例
other_kwargs = {
    "response_format": {
        "type": "json_object"
    },
}

from miletalk.llmconfig import get_agent_model, get_agent_temperature
llm = get_llm(get_agent_model("answer_checker"), temperature=get_agent_temperature("answer_checker"), other_kwargs=other_kwargs)
answer_checker = AnswerCheckerAgent(llm)


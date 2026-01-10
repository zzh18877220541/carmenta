# src/agents/recaller.py
"""
回忆智能体 - 负责从记忆库中筛选相关记忆
"""
from __future__ import annotations
from typing import List, Dict, Any
from datetime import datetime
import json
from pathlib import Path
from dotenv import load_dotenv

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.exceptions import OutputParserException

from miletalk.llmconfig import get_llm, load_prompt_with_kvcache
from miletalk.core.models import Memory
from miletalk.core.output_patches import fix_json_output

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(dotenv_path=ENV_FILE, override=False)

PROMPTS_DIR = Path(__file__).resolve().parents[2] / "prompts" / "Recaller"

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


class RecallerAgent:
    """
    回忆智能体，负责从记忆库中筛选与当前对话相关的记忆
    
    职责：
    - 接收用户当前请求和记忆库
    - 分析哪些记忆与当前请求相关
    - 返回筛选后的相关记忆列表
    """
    
    def __init__(self, llm):
        self.llm = llm
        self.output_parser = JsonOutputParser()
        # 使用 KVCache 优化的 prompt 加载
        self.prompt = load_prompt_with_kvcache(PROMPTS_DIR / "recaller.md")
        self.chain = self._create_chain(self.prompt)
        
        print(_colorize("=" * 60, "banner"))
        print(_colorize(" 回忆智能体初始化完成 ", "title"))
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
                "current_time": lambda x: format_time(x.get("current_time")),
                "conversation_history": lambda x: json.dumps(
                    [t.model_dump(mode="json") for t in x["conversation_history"]], 
                    ensure_ascii=False, 
                    indent=2
                ) if x.get("conversation_history") else "[]",
                "user_text": lambda x: x["user_text"],
                "current_stage": lambda x: x["current_stage"],
                "memories": lambda x: json.dumps(
                    [m.model_dump(mode="json") for m in x["memories"]], 
                    ensure_ascii=False, 
                    indent=2
                ),
            }
            | prompt
            | self.llm
            | fix_json_output
            | self.output_parser
        )
    
    def recall(
        self, 
        user_text: str, 
        current_stage: str,
        memories: List[Memory],
        conversation_history: List = None,
        current_time = None,
        callbacks: list = None
    ) -> tuple[List[Memory], bool, str, bool]:
        """
        根据当前对话上下文筛选相关记忆
        
        Args:
            user_text: 用户当前说的话
            current_stage: 当前阶段描述
            memories: 记忆库中的所有记忆
            conversation_history: 本 session 的完整对话历史
            current_time: 当前时间（用于判断提醒类记忆）
            
        Returns:
            (筛选后的相关记忆列表, 是否需要向用户询问信息, 缺失信息描述, 是否有提醒)
        """
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # 即使记忆库为空，也需要调用 LLM 判断是否需要向用户追问
        if not memories:
            print(f"🧠 [{timestamp}] 回忆检索: 记忆库为空，检查是否需要追问...")
        
        payload = {
            "current_time": current_time or datetime.now(),
            "conversation_history": conversation_history or [],
            "user_text": user_text,
            "current_stage": current_stage,
            "memories": memories or [],  # 确保是空列表而不是 None
        }
        
        try:
            # 构建 config，支持回调
            config = {}
            if callbacks:
                config["callbacks"] = callbacks
            
            result = self.chain.invoke(payload, config=config if config else None)
        except OutputParserException as exc:
            print(f"[{timestamp}] RecallerAgent 解析失败: {exc}")
            # 失败时返回所有记忆（降级处理）
            return memories, False, "", False
        except Exception as exc:
            print(f"[{timestamp}] RecallerAgent 调用失败: {exc}")
            return memories, False, "", False
        
        # 解析结果
        relevant_memories_data = result.get("relevant_memories", [])
        has_reminder = result.get("has_reminder", False)
        needs_user_info = result.get("needs_user_info", False)
        missing_info = result.get("missing_info", "")
        summary = result.get("summary", "")
        
        # 根据返回的 ID 筛选出对应的 Memory 对象
        relevant_ids = {m["id"] for m in relevant_memories_data}
        filtered_memories = [m for m in memories if m.id in relevant_ids]
        
        # 打印筛选结果
        print(f"🧠 [{timestamp}] 回忆检索: {len(memories)} → {len(filtered_memories)} 条相关记忆")
        if summary:
            print(f"🧠 [{timestamp}] {summary}")
        
        # 输出找到的具体记忆内容
        if filtered_memories:
            for i, mem in enumerate(filtered_memories, 1):
                # 找到对应的 reason
                reason = ""
                for rm in relevant_memories_data:
                    if rm["id"] == mem.id:
                        reason = rm.get("reason", "")
                        break
                content_preview = mem.content[:80] + "..." if len(mem.content) > 80 else mem.content
                print(f"🧠 [{timestamp}]   [{i}] {content_preview}")
                if reason:
                    print(f"🧠 [{timestamp}]       原因: {reason}")
        
        # 输出缺失信息提示
        if needs_user_info and missing_info:
            print(f"🧠 [{timestamp}] ⚠️ 需要向用户询问: {missing_info}")
        
        # 输出提醒信息
        if has_reminder:
            print(f"🧠 [{timestamp}] ⏰ 有需要提醒用户的记忆")
        
        return filtered_memories, needs_user_info, missing_info, has_reminder


# 创建全局实例
other_kwargs = {
    "response_format": {
        "type": "json_object"
    },
}

from miletalk.llmconfig import get_agent_model, get_agent_temperature
llm = get_llm(get_agent_model("recaller"), temperature=get_agent_temperature("recaller"), other_kwargs=other_kwargs)
recaller = RecallerAgent(llm)


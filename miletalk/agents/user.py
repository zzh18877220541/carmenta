# src/agents/user.py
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

PROMPTS_DIR = Path(__file__).resolve().parents[2] / "prompts" / "User"

class UserAgent:
    """
    用户智能体，负责根据脚本计划生成具体对话内容
    """

    def __init__(self, llm):
        
        self.llm = llm
        self.output_parser = JsonOutputParser()
        self.prompt = ChatPromptTemplate.from_template(self._load_prompt_from_file("user.md"))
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
        print(f"[{timestamp}] UserAgent 调用失败: {error}")
        raw_output = getattr(error, "llm_output", None)
        if raw_output:
            print(f"[{timestamp}] UserAgent 原始输出:\n{raw_output}")
    
    def generate_turn(self, script: Script, session: Session, tools: List[ToolCall], memories: List[Memory], user_profile: UserProfile, turn_id: int) -> Turn:
        """
        根据脚本、会话、记忆和用户档案生成用户发言
        """
        payload = {
            "script": script,
            "session": session,
            "tools": tools,
            "memories": memories,
            "user_profile": user_profile
        }
        try:
            user_turn_data = self.chain.invoke(payload)
        except OutputParserException as exc:
            self._print_chain_error(exc)
            raise
        except Exception as exc:
            self._print_chain_error(exc)
            raise
        
        # === 动态剧本更新逻辑 ===
        current_stage = user_turn_data.get("stage", "")
        last_stage = user_turn_data.get("last_stage", "")
        
        # 如果阶段发生变化，删除已完成的 stage
        if current_stage != last_stage and last_stage:
            self._update_script_stages(script, last_stage)
        
        user_turn = Turn(
            id=turn_id,
            speaker="user",
            text=user_turn_data.get("text", None),  # 只输出文本，不输出思考
            query=user_turn_data.get("query", False),
            end=user_turn_data.get("end", False)
        )
        return user_turn
    
    def _update_script_stages(self, script: Script, completed_stage: str):
        """
        从剧本中删除已完成的阶段（动态剧本功能）
        
        这个功能用于解决 User 跳跃 stage 导致的混乱问题：
        当 User 认为某个 stage 已完成并进入下一个 stage 时，
        我们从剧本中删除已完成的 stage，保持剧本的一致性。
        """
        # 尝试精确匹配
        if completed_stage in script.stages:
            script.stages.remove(completed_stage)
            self._log_stage_update("精确匹配", completed_stage)
            return
        
        # 尝试模糊匹配（处理 LLM 输出可能有细微差异的情况）
        for stage in script.stages[:]:  # 使用切片创建副本进行迭代
            # 比较前30个字符或使用包含关系
            if (completed_stage[:30] in stage or 
                stage[:30] in completed_stage or
                self._normalize_stage(completed_stage) == self._normalize_stage(stage)):
                script.stages.remove(stage)
                self._log_stage_update("模糊匹配", stage)
                return
        
        # 未找到匹配，记录警告
        self._log_stage_update("未找到匹配", completed_stage, warning=True)
    
    def _normalize_stage(self, stage: str) -> str:
        """标准化 stage 字符串，用于模糊匹配"""
        # 移除空白字符和标点，转为小写
        import re
        return re.sub(r'[\s\u3000，。、；：""''！？\-—·]', '', stage.lower())
    
    def _log_stage_update(self, match_type: str, stage: str, warning: bool = False):
        """记录 stage 更新日志"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        stage_preview = stage[:40] + "..." if len(stage) > 40 else stage
        
        if warning:
            print(f"⚠️  [{timestamp}] 动态剧本: {match_type} - {stage_preview}")
        else:
            print(f"🎬 [{timestamp}] 动态剧本: 已完成阶段 ({match_type}) - {stage_preview}")

other_kwargs = {
    "response_format": {
        "type": "json_object"
    },
    # "reasoning": {
    #     "effort": "low",
    # }
}
llm = get_llm("CLAUDE", other_kwargs=other_kwargs)
user = UserAgent(llm=llm)

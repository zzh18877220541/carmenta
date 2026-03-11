# miletalk/agents/world_knowledge.py
"""
世界知识智能体 - 处理需要外部知识的工具调用

功能：
1. 为 get_weather、get_system_status 等工具生成模拟返回值（每个工具独立提示词）
2. 根据工具调用结果生成用户看到的环境描述
"""
from __future__ import annotations
from typing import Dict, Any, Optional, List
from datetime import datetime
import json

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser, StrOutputParser

from miletalk.config import get_prompts_dir, get_agent_model, get_agent_temperature
from miletalk.llm import get_llm


# ============================================================
# 提示词加载
# ============================================================

PROMPTS_DIR = get_prompts_dir("WorldKnowledge")

# 支持独立提示词的工具名称 -> 提示词文件名映射
TOOL_PROMPT_FILES = {
    "get_weather": "get_weather.md",
    "get_system_status": "get_system_status.md",
    "express_tracking": "express_tracking.md",
    "ip_location": "ip_location.md",
    "read_latest_message": "read_latest_message.md",
    "take_picture": "take_picture.md",
    "query_traffic": "query_traffic.md",
}

# 提示词缓存（避免重复读取文件）
_prompt_cache: Dict[str, str] = {}


def _load_prompt(filename: str) -> str:
    """加载提示词文件（带缓存）"""
    if filename in _prompt_cache:
        return _prompt_cache[filename]
    prompt_path = PROMPTS_DIR / filename
    with open(prompt_path, "r", encoding="utf-8") as f:
        content = f.read()
    _prompt_cache[filename] = content
    return content


# ============================================================
# WorldKnowledgeAgent 类
# ============================================================

class WorldKnowledgeAgent:
    """
    世界知识智能体
    
    使用 LLM 为需要外部知识的工具调用生成合理的模拟返回值，
    并根据工具调用结果生成环境描述。
    
    每个工具有独立的提示词文件，支持传入场景上下文。

    支持 record/replay 模式，用于 benchmark 冻结：
    - record 模式（默认）：正常生成后将结果记录到 fixture store
    - replay 模式：优先从 fixture store 读取，无匹配时回退到 LLM
    """
    
    def __init__(self, llm=None):
        """初始化世界知识智能体"""
        if llm is None:
            llm = get_llm(
                get_agent_model("world_knowledge"),
                temperature=get_agent_temperature("world_knowledge")
            )
        self.llm = llm
        
        # 工具链缓存：tool_name -> chain
        self._tool_chains: Dict[str, Any] = {}
        
        # 环境描述生成链
        env_desc_prompt = _load_prompt("environment_description.md")
        self.env_desc_chain = (
            ChatPromptTemplate.from_template(env_desc_prompt) 
            | self.llm 
            | StrOutputParser()
        )

        # record/replay 支持
        self._replay_mode: bool = False
        self._recorded_fixtures: List[Dict[str, Any]] = []
        self._replay_index: Dict[str, List[Dict[str, Any]]] = {}
        self._replay_cursors: Dict[str, int] = {}
        self._current_session_id: int = 0

    @staticmethod
    def _normalize_tool_args(tool_args: Dict[str, Any]) -> str:
        """稳定序列化 tool_args，用于 benchmark fixture 索引 key。"""
        try:
            return json.dumps(tool_args or {}, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        except TypeError:
            # 极少数不可 JSON 序列化值退化到 repr，保证仍可匹配。
            return repr(tool_args)

    def _build_fixture_key(self, session_id: int, tool_name: str, tool_args: Dict[str, Any]) -> str:
        return f"{session_id}::{tool_name}::{self._normalize_tool_args(tool_args)}"

    def set_replay_fixtures(self, fixtures: List[Dict[str, Any]]) -> None:
        """加载 benchmark 中的 world fixtures 并开启 replay 模式

        按 `session_id + tool_name + tool_args` 建索引，每个 key 维护独立 cursor。
        同一工具跨 session 或参数不同都不会串位。
        """
        self._replay_mode = True
        self._recorded_fixtures = []
        self._replay_index = {}
        self._replay_cursors = {}
        for entry in fixtures:
            key = self._build_fixture_key(
                int(entry.get("session_id", 0)),
                entry.get("tool_name", ""),
                entry.get("tool_args", {}) or {},
            )
            self._replay_index.setdefault(key, []).append(entry)
            self._replay_cursors.setdefault(key, 0)

    def get_recorded_fixtures(self) -> List[Dict[str, Any]]:
        """导出当前 record 模式下录制的 fixtures"""
        return list(self._recorded_fixtures)

    def reset_record_mode(self) -> None:
        """切回 record 模式并清空历史 fixture。

        同一 Python 进程里多次运行 pipeline 时，避免 benchmark 回放状态泄漏到下一次生成。
        """
        self._replay_mode = False
        self._recorded_fixtures = []
        self._replay_index = {}
        self._replay_cursors = {}

    def _try_replay(self, tool_name: str, tool_args: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """在 replay 模式下按 `session_id + tool_name + tool_args` 精确匹配 fixture"""
        if not self._replay_mode:
            return None
        key = self._build_fixture_key(self._current_session_id, tool_name, tool_args)
        entries = self._replay_index.get(key)
        if not entries:
            return None
        cursor = self._replay_cursors.get(key, 0)
        if cursor >= len(entries):
            return None
        self._replay_cursors[key] = cursor + 1
        return entries[cursor].get("result")

    def _record(self, tool_name: str, tool_args: Dict[str, Any], result: Any) -> None:
        """record 模式下记录本次调用（携带当前 session_id）"""
        if not self._replay_mode:
            self._recorded_fixtures.append({
                "tool_name": tool_name,
                "tool_args": tool_args,
                "result": result,
                "session_id": self._current_session_id,
            })

    def set_current_session_id(self, session_id: int) -> None:
        """pipeline 每次进入新 session 时调用"""
        self._current_session_id = session_id
    
    def _get_tool_chain(self, tool_name: str):
        """获取指定工具的 LLM 链（延迟创建 + 缓存）"""
        if tool_name in self._tool_chains:
            return self._tool_chains[tool_name]
        
        prompt_file = TOOL_PROMPT_FILES.get(tool_name)
        if not prompt_file:
            raise ValueError(f"不支持的工具: {tool_name}，支持的工具: {list(TOOL_PROMPT_FILES.keys())}")
        
        prompt_content = _load_prompt(prompt_file)
        chain = (
            ChatPromptTemplate.from_template(prompt_content)
            | self.llm
            | JsonOutputParser()
        )
        self._tool_chains[tool_name] = chain
        return chain
    
    def generate_result(
        self, 
        tool_name: str, 
        tool_args: Dict[str, Any],
        current_time: Optional[datetime] = None,
        user_city: str = "未知",
        scenario_description: str = "",
        conversation_history: str = "",
        callbacks: list = None
    ) -> Dict[str, Any]:
        """
        为工具调用生成模拟返回值
        
        Args:
            tool_name: 工具名称（必须在 TOOL_PROMPT_FILES 中）
            tool_args: 工具参数
            current_time: 当前时间（用于生成合理的天气等数据）
            user_city: 用户所在城市
            scenario_description: 当前场景描述
            conversation_history: 最近对话历史（格式化文本），供需要上下文的工具使用
            callbacks: 回调列表
        
        Returns:
            模拟的工具返回值
        """
        if current_time is None:
            current_time = datetime.now()

        replayed = self._try_replay(tool_name, tool_args)
        if replayed is not None:
            return replayed

        chain = self._get_tool_chain(tool_name)
        
        payload = {
            "tool_args": json.dumps(tool_args, ensure_ascii=False),
            "current_date": current_time.strftime("%Y-%m-%d"),
            "current_time": current_time.strftime("%H:%M:%S"),
            "user_city": user_city or "未知",
            "scenario_description": scenario_description or "无",
            "conversation_history": conversation_history or "无",
        }
        
        config = {"callbacks": callbacks} if callbacks else {}
        
        try:
            result = chain.invoke(payload, config=config)
            self._record(tool_name, tool_args, result)
            return result
        except Exception as e:
            return {"error": f"生成失败: {str(e)}"}
    
    def generate_environment_description(
        self,
        scenario: Dict[str, Any],
        user_profile: Dict[str, Any],
        current_stage: str,
        current_time: datetime,
        user_text: str,
        assistant_text: str,
        tool_calls: List[Dict[str, Any]],
        callbacks: list = None
    ) -> str:
        """
        根据工具调用结果生成环境描述
        
        Args:
            scenario: 场景信息
            user_profile: 用户档案
            current_stage: 当前阶段
            current_time: 当前时间
            user_text: 用户发言
            assistant_text: 助手发言
            tool_calls: 工具调用记录列表，每项包含 {name, args, result}
            callbacks: 回调列表
        
        Returns:
            环境描述文本
        """
        # 格式化工具调用记录
        if tool_calls:
            tool_calls_str = "\n".join([
                f"- {tc['name']}({json.dumps(tc.get('args', {}), ensure_ascii=False)}) → {tc.get('result', '成功')}"
                for tc in tool_calls
            ])
        else:
            tool_calls_str = "（本轮无工具调用）"
        
        # 格式化场景信息
        scenario_str = json.dumps(scenario, ensure_ascii=False, indent=2) if scenario else "无"
        
        # 格式化用户档案（只取关键信息）
        profile_str = json.dumps({
            "name": user_profile.get("name", "用户"),
            "car_model": user_profile.get("car_model", "未知"),
            "city": user_profile.get("city", "未知"),
        }, ensure_ascii=False) if user_profile else "无"
        
        payload = {
            "scenario": scenario_str,
            "user_profile": profile_str,
            "current_stage": current_stage,
            "current_time": current_time.strftime("%Y-%m-%d %H:%M:%S"),
            "user_text": user_text or "（无发言）",
            "assistant_text": assistant_text or "（无发言）",
            "tool_calls": tool_calls_str,
        }
        
        config = {"callbacks": callbacks} if callbacks else {}
        
        try:
            result = self.env_desc_chain.invoke(payload, config=config)
            return result.strip()
        except Exception as e:
            return f"（环境描述生成失败: {str(e)}）"


# ============================================================
# 模块级实例
# ============================================================

# 延迟初始化
world_knowledge_agent = None


def get_world_knowledge_agent() -> WorldKnowledgeAgent:
    """获取世界知识智能体实例"""
    global world_knowledge_agent
    if world_knowledge_agent is None:
        world_knowledge_agent = WorldKnowledgeAgent()
    return world_knowledge_agent

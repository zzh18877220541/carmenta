# src/agents/topic_selector.py
"""
话题选择智能体 - 负责从话题库中选择适合当前场景的话题

职责：
- 根据场景从通用话题、工具话题、偏好话题中选择
- 处理偏好话题的解锁状态
- 已解锁的偏好话题自动转换为对应的 recall 话题
"""
from __future__ import annotations
from typing import List, Optional, Dict, Any
from dataclasses import dataclass
import json
from pathlib import Path
from dotenv import load_dotenv

from langchain_core.output_parsers import JsonOutputParser

from miletalk.llmconfig import get_llm, get_agent_model, get_agent_temperature, load_prompt_with_kvcache
from miletalk.core.models import (
    Scenario, GeneralTopic, ToolCallTopic, PreferenceTopic, 
    PreferenceRecallTopic, TopicType, UserProfile
)
from miletalk.core.output_patches import fix_json_output
from miletalk.core.preference_manager import get_preference_topic_manager

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(dotenv_path=ENV_FILE, override=False)

# 提示词目录
PROMPTS_DIR = Path(__file__).resolve().parents[2] / "prompts" / "TopicSelector"

# 日志颜色
RESET = "\033[0m"
COLORS = {
    "banner": "\033[95m",
    "title": "\033[94m",
    "info": "\033[96m",
    "success": "\033[92m",
    "detail": "\033[90m",
    "warning": "\033[93m",
}

# 静默模式
_SILENT_MODE = False

def set_silent_mode(silent: bool = True):
    global _SILENT_MODE
    _SILENT_MODE = silent

def _log(message: str, tone: str = "detail") -> None:
    if _SILENT_MODE:
        return
    color = COLORS.get(tone, "")
    print(f"{color}{message}{RESET if color else ''}")


@dataclass
class SelectedTopics:
    """选择的话题结果"""
    general_topics: List[GeneralTopic]          # 选中的通用话题
    tool_topics: List[ToolCallTopic]            # 选中的工具话题
    preference_topics: List[PreferenceTopic | PreferenceRecallTopic]  # 选中的偏好话题（可能已转换）
    raw_topic_ids: List[str]                    # 原始选中的话题 ID 列表


class TopicSelectorAgent:
    """
    话题选择智能体
    
    负责根据场景和话题库选择合适的话题，并处理偏好话题的状态转换。
    """
    
    def __init__(self, llm):
        self.llm = llm
        self.output_parser = JsonOutputParser()
        self.prompt = self._create_prompt()
        self.chain = self._create_chain()
        
        _log("=" * 60, "banner")
        _log(" 话题选择智能体初始化完成 ", "title")
        _log("=" * 60, "banner")
    
    def _create_prompt(self) -> ChatPromptTemplate:
        """创建话题选择提示词"""
        prompt_path = PROMPTS_DIR / "topic_selector.md"
        # 使用 KVCache 优化的 prompt 加载
        return load_prompt_with_kvcache(prompt_path)
    
    def _format_user_profile(self, user_profile: Optional[UserProfile]) -> str:
        """格式化用户档案为提示词友好的格式"""
        if user_profile is None:
            return "（无用户档案）"
        
        lines = []
        lines.append(f"- 姓名: {user_profile.name}")
        lines.append(f"- 性别: {user_profile.gender}")
        if user_profile.age:
            lines.append(f"- 年龄: {user_profile.age}")
        if user_profile.home_address:
            lines.append(f"- 家庭住址: {user_profile.home_address}")
        if user_profile.work_address:
            lines.append(f"- 工作地址: {user_profile.work_address}")
        if user_profile.music_preference:
            lines.append(f"- 音乐偏好: {user_profile.music_preference}")
        if user_profile.driving_style:
            lines.append(f"- 驾驶风格: {user_profile.driving_style}")
        if user_profile.metadata:
            for key, value in user_profile.metadata.items():
                lines.append(f"- {key}: {value}")
        
        return "\n".join(lines)
    
    def _create_chain(self):
        """创建 LangChain 链"""
        return (
            {
                "user_profile": lambda x: self._format_user_profile(x.get("user_profile")),
                "scenario": lambda x: json.dumps(
                    x["scenario"].model_dump(mode="json"),
                    ensure_ascii=False,
                    indent=2
                ),
                "general_topics": lambda x: json.dumps(
                    [{"id": t.id, "name": t.name, "description": t.description} 
                     for t in x["general_topics"]],
                    ensure_ascii=False,
                    indent=2
                ),
                "tool_topics": lambda x: json.dumps(
                    [{"id": t.id, "name": t.name, "description": t.description}
                     for t in x["tool_topics"]],
                    ensure_ascii=False,
                    indent=2
                ),
                "preference_topics": lambda x: json.dumps(
                    [{"id": t.id, "name": t.name, "description": t.description,
                      "is_unlocked": get_preference_topic_manager().is_unlocked(t.id)}
                     for t in x["preference_topics"]],
                    ensure_ascii=False,
                    indent=2
                ),
                "general_count": lambda x: x.get("general_count", 5),
                "tool_count": lambda x: x.get("tool_count", 5),
                "preference_count": lambda x: x.get("preference_count", 1),
            }
            | self.prompt
            | self.llm
            | fix_json_output
            | self.output_parser
        )
    
    def select_topics(
        self,
        scenario: Scenario,
        general_topics: List[GeneralTopic],
        tool_topics: List[ToolCallTopic],
        preference_topics: List[PreferenceTopic],
        user_profile: Optional[UserProfile] = None,
        callbacks: list = None,
        general_count: int = 5,
        tool_count: int = 5,
        preference_count: int = 1,
    ) -> SelectedTopics:
        """
        选择话题
        
        Args:
            scenario: 当前场景
            general_topics: 所有通用话题
            tool_topics: 所有工具话题
            preference_topics: 所有偏好话题
            user_profile: 用户档案（可选）
            callbacks: LangChain 回调列表
            general_count: 选择的通用话题数量（默认 5）
            tool_count: 选择的工具话题数量（默认 5）
            preference_count: 选择的偏好话题数量（默认 1）
            
        Returns:
            SelectedTopics 对象，包含选中的话题
        """
        _log(f"[话题选择] 场景: {scenario.name}", "info")
        
        # 调用 LLM 选择话题
        payload = {
            "scenario": scenario,
            "general_topics": general_topics,
            "tool_topics": tool_topics,
            "preference_topics": preference_topics,
            "user_profile": user_profile,
            "general_count": general_count,
            "tool_count": tool_count,
            "preference_count": preference_count,
        }
        
        # 构建 config，支持回调
        config = {}
        if callbacks:
            config["callbacks"] = callbacks
        
        result = self.chain.invoke(payload, config=config if config else None)
        
        # 解析结果
        general_ids = result.get("general_topic_ids", [])
        tool_ids = result.get("tool_topic_ids", [])
        preference_ids = result.get("preference_topic_ids", [])
        
        _log(f"[话题选择] 选中通用话题: {len(general_ids)} 个", "detail")
        _log(f"[话题选择] 选中工具话题: {len(tool_ids)} 个", "detail")
        _log(f"[话题选择] 选中偏好话题: {len(preference_ids)} 个", "detail")
        
        # 构建索引
        general_map = {t.id: t for t in general_topics}
        tool_map = {t.id: t for t in tool_topics}
        preference_map = {t.id: t for t in preference_topics}
        
        # 获取选中的话题对象
        selected_general = [general_map[tid] for tid in general_ids if tid in general_map]
        selected_tool = [tool_map[tid] for tid in tool_ids if tid in tool_map]
        
        # 处理偏好话题（应用解锁逻辑）
        pref_manager = get_preference_topic_manager()
        selected_preference = []
        for tid in preference_ids:
            if tid in preference_map:
                processed = pref_manager.process_selected_topic(tid)
                if processed:
                    selected_preference.append(processed)
                    if pref_manager.is_unlocked(tid):
                        _log(f"[话题选择] 偏好话题 {tid} 已解锁，转换为 recall 话题", "success")
        
        # 合并所有选中的话题 ID
        all_ids = general_ids + tool_ids + preference_ids
        
        return SelectedTopics(
            general_topics=selected_general,
            tool_topics=selected_tool,
            preference_topics=selected_preference,
            raw_topic_ids=all_ids,
        )


# 创建全局实例
other_kwargs = {
    "response_format": {
        "type": "json_object"
    },
}
llm = get_llm(
    get_agent_model("topic_selector"),
    temperature=get_agent_temperature("topic_selector"),
    other_kwargs=other_kwargs
)
topic_selector = TopicSelectorAgent(llm)


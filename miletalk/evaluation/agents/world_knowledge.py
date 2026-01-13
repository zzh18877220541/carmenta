# miletalk/agents/world_knowledge.py
"""
世界知识智能体 - 处理需要外部知识的工具调用

功能：
1. 为 search_poi、get_weather、get_system_status 等工具生成模拟返回值
2. 根据工具调用结果生成用户看到的环境描述
"""
from __future__ import annotations
from typing import Dict, Any, Optional, List
from datetime import datetime
import json

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser, StrOutputParser

from miletalk.config import PROMPTS_DIR, get_agent_model, get_agent_temperature
from miletalk.llm import get_llm


# ============================================================
# 提示词加载
# ============================================================

def _load_prompt(filename: str) -> str:
    """加载提示词文件"""
    prompt_path = PROMPTS_DIR / "WorldKnowledge" / filename
    with open(prompt_path, "r", encoding="utf-8") as f:
        return f.read()


# ============================================================
# WorldKnowledgeAgent 类
# ============================================================

class WorldKnowledgeAgent:
    """
    世界知识智能体
    
    使用 LLM 为需要外部知识的工具调用生成合理的模拟返回值，
    并根据工具调用结果生成环境描述。
    """
    
    def __init__(self, llm=None):
        """初始化世界知识智能体"""
        if llm is None:
            # 使用快速、便宜的模型
            llm = get_llm(
                get_agent_model("world_knowledge"),
                temperature=get_agent_temperature("world_knowledge")
            )
        self.llm = llm
        
        # 工具结果生成链
        tool_result_prompt = _load_prompt("tool_result.md")
        self.tool_result_chain = (
            ChatPromptTemplate.from_template(tool_result_prompt) 
            | self.llm 
            | JsonOutputParser()
        )
        
        # 环境描述生成链
        env_desc_prompt = _load_prompt("environment_description.md")
        self.env_desc_chain = (
            ChatPromptTemplate.from_template(env_desc_prompt) 
            | self.llm 
            | StrOutputParser()
        )
    
    def generate_result(
        self, 
        tool_name: str, 
        tool_args: Dict[str, Any],
        current_time: Optional[datetime] = None,
        callbacks: list = None
    ) -> Dict[str, Any]:
        """
        为工具调用生成模拟返回值
        
        Args:
            tool_name: 工具名称
            tool_args: 工具参数
            current_time: 当前时间（用于生成合理的天气等数据）
            callbacks: 回调列表
        
        Returns:
            模拟的工具返回值
        """
        if current_time is None:
            current_time = datetime.now()
        
        payload = {
            "tool_name": tool_name,
            "tool_args": json.dumps(tool_args, ensure_ascii=False),
            "current_date": current_time.strftime("%Y-%m-%d"),
            "current_time": current_time.strftime("%H:%M:%S"),
        }
        
        config = {"callbacks": callbacks} if callbacks else {}
        
        try:
            result = self.tool_result_chain.invoke(payload, config=config)
            return result
        except Exception as e:
            # 返回默认错误响应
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

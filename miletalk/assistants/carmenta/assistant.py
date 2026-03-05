# miletalk/assistants/carmenta/assistant.py
"""
Carmenta 助手 - 自研白盒助手实现

架构说明：
- Router -> Specialist 模式
- 简单任务：直接由主 Agent 处理
- 复杂任务：路由到专门的 Skill 处理
- 内置记忆管理（manager）和记忆召回（recaller）
"""
from __future__ import annotations
from typing import List, Optional, Dict, Any
from datetime import datetime
import json

from langchain_core.messages import HumanMessage, AIMessage, ToolMessage, SystemMessage
from langchain_core.tools import StructuredTool
from pydantic import BaseModel, Field

from miletalk.assistants.interface import (
    AssistantInterface,
    AssistantContext,
    AssistantResponse,
)
from miletalk.config import get_prompts_dir, get_agent_model, get_agent_temperature
from miletalk.llm import get_llm
from miletalk.core.models import Turn, ToolCall
from miletalk.core.output_patches import fix_json_output
from miletalk.core.tools import (
    set_navigation_tools,
    set_current_time,
    set_recent_conversation,
    TOOL_MAP,
    get_tool_by_name,
    ALL_TOOLS,
)
from miletalk.assistants.carmenta.skills import get_skill_registry, SkillDefinition
from miletalk.i18n import t

PROMPTS_DIR = get_prompts_dir("Assistant")

# 最大工具调用次数（防止无限循环）
MAX_TOOL_ITERATIONS = 5


# ============================================================
# 辅助函数
# ============================================================

def _format_time(dt) -> str:
    """格式化时间为字符串"""
    if dt is None:
        return t("none_value")
    return dt.strftime("%Y-%m-%d %H:%M:%S") if hasattr(dt, 'strftime') else str(dt)


def _format_date_only(dt) -> str:
    """只格式化日期部分"""
    if dt is None:
        return t("none_value")
    return dt.strftime("%Y-%m-%d") if hasattr(dt, 'strftime') else str(dt)


def _build_context_message(context: AssistantContext) -> str:
    """从 AssistantContext 构建上下文消息内容"""
    parts = []
    
    # 场景信息
    if context.scenario:
        parts.append(f"<scenario>\n{json.dumps(context.scenario, ensure_ascii=False)}\n</scenario>")
    
    # 时间信息
    parts.append(f"<start_time>\n{_format_time(context.current_time)}\n</start_time>")
    
    # 当前日期
    if context.current_time:
        parts.append(f"<current_date>\n{_format_date_only(context.current_time)}\n</current_date>")
    
    # 对话历史
    turns_json = json.dumps(
        [turn.model_dump(mode="json") for turn in context.turns],
        ensure_ascii=False
    )
    parts.append(f"<turns>\n{turns_json}\n</turns>")
    
    # 记忆
    memories_json = json.dumps(
        [m.model_dump(mode="json") for m in context.recalled_memories],
        ensure_ascii=False
    )
    parts.append(f"<memories>\n{memories_json}\n</memories>")
    
    # 记忆召回信息
    parts.append(
        f"<memory_recall_info>\n"
        f"{t('recall_needs_user_info')}：{context.needs_user_info}\n"
        f"{t('recall_missing_info')}：{context.missing_info}\n"
        f"{t('recall_has_reminder')}：{context.has_reminder}\n"
        f"{t('recall_reminder_content')}：{context.reminder_content}\n"
        f"</memory_recall_info>"
    )
    
    return "\n\n".join(parts)


def _resolve_tools_from_names(tool_names: List[str]) -> List:
    """根据工具名称列表获取对应的工具函数"""
    tools = []
    for name in tool_names:
        tool_func = get_tool_by_name(name)
        if tool_func:
            tools.append(tool_func)
        else:
            print(f"⚠️  未找到工具: {name}")
    return tools


# ============================================================
# CarmentaAssistant 类
# ============================================================

class CarmentaAssistant(AssistantInterface):
    """
    Carmenta 助手 - 自研白盒助手
    
    特点：
    - 完全可控和可观测
    - 支持 Skill 系统（Router -> Specialist 模式）
    - 真实工具调用
    - 内置记忆管理
    """

    def __init__(
        self,
        llm=None,
        enable_skills: bool = True,
        memory_tools=None,
        navigation_tools=None,
    ):
        """
        初始化 Carmenta 助手
        
        Args:
            llm: LangChain LLM 实例（可选，默认使用配置中的模型）
            enable_skills: 是否启用 Skill 系统（默认启用）
            memory_tools: 记忆工具实例（可选）
            navigation_tools: 导航工具实例（可选）
        """
        # 如果没有提供 LLM，使用默认配置
        if llm is None:
            llm = get_llm(
                get_agent_model("assistant"),
                temperature=get_agent_temperature("assistant"),
            )
        
        self.llm = llm
        self.enable_skills = enable_skills
        self.memory_tools = memory_tools
        self.navigation_tools = navigation_tools
        
        # 注入导航工具
        if navigation_tools:
            set_navigation_tools(navigation_tools)
        
        # Skill 注册表
        self.skill_registry = get_skill_registry() if enable_skills else None
        
        # 获取技能专用工具名（这些工具不对主 Agent 暴露）
        SHARED_TOOLS = {"start_navigation"}  # 共享工具列表
        
        skill_only_tool_names = set()
        if self.skill_registry:
            for skill in self.skill_registry.get_all_skills():
                skill_only_tool_names.update(
                    name for name in skill.tool_names if name not in SHARED_TOOLS
                )
        
        # 从 ALL_TOOLS 中排除技能专用工具
        self.base_tools = [t for t in ALL_TOOLS if t.name not in skill_only_tool_names]
        self.base_tool_map = {t.name: t for t in self.base_tools}
        
        # 保留完整工具映射（用于 Skill 执行时）
        self.all_tool_map = TOOL_MAP
        
        # 加载主提示词
        self.system_prompt = self._load_system_prompt()
        
        # 绑定基础工具到 LLM
        if self.base_tools:
            self.llm_with_base_tools = llm.bind_tools(self.base_tools)
        else:
            self.llm_with_base_tools = llm
    
    @property
    def assistant_type(self) -> str:
        return "carmenta"
    
    @property
    def supports_memory_operations(self) -> bool:
        return True
    
    @property
    def has_internal_tools(self) -> bool:
        return False  # 使用我们的工具
    
    @property
    def has_internal_memory(self) -> bool:
        return True  # 内置记忆管理
    
    def _format_tools_for_prompt(self) -> str:
        """格式化工具列表用于提示词"""
        lines = []
        for tool in self.base_tools:
            lines.append(f"- **{tool.name}**: {tool.description}")
        return "\n".join(lines) if lines else t("no_available_tools")
    
    def _format_skills_for_prompt(self) -> str:
        """格式化技能列表用于提示词"""
        if not self.skill_registry:
            return t("no_available_skills")
        
        skills = self.skill_registry.get_all_skills()
        if not skills:
            return t("no_available_skills")
        
        lines = []
        for skill in skills:
            lines.append(f"- **activate_{skill.name}**: {skill.description}")
        return "\n".join(lines)
    
    def _load_system_prompt(self) -> str:
        """加载系统提示词并注入工具/技能列表"""
        prompt_path = PROMPTS_DIR / "assistant.md"
        with open(prompt_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 提取 "## 输入变量" 之前的内容作为 system prompt
        split_markers = ["## 输入变量", "## 输入信息", "## Input Variables", "## Input"]
        for marker in split_markers:
            if marker in content:
                content = content.split(marker)[0].strip()
                break
        
        # 动态注入工具和技能列表
        content = content.replace("{available_tools}", self._format_tools_for_prompt())
        content = content.replace("{available_skills}", self._format_skills_for_prompt())
        
        return content

    def _execute_tool(self, tool_call: Dict[str, Any], tool_map: Dict) -> str:
        """执行工具调用"""
        tool_name = tool_call.get("name")
        tool_args = tool_call.get("args", {})
        
        if tool_name not in tool_map:
            return f"{t('error_unknown_tool')} '{tool_name}'"
        
        tool = tool_map[tool_name]
        try:
            result = tool.invoke(tool_args)
            return result
        except Exception as e:
            return f"{t('tool_exec_error')}: {str(e)}"
    
    # 导航相关工具名称
    NAVIGATION_TOOLS = {"query_navigation_by_date", "query_navigation_by_destination"}
    
    def _extract_navigation_tool_results(self, tool_results: List[Dict]) -> List[Dict]:
        """从工具调用结果中提取导航相关的结果"""
        navigation_results = []
        
        for result in tool_results:
            tool_name = result.get("name", "")
            
            # 直接的导航工具调用
            if tool_name in self.NAVIGATION_TOOLS:
                navigation_results.append(result)
            
            # Skill 激活器的返回值（包含嵌套的工具结果）
            elif tool_name.startswith("activate_"):
                try:
                    skill_output = json.loads(result.get("result", "{}"))
                    nested_results = skill_output.get("tool_results", [])
                    
                    for nested in nested_results:
                        if nested.get("name") in self.NAVIGATION_TOOLS:
                            navigation_results.append(nested)
                except (json.JSONDecodeError, TypeError):
                    pass
        
        return navigation_results
    
    def _run_tool_loop(
        self, 
        messages: List, 
        llm_with_tools,
        tool_map: Dict,
        max_iterations: int = MAX_TOOL_ITERATIONS,
        callbacks: list = None,
        skill_name: str = None,
        formatter = None,
        tool_results_collector: List[Dict] = None,
    ) -> AIMessage:
        """执行工具调用循环"""
        config = {"callbacks": callbacks} if callbacks else {}
        prefix = f" [Skill:{skill_name}]" if skill_name else ""
        
        for iteration in range(max_iterations):
            response = llm_with_tools.invoke(messages, config=config)
            
            if not response.tool_calls:
                return response
            
            # 输出 AI 的预告文本
            if response.content:
                if formatter:
                    formatter.thought_output(response.content, prefix)
                else:
                    timestamp = datetime.now().strftime("%H:%M:%S")
                    print(f"    💬 [{timestamp}]{prefix} {response.content}")
            
            messages.append(response)
            
            for tool_call in response.tool_calls:
                tool_name = tool_call.get("name")
                tool_id = tool_call.get("id")
                tool_args = tool_call.get("args", {})
                
                if formatter:
                    formatter.tool_call_output(tool_call, prefix)
                else:
                    timestamp = datetime.now().strftime("%H:%M:%S")
                    print(f"  🔧 [{timestamp}]{prefix} 调用工具: {json.dumps(tool_call, ensure_ascii=False)}")
                
                result = self._execute_tool(tool_call, tool_map)
                
                if formatter:
                    formatter.tool_result_output(result, prefix)
                else:
                    timestamp = datetime.now().strftime("%H:%M:%S")
                    result_preview = result[:100] + "..." if len(result) > 100 else result
                    print(f"  📋 [{timestamp}]{prefix} 工具结果: {result_preview}")
                
                if tool_results_collector is not None:
                    tool_results_collector.append({
                        "name": tool_name,
                        "args": tool_args,
                        "result": result,
                    })
                
                messages.append(ToolMessage(
                    content=result,
                    tool_call_id=tool_id,
                    name=tool_name
                ))
        
        print(f"⚠️  达到最大工具调用次数 ({max_iterations})，强制结束")
        return llm_with_tools.invoke(messages, config=config)

    def _run_skill(
        self, 
        skill: SkillDefinition,
        user_query: str,
        context: Dict[str, Any],
        callbacks: list = None,
        formatter = None,
    ) -> str:
        """执行 Skill"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"🚀 [{timestamp}] [Skill Activated]: {skill.name}")
        
        skill_tools = _resolve_tools_from_names(skill.tool_names)
        skill_tool_map = {t.name: t for t in skill_tools}
        
        if not skill_tools:
            return t("error_skill_no_tools", name=skill.name)
        
        current_date = context.get("current_date", _format_date_only(datetime.now()))
        skill_instructions = skill.instructions.replace("{current_date}", current_date)
        from miletalk.configs.language import LANGUAGE
        if LANGUAGE == "zh":
            skill_instructions += f"\n\n## 当前时间\n当前日期: {current_date}"
        else:
            skill_instructions += f"\n\n## Current Time\nCurrent date: {current_date}"
        
        messages = [
            SystemMessage(content=skill_instructions),
            HumanMessage(content=user_query)
        ]
        
        skill_llm = self.llm.bind_tools(skill_tools)
        skill_tool_results = []
        
        response = self._run_tool_loop(
            messages=messages,
            llm_with_tools=skill_llm,
            tool_map=skill_tool_map,
            max_iterations=skill.max_iterations,
            callbacks=callbacks,
            skill_name=skill.name,
            formatter=formatter,
            tool_results_collector=skill_tool_results,
        )
        
        result = {
            "response": response.content,
            "tool_results": skill_tool_results,
        }
        return json.dumps(result, ensure_ascii=False)

    def _create_skill_activators(
        self,
        context: Dict[str, Any],
        callbacks: list = None,
        formatter = None
    ) -> List:
        """创建 Skill 激活工具"""
        if not self.skill_registry:
            return []
        
        activators = []
        
        class SkillActivatorInput(BaseModel):
            query: str = Field(description="用户的原始问题")
        
        for skill in self.skill_registry.get_all_skills():
            def create_activator_func(s: SkillDefinition, fmt):
                def activate(query: str) -> str:
                    return self._run_skill(s, query, context, callbacks, formatter=fmt)
                return activate
            
            activator = StructuredTool(
                name=f"activate_{skill.name}",
                description=skill.description,
                func=create_activator_func(skill, formatter),
                args_schema=SkillActivatorInput,
            )
            activators.append(activator)
        
        return activators
    
    def respond(
        self,
        user_input: str,
        context: AssistantContext,
        callbacks: list = None,
        formatter = None,
    ) -> AssistantResponse:
        """
        生成助手回复
        
        实现 AssistantInterface.respond() 方法
        """
        # 设置当前时间
        if context.current_time:
            set_current_time(context.current_time)
        
        # 设置最近对话历史（供路况等需要上下文的工具使用）
        set_recent_conversation(context.turns)
        
        # 打印阶段信息
        timestamp = datetime.now().strftime("%H:%M:%S")
        stage_desc = context.current_stage.description if hasattr(context.current_stage, 'description') else str(context.current_stage)
        current_preview = stage_desc[:50] + "..." if len(stage_desc) > 50 else stage_desc
        print(f"🤖 [{timestamp}] 助手响应阶段 [{context.stage_index + 1}/{context.total_stages}]: \"{current_preview}\"")
        
        # 构建内部上下文
        internal_context = {
            "current_date": _format_date_only(context.current_time) if context.current_time else _format_date_only(datetime.now()),
        }
        
        # 构建消息
        context_message = _build_context_message(context)
        
        # 准备工具：基础工具 + Skill 激活器
        all_tools = list(self.base_tools)
        if self.enable_skills:
            skill_activators = self._create_skill_activators(internal_context, callbacks, formatter)
            all_tools.extend(skill_activators)
        
        tool_map = {t.name: t for t in all_tools}
        llm_with_all_tools = self.llm.bind_tools(all_tools) if all_tools else self.llm
        
        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=context_message)
        ]
        
        # 收集工具调用结果
        tool_results_collector = []
        
        try:
            response = self._run_tool_loop(
                messages=messages,
                llm_with_tools=llm_with_all_tools,
                tool_map=tool_map,
                max_iterations=MAX_TOOL_ITERATIONS,
                callbacks=callbacks,
                formatter=formatter,
                tool_results_collector=tool_results_collector,
            )
            
            response_text = response.content
            
            # 尝试解析 JSON
            try:
                fixed_text = fix_json_output(response_text)
                assistant_turn_data = json.loads(fixed_text)
            except json.JSONDecodeError:
                assistant_turn_data = {"text": response_text, "tool_call": None}
            
        except Exception as exc:
            timestamp = datetime.now().isoformat()
            print(f"[{timestamp}] CarmentaAssistant 调用失败: {exc}")
            raise

        # 处理 tool_call
        primary_tool_call = None
        navigation_destination = None
        
        for tool_result in tool_results_collector:
            if tool_result.get("name") == "start_navigation":
                primary_tool_call = ToolCall(
                    name="start_navigation",
                    arguments=tool_result.get("args", {})
                )
                navigation_destination = tool_result.get("args", {}).get("destination")
                break
        
        # 如果没有 start_navigation，尝试从响应文本解析
        if not primary_tool_call:
            raw_tool_call = assistant_turn_data.get("tool_call")
            if raw_tool_call:
                if isinstance(raw_tool_call, list) and len(raw_tool_call) > 0:
                    raw_tool_call = raw_tool_call[0]
                if isinstance(raw_tool_call, dict):
                    primary_tool_call = ToolCall(**raw_tool_call)
        
        # 提取导航工具结果
        navigation_tool_results = self._extract_navigation_tool_results(tool_results_collector)
        
        return AssistantResponse(
            text=assistant_turn_data.get("text", ""),
            tool_calls=tool_results_collector,
            primary_tool_call=primary_tool_call,
            navigation_destination=navigation_destination,
            navigation_tool_results=navigation_tool_results,
        )


# ============================================================
# 模块级实例化（向后兼容）
# ============================================================

def get_carmenta_assistant(
    llm=None,
    enable_skills: bool = True,
    memory_tools=None,
    navigation_tools=None,
) -> CarmentaAssistant:
    """
    获取 Carmenta 助手实例
    
    这是推荐的获取助手实例的方式，
    支持依赖注入和配置。
    """
    return CarmentaAssistant(
        llm=llm,
        enable_skills=enable_skills,
        memory_tools=memory_tools,
        navigation_tools=navigation_tools,
    )


# 创建默认实例（向后兼容旧代码）
_default_assistant: Optional[CarmentaAssistant] = None


def get_default_assistant() -> CarmentaAssistant:
    """获取默认助手实例（单例）"""
    global _default_assistant
    if _default_assistant is None:
        _default_assistant = CarmentaAssistant()
    return _default_assistant

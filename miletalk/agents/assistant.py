# src/agents/assistant.py
"""
助手智能体 - 支持 Skill 系统的真实工具调用

架构说明：
- Router -> Specialist 模式
- 简单任务：直接由主 Agent 处理
- 复杂任务：路由到专门的 Skill 处理
"""
from __future__ import annotations
from typing import List, Optional, Dict, Any, Callable
from datetime import datetime
import json

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.exceptions import OutputParserException
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage, SystemMessage
from langchain_core.tools import tool

from miletalk.config import get_prompts_dir
from miletalk.llm import get_llm
from miletalk.core.models import Script, Turn, Session, ToolCall, Memory, UserProfile
from miletalk.core.output_patches import fix_json_output
from miletalk.core.tools import (
    set_navigation_tools,
    set_current_time,
    TOOL_MAP,
    get_tool_by_name,
    ALL_TOOLS,
)
from miletalk.skills import get_skill_registry, SkillDefinition

PROMPTS_DIR = get_prompts_dir("Assistant")


# ============================================================
# 配置常量
# ============================================================

# 最大工具调用次数（防止无限循环）
MAX_TOOL_ITERATIONS = 5


# ============================================================
# 辅助函数
# ============================================================

def _format_time(dt) -> str:
    """格式化时间为字符串"""
    if dt is None:
        return "无"
    return dt.strftime("%Y-%m-%d %H:%M:%S") if hasattr(dt, 'strftime') else str(dt)


def _format_date_only(dt) -> str:
    """只格式化日期部分"""
    if dt is None:
        return "无"
    return dt.strftime("%Y-%m-%d") if hasattr(dt, 'strftime') else str(dt)


def _build_context_message(payload: Dict[str, Any]) -> str:
    """构建上下文消息内容"""
    parts = []
    
    # 场景信息
    scenario = payload.get("scenario") or {}
    if scenario:
        parts.append(f"<scenario>\n{json.dumps(scenario, ensure_ascii=False)}\n</scenario>")
    
    # 时间信息
    parts.append(f"<start_time>\n{_format_time(payload.get('start_time'))}\n</start_time>")
    
    # 当前日期
    start_time = payload.get('start_time')
    if start_time:
        parts.append(f"<current_date>\n{_format_date_only(start_time)}\n</current_date>")
    
    # 阶段信息
    stage_index = payload.get("stage_index", 0)
    total_stages = payload.get("total_stages", 1)
    current_stage = payload.get("current_stage") or ""
    parts.append(f"<current_stage>\n第 {stage_index} 个，共 {total_stages} 个\n{current_stage}\n</current_stage>")
    
    # 对话历史
    turns = payload.get("turns_json") or "[]"
    parts.append(f"<turns>\n{turns}\n</turns>")
    
    # 记忆
    memories = payload.get("memories_json") or "[]"
    parts.append(f"<memories>\n{memories}\n</memories>")
    
    # 记忆召回信息
    needs_user_info = payload.get("needs_user_info", False)
    missing_info = payload.get("missing_info") or ""
    has_reminder = payload.get("has_reminder", False)
    reminder_content = payload.get("reminder_content") or ""
    parts.append(f"<memory_recall_info>\n是否需要向用户询问信息：{needs_user_info}\n缺失的信息：{missing_info}\n是否有需要提醒的记忆：{has_reminder}\n需要提醒的内容：{reminder_content}\n</memory_recall_info>")
    
    return "\n\n".join(parts)


def _resolve_tools_from_names(tool_names: List[str]) -> List:
    """
    根据工具名称列表获取对应的工具函数
    
    Args:
        tool_names: 工具名称列表
    
    Returns:
        工具函数列表
    """
    tools = []
    for name in tool_names:
        tool_func = get_tool_by_name(name)
        if tool_func:
            tools.append(tool_func)
        else:
            print(f"⚠️  未找到工具: {name}")
    return tools


# ============================================================
# AssistantAgent 类
# ============================================================

class AssistantAgent:
    """
    助手智能体 - 支持 Skill 系统
    
    架构：Router -> Specialist
    - 简单任务（车控、查询等）：直接处理
    - 复杂任务（导航历史等）：路由到对应 Skill
    """

    def __init__(self, llm, enable_skills: bool = True):
        """
        初始化助手智能体
        
        Args:
            llm: LangChain LLM 实例
            enable_skills: 是否启用 Skill 系统（默认启用）
        """
        self.llm = llm
        self.enable_skills = enable_skills
        
        # Skill 注册表（需要先初始化，以便获取技能专用工具列表）
        self.skill_registry = get_skill_registry() if enable_skills else None
        
        # 获取技能专用工具名（这些工具不对主 Agent 暴露）
        # 注意：某些工具（如 start_navigation）是"共享工具"，既被 Skill 使用，也应对主 Agent 可用
        SHARED_TOOLS = {"start_navigation"}  # 共享工具列表
        
        skill_only_tool_names = set()
        if self.skill_registry:
            for skill in self.skill_registry.get_all_skills():
                # 只排除非共享的 Skill 专用工具
                skill_only_tool_names.update(
                    name for name in skill.tool_names if name not in SHARED_TOOLS
                )
        
        # 从 ALL_TOOLS 中排除技能专用工具，保留基础工具和共享工具
        self.base_tools = [t for t in ALL_TOOLS if t.name not in skill_only_tool_names]
        self.base_tool_map = {t.name: t for t in self.base_tools}
        
        # 保留完整工具映射（用于 Skill 执行时）
        self.all_tool_map = TOOL_MAP
        
        # 加载主提示词（需要在 tools 和 skills 初始化后）
        self.system_prompt = self._load_system_prompt()
        
        # 绑定基础工具到 LLM
        if self.base_tools:
            self.llm_with_base_tools = llm.bind_tools(self.base_tools)
        else:
            self.llm_with_base_tools = llm
    
    def _format_tools_for_prompt(self) -> str:
        """格式化工具列表用于提示词（描述来自 @tool 的 docstring）"""
        lines = []
        for tool in self.base_tools:
            lines.append(f"- **{tool.name}**: {tool.description}")
        return "\n".join(lines) if lines else "（无可用工具）"
    
    def _format_skills_for_prompt(self) -> str:
        """格式化技能列表用于提示词"""
        if not self.skill_registry:
            return "（无可用技能）"
        
        skills = self.skill_registry.get_all_skills()
        if not skills:
            return "（无可用技能）"
        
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
        split_markers = ["## 输入变量", "## 输入信息", "## Input"]
        for marker in split_markers:
            if marker in content:
                content = content.split(marker)[0].strip()
                break
        
        # 动态注入工具和技能列表
        content = content.replace("{available_tools}", self._format_tools_for_prompt())
        content = content.replace("{available_skills}", self._format_skills_for_prompt())
        
        return content

    def _print_chain_error(self, error: Exception):
        """打印错误信息"""
        timestamp = datetime.now().isoformat()
        print(f"[{timestamp}] AssistantAgent 调用失败: {error}")
        raw_output = getattr(error, "llm_output", None)
        if raw_output:
            print(f"[{timestamp}] AssistantAgent 原始输出:\n{raw_output}")
    
    def _get_tools_by_names(self, tool_names: List[str]) -> List:
        """根据名称列表获取工具"""
        return _resolve_tools_from_names(tool_names)
    
    def _execute_tool(self, tool_call: Dict[str, Any], tool_map: Dict) -> str:
        """执行工具调用"""
        tool_name = tool_call.get("name")
        tool_args = tool_call.get("args", {})
        
        if tool_name not in tool_map:
            return f"错误: 未知工具 '{tool_name}'"
        
        tool = tool_map[tool_name]
        try:
            result = tool.invoke(tool_args)
            return result
        except Exception as e:
            return f"工具执行错误: {str(e)}"
    
    # 导航相关工具名称
    NAVIGATION_TOOLS = {"query_navigation_by_date", "query_navigation_by_destination"}
    
    def _extract_navigation_tool_results(self, tool_results: List[Dict]) -> List[Dict]:
        """
        从工具调用结果中提取导航相关的结果
        
        包括：
        - 直接调用的导航工具结果
        - Skill 内部调用的导航工具结果（从 Skill 返回值中解析）
        
        Args:
            tool_results: 工具调用结果列表
            
        Returns:
            导航工具调用结果列表
        """
        navigation_results = []
        
        for result in tool_results:
            tool_name = result.get("name", "")
            
            # 直接的导航工具调用
            if tool_name in self.NAVIGATION_TOOLS:
                navigation_results.append(result)
            
            # Skill 激活器的返回值（包含嵌套的工具结果）
            elif tool_name.startswith("activate_"):
                try:
                    # 尝试解析 Skill 返回的 JSON
                    skill_output = json.loads(result.get("result", "{}"))
                    nested_results = skill_output.get("tool_results", [])
                    
                    # 从嵌套结果中提取导航工具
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
        """
        执行工具调用循环
        
        Args:
            messages: 消息列表
            llm_with_tools: 绑定了工具的 LLM
            tool_map: 工具名称到工具的映射
            max_iterations: 最大迭代次数
            callbacks: 回调列表
            skill_name: Skill 名称（用于日志）
            formatter: 输出格式化器
            tool_results_collector: 可选的列表，用于收集工具调用结果
        
        Returns:
            最终的 AI 消息
        """
        config = {"callbacks": callbacks} if callbacks else {}
        prefix = f" [Skill:{skill_name}]" if skill_name else ""
        
        for iteration in range(max_iterations):
            # 调用 LLM
            response = llm_with_tools.invoke(messages, config=config)
            
            # 检查是否有工具调用
            if not response.tool_calls:
                # 没有工具调用，直接返回最终响应
                return response
            
            # 有工具调用，先输出 AI 的预告文本（如果有）
            # 注意：预告文本只实时输出，不合并到最终响应中（避免重复）
            if response.content:
                if formatter:
                    formatter.thought_output(response.content, prefix)
                else:
                    timestamp = datetime.now().strftime("%H:%M:%S")
                    print(f"    💬 [{timestamp}]{prefix} {response.content}")
            
            # 执行工具调用
            messages.append(response)
            
            for tool_call in response.tool_calls:
                tool_name = tool_call.get("name")
                tool_id = tool_call.get("id")
                tool_args = tool_call.get("args", {})
                
                # 输出工具调用信息
                if formatter:
                    formatter.tool_call_output(tool_name, tool_args, prefix)
                else:
                    timestamp = datetime.now().strftime("%H:%M:%S")
                    print(f"  🔧 [{timestamp}]{prefix} 调用工具: {tool_name}({json.dumps(tool_args, ensure_ascii=False)})")
                
                # 执行工具
                result = self._execute_tool(tool_call, tool_map)
                
                # 输出工具结果
                if formatter:
                    formatter.tool_result_output(result, prefix)
                else:
                    timestamp = datetime.now().strftime("%H:%M:%S")
                    result_preview = result[:100] + "..." if len(result) > 100 else result
                    print(f"  📋 [{timestamp}]{prefix} 工具结果: {result_preview}")
                
                # 收集工具调用结果（如果提供了收集器）
                if tool_results_collector is not None:
                    tool_results_collector.append({
                        "name": tool_name,
                        "args": tool_args,
                        "result": result,
                    })
                
                # 添加工具结果到消息
                messages.append(ToolMessage(
                    content=result,
                    tool_call_id=tool_id,
                    name=tool_name
                ))
        
        # 达到最大迭代次数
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
        """
        执行 Skill
        
        Args:
            skill: Skill 定义
            user_query: 用户原始问题
            context: 上下文信息（包含 current_date 等）
            callbacks: 回调列表
            formatter: 输出格式化器
        
        Returns:
            Skill 执行结果
        """
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"🚀 [{timestamp}] [Skill Activated]: {skill.name}")
        
        # 1. 准备该 Skill 专用的工具箱
        skill_tools = self._get_tools_by_names(skill.tool_names)
        skill_tool_map = {t.name: t for t in skill_tools}
        
        if not skill_tools:
            return f"错误: Skill '{skill.name}' 没有可用的工具"
        
        # 2. 构造 Skill 专用的 Prompt
        # 注入当前日期到指令中
        current_date = context.get("current_date", _format_date_only(datetime.now()))
        skill_instructions = skill.instructions.replace("{current_date}", current_date)
        
        # 添加当前日期信息
        skill_instructions += f"\n\n## 当前时间\n当前日期: {current_date}"
        
        # 3. 构建消息
        messages = [
            SystemMessage(content=skill_instructions),
            HumanMessage(content=user_query)
        ]
        
        # 4. 绑定工具并执行循环
        skill_llm = self.llm.bind_tools(skill_tools)
        
        # 收集工具调用结果（Skill 内部也需要收集，以便传递给父级）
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
        
        # 返回响应内容和工具调用结果（以 JSON 格式编码）
        result = {
            "response": response.content,
            "tool_results": skill_tool_results,
        }
        return json.dumps(result, ensure_ascii=False)

    def _create_skill_activators(self, context: Dict[str, Any], callbacks: list = None, formatter = None) -> List:
        """
        创建 Skill 激活工具
        
        为每个注册的 Skill 创建一个激活工具，
        LLM 可以通过调用这些工具来激活对应的 Skill。
        
        Args:
            context: 上下文信息
            callbacks: 回调列表
            formatter: 输出格式化器
        
        Returns:
            Skill 激活工具列表
        """
        from langchain_core.tools import StructuredTool
        from pydantic import BaseModel, Field
        
        if not self.skill_registry:
            return []
        
        activators = []
        
        # 定义输入 schema
        class SkillActivatorInput(BaseModel):
            query: str = Field(description="用户的原始问题")
        
        for skill in self.skill_registry.get_all_skills():
            # 使用闭包捕获 skill 和 formatter
            def create_activator_func(s: SkillDefinition, fmt):
                def activate(query: str) -> str:
                    return self._run_skill(s, query, context, callbacks, formatter=fmt)
                return activate
            
            # 创建 StructuredTool
            activator = StructuredTool(
                name=f"activate_{skill.name}",
                description=skill.description,
                func=create_activator_func(skill, formatter),
                args_schema=SkillActivatorInput,
            )
            activators.append(activator)
        
        return activators
    
    def generate_turn(
        self, 
        script: Script, 
        session: Session, 
        memories: List[Memory], 
        user_profile: UserProfile, 
        turn_id: int,
        current_stage: str,
        stage_index: int,
        start_time = None,
        end_time = None,
        scenario: dict = None,
        needs_user_info: bool = False,
        missing_info: str = "",
        has_reminder: bool = False,
        reminder_content: str = "",
        callbacks: list = None,
        formatter = None,
    ) -> Turn:
        """
        根据脚本、会话、记忆、用户档案和当前阶段生成助手发言
        
        使用 Router -> Specialist 模式：
        - 简单任务直接处理
        - 复杂任务路由到对应 Skill
        """
        # 设置当前时间
        if start_time:
            set_current_time(start_time)
        
        # 打印传入的阶段信息
        timestamp = datetime.now().strftime("%H:%M:%S")
        current_preview = current_stage[:50] + "..." if len(current_stage) > 50 else current_stage
        print(f"🤖 [{timestamp}] 助手响应阶段 [{stage_index + 1}/{len(script.stages)}]: \"{current_preview}\"")
        
        # 输出轮次标题（在阶段信息之后）
        if formatter:
            formatter.turn_start("assistant", turn_id)
        
        # 准备数据
        turns_json = json.dumps(
            [turn.model_dump(mode="json") for turn in session.turns], 
            ensure_ascii=False
        )
        memories_json = json.dumps(
            [memory.model_dump(mode="json") for memory in memories], 
            ensure_ascii=False
        )
        
        # 构建上下文
        context = {
            "session": session,
            "turns_json": turns_json,
            "memories_json": memories_json,
            "current_stage": current_stage,
            "stage_index": stage_index,
            "total_stages": len(script.stages),
            "start_time": start_time,
            "end_time": end_time,
            "scenario": scenario or {},
            "needs_user_info": needs_user_info,
            "missing_info": missing_info,
            "has_reminder": has_reminder,
            "reminder_content": reminder_content,
            "current_date": _format_date_only(start_time) if start_time else _format_date_only(datetime.now()),
        }
        
        # 构建消息
        context_message = _build_context_message(context)
        
        # 准备工具：基础工具 + Skill 激活器
        all_tools = list(self.base_tools)
        if self.enable_skills:
            skill_activators = self._create_skill_activators(context, callbacks, formatter)
            all_tools.extend(skill_activators)
        
        tool_map = {t.name: t for t in all_tools}
        llm_with_all_tools = self.llm.bind_tools(all_tools) if all_tools else self.llm
        
        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=context_message)
        ]
        
        # 收集工具调用结果（用于 answer_checker 判断导航信息使用）
        tool_results_collector = []
        
        try:
            # 执行工具调用循环
            response = self._run_tool_loop(
                messages=messages,
                llm_with_tools=llm_with_all_tools,
                tool_map=tool_map,
                max_iterations=MAX_TOOL_ITERATIONS,
                callbacks=callbacks,
                formatter=formatter,
                tool_results_collector=tool_results_collector,
            )
            
            # 解析响应
            response_text = response.content
            
            # 尝试解析 JSON
            try:
                fixed_text = fix_json_output(response_text)
                assistant_turn_data = json.loads(fixed_text)
            except json.JSONDecodeError:
                # 如果不是 JSON，将整个响应作为 text
                assistant_turn_data = {"text": response_text, "tool_call": None}
            
        except OutputParserException as exc:
            self._print_chain_error(exc)
            raise
        except Exception as exc:
            self._print_chain_error(exc)
            raise

        # 处理 tool_call
        # 优先从实际执行的工具调用中提取（真实工具调用系统）
        tool_call_obj = None
        
        # 查找 start_navigation 调用（用于记录导航行为）
        for tool_result in tool_results_collector:
            if tool_result.get("name") == "start_navigation":
                tool_call_obj = ToolCall(
                    name="start_navigation",
                    arguments=tool_result.get("args", {})
                )
                break  # 使用第一个 start_navigation 调用
        
        # 如果没有 start_navigation，尝试从响应文本解析（兼容旧逻辑）
        if not tool_call_obj:
            raw_tool_call = assistant_turn_data.get("tool_call")
            if raw_tool_call:
                if isinstance(raw_tool_call, list) and len(raw_tool_call) > 0:
                    raw_tool_call = raw_tool_call[0]
                if isinstance(raw_tool_call, dict):
                    tool_call_obj = ToolCall(**raw_tool_call)
        
        assistant_turn = Turn(
            id=turn_id,
            speaker="assistant",
            text=assistant_turn_data.get("text", ""),
            answer=False,
            tool_call=tool_call_obj,
        )
        
        # 处理 Skill 返回的嵌套工具结果（用于 answer_checker）
        navigation_tool_results = self._extract_navigation_tool_results(tool_results_collector)
        
        # 返回：Turn, 导航工具结果, 所有工具调用记录
        return assistant_turn, navigation_tool_results, tool_results_collector


# ============================================================
# 模块级实例化
# ============================================================

from miletalk.config import get_agent_model, get_agent_temperature

llm = get_llm(
    get_agent_model("assistant"), 
    temperature=get_agent_temperature("assistant"),
)

# 创建支持 Skill 系统的 assistant 实例
# 工具列表直接从 miletalk/core/tools.py 的 ALL_TOOLS 获取
assistant = AssistantAgent(llm, enable_skills=True)
